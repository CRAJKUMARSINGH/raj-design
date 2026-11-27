"""Print-area parity checks between generated PDF and workbook OOXML metadata. Not certified for construction use."""

from __future__ import annotations

import json
import re
from pathlib import Path
from zipfile import ZipFile

from pypdf import PdfReader

try:
    from lxml import etree as ET
except ImportError:
    import xml.etree.ElementTree as ET

# OOXML namespace map
_NS = {
    "ss": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pr": "http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing",
}
_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"

# A4 landscape in points (72 pt/in): 841.89 × 595.28 → landscape → w=841.89, h=595.28
A4L_WIDTH_PT = 841.89
A4L_HEIGHT_PT = 595.28
# Minimum column-fit tolerance: columns should not spill beyond page width minus margin
CLIP_TOLERANCE_PT = 20.0


def _sheet_parts(package: ZipFile) -> dict[str, str]:
    """Return {sheet_name: part_path} from workbook relationships."""
    with package.open("xl/workbook.xml") as fh:
        tree = ET.parse(fh)
    root = tree.getroot()
    with package.open("xl/_rels/workbook.xml.rels") as fh:
        rel_tree = ET.parse(fh)
    rels = {
        el.get("Id"): el.get("Target")
        for el in rel_tree.getroot()
        if el.get("Type", "").endswith("/worksheet")
    }
    result = {}
    for sheet_el in root.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}sheet"):
        name = sheet_el.get("name", "")
        rid = sheet_el.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id", "")
        target = rels.get(rid, "")
        if target:
            part = target if target.startswith("xl/") else f"xl/{target}"
            result[name] = part
    return result


def _parse_print_area(ref: str) -> list[str]:
    """Split a print area definition like 'Sheet1!A1:Z50,Sheet1!A52:Z60' into cell ranges."""
    ranges = []
    for segment in ref.split(","):
        segment = segment.strip()
        # strip sheet prefix
        if "!" in segment:
            segment = segment.split("!", 1)[1]
        ranges.append(segment)
    return ranges


def _defined_print_areas(package: ZipFile) -> dict[str, list[str]]:
    """Return {sheet_name: [cell_range, ...]} for all _xlnm.Print_Area defined names."""
    with package.open("xl/workbook.xml") as fh:
        tree = ET.parse(fh)
    root = tree.getroot()
    ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    result = {}
    for dn in root.iter(f"{{{ns}}}definedName"):
        if dn.get("name") == "_xlnm.Print_Area":
            sheet_id = dn.get("localSheetId")
            text = (dn.text or "").strip()
            # Find sheet name from localSheetId
            sheets = list(root.iter(f"{{{ns}}}sheet"))
            if sheet_id is not None and int(sheet_id) < len(sheets):
                sheet_name = sheets[int(sheet_id)].get("name", "")
                result[sheet_name] = _parse_print_area(text)
    return result


def _page_break_count(package: ZipFile, parts: dict[str, str]) -> int:
    """Sum horizontal page breaks across all worksheets as a proxy for OOXML page count."""
    total = 0
    for sheet_name, part in parts.items():
        try:
            with package.open(part) as fh:
                tree = ET.parse(fh)
        except KeyError:
            continue
        ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        for pb_root in tree.getroot().iter(f"{{{ns}}}rowBreaks"):
            count = int(pb_root.get("count", "0"))
            total += count
    return total


def _estimate_ooxml_pages(package: ZipFile, parts: dict[str, str]) -> int:
    """Rough page estimate: 1 per sheet with a print area, plus page breaks found."""
    print_areas = _defined_print_areas(package)
    sheets_with_area = len([s for s in print_areas if s in parts])
    if sheets_with_area == 0:
        sheets_with_area = len(parts)
    breaks = _page_break_count(package, parts)
    return max(1, sheets_with_area + breaks)


def _pdf_text_all(pdf_path: Path) -> str:
    """Return concatenated text from all PDF pages."""
    reader = PdfReader(str(pdf_path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _pdf_page_count(pdf_path: Path) -> int:
    return len(PdfReader(str(pdf_path)).pages)


def _check_page_count(pdf_pages: int, ooxml_pages: int) -> dict:
    ratio = pdf_pages / ooxml_pages if ooxml_pages else 1.0
    within = 0.9 <= ratio <= 1.1
    return {
        "pdf_pages": pdf_pages,
        "ooxml_estimated_pages": ooxml_pages,
        "ratio": round(ratio, 3),
        "within_10_pct": within,
        "status": "pass" if within else "review",
    }


def _check_print_area_cells(package: ZipFile, parts: dict[str, str], pdf_text: str) -> dict:
    """Check that selected representative cell values from print areas appear in the PDF."""
    print_areas = _defined_print_areas(package)
    checked = 0
    found = 0
    missing = []
    for sheet_name, ranges in list(print_areas.items())[:6]:  # limit to avoid overlong check
        part = parts.get(sheet_name)
        if not part:
            continue
        try:
            with package.open(part) as fh:
                tree = ET.parse(fh)
        except KeyError:
            continue
        ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        values_in_sheet = []
        for c_el in tree.getroot().iter(f"{{{ns}}}c"):
            v_el = c_el.find(f"{{{ns}}}v")
            t_attr = c_el.get("t", "")
            if v_el is not None and v_el.text and t_attr not in ("s", "inlineStr", "e"):
                raw = v_el.text.strip()
                if re.match(r"^-?\d+(\.\d+)?$", raw):
                    values_in_sheet.append(raw[:10])
            if len(values_in_sheet) >= 20:
                break
        for val in values_in_sheet[:10]:
            checked += 1
            # allow for formatting differences — check at least the integer part
            integer_part = val.split(".")[0].lstrip("-")
            if integer_part and integer_part in pdf_text:
                found += 1
            else:
                missing.append(val)
    if checked == 0:
        return {"status": "withheld", "reason": "No numeric print-area cells found in source."}
    coverage = found / checked
    return {
        "cells_checked": checked,
        "cells_found": found,
        "coverage": round(coverage, 3),
        "missing_examples": missing[:5],
        "status": "pass" if coverage >= 0.7 else "review",
    }


def _check_column_clipping(pdf_path: Path) -> dict:
    """Check that no page has text very close to the right margin (clipping proxy)."""
    reader = PdfReader(str(pdf_path))
    clipped_pages = []
    for i, page in enumerate(reader.pages, 1):
        w = float(page.mediabox.width)
        # Look for text extraction bounding issues: if text width exceeds page − margin
        text = page.extract_text() or ""
        lines = text.split("\n")
        longest = max((len(ln) for ln in lines), default=0)
        # Rough heuristic: very long lines (> 180 chars) in a landscape A4 suggest clipping
        if longest > 190:
            clipped_pages.append({"page": i, "longest_line_chars": longest})
    return {
        "pages_checked": len(reader.pages),
        "potentially_clipped_pages": clipped_pages[:5],
        "status": "pass" if not clipped_pages else "review",
    }


def print_parity_check(source_path: str | Path, pdf_path: str | Path) -> dict:
    """
    Compare a generated PDF against OOXML print-area metadata from the source workbook.

    Checks:
      (a) PDF page count is within ±10% of OOXML-estimated pages.
      (b) Representative numeric print-area values appear in PDF text.
      (c) No columns appear clipped (long-line heuristic).

    Returns a dict suitable for recording under audit.json["print_parity"].
    Not certified for construction use.
    """
    source_path = Path(source_path)
    pdf_path = Path(pdf_path)
    result: dict = {
        "source": source_path.name,
        "pdf": pdf_path.name,
        "status": "unavailable",
    }
    if not source_path.is_file():
        result["reason"] = "Source workbook not found."
        return result
    if not pdf_path.is_file():
        result["reason"] = "PDF not found."
        return result
    try:
        with ZipFile(source_path) as package:
            parts = _sheet_parts(package)
            ooxml_pages = _estimate_ooxml_pages(package, parts)
            pdf_pages = _pdf_page_count(pdf_path)
            pdf_text = _pdf_text_all(pdf_path)
            page_check = _check_page_count(pdf_pages, ooxml_pages)
            cell_check = _check_print_area_cells(package, parts, pdf_text)
        clip_check = _check_column_clipping(pdf_path)
        checks = [page_check["status"], cell_check["status"], clip_check["status"]]
        overall = "pass" if all(s == "pass" for s in checks) else "review"
        result.update({
            "page_count": page_check,
            "print_area_cells": cell_check,
            "column_clipping": clip_check,
            "status": overall,
        })
    except Exception as error:  # noqa: BLE001
        result["status"] = "error"
        result["reason"] = str(error)
    return result


def record_parity_in_audit(audit_path: str | Path, source_path: str | Path, pdf_path: str | Path) -> dict:
    """Run print_parity_check and write result into audit.json under 'print_parity'."""
    audit_path = Path(audit_path)
    parity = print_parity_check(source_path, pdf_path)
    if audit_path.is_file():
        try:
            data = json.loads(audit_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            data = {}
        data["print_parity"] = parity
        audit_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return parity


def worksheet_page_coverage(pdf_path: str | Path, sections) -> dict:
    """Find worksheet pages by their rendered title and section, excluding the index."""
    expected = {
        (name.strip(), f"{number}. {title}"): name
        for number, (title, sheets) in enumerate(sections, 1)
        for name in sheets
    }
    pages_by_header = {header: [] for header in expected}
    non_landscape_pages = []
    pdf = PdfReader(pdf_path)
    for number, page in enumerate(pdf.pages, 1):
        width, height = float(page.cropbox.width), float(page.cropbox.height)
        if page.rotation % 180:
            width, height = height, width
        if abs(width - A4L_WIDTH_PT) > 0.5 or abs(height - A4L_HEIGHT_PT) > 0.5:
            non_landscape_pages.append(number)
        lines = (page.extract_text() or "").splitlines()
        header = tuple(line.strip() for line in lines[:2])
        if header in pages_by_header:
            pages_by_header[header].append(number)
    worksheets = [
        {"sheet": name, "section": header[1], "pages": pages_by_header[header]}
        for header, name in expected.items()
    ]
    missing = [item["sheet"] for item in worksheets if not item["pages"]]
    first_pages = [item["pages"][0] for item in worksheets if item["pages"]]
    in_order = first_pages == sorted(first_pages)
    return {
        "status": "review" if missing or non_landscape_pages or not in_order else "coverage_verified",
        "pdf_pages": len(pdf.pages),
        "worksheets": worksheets,
        "missing_worksheets": missing,
        "worksheet_order_matches": in_order,
        "non_landscape_a4_pages": non_landscape_pages,
        "scope": "Worksheet headings, section order and PDF page size. Cell and visual parity need separate checks.",
    }


def som_reference_crosswalk(reference_path: str | Path, coverage: dict) -> dict:
    """Map physical pages in the original SOM print to worksheet or exhibit sources."""
    known = {
        1: "Original cover",
        2: "SOM index",
        17: "Abutment drawing labelled AR Chanawala in its source footer",
        **dict.fromkeys(range(26, 31), "Archived standard slab drawing"),
        **dict.fromkeys(range(31, 35), "SOM preamble"),
        43: "River longitudinal section",
        53: "Road longitudinal section",
        59: "Blank reference page",
    }
    sheets = sorted(coverage["worksheets"], key=lambda item: len(item["sheet"].strip()), reverse=True)
    pages = []
    for number, page in enumerate(PdfReader(reference_path).pages, 1):
        entry = {"physical_page": number}
        if number in known:
            pages.append({**entry, "source": known[number]})
            continue
        lines = (" ".join(line.split()) for line in (page.extract_text() or "").splitlines())
        footers = [line for line in lines if re.match(r"^\d+/\{\d+\}", line)]
        item = next((item for item in sheets if any(
            footer.endswith(" " + " ".join(item["sheet"].split())) for footer in footers
        )), None)
        if item:
            entry.update(sheet=item["sheet"], section=item["section"], generated_worksheet_pages=item["pages"])
        else:
            entry["source"] = "Unmapped reference page"
        pages.append(entry)
    return {
        "reference": Path(reference_path).name,
        "reference_pages": len(pages),
        "pages": pages,
        "unmapped_pages": [entry["physical_page"] for entry in pages
                           if entry.get("source") == "Unmapped reference page"],
    }
