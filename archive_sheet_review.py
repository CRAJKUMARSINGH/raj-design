"""Check approved archive sheets locally without exporting workbook content."""

import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from pathlib import Path

from openpyxl import load_workbook
import xlrd

from bedach_issue import compare_bbs
from pdf_layout import review_document
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph


def sheet_names(data, suffix):
    if suffix == ".xls":
        book = xlrd.open_workbook(file_contents=data, on_demand=True)
        try:
            return book.sheet_names()
        finally:
            book.release_resources()
    if suffix == ".xlsx":
        with BytesIO(data) as stream:
            book = load_workbook(stream, read_only=True, keep_links=False)
            try:
                return book.sheetnames
            finally:
                book.close()
    return None


def source_path(root, relative):
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root):
        raise ValueError("Archive source path lies outside the approved directory.")
    return candidate


def ayad_response_evidence(data):
    book = xlrd.open_workbook(file_contents=data, on_demand=True)
    try:
        sheet = book.sheet_by_name("Sheet1")
        if sheet.row_values(1)[:2] != ["Observation", "Rectification/ Clarification"]:
            raise ValueError("Ayad observation and response columns changed.")
        results = []
        for row, topic, marker in ((5, "Wearing coat", "2 kn/sqm"),
                                   (8, "SBC first response", "450 kn/sqm"),
                                   (9, "SBC second response", "450 kn/sqm")):
            response = " ".join(str(sheet.cell_value(row - 1, 1)).lower().split())
            results.append({"topic": topic, "cell": f"Sheet1!B{row}", "expected_text": marker,
                            "response_supports_correction": marker in response,
                            "final_issue_status": "review_required"})
        return results
    finally:
        book.release_resources()


def inspect_group(root, group):
    sources = []
    schedules = {}
    ayad = None
    for record in group["sources"]:
        result = dict(record)
        try:
            path = source_path(root, record["path"])
            data = path.read_bytes()
            if sha256(data).hexdigest() != record["sha256"]:
                result["status"] = "hash_changed"
            else:
                names = sheet_names(data, path.suffix.lower())
                result["status"] = "sheets_indexed" if names is not None else "hash_verified"
                if names is not None:
                    result["sheets"] = names
                if group["group"] == "ayad" and path.name.startswith("Revisions in responce"):
                    ayad = ayad_response_evidence(data)
                if group["group"] == "bedach" and path.name == "BAR BENDING SCHEDULE  BEDACH BRIDGE.xls":
                    issue = "dispatch" if path.parent.name == "DISPATCH 21 NOV 2025" else "working"
                    schedules[issue] = data
        except (OSError, ValueError, xlrd.XLRDError) as error:
            result.update(status="unavailable", reason=str(error))
        sources.append(result)
    result = {**group, "sources": sources, "engineering_status": "review_required"}
    if ayad is not None:
        result["ayad_response_checks"] = ayad
    if schedules.keys() == {"working", "dispatch"}:
        try:
            result["bedach_bbs_comparison"] = compare_bbs(schedules["working"], schedules["dispatch"])
        except (ValueError, xlrd.XLRDError) as error:
            result["bedach_bbs_comparison"] = {"status": "unavailable", "reason": str(error)}
    return result


def generate(archive, register, outputs):
    root = archive.resolve(strict=True)
    records = json.loads(register.read_text(encoding="utf-8-sig"))
    ist = timezone(timedelta(hours=5, minutes=30))
    stamp = datetime.now(ist).strftime("%Y-%m-%d_%H%M%S")
    run = outputs / f"{stamp}_IST_archive-sheet-evidence"
    submitted = run / "input"
    submitted.mkdir(parents=True)
    (submitted / "approved-sources.json").write_bytes(register.read_bytes())
    out = run / "output"
    out.mkdir()
    audit = [inspect_group(root, group) for group in records]
    (out / "archive-sheet-audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    styles = getSampleStyleSheet()
    story = []
    for row in audit:
        counts = {status: sum(item["status"] == status for item in row["sources"])
                  for status in ("sheets_indexed", "hash_verified", "hash_changed", "unavailable")}
        story.append(Paragraph(escape(row["group"]), styles["Heading2"]))
        story.append(Paragraph(
            f"{counts['sheets_indexed']} workbook indexes and {counts['hash_verified']} document hashes verified. "
            f"{counts['hash_changed']} changed and {counts['unavailable']} unavailable.", styles["BodyText"]))
        if "bedach_bbs_comparison" in row:
            story.append(Paragraph("Working and dispatch BBS comparison is recorded in the local audit.",
                                   styles["BodyText"]))
        if "ayad_response_checks" in row:
            matched = sum(check["response_supports_correction"] for check in row["ayad_response_checks"])
            story.append(Paragraph(f"{matched} of 3 archived response checks match. Final issue review is open.",
                                   styles["BodyText"]))
    review_document(out / "archive-sheet-review.pdf", "Approved archive source checks").build(story)
    return run


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("register", type=Path)
    parser.add_argument("--outputs", type=Path, default=Path(__file__).resolve().parent / "outputs")
    args = parser.parse_args()
    print(generate(args.archive, args.register, args.outputs))
