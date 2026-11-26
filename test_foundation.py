from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bedach import review_footings
from foundation import uniaxial_contact
from integration import BEDACH_SOURCES, SOM
from unresolved import linked_filenames, source_dependency, write_unresolved
from workbook import load_source_workbook


class FoundationTests(unittest.TestCase):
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
                              "Table,F6,MATCH,=F5,\n", encoding="utf-8")
            self.assertEqual(write_unresolved(SOM, source, target), {"External reference": 1})
            self.assertIn(expected, target.read_text(encoding="utf-8-sig"))
