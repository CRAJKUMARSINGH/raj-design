import hashlib
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from openpyxl import Workbook

from archive_sheet_review import inspect_group, source_path
from approved_archive import verified_xls, verified_xlsx

# Real XLS file from the approved archive — used as a copy-based fixture so we
# don't need xlwt to create XLS files programmatically.
_SCOUR_XLS = (
    Path(__file__).resolve().parent
    / "sources" / "archive" / "approved"
    / "legacy-load-and-water" / "023" / "SCOUR.xls"
)
_SCOUR_SHA256 = "95d12fe749db66839ba4937f7d21782c52864beded2702c7928be916f9de95ef"

# The private approved archive is Git-ignored, so these copy-based checks run
# only where that archive is present; a clean checkout skips them.
_ARCHIVE_PRESENT = _SCOUR_XLS.is_file()
_SKIP_REASON = "Requires the private approved archive (Git-ignored)."


class ArchiveSheetReviewTests(unittest.TestCase):
    def test_only_hash_matched_workbook_is_indexed(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            book = Workbook()
            book.active.title = "Evidence"
            book.active["A1"] = "Private example never exported"
            content = BytesIO()
            book.save(content)
            data = content.getvalue()
            (root / "example.xlsx").write_bytes(data)
            record = {"path": "example.xlsx", "sha256": hashlib.sha256(data).hexdigest()}
            group = {"group": "test", "sources": [record]}
            source, = inspect_group(root, group)["sources"]
            self.assertEqual(source, {**record, "status": "sheets_indexed", "sheets": ["Evidence"]})

            (root / "example.xlsx").write_bytes(b"changed")
            source, = inspect_group(root, group)["sources"]
            self.assertEqual(source["status"], "hash_changed")
            self.assertNotIn("sheets", source)

    def test_outside_archive_path_is_rejected(self):
        with self.assertRaises(ValueError):
            source_path(Path.cwd(), "../outside.xls")

    # ------------------------------------------------------------------
    # verified_xls / verified_xlsx guard tests (task 1.3, req 1.6, 8.4)
    # ------------------------------------------------------------------

    @unittest.skipUnless(_ARCHIVE_PRESENT, _SKIP_REASON)
    def test_verified_xls_raises_on_hash_mismatch_before_reading(self):
        """Hash mismatch must raise ValueError; no cell should be read."""
        with TemporaryDirectory() as directory:
            root = Path(directory)
            # Copy the real XLS into the temp approved_dir.
            (root / "SCOUR.xls").write_bytes(_SCOUR_XLS.read_bytes())
            wrong_hash = "a" * 64  # 64-char hex string, guaranteed wrong
            with self.assertRaises(ValueError):
                verified_xls(root, "SCOUR.xls", wrong_hash)

    def test_verified_xlsx_raises_on_hash_mismatch_before_reading(self):
        """Hash mismatch on an XLSX must raise ValueError before any cell is read."""
        with TemporaryDirectory() as directory:
            root = Path(directory)
            # Build a minimal XLSX in memory and write it to the temp dir.
            book = Workbook()
            book.active.title = "Data"
            book.active["A1"] = 42
            buf = BytesIO()
            book.save(buf)
            data = buf.getvalue()
            (root / "test.xlsx").write_bytes(data)
            wrong_hash = "b" * 64
            with self.assertRaises(ValueError):
                verified_xlsx(root, "test.xlsx", wrong_hash)

    @unittest.skipUnless(_ARCHIVE_PRESENT, _SKIP_REASON)
    def test_verified_xls_returns_readable_book_on_correct_hash(self):
        """A matching SHA-256 must return an xlrd workbook whose sheets are readable."""
        with TemporaryDirectory() as directory:
            root = Path(directory)
            xls_data = _SCOUR_XLS.read_bytes()
            (root / "SCOUR.xls").write_bytes(xls_data)
            book = verified_xls(root, "SCOUR.xls", _SCOUR_SHA256)
            try:
                names = book.sheet_names()
            finally:
                book.release_resources()
            self.assertIsInstance(names, list)
            self.assertGreater(len(names), 0)

    def test_verified_xlsx_returns_readable_workbook_on_correct_hash(self):
        """A matching SHA-256 must return an openpyxl workbook with accessible sheets."""
        with TemporaryDirectory() as directory:
            root = Path(directory)
            book_out = Workbook()
            book_out.active.title = "Results"
            book_out.active["B2"] = "test_value"
            buf = BytesIO()
            book_out.save(buf)
            data = buf.getvalue()
            correct_hash = hashlib.sha256(data).hexdigest()
            (root / "fixture.xlsx").write_bytes(data)
            wb = verified_xlsx(root, "fixture.xlsx", correct_hash)
            try:
                sheet_names = wb.sheetnames
            finally:
                wb.close()
            self.assertIn("Results", sheet_names)

    @unittest.skipUnless(_ARCHIVE_PRESENT, _SKIP_REASON)
    def test_verified_xls_raises_for_path_escaping_approved_dir(self):
        """A relative path that resolves outside approved_dir must raise ValueError."""
        with TemporaryDirectory() as outer:
            outer_path = Path(outer)
            inner = outer_path / "approved"
            inner.mkdir()
            # Place the XLS one level above the approved_dir.
            xls_data = _SCOUR_XLS.read_bytes()
            (outer_path / "SCOUR.xls").write_bytes(xls_data)
            with self.assertRaises(ValueError):
                verified_xls(inner, "../SCOUR.xls", _SCOUR_SHA256)

    def test_verified_xlsx_raises_for_path_escaping_approved_dir(self):
        """Same path-escape guard applies to XLSX via verified_xlsx."""
        with TemporaryDirectory() as outer:
            outer_path = Path(outer)
            inner = outer_path / "approved"
            inner.mkdir()
            book_out = Workbook()
            book_out.active.title = "Escape"
            buf = BytesIO()
            book_out.save(buf)
            data = buf.getvalue()
            correct_hash = hashlib.sha256(data).hexdigest()
            (outer_path / "escape.xlsx").write_bytes(data)
            with self.assertRaises(ValueError):
                verified_xlsx(inner, "../escape.xlsx", correct_hash)
