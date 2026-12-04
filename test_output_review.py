import unittest

from openpyxl import Workbook

from output_review import report_checks


class ProjectOutputReviewTests(unittest.TestCase):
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
