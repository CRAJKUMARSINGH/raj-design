"""Regression checks for the BEDACH extension and its archived sources."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bedach import review_estimate, review_footings, review_measurements
from engine import calculate, sheet_values
from integration import BEDACH_SOURCES, SIRVAL, SOM
from openpyxl import load_workbook
from repair import (bedach_load_summary_repairs, bedach_stress_diagram_repairs,
                    bedach_title_array, deck_anchorage_repairs, plan_repairs)
from workbook import load_source_workbook, write_workbook


class BedachTests(unittest.TestCase):
    def test_estimates_reconcile_and_retain_zero_quantity(self):
        with TemporaryDirectory() as directory:
            for case, expected, zero in (
                ("bedach-high", 109201445.98, 0),
                ("bedach-submersible", 100003890.16, 1),
            ):
                with self.subTest(case=case):
                    source = load_source_workbook(BEDACH_SOURCES[case], data_only=True)
                    report = review_estimate(source, Path(directory) / "estimate.csv")
                    self.assertAlmostEqual(report["abstract_recomputed_inr"], expected, places=2)
                    self.assertTrue(report["abstract_matches"])
                    self.assertEqual(report["line_status"]["ZERO QUANTITY"], zero)
                    self.assertEqual(report["line_status"]["MATCH"], 35 - zero)
                    self.assertEqual(report["general_abstract_grand_total_recomputed_inr"],
                                     report["general_abstract_grand_total_inr"])

    def test_footing_screen_does_not_accept_archived_pressure_as_verified(self):
        workbook = load_source_workbook(BEDACH_SOURCES["bedach-high"], data_only=True)
        abutment, return_wall = review_footings(workbook)
        self.assertEqual(abutment["status"], "Outside middle third")
        self.assertAlmostEqual(return_wall["eccentricity_m"], 2.16202197)
        self.assertEqual(return_wall["status"], "Resultant at or beyond footing edge")

    def test_dimensioned_bedach_volume_check(self):
        workbook = load_source_workbook(BEDACH_SOURCES["bedach-high"], data_only=True)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.csv"
            review = review_measurements(workbook, path)
            with path.open(encoding="utf-8-sig", newline="") as stream:
                rows = {item["source_cell"]: item for item in csv.DictReader(stream)}
            excavation = rows["Bridge measurements!H12"]
            self.assertEqual(excavation["status"], "MATCH")
            self.assertAlmostEqual(float(excavation["rectangular_product_m3"]), 697.5422838641477)
            self.assertEqual(rows["Bridge measurements!H14"]["status"], "SOURCE ONLY")
            self.assertEqual(review["lines"], sum(review["status"].values()))

    def test_reconstructed_local_links(self):
        changes = bedach_load_summary_repairs(
            BEDACH_SOURCES["bedach-submersible"], BEDACH_SOURCES["bedach-high"], SIRVAL)
        by_cell = {cell: formula for _, cell, _, formula in changes}
        self.assertEqual(len(by_cell), 60)
        self.assertEqual(by_cell["A5"], "LLOAD!I31")
        self.assertEqual(by_cell["C17"], "LLOAD!H273+LLOAD!H274")

    def test_anchorage_reconstruction_uses_local_afflux_evidence(self):
        for case, source in (("sirval", SIRVAL), *BEDACH_SOURCES.items()):
            with self.subTest(case=case):
                changes, evidence = deck_anchorage_repairs(source, case, SOM)
                self.assertEqual(len(changes), 6)
                self.assertEqual(len(evidence), 6)
                self.assertEqual({item["cell"] for item in evidence},
                                 {"L6", "D7", "F9", "E20", "I24", "F26"})
                self.assertTrue(all(item["status"] == "reconstructed_requires_engineering_review"
                                    for item in evidence))
                self.assertTrue(all(item["donor_workbook"] == SOM.name and item["dependency_map"]
                                    for item in evidence))
                velocity = next(item for item in evidence if item["cell"] == "E20")
                if case == "sirval":
                    self.assertEqual(velocity["source_cells"],
                                     ["afflux calculation!C13", "afflux calculation!C83"])
                else:
                    cell = "B91" if case == "bedach-high" else "B92"
                    self.assertEqual(velocity["source_cells"], [f"afflux calculation!{cell}"])
                    self.assertEqual(velocity["output_unit"], "m/s")

    def test_literal_anchorage_errors_become_formulas_in_generated_copy(self):
        source = BEDACH_SOURCES["bedach-submersible"]
        changes, _ = deck_anchorage_repairs(source, "bedach-submersible", SOM)
        values = {cell: index + 1 for index, (_, cell, _, _) in enumerate(changes)}
        with TemporaryDirectory() as directory:
            output = Path(directory) / "review.xlsx"
            write_workbook(source, output, {}, computed={
                ("Deck Anchorage", cell): value for cell, value in values.items()
            }, repairs=changes)
            formulas = load_workbook(output)["Deck Anchorage"]
            cached = load_workbook(output, data_only=True)["Deck Anchorage"]
            self.assertEqual(formulas["D7"].data_type, "f")
            self.assertEqual(formulas["D7"].value, "='afflux calculation'!B87")
            self.assertEqual(cached["D7"].value, values["D7"])

    def test_sirval_anchorage_recalculates_from_local_afflux_and_title(self):
        changes, evidence = deck_anchorage_repairs(SIRVAL, "sirval", SOM)
        repairs = [*plan_repairs(SIRVAL, restore_deck_heading=True), *changes]
        transfer = next(item for item in evidence if item["cell"] == "I24")
        self.assertEqual(transfer["donor_workbook"], SOM.name)
        self.assertEqual(transfer["donor_formula"], "=D24+'afflux calculation'!B78")
        self.assertEqual(transfer["replayed_formula"], "=D24+'afflux calculation'!B84")
        with TemporaryDirectory() as directory:
            copy = Path(directory) / "sirval-review.xlsx"
            for afflux, title in ((0.14, "HIGH LEVEL BRIDGE - ACROSS SIRVAL RIVER"),
                                  (0.25, "SIRVAL local title variation")):
                write_workbook(SIRVAL, copy, {"afflux calculation!B84": afflux}, repairs=repairs)
                if title == "SIRVAL local title variation":
                    workbook = load_workbook(copy)
                    try:
                        workbook["STABILITY CHECK FOR PIER"]["A2"] = title
                        workbook.save(copy)
                    finally:
                        workbook.close()
                values = sheet_values(copy, calculate(copy, {}, typed=True))
                self.assertEqual(values["Deck Anchorage", "A2"], title)
                self.assertAlmostEqual(values["Deck Anchorage", "D7"], afflux)
                self.assertAlmostEqual(values["Deck Anchorage", "F26"], afflux)
                self.assertAlmostEqual(values["Deck Anchorage", "I24"],
                                       values["Deck Anchorage", "D24"] + afflux)

    def test_stress_diagram_links_match_sirval_drawing_and_archive(self):
        changes, evidence = bedach_stress_diagram_repairs(BEDACH_SOURCES["bedach-high"], SIRVAL)
        self.assertEqual(len(changes), 3)
        self.assertEqual({item["cell"] for item in evidence}, {"B8", "F8", "D18"})
        self.assertEqual([item["archived_value"] for item in evidence], [1, 1, 6.45])
        self.assertTrue(all(item["status"] == "reconstructed_requires_engineering_review"
                            for item in evidence))

    def test_native_array_and_print_metadata(self):
        high = BEDACH_SOURCES["bedach-high"]
        submersible = BEDACH_SOURCES["bedach-submersible"]
        array = bedach_title_array(high)
        with TemporaryDirectory() as directory:
            copy = Path(directory) / "review.xlsx"
            write_workbook(high, copy, {}, computed={}, array_values=array)
            book = load_workbook(copy, data_only=True)
            self.assertIn("HIGH-LEVEL SKEW BRIDGE", book["Tech Report"]["D3"].value)
            self.assertEqual(book["Tech Report"]["K3"].value, 0)
            self.assertEqual(load_workbook(copy)["Tech Report"].array_formulae, {"D3": "D3:K3"})
            self.assertEqual(len(write_workbook(submersible, copy, {})), 11)
            self.assertIn("Bridge measurements", load_workbook(copy).sheetnames)


class TestArchivedSkewLoadBenchmark(unittest.TestCase):
    def test_compatible_and_incompatible_archived_load_chains(self):
        from bedach import review_skew_load_benchmark
        from integration import BEDACH_SOURCES
        from workbook import load_source_workbook

        for key, should_replay in (("bedach-high", True), ("bedach-submersible", False)):
            with self.subTest(case=key):
                archived = load_source_workbook(BEDACH_SOURCES[key], data_only=True)
                formulas = load_source_workbook(BEDACH_SOURCES[key])
                try:
                    result = review_skew_load_benchmark(archived, formulas)
                    self.assertEqual(result["skew_deg"], 30)
                    self.assertAlmostEqual(result["cosine_delta"], 0.0001326906210243)
                    self.assertEqual(result["structural_skew"]["status"], "withheld")
                    replay = result["live_load_assembly"]
                    if should_replay:
                        self.assertTrue(replay["matches"])
                        self.assertAlmostEqual(replay["recomputed_kn"], 788.2663473053892)
                        formulas["LLOAD"]["I173"] = "=I170+I171"
                        modified = review_skew_load_benchmark(archived, formulas)
                        self.assertIn("LLOAD!I173", modified["live_load_assembly"]["source_formula_differences"])
                    else:
                        self.assertEqual(replay["status"], "withheld")
                finally:
                    archived.close()
                    formulas.close()
