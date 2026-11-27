"""Tests for print_parity and annexures modules. Item 18 and 19."""
import json
import os
import tempfile
import unittest
from pathlib import Path


class TestPrintParityMissingFiles(unittest.TestCase):
    def test_missing_source(self):
        from print_parity import print_parity_check
        result = print_parity_check("nonexistent.xlsx", "nonexistent.pdf")
        self.assertEqual(result["status"], "unavailable")

    def test_missing_pdf(self):
        from print_parity import print_parity_check
        # source exists (use a real xlsx from CODE-JUNCTION), pdf does not
        src = Path(__file__).parent / "CODE-JUNCTION" / "design of Pier Footing SOM 060905.xlsx"
        result = print_parity_check(src, "nonexistent.pdf")
        self.assertEqual(result["status"], "unavailable")

    def test_print_parity_check_records_status(self):
        """Item 18: check that print_parity_check returns a dict with a status key."""
        from print_parity import print_parity_check
        result = print_parity_check("nonexistent.xlsx", "nonexistent.pdf")
        self.assertIn("status", result)
        self.assertIsInstance(result["status"], str)

    def test_record_parity_in_audit_creates_key(self):
        """record_parity_in_audit writes print_parity key into audit.json."""
        from print_parity import record_parity_in_audit
        with tempfile.TemporaryDirectory() as td:
            audit_path = Path(td) / "audit.json"
            audit_path.write_text(json.dumps({"existing": True}), encoding="utf-8")
            result = record_parity_in_audit(audit_path, "nonexistent.xlsx", "nonexistent.pdf")
            updated = json.loads(audit_path.read_text(encoding="utf-8"))
            self.assertIn("print_parity", updated)
            self.assertIn("status", updated["print_parity"])


class TestAnnexureRegister(unittest.TestCase):
    def test_annexure_register_covers_all_sections(self):
        """Item 19: annexure register covers all 18 sections."""
        from annexures import annexure_register, annexure_summary
        reg = annexure_register()
        self.assertIsInstance(reg, list)
        self.assertGreater(len(reg), 10)
        sections = {item["section"] for item in reg}
        # Must cover all 18 sections
        for s in range(1, 19):
            self.assertIn(s, sections, f"Section {s} missing from annexure register.")

    def test_annexure_entries_have_required_fields(self):
        from annexures import annexure_register
        required = {"name", "section", "type", "status", "notes"}
        for item in annexure_register():
            for f in required:
                self.assertIn(f, item, f"Field {f!r} missing in {item}")

    def test_annexure_status_values(self):
        from annexures import annexure_register
        valid_statuses = {"verified", "reference_only", "missing"}
        for item in annexure_register():
            self.assertIn(item["status"], valid_statuses)

    def test_annexure_summary_counts(self):
        from annexures import annexure_register, annexure_summary
        reg = annexure_register()
        summary = annexure_summary()
        self.assertEqual(summary["total"], len(reg))


if __name__ == "__main__":
    unittest.main()
