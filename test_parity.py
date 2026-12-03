"""Tests for print_parity and annexures modules. Item 18 and 19."""
import json
import os
import tempfile
import unittest
from pathlib import Path


class TestGeneratedPdfLayout(unittest.TestCase):
    def test_story_frame_has_exact_unpadded_margins(self):
        from io import BytesIO
        from pypdf import PdfReader
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import Paragraph
        from pdf_layout import MARGIN_PT, PAGE_SIZE, review_document

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.pdf"
            document = review_document(path, "Layout contract")
            frame = document.pageTemplates[0].frames[0]
            margin = 15 * 72 / 25.4
            self.assertAlmostEqual(MARGIN_PT, margin)
            for x, y in ((frame._x1, frame._y1), (PAGE_SIZE[0] - frame._x2, PAGE_SIZE[1] - frame._y2)):
                self.assertAlmostEqual(x, margin)
                self.assertAlmostEqual(y, margin)
            self.assertEqual((frame._leftPadding, frame._rightPadding, frame._topPadding, frame._bottomPadding),
                             (0, 0, 0, 0))
            document.build([Paragraph("Review content", getSampleStyleSheet()["BodyText"])])
            page = PdfReader(BytesIO(path.read_bytes())).pages[0]
            self.assertAlmostEqual(float(page.mediabox.width), PAGE_SIZE[0], places=3)
            self.assertAlmostEqual(float(page.mediabox.height), PAGE_SIZE[1], places=3)
            self.assertIn("ENGINEERING REVIEW REQUIRED", page.extract_text())

    def test_review_canvas_uses_the_same_page_bounds(self):
        from pdf_layout import MARGIN_PT, PAGE_H
        from template_report import BOTTOM, MARGIN, TOP

        self.assertEqual(MARGIN, MARGIN_PT)
        self.assertEqual(BOTTOM, MARGIN_PT)
        self.assertEqual(TOP, PAGE_H - MARGIN_PT)


class TestPrintParityMissingFiles(unittest.TestCase):
    def test_missing_source(self):
        from print_parity import print_parity_check
        result = print_parity_check("nonexistent.xlsx", "nonexistent.pdf")
        self.assertEqual(result["status"], "unavailable")

    def test_missing_pdf(self):
        from print_parity import print_parity_check
        # source exists (use a real xlsx from sources/legacy), pdf does not
        src = Path(__file__).parent / "sources" / "legacy" / "design of Pier Footing SOM 060905.xlsx"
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


class TestWorksheetPageCoverage(unittest.TestCase):
    def test_matching_titles_in_the_index_or_wrong_section_do_not_count(self):
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.pdfgen.canvas import Canvas
        from print_parity import worksheet_page_coverage

        sections = (("Hydraulics", ("Depth",)), ("Footing", ("Bearing", "Pressure")))
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "report.pdf"
            pdf = Canvas(str(path), pagesize=landscape(A4))
            for title, section, page_size in (
                ("Index", "Depth Bearing Pressure", landscape(A4)),
                ("Bearing", "1. Hydraulics", landscape(A4)),
                ("Pressure", "2. Footing", A4),
                ("Depth", "1. Hydraulics", landscape(A4)),
            ):
                pdf.setPageSize(page_size)
                pdf.drawString(20, 250, title)
                pdf.drawString(20, 230, section)
                pdf.showPage()
            pdf.save()
            result = worksheet_page_coverage(path, sections)

        self.assertEqual(result["status"], "review")
        self.assertEqual(result["missing_worksheets"], ["Bearing"])
        self.assertEqual(result["non_landscape_a4_pages"], [3])
        self.assertFalse(result["worksheet_order_matches"])
        self.assertEqual(result["worksheets"][0]["pages"], [4])

    def test_equation_script_runs_survive_pdf_rendering(self):
        from io import BytesIO
        from openpyxl.cell.rich_text import CellRichText, TextBlock
        from openpyxl.cell.text import InlineFont
        from pypdf import PdfReader
        from reportlab.pdfgen.canvas import Canvas
        from template_report import script_paragraph

        source = CellRichText(
            "d", TextBlock(InlineFont(vertAlign="subscript"), "m"),
            " < A", TextBlock(InlineFont(vertAlign="superscript"), "2/3"),
        )
        paragraph = script_paragraph(source, None, "Helvetica", 10)
        paragraph.wrap(150, 100)
        buffer = BytesIO()
        pdf = Canvas(buffer)
        paragraph.drawOn(pdf, 50, 50)
        pdf.save()

        page = PdfReader(buffer).pages[0]
        self.assertIn("dm < A2/3", page.extract_text())
        rises = [operands[0] for operands, operator in page.get_contents().operations
                 if operator == b"Ts"]
        self.assertTrue(any(value < 0 for value in rises))
        self.assertTrue(any(value > 0 for value in rises))


class TestAnnexureRegister(unittest.TestCase):
    def test_annexure_register_covers_all_sections(self):
        """The annexures use the original index's numbering and titles."""
        import re
        from pypdf import PdfReader
        from annexures import annexure_register

        reg = annexure_register()
        source = Path(__file__).parent / "sources" / "01 INDEX.pdf"
        text = PdfReader(source).pages[0].extract_text()
        sections = {int(number): title.strip() for number, title in
                    re.findall(r"^([0-9]+)\. +(.+)$", text, re.MULTILINE)}
        self.assertEqual(len(sections), 18)
        self.assertEqual({item["section"]: item["section_title"] for item in reg}, sections)
        geotechnical = next(item for item in reg if item["name"] ==
                            "Project geotechnical investigation")
        self.assertEqual((geotechnical["section"], geotechnical["status"]), (10, "missing"))
        self.assertFalse(any("SIRVAL" in item["name"] for item in reg))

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
