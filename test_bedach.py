"""Regression checks for the BEDACH extension and its archived sources."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bedach import review_estimate, review_footings, review_measurements
from integration import BEDACH_SOURCES, SIRVAL
from openpyxl import load_workbook
from repair import bedach_load_summary_repairs, bedach_title_array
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
