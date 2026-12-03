import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bedach import review_footings
from foundation import footing_contact_evidence, legacy_shear_strip, review_som_bearing, review_som_shear_width, uniaxial_contact
from template_report import text_value, withheld_check_keys
from integration import BEDACH_SOURCES, SOM
from unresolved import linked_filenames, source_dependency, write_unresolved
from workbook import load_source_workbook


class FoundationTests(unittest.TestCase):
    def test_contact_evidence_respects_axes_and_outside_edge(self):
        for x, y, axis, expected_length, expected_peak in (
            (-90, 0, "x", 1.8, 200 / (2 * 1.8)),
            (0, -60, "y", 1.2, 200 / (3 * 1.2)),
        ):
            result = footing_contact_evidence(100, 2, 3, x, y, False)
            self.assertEqual(result["moment_axis"], axis)
            self.assertAlmostEqual(result["contact_length_m"], expected_length)
            self.assertAlmostEqual(result["q_max_kpa"], expected_peak)
        self.assertEqual(footing_contact_evidence(100, 2, 3, 10, 90, False)["status"], "withheld")
        self.assertIsNone(footing_contact_evidence(100, 2, 3, 0, 100, False)["q_max_kpa"])
        self.assertEqual(footing_contact_evidence(100, 2, 3, 6, 5, True)["status"], "linear_full_contact")

    def test_biaxial_resultant_distinguishes_kern_and_footprint_edges(self):
        interior = footing_contact_evidence(100, 2, 4, -40, 20, False)
        self.assertEqual(interior["status"], "withheld")
        self.assertEqual(interior["resultant"]["eccentricity_along_width_m"], .2)
        self.assertEqual(interior["resultant"]["eccentricity_along_length_m"], -.4)
        self.assertAlmostEqual(interior["resultant"]["kern_ratio"], 1.2)
        self.assertFalse(interior["resultant"]["at_or_beyond_edge"])
        for y in (-100, 100):
            edge = footing_contact_evidence(100, 2, 4, 1, y, False)
            self.assertTrue(edge["resultant"]["at_or_beyond_edge"])
            self.assertIn("cannot equilibrate", edge["reason"])
            self.assertNotIn("q_max_kpa", edge)

    def test_legacy_strip_widths_and_workbook_results(self):
        book = load_source_workbook(SOM, data_only=True)
        review = review_som_shear_width(book, {"D18": 3.6, "B21": 0}, {"D18": 4.2, "B21": 0})
        for section, expected_ayad in zip(review["sections"], (125.4534972207495, 157.84964761904763)):
            self.assertTrue(all(item["matches"] for item in section["baseline_comparison"].values()))
            replay, pier_plan, ayad = section["scenarios"]
            self.assertAlmostEqual(pier_plan["width_m"], 3.8, places=5)
            self.assertAlmostEqual(replay["width_m"], 3.6, places=5)
            self.assertAlmostEqual(ayad["width_m"], 4.2, places=5)
            self.assertEqual([round(row["width_m"], 1) for row in section["scenarios"]], [3.6, 3.8, 4.2])
            self.assertAlmostEqual(ayad["outputs"]["E56"], expected_ayad, places=5)
            self.assertGreater(ayad["outputs"]["E58"], pier_plan["outputs"]["E58"])
            self.assertLess(ayad["outputs"]["E68"], replay["outputs"]["E68"])
        self.assertIsNone(legacy_shear_strip(3.6, 0, 100, 800, 16, 200)["E68"])
        with self.assertRaises(ValueError):
            legacy_shear_strip(3.6, 3.7, 100, 800, 16, 200)
        with self.assertRaises(ValueError):
            review_som_shear_width(book, {"D18": 3.6, "B21": 0.1})

    def test_footing_shear_publication_uses_active_values(self):
        sheet = load_source_workbook(SOM, data_only=True)["FOOTING DESIGN"]
        archived = sheet["D65"].value
        for demand, comparison in (
            (.05, "Shear below worksheet limit"),
            (.23, "Shear equals worksheet limit"),
            (.25, "Shear exceeds worksheet limit"),
            (-.19, "Shear sign requires review"),
            ("#REF!", "Shear comparison withheld"),
        ):
            sheet["E60"] = demand
            self.assertEqual(text_value(sheet["D65"]), comparison)
        self.assertEqual(sheet["D65"].value, archived)

    def test_anchorage_publication_withholds_unresolved_verdict(self):
        sheet = load_source_workbook(SOM, data_only=True)["Deck Anchorage"]
        self.assertEqual(text_value(sheet["H16"]), sheet["H16"].value)
        sheet["H15"] = "#REF!"
        self.assertEqual(text_value(sheet["H16"]), "Check withheld")
        sheet["H36"] = 2
        self.assertEqual(text_value(sheet["H37"]), "Archived threshold failed")
        withheld = withheld_check_keys(["Deck Anchorage!H16", "Deck Anchorage!H37"])
        self.assertEqual(withheld, {("Deck Anchorage", "H16"), ("Deck Anchorage", "H37")})
        self.assertEqual(text_value(sheet["H16"], withheld),
                         "Check withheld: reconstructed inputs require engineering review")
        self.assertEqual(text_value(sheet["H37"], withheld),
                         "Check withheld: reconstructed inputs require engineering review")

    def test_som_bearing_follows_active_capacity_and_exposes_peak_adjustment(self):
        book = load_source_workbook(SOM, data_only=True)
        cases = review_som_bearing(book)
        self.assertEqual(len(cases), 11)
        self.assertEqual(cases[0]["screen"], "Within active SBC")
        self.assertAlmostEqual(cases[0]["peak_difference_kpa"], 0)
        self.assertEqual(cases[0]["service_actions"]["compression_kn"],
                         book["STABILITY CHECK FOR PIER"]["D213"].value)
        self.assertAlmostEqual(cases[0]["sbc_utilisation"],
                               cases[0]["model_max_kpa"] / cases[0]["active_sbc_kpa"])
        self.assertLessEqual(cases[0]["contact_evidence"]["resultant"]["kern_ratio"], 1)
        self.assertIn("toe moments", cases[-1]["service_actions"]["basis"])
        adjusted = [case["workbook_max_cell"] for case in cases
                    if case["peak_difference_kpa"] > 10]
        self.assertEqual(adjusted, ["D225", "D279"])
        self.assertAlmostEqual(cases[-1]["model_max_kpa"], 159.922568, places=5)
        book["STABILITY CHECK FOR PIER"]["G17"] = 130
        self.assertEqual(review_som_bearing(book)[0]["screen"], "Exceeds active SBC")
        book["STABILITY CHECK FOR PIER"]["H213"] = 10_000
        uplift = review_som_bearing(book)[0]
        self.assertEqual(uplift["screen"], "Withheld: uplift")
        self.assertIsNone(uplift["sbc_utilisation"])
        book["STABILITY CHECK FOR PIER"]["H213"] = "#N/A"
        self.assertEqual(review_som_bearing(book)[0]["screen"], "Unavailable")

    def test_full_and_partial_contact_equilibrium(self):
        full = uniaxial_contact(600, 6, 2, 600)
        self.assertEqual(full["state"], "full_contact")
        self.assertEqual(full["q_min_kpa"], 0)
        self.assertEqual(full["q_max_kpa"], 100)
        partial = uniaxial_contact(600, 6, 2, -1200)
        self.assertEqual(partial["state"], "partial_contact")
        contact = partial["contact_length_m"]
        self.assertEqual(contact, 3)
        self.assertAlmostEqual(partial["q_max_kpa"] * 2 * contact / 2, 600)
        self.assertAlmostEqual((3 - contact / 3) * 600, 1200)

    def test_edge_withholds_pressure_and_invalid_load_fails(self):
        for moment in (1800, -1800, 1900):
            result = uniaxial_contact(600, 6, 2, moment)
            self.assertEqual(result["state"], "resultant_at_or_beyond_edge")
            self.assertIsNone(result["q_max_kpa"])
        with self.assertRaises(ValueError):
            uniaxial_contact(0, 6, 2, 600)

    def test_bedach_diagnostics_keep_archived_pressure(self):
        book = load_source_workbook(BEDACH_SOURCES["bedach-high"], data_only=True)
        abutment, return_wall = review_footings(book)
        self.assertEqual(abutment["uniaxial_contact"]["state"], "partial_contact")
        self.assertAlmostEqual(abutment["uniaxial_contact"]["q_max_kpa"], 15.38, delta=.01)
        self.assertAlmostEqual(abutment["archived_pressure_kpa"], 187.68)
        self.assertIsNone(return_wall["uniaxial_contact"]["q_max_kpa"])
        book[abutment["sheet"]][abutment["transverse_moment_cell"]] = 5
        self.assertIsNone(review_footings(book)[0]["uniaxial_contact"])

    def test_trace_external_refs_without_using_cached_values(self):
        names = linked_filenames(SOM)
        expected = "AQUEDUCT ACROSS SOM RIVER 181205.xls"
        self.assertEqual(source_dependency("=[1]TROUGH!A21", names),
                         ("External reference", expected, "[1]TROUGH!A21"))
        self.assertEqual(source_dependency("=#REF!", names)[0], "Source formula error")
        with TemporaryDirectory() as folder:
            source = Path(folder) / "audit.csv"
            target = Path(folder) / "unresolved.csv"
            source.write_text("sheet,cell,status,formula,replayed_formula\n"
                              "Table,F5,UNRESOLVED,=[1]TROUGH!A21,\n"
                              "Table,F6,MATCH,=F5,\n"
                              "Other,A1,UNRESOLVED,=SUM('TABLE'!$F$5:$F$6),\n"
                              "Other,A2,UNRESOLVED,=10,=A1\n", encoding="utf-8")
            self.assertEqual(write_unresolved(SOM, source, target),
                             {"External reference": 1, "Depends on external reference or source error": 2})
            with target.open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(json.loads(rows[-1]["unresolved_precedents"]), [["Other", "A1"]])
            self.assertEqual(json.loads(rows[-1]["terminal_precedents"])[0]["linked_workbook"],
                             expected)

    def test_dependency_priority_counts_shared_descendants_once(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "audit.csv"
            target = Path(folder) / "unresolved.csv"
            priority = Path(folder) / "dependency-priority.csv"
            source.write_text("sheet,cell,status,formula,replayed_formula\n"
                              "Table,F5,UNRESOLVED,=[1]TROUGH!A21,\n"
                              "Table,F6,UNRESOLVED,=[1]TROUGH!A22,\n"
                              "Table,F7,UNRESOLVED,=F5+F6,\n"
                              "Table,F8,UNRESOLVED,=#REF!,\n", encoding="utf-8")
            write_unresolved(SOM, source, target, priority_csv=priority)
            with priority.open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(rows[0]["source"], "AQUEDUCT ACROSS SOM RIVER 181205.xls")
            self.assertEqual(rows[0]["affected_formula_count"], "3")
            self.assertEqual(rows[0]["source_cells"], "Table!F5 | Table!F6")
            self.assertEqual(rows[1]["affected_formula_count"], "1")
