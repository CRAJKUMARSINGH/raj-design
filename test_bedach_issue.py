from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from openpyxl import Workbook

from bedach_issue import DIMENSIONS, SHEET, build_issue, collect, compare_dimensions


class BedachIssueTests(TestCase):
    def setUp(self):
        self.book = Workbook()
        self.addCleanup(self.book.close)
        sheet = self.book.active
        sheet.title = SHEET
        sheet["A2"] = "DESIGN OF SUBMERSIBLE SKEW BRIDGE ACROSS BEDACH RIVER"
        for (_, row, label, _), value in zip(DIMENSIONS, (10, 11.2, 442.5, 442.63), strict=True):
            sheet[f"B{row}"], sheet[f"E{row}"], sheet[f"F{row}"] = label, value, "M"
        chainages = " ".join(f"{146.6 + 10.8 * index:.2f}" for index in range(13))
        self.gad = ("DRAWING OF SKEW SUBMERSIBLE BRIDGE ACROSS BEDACH RIVER SECTIONAL ELEVATION 10800 "
                    "RIGHT EFFECTIVE SPAN 10000 MM HIGH FLOOD LEVEL 442.500 M DECK LEVEL 442.630 M "
                    + chainages)

    def test_drawing_unit_normalisation_and_spacing_conflict(self):
        review = compare_dimensions(self.book, self.gad)
        self.assertEqual([item["status"] for item in review],
                         ["value_agrees", "dimension_difference_review", "value_agrees", "value_agrees"])
        self.assertEqual(review[1]["workbook_minus_drawing"], 0.4)

    def test_different_project_or_inconsistent_chainage_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "drawing project"):
            compare_dimensions(self.book, self.gad.replace("BEDACH", "SOM"))
        with self.assertRaisesRegex(ValueError, "bay labels and chainages"):
            compare_dimensions(self.book, self.gad.replace("157.40", "157.50"))

    def test_changed_and_missing_evidence_are_withheld(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "archive"
            archive.mkdir()
            accepted = b"archived bytes"
            expected = sha256(accepted).hexdigest()
            (archive / "verified.pdf").write_bytes(accepted)
            (archive / "changed.pdf").write_bytes(b"other bytes")
            sources = tuple((name, label, "archive", Path(name), expected)
                            for name, label in (("verified.pdf", "Verified"), ("changed.pdf", "Changed"),
                                                ("missing.pdf", "Missing")))
            with patch("bedach_issue.SOURCES", sources):
                documents, data = collect(archive, root / "bundle")
                self.assertEqual([item["status"] for item in documents],
                                 ["source_matched", "source_changed", "missing"])
                self.assertEqual(data, {"verified.pdf": accepted})
                self.assertEqual((root / "bundle/evidence/verified.pdf").read_bytes(), accepted)

    def test_output_inside_archive_is_rejected(self):
        with TemporaryDirectory() as temp:
            archive = Path(temp)
            with self.assertRaisesRegex(ValueError, "outside the archive"):
                build_issue(archive, archive / "output")
            self.assertFalse((archive / "output").exists())
