import unittest

from openpyxl import Workbook

from casebook import FIELDS, read_precedent


class CasebookTests(unittest.TestCase):
    def setUp(self):
        self.book = Workbook()
        for _, name, row, source_label, unit, _ in FIELDS:
            sheet = self.book[name] if name in self.book else self.book.create_sheet(name)
            sheet["A2"] = "Verified project"
            sheet[f"B{row}"] = source_label
            sheet[f"E{row}"] = 10
            sheet[f"F{row}"] = unit
        self.addCleanup(self.book.close)

    def test_same_worksheet_and_cells_with_different_project_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Project identity mismatch"):
            read_precedent(self.book, "Different project")

    def test_same_project_with_changed_unit_is_rejected(self):
        self.book["FOOTING DESIGN"]["F56"] = "kN"
        with self.assertRaisesRegex(ValueError, "Worksheet label or units changed"):
            read_precedent(self.book, "Verified project")
