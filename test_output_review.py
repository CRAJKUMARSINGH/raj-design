import unittest

from openpyxl import Workbook

from output_review import report_checks
from pier_water_current import DIRECTIONS, PIER, review_pier_water_current


class ProjectOutputReviewTests(unittest.TestCase):
    def test_reports_member_responsible_for_transverse_moment_difference(self):
        book = Workbook()
        sheet = book.create_sheet(PIER)
        for direction, (forces, totals) in DIRECTIONS.items():
            for row in forces:
                sheet[f"M{row}"] = 2
                sheet[f"P{row}"] = 12
                for offset in range(1, 4):
                    sheet[f"D{row + offset}"] = 10
                    sheet[f"J{row + offset}"] = 4
            for total in totals:
                sheet[f"J{total}"] = 12
        sheet["J150"] = 9
        sheet["J158"] = 17
        rows = review_pier_water_current(book)
        self.assertTrue(all(row["status"] == "matches" for row in rows[:-1]))
        self.assertEqual(rows[-1]["moment_difference_knm"], -5)
        self.assertEqual(rows[-1]["members"][-1]["workbook_moment_cell"], "J150")
        notes = report_checks(book, "sirval", {"pier_water_current": rows})[3]
        self.assertTrue(any("Pier shaft moment from M147" in note and "J150" in note for note in notes))

    def test_uses_current_flood_values_and_flags_mismatch(self):
        book = Workbook()
        hydraulic = book.create_sheet("HYDRAULICS")
        afflux = book.create_sheet("afflux calculation")
        hydraulic["F4"] = 20
        afflux["B78"] = .2
        afflux["F79"] = 20.2
        self.assertIn("agree within", report_checks(book, "som", {})[2][0])
        hydraulic["F4"] = 20.1
        self.assertIn("Reconcile the difference", report_checks(book, "som", {})[2][0])
        afflux["F79"] = "#VALUE!"
        self.assertIn("withheld", report_checks(book, "som", {})[2][0])

    def test_preserves_arrangement_and_anchorage_dispositions(self):
        report = report_checks(None, "sirval", {
            "drawing_geometry": {"inputs": {"span": 11.2}, "design_notes_span_cc_m": 10.8},
            "withheld_checks": ["Deck Anchorage!H16"],
        })
        self.assertIn("11.20 m", report[11][0])
        self.assertIn("10.80 m", report[11][0])
        self.assertIn("withheld", report[16][0])
