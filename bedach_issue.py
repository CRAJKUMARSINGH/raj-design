"""Build a read-only BEDACH drawing and schedule evidence check."""

import argparse
import csv
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from math import isfinite
from pathlib import Path
import re
from tempfile import TemporaryDirectory

try:
    import xlrd as xlrd
except ImportError:
    xlrd = None  # xlrd is optional; bedach_issue CLI requires it, server routes test for it
from pypdf import PdfReader

from workbook import load_source_workbook


PROJECT = Path("CHITORGARH PWD")
BEDACH = PROJECT / "bedach bridge"
NOVEMBER = BEDACH / "DISPATCH 21 NOV 2025"
JANUARY = PROJECT / "DISPATCH 06 JAN 2026"
SCHEDULE = "BAR BENDING SCHEDULE  BEDACH BRIDGE.xls"
DETAILS = (
    ("01", "Abutment section and plan", "SECTION OF ABUTMENT",
     "57d71a8ac372641d2d4227ece6055365decc230ea34b82b9764d50fc6b46c0eb"),
    ("02", "Abutment reinforcement", "REINFORCEMENT DETAIL",
     "467fd29e02f6df52927ecd90158f754153930999ebd014568f99c63568abe389"),
    ("03", "Return wall details", "SECTION OF RETURN WALLS",
     "479b0c2f121506a62c3d913def7bfc59abf17475089fd1dea3993266d7fa1181"),
    ("04", "Abutment cap reinforcement", "ABUTMENT CAP",
     "116a345f3be71cecef371025a7d5d089d2a607e31f270c8305280b11339da2ea"),
)
# Dispatch dates identify archive folders. A common approved revision needs separate evidence.
SOURCES = (
    ("stability.xlsx", "Submersible stability workbook", "Working files",
     BEDACH / "plus Stability Analysis SUBMERSIBLE BRIDGE - BEDACH.xlsx",
     "0b08b7c10c954a7b0ec96effbf67d2157e48121ba43a6968cd14c7e583e849dd"),
    ("arrangement.pdf", "General arrangement drawing", "21 Nov 2025 dispatch",
     NOVEMBER / "gad_bedach.pdf", "87e48971d74e1c3d8133e42df85a3d6b652997cd29f5fccf967a46b4fa6cd6b1"),
    ("bbs-working.xls", "Working bar bending schedule", "Working files",
     BEDACH / SCHEDULE, "4f1ec3cd172275368831e4d845395c3191163b3ed95af24d2b6ea7ddb73ad8ef"),
    ("bbs-dispatch.xls", "Dispatched bar bending schedule", "21 Nov 2025 dispatch",
     NOVEMBER / SCHEDULE, "c136672b9b2d3243d0c8979b0bcc325a2ca8bb665b7841f16dddba578a85f018"),
    *((f"abutment-{suffix}.pdf", label, "6 Jan 2026 dispatch", JANUARY / f"ABUT_BEDACH{suffix}.pdf", digest)
      for suffix, label, _, digest in DETAILS),
)
DOWNLOADS = {"issue.json", "checks.csv", *(f"evidence/{name}" for name, *_ in SOURCES)}
SHEET = "STABILITY CHECK FOR PIER"
DIMENSIONS = (
    ("Right effective span", 5, "RIGHT EFFECTIVE SPAN", "Plan · 10000 mm right effective span"),
    ("Support spacing", 6, "SPAN C/C OF PIERS",
     "Sectional elevation · 10800 mm bay labels and chainages 146.60 to 276.20 m"),
    ("High flood level", 8, "H.F.L.", "Sectional elevation · high flood level 442.500 m"),
    ("Deck level", 21, "DECK LEVEL OF THE BRIDGE", "Sectional elevation · deck level 442.630 m"),
)


def pdf_text(data):
    reader = PdfReader(BytesIO(data))
    if len(reader.pages) != 1:
        raise ValueError("Expected a single drawing sheet.")
    return " ".join(reader.pages[0].extract_text().upper().split())


def compare_dimensions(workbook, drawing):
    sheet = workbook[SHEET]
    if sheet["A2"].value != "DESIGN OF SUBMERSIBLE SKEW BRIDGE ACROSS BEDACH RIVER":
        raise ValueError("The workbook project and bridge type do not match.")
    if "DRAWING OF SKEW SUBMERSIBLE BRIDGE ACROSS BEDACH RIVER" not in drawing:
        raise ValueError("The arrangement drawing project and bridge type do not match.")
    chainages = sorted({float(value) for value in re.findall(r"\b[12]\d{2}\.\d{2}\b", drawing)})
    intervals = {round(right - left, 2) for left, right in zip(chainages, chainages[1:])}
    if ("SECTIONAL ELEVATION" not in drawing or "10800" not in drawing
            or len(chainages) != 13 or chainages[0] != 146.6 or chainages[-1] != 276.2
            or intervals != {10.8}):
        raise ValueError("The reviewed sectional elevation bay labels and chainages do not agree.")
    drawing_values = (
        drawing_number(drawing, r"RIGHT EFFECTIVE SPAN ([0-9.]+) MM") / 1000,
        10.8,
        drawing_number(drawing, r"HIGH FLOOD LEVEL ([0-9.]+) M"),
        drawing_number(drawing, r"DECK LEVEL ([0-9.]+) M"),
    )
    rows = []
    for (quantity, row, label, location), drawing_value in zip(DIMENSIONS, drawing_values, strict=True):
        reference = f"{SHEET}!E{row}"
        if sheet[f"B{row}"].value != label or sheet[f"F{row}"].value != "M":
            raise ValueError(f"Source label or unit changed at {reference}.")
        value = sheet[f"E{row}"].value
        if type(value) not in (float, int) or not isfinite(value):
            raise ValueError(f"Expected a finite measurement at {reference}.")
        difference = round(value - drawing_value, 6)
        rows.append({
            "quantity": quantity, "unit": "m", "workbook": value, "workbook_cell": reference,
            "unit_cell": f"{SHEET}!F{row}", "drawing": drawing_value, "drawing_page": 1,
            "drawing_location": location, "workbook_minus_drawing": difference,
            "status": "dimension_difference_review" if difference else "value_agrees",
        })
    return rows


def drawing_number(drawing, pattern):
    values = {float(value) for value in re.findall(pattern, drawing)}
    if len(values) != 1:
        raise ValueError(f"Expected one distinct drawing value for {pattern}.")
    return values.pop()


def compare_bbs(working, dispatch):
    if xlrd is None:
        return {"status": "unavailable", "reason": "xlrd not installed in this environment"}
    books = [xlrd.open_workbook(file_contents=data) for data in (working, dispatch)]
    required = ("PIER FOOTING & PIER", "ABUT FOOTING & ABUT", "PIER ABUT CAP", "skew slab image", "skew slab")
    for book in books:
        if tuple(book.sheet_names()) != required:
            raise ValueError("BEDACH bar schedule sheet identity changed.")
        headers = book.sheet_by_name(required[0]).row_values(1)
        if [headers[i] for i in (6, 7, 9, 10, 11)] != [
            "DIA OF BAR IN MM", "SPACING IN MM", "LENGTH OF EACH BAR (M)", "TOTAL LENGTH (M)", "Unit Weight Kg/M"
        ]:
            raise ValueError("BEDACH pier footing and pier schedule unit labels changed.")
    results = []
    for name in required:
        cells = []
        for book in books:
            sheet = book.sheet_by_name(name)
            cells.append({(row, col): (cell.ctype, cell.value)
                          for row in range(sheet.nrows)
                          for col, cell in enumerate(sheet.row(row))
                          if cell.ctype not in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK)})
        left, right = cells
        selected = left.keys() | right.keys()
        results.append({"sheet": name, "populated_cells_compared": len(selected),
                        "changed_cell_count": sum(left.get(index) != right.get(index) for index in selected)})
    return {"same_file_bytes": working == dispatch, "sheets": results,
            "scope": "Typed stored cell values. Formulas, formatting and embedded drawing content require separate review."}


def collect(archive, bundle):
    archive = archive.resolve()
    evidence = bundle / "evidence"
    evidence.mkdir(parents=True)
    documents, accepted = [], {}
    for name, label, group, source, expected in SOURCES:
        path = (archive / source).resolve()
        if not path.is_relative_to(archive):
            raise ValueError(f"Evidence path leaves archive: {source}")
        document = {"label": label, "archive_group": group, "archive_path": source.as_posix(),
                    "expected_sha256": expected, "status": "missing"}
        if path.is_file():
            data = path.read_bytes()
            document["sha256"] = sha256(data).hexdigest()
            document["status"] = "source_changed"
            if document["sha256"] == expected:
                document.update(status="source_matched", snapshot=f"evidence/{name}")
                (evidence / name).write_bytes(data)
                accepted[name] = data
        documents.append(document)
    return documents, accepted


def render_html(report):
    def table_row(values):
        return "<tr>" + "".join(f"<td>{escape(str(value))}</td>" for value in values) + "</tr>"

    dimensions = "".join(table_row((item["quantity"], f'{item["workbook"]:.3f}', f'{item["drawing"]:.3f}',
                                     f'{item["workbook_minus_drawing"]:+.3f}', item["status"].replace("_", " "),
                                     item["workbook_cell"], item["drawing_location"]))
                         for item in report["dimensions"])
    documents = []
    for item in report["documents"]:
        label = escape(item["label"])
        if item.get("snapshot"):
            label = f'<a href="{item["snapshot"]}">{label}</a>'
        documents.append(f'<tr><td>{label}</td><td>{escape(item["archive_group"])}</td>'
                         f'<td>{item["status"].replace("_", " ")}</td>'
                         f'<td>{escape(item["archive_path"])}</td></tr>')
    bbs = report["schedule"]
    schedule = ("The two schedule files have different hashes."
                if bbs and not bbs["same_file_bytes"] else "See the schedule evidence status.")
    if bbs:
        changed = sum(item["changed_cell_count"] for item in bbs["sheets"])
        schedule += f' {len(bbs["sheets"])} sheets were compared, with {changed} changed stored cell values.'
    issues = "".join(f"<li>{escape(item)}</li>" for item in report["findings"])
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BEDACH drawing issue check | RAJ-DESIGN</title>
<style>
body{{margin:28px auto;padding:0 20px;max-width:1120px;color:#173449;font:16px system-ui,sans-serif}}
table{{width:100%;border-collapse:collapse;font-size:.91rem}}th,td{{padding:8px;text-align:left;border-bottom:1px solid #cfdde4}}
thead{{background:#e7f1f4}}div{{overflow:auto}}a{{color:#0b647c}}li{{margin:8px 0}}
</style>
<main><h1>BEDACH drawing issue check</h1><p>Engineering review required</p>
<p><a href="issue.json">Issue evidence JSON</a> · <a href="checks.csv">Dimension checks CSV</a></p>
<h2>Review findings</h2><ul>{issues}</ul>
<h2>Drawing and workbook dimensions</h2>
<div><table><thead><tr><th>Quantity</th><th>Workbook (m)</th><th>Drawing (m)</th><th>Difference (m)</th>
<th>Status</th><th>Workbook cell</th><th>Drawing callout</th></tr></thead><tbody>{dimensions}</tbody></table></div>
<h2>Bar bending schedules</h2><p>{schedule}</p><p>{escape(bbs["scope"]) if bbs else ""}</p>
<h2>Evidence files</h2><div><table><thead><tr><th>Document</th><th>Archive group</th><th>Status</th>
<th>Archive path</th></tr></thead><tbody>{"".join(documents)}</tbody></table></div></main></html>"""


def build_issue(archive, output):
    archive, output = Path(archive).resolve(), Path(output).resolve()
    if not archive.is_dir() or output.is_relative_to(archive):
        raise ValueError("Supply an archive directory and a new output folder outside the archive.")
    if output.exists():
        raise FileExistsError(f"Output folder already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".bedach-issue-", dir=output.parent) as temp:
        bundle = Path(temp) / "bundle"
        documents, data = collect(archive, bundle)
        report = {"schema_version": 1, "status": "engineering_review_required",
                  "project": "BEDACH skew submersible bridge, Chittorgarh PWD archive",
                  "documents": documents, "dimensions": [], "schedule": None, "details": [],
                  "findings": ["The workbook, November arrangement and January abutment sheets need a verified "
                               "revision relationship before they can form one approved issue."]}
        for item in documents:
            if item["status"] != "source_matched":
                report["findings"].append(f'{item["label"]} is {item["status"].replace("_", " ")}.')
        if {"stability.xlsx", "arrangement.pdf"} <= data.keys():
            book = load_source_workbook(BytesIO(data["stability.xlsx"]), data_only=True)
            try:
                report["dimensions"] = compare_dimensions(book, pdf_text(data["arrangement.pdf"]))
            finally:
                book.close()
            for item in report["dimensions"]:
                if item["status"] == "dimension_difference_review":
                    report["findings"].append(
                        f'{item["quantity"]} differs by {abs(item["workbook_minus_drawing"]):.3f} m. '
                        "Confirm the applicable axis and revision before using the spacing.")
        else:
            report["findings"].append("Drawing and workbook comparison awaits verified copies.")
        if {"bbs-working.xls", "bbs-dispatch.xls"} <= data.keys():
            report["schedule"] = compare_bbs(data["bbs-working.xls"], data["bbs-dispatch.xls"])
        for suffix, label, marker, _ in DETAILS:
            name = f"abutment-{suffix}.pdf"
            if name in data:
                if marker not in pdf_text(data[name]):
                    raise ValueError(f"Expected detail heading unavailable in {name}.")
                report["details"].append({"label": label, "snapshot": f"evidence/{name}", "page": 1,
                                          "source_heading": marker, "status": "revision_relationship_unverified"})
        (bundle / "issue.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
        (bundle / "index.html").write_text(render_html(report), encoding="utf-8")
        with (bundle / "checks.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=(
                "quantity", "unit", "workbook", "workbook_cell", "unit_cell", "drawing", "drawing_page",
                "drawing_location", "workbook_minus_drawing", "status"))
            writer.writeheader()
            writer.writerows(report["dimensions"])
        if output.exists():
            raise FileExistsError(f"Output folder already exists: {output}")
        bundle.rename(output)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--archive", type=Path, default=Path(r"E:\BRIDGE DESIGN"))
    args = parser.parse_args()
    try:
        build_issue(args.archive, args.output)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(args.output / "index.html")
