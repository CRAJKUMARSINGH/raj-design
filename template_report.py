"""Publish A4 landscape design reviews from recalculated workbooks."""

from bisect import bisect_right
from io import BytesIO
from itertools import accumulate
import re
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from bedach import ESTIMATE_SHEETS, numeric
from drawings import elevation, plan
from project import CASE_LABELS, GeometryProject
from worksheet_assets import EMU_PER_POINT, archived_sheet_images, load_assets, paint_chart, paint_shape


SECTIONS = (
    ("Preamble", ()),
    ("Hydraulic Design", ("HYDRAULICS", "afflux calculation")),
    ("Stability Check for Pier in Different Load Cases",
     ("LLOAD", "loadsumm ", "LL-ABSTRACT", "STABILITY CHECK FOR PIER", "abstract of stresses")),
    ("Computation of Reinforcement in Pier", ("STEEL IN FLARED  PIER BASE ", "STEEL IN PIER")),
    ("Design of Pier Footing", ("FOOTING DESIGN", "Footing STRESS DIAGRAM")),
    ("Design of Pier Footing Cap", ("Pier Cap LL tracked vehicle", "Pier Cap")),
    ("Stability Check for Abutment in Different Load Cases", ("STABILITY CHECK ABUTMENT",)),
    ("Design of Abutment Footing", ("ABUTMENT FOOTING DESIGN", "Abut Footing STRESS DIAGRAM")),
    ("Cross Sections & L Section of the River", ("CROSS SECTION", "Bed Slope")),
    ("Geotechnical Investigation Report", ()),
    ("General Arrangement Drawing", ()),
    ("Details of Pier Complete Drawing", ()),
    ("Pier Reinforcement Details", ()),
    ("Details of Bottom Anchorage of Pier", ()),
    ("Details of Reinforcement in Pier cap", ()),
    ("Deck Slab Anchorage Detail", ("Deck Anchorage",)),
    ("Details of Abutment Complete Drawing", ("AbutMENT Drawing", "STEEL IN ABUTMENT",
                                            "Abutment Cap", "DIRT DirectLoad_BM", "DIRT LL_BM",
                                            "DIRT WALL REINFORCEMENT")),
    ("Details of Approach Slab", ()),
)

# The supplied sources include calculation and diagram sheets, plus a compiled
# printout. Releases still need the original survey, geotechnical and detail annexures.
AVAILABILITY = {
    9: "Workbook charts and archived road and river profiles.",
    10: "Referenced investigation is unavailable as a verified source attachment.",
    11: "Complete signed arrangement drawing unavailable in the workbook.",
    12: "See the pier stability worksheet. Complete detail drawing unavailable.",
    13: "See section 4 for calculation worksheets. Separate reinforcement drawing unavailable.",
    14: "Independent pier bottom anchorage detail unavailable.",
    15: "See section 6 for calculation worksheets. Separate reinforcement drawing unavailable.",
    18: "See AbutMENT Drawing in section 17 for archived approach-slab geometry.",
}

BEDACH_SECTION_SHEETS = {
    1: ("TechNote",),
    8: (*SECTIONS[7][1], "CAN-ABUTMENT FOOTING DESIGN",
        "Abut Footing STRESS DIAGRAM (2)", "CAN-RETURN FOOTING DESIGN"),
    10: ("SBC",),
    17: (*SECTIONS[16][1], "STEEL IN CANT-ABUTMENT", "STEEL IN CANT-RETURNS"),
    19: ESTIMATE_SHEETS,
}

PAGE_W, PAGE_H = landscape(A4)
MARGIN = 30
TOP = PAGE_H - 57
BOTTOM = 35
INK = colors.HexColor("#18364b")
RULE = colors.HexColor("#d4dfe6")
TEAL = colors.HexColor("#156d73")


class ReviewCanvas(Canvas):
    def __init__(self, path, case):
        super().__init__(str(path), pagesize=landscape(A4))
        self.case = case


def header(pdf, section, title):
    pdf.setFillColor(INK)
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(MARGIN, PAGE_H - 24, title)
    pdf.setFont("Helvetica", 8)
    pdf.drawString(MARGIN, PAGE_H - 39, section)
    river = pdf.case.split("-")[0].upper()
    pdf.drawRightString(PAGE_W - MARGIN, PAGE_H - 39, f"{river} RIVER | LEGACY REVIEW")
    pdf.setStrokeColor(RULE)
    pdf.line(MARGIN, PAGE_H - 45, PAGE_W - MARGIN, PAGE_H - 45)
    pdf.drawString(MARGIN, 19, "ENGINEERING REVIEW REQUIRED | NOT FOR CONSTRUCTION")
    pdf.drawRightString(PAGE_W - MARGIN, 19, str(pdf.getPageNumber()))


def text_value(cell):
    value = cell.value
    if cell.parent.title == "Deck Anchorage" and isinstance(value, str) and "hence" in value.casefold():
        checks = {"H16": ("H15", lambda result: result < 0), "H37": ("H36", lambda result: result > 2)}
        if cell.coordinate in checks:
            address, passes = checks[cell.coordinate]
            result = cell.parent[address].value
            if not numeric(result):
                return "Check withheld"
            if not passes(result):
                return "Archived threshold failed"
    if cell.data_type == "e":
        return "UNRESOLVED"
    if type(value) in (int, float):
        format_code = cell.number_format.split(";")[0]
        decimals = re.search(r"\.([0#]+)", format_code)
        if "%" in format_code:
            return f"{value:.{len(decimals[1]) if decimals else 0}%}"
        if re.search(r"E[+-]0", format_code, re.I):
            return f"{value:.{len(decimals[1]) if decimals else 0}E}"
        if decimals:
            return f"{value:.{min(10, len(decimals[1]))}f}"
        if re.fullmatch(r"[#,0]+", format_code):
            return f"{value:,.0f}" if "," in format_code else f"{value:.0f}"
        return f"{value:.8g}"
    if cell.data_type == "str":
        # Format long binary floating-point tails in computed narrative only.
        return re.sub(r"(?<![\w.])(-?\d+\.\d{12,})(?![\w.])",
                      lambda match: f"{float(match[1]):.15g}", value)
    return str(value)


def sheet_size(sheet, assets):
    occupied = [cell for row in sheet for cell in row if cell.value is not None]
    last_column = max(cell.column for cell in occupied)
    last_row = max(cell.row for cell in occupied)
    for area in sheet.merged_cells.ranges:
        if sheet.cell(area.min_row, area.min_col).value is not None:
            last_column = max(last_column, area.max_col)
            last_row = max(last_row, area.max_row)
    for first, last, _, _ in assets:
        last_column = max(last_column, max(first[0], last[0]) + 1)
        last_row = max(last_row, max(first[1], last[1]) + 1)
    return last_column, last_row


def prepare_rows(sheet, assets):
    columns, rows = sheet_size(sheet, assets)
    default = sheet.sheet_format.defaultColWidth or 8.43
    widths = [(default * 7 + 5) * .75] * columns
    for key, dimension in sheet.column_dimensions.items():
        first = dimension.min or column_index_from_string(key)
        last = dimension.max or first
        for i in range(first - 1, min(last, columns)):
            widths[i] = 0 if dimension.hidden else (dimension.width * 7 + 5) * .75
    scale = min(1, (PAGE_W - MARGIN * 2) / sum(widths))
    xs = list(accumulate((width * scale for width in widths), initial=MARGIN))
    heights = []
    content = []
    merges = {(merge.min_row, merge.min_col): merge for merge in sheet.merged_cells.ranges}
    for row in range(1, rows + 1):
        dimension = sheet.row_dimensions.get(row)
        native = (dimension.height if dimension and dimension.height is not None
                  else sheet.sheet_format.defaultRowHeight or 15)
        hidden = dimension and dimension.hidden
        height = 0 if hidden else native * scale
        entries = []
        if not hidden:
            for col in range(1, columns + 1):
                cell = sheet.cell(row, col)
                if cell.value is None or widths[col - 1] == 0:
                    continue
                merge = merges.get((row, col))
                stop = merge.max_col if merge else col
                if not merge and cell.data_type == "s" and not cell.alignment.wrap_text:
                    while stop < columns and sheet.cell(row, stop + 1).value is None:
                        if (row, stop + 1) in merges:
                            break
                        stop += 1
                span = xs[stop] - xs[col - 1]
                available = max(1, span - 4)
                font = "Helvetica-Bold" if cell.font.bold else "Helvetica"
                size = max(4.6, min(13, (cell.font.sz or 10) * scale))
                value = text_value(cell)
                if cell.data_type == "s" or cell.data_type == "str":
                    lines = [line for para in value.splitlines()
                             for line in (simpleSplit(para, font, size, available) or [""])]
                else:
                    lines = [value]
                longest = max((stringWidth(line, font, size) for line in lines), default=0)
                if longest > available:
                    size *= available / longest
                leading = size * 1.16
                height = max(height, len(lines) * leading + 4)
                entries.append((cell, stop, lines, font, size, leading))
        heights.append(height)
        content.append(entries)
    return xs, list(accumulate(heights, initial=0)), content, scale


def page_limits(sheet, ys, assets):
    fit = TOP - BOTTOM
    count = len(ys) - 1
    breaks = sorted(item.id for item in sheet.row_breaks.brk if item.man)
    keep = [(first[1], last[1] + 1) for first, last, _, chart in assets if chart is not None]
    start = 0
    while start < count:
        stop = max(start + 1, bisect_right(ys, ys[start] + fit) - 1)
        candidates = [value for value in breaks if start < value < stop]
        if candidates:
            stop = candidates[0]
        for first, last in keep:
            if start < first < stop < last and ys[last] - ys[first] < fit:
                stop = first
        yield start, stop
        start = stop


def print_sheet(pdf, book, sheet, assets, section, bookmark=None, *, outline_level=0):
    xs, ys, content, scale = prepare_rows(sheet, assets)
    for start, stop in page_limits(sheet, ys, assets):
        if bookmark is not None:
            pdf.bookmarkPage(bookmark)
            pdf.addOutlineEntry(sheet.title.strip() if outline_level else section, bookmark, level=outline_level)
            bookmark = None
        header(pdf, section, sheet.title.strip())
        offset = TOP + ys[start]
        for row in range(start, stop):
            top = offset - ys[row]
            height = ys[row + 1] - ys[row]
            for cell, end, lines, font, size, leading in content[row]:
                x, right = xs[cell.column - 1], xs[end]
                fill = cell.fill
                if fill.patternType == "solid" and fill.fgColor.type == "rgb":
                    pdf.setFillColor(colors.HexColor("#" + fill.fgColor.rgb[-6:]))
                    pdf.rect(x, top - height, right - x, height, fill=1, stroke=0)
                elif cell.data_type == "e":
                    pdf.setFillColor(colors.HexColor("#fce8e1"))
                    pdf.rect(x, top - height, right - x, height, fill=1, stroke=0)
                pdf.setStrokeColor(RULE)
                pdf.setLineWidth(.24)
                for side, coordinates in (
                    ("bottom", (x, top - height, right, top - height)),
                    ("top", (x, top, right, top)),
                    ("left", (x, top, x, top - height)),
                    ("right", (right, top, right, top - height)),
                ):
                    border = getattr(cell.border, side)
                    if border is not None and border.style:
                        pdf.line(*coordinates)
                pdf.setFillColor(colors.HexColor("#a13d25") if cell.data_type == "e" else INK)
                pdf.setFont(font, size)
                for i, line in enumerate(lines):
                    y = top - size - 2 - i * leading
                    alignment = cell.alignment.horizontal
                    if alignment in {"center", "centerContinuous"}:
                        pdf.drawCentredString((x + right) / 2, y, line)
                    elif alignment == "right" or (alignment in (None, "general")
                                                  and type(cell.value) in (int, float)):
                        pdf.drawRightString(right - 2, y, line)
                    else:
                        pdf.drawString(x + 2, y, line)
        pdf.saveState()
        clip = pdf.beginPath()
        clip.rect(MARGIN, max(BOTTOM, offset - ys[stop]), PAGE_W - MARGIN * 2,
                  TOP - max(BOTTOM, offset - ys[stop]))
        pdf.clipPath(clip, stroke=0)
        for first, last, shape, chart in assets:
            if min(first[1], last[1]) >= stop or max(first[1], last[1]) < start:
                continue
            x1, y1 = point(first, xs, ys, scale, offset)
            x2, y2 = point(last, xs, ys, scale, offset)
            x, y, width, height = min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)
            if chart is not None:
                paint_chart(pdf, book, sheet.title.strip(), chart, x, y, width, height)
            else:
                paint_shape(pdf, shape, x, y, width, height, scale)
        pdf.restoreState()
        pdf.showPage()


def point(marker, xs, ys, scale, offset):
    col, row, dx, dy = marker
    return xs[col] + dx / EMU_PER_POINT * scale, offset - ys[row] - dy / EMU_PER_POINT * scale


def print_index(pdf, sections, book, has_arrangement):
    if pdf.case == "som":
        subtitle = "Kherwara - Jawas - Suveri Road | Km 9/000"
        title = "Design of submersible bridge across SOM River"
    elif pdf.case == "sirval":
        subtitle = "High-level bridge | Original stability and estimate workbooks"
        title = "Design of high-level bridge across SIRVAL River"
    else:
        bedach_type = "high-level" if pdf.case == "bedach-high" else "submersible"
        title = f"Design of {bedach_type} skew bridge across BEDACH River"
        subtitle = "Design, abutment details and estimate | CODE-JUNCTION workbook"
    header(pdf, subtitle, title)
    is_bedach = pdf.case.startswith("bedach-")
    if is_bedach:
        note = book["TechNote"]
        preamble_text = " ".join(cell.value for cell in note["A"] if isinstance(cell.value, str))
        spans = re.search(r"\b(\d+)\s+(?:Nos?\.?\s+of\s+)?spans\b", preamble_text, re.I)
        for index, (label, value) in enumerate((
            ("High flood level (m)", display_number(note["L8"].value, decimals=3)),
            ("Deck level (m)", display_number(note["M8"].value, decimals=3)),
            ("Spans in preamble", spans[1] if spans else "Unavailable"),
        )):
            x = MARGIN + index * 267
            pdf.setFillColor(colors.HexColor("#eaf3f3"))
            pdf.roundRect(x, TOP - 46, 247, 42, 4, fill=1, stroke=0)
            pdf.setFillColor(TEAL)
            pdf.setFont("Helvetica", 8)
            pdf.drawString(x + 10, TOP - 18, label)
            pdf.setFont("Helvetica-Bold", 14)
            pdf.drawString(x + 10, TOP - 36, value)
    for number, (title, sheets) in enumerate(sections, 1):
        y = TOP - (50 if is_bedach else 0) - 17 * number
        if is_bedach and number in {8, 17, 19}:
            pdf.setFillColor(colors.HexColor("#edf5f5"))
            pdf.rect(MARGIN, y - 4, PAGE_W - MARGIN * 2, 16, fill=1, stroke=0)
        pdf.setFillColor(INK)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawRightString(MARGIN + 20, y, str(number))
        pdf.setFont("Helvetica", 9)
        pdf.drawString(MARGIN + 30, y, title)
        if sheets or number == 1 or (number == 11 and has_arrangement):
            pdf.linkRect("", f"section-{number}", (MARGIN, y - 3, 355, y + 9), relative=0)
        note = AVAILABILITY.get(number) if pdf.case == "som" else None
        if pdf.case == "sirval" and not sheets and number != 1:
            note = "Referenced annexure unavailable in the supplied SIRVAL source files."
        if pdf.case == "sirval" and number == 9:
            note = "Available bed slope worksheet. Original complete survey unavailable."
        if number == 11 and has_arrangement:
            note = "Schematic plan and elevation from workbook geometry."
        if is_bedach:
            note = {
                8: "Archived footing inputs and cantilever/return wall checks.",
                10: "SBC worksheet and embedded exhibits.",
                17: "Abutment, cantilever walls, returns, cap and dirt wall.",
                19: "Technical report, price abstract and detailed measurements.",
            }.get(number, "See linked worksheet detail." if sheets else "Source drawing unavailable.")
        if note:
            pdf.setFillColor(colors.HexColor("#586b76"))
            pdf.drawString(360, y, note)
        pdf.setStrokeColor(RULE)
        pdf.line(MARGIN, y - 5, PAGE_W - MARGIN, y - 5)
    pdf.setFont("Helvetica", 9)
    pdf.setFillColor(INK)
    pdf.drawString(MARGIN, 130, "Workbook-derived tables and drawings. Original worksheet prose may contain historical values.")
    pdf.drawString(MARGIN, 113, "UNRESOLVED indicates that a formula could not be evaluated with the available evidence.")
    pdf.showPage()


def bedach_review_summary(pdf, number, review):
    if number == 8:
        heading = "Cantilever abutments and return walls"
        caption = "Eccentricity screen using the archived axial load, longitudinal moment and footing length."
        columns = ("Worksheet", "Length (m)", "Ecc. (m)", "Source pressure", "Contact screen", "Model peak")
        positions = (40, 265, 328, 393, 512, 733)
        entries = []
        for row in review["abutment_review"]:
            peak = (row.get("uniaxial_contact") or {}).get("q_max_kpa")
            entries.append((row["sheet"], display_number(row["length_m"]), display_number(row["eccentricity_m"]),
                            display_number(row["archived_pressure_kpa"]) + " kN/m²", row["status"],
                            f"{peak:.2f} kN/m²" if numeric(peak) else "Withheld"))
        notes = (
            "The screen uses e = |M| / V along the stated longitudinal axis. Confirm the load axis and footing dimensions.",
            "The model peak uses the listed total force and plan dimensions with uniaxial, compression-only contact.",
            "Confirm the total-force versus strip-load basis before comparing the model peak with the archived pressure.",
            "Archived sheets may retain SIRVAL titles, reduced levels or loads. Verify these before reusing the design.",
        )
    else:
        heading = "Estimate reconciliation"
        estimate = review["estimate_review"]
        caption = estimate["basis"]
        columns = ("Source", "Amount (INR)", "Reference")
        positions = (40, 425, 595)
        entries = [
            ("Recomputed quantity × rate total", display_number(estimate["abstract_recomputed_inr"]), "Priced lines in Abstract"),
            ("Archived cost abstract", display_number(estimate["abstract_archived_inr"]), estimate["abstract_cell"]),
            ("General abstract including charges", display_number(estimate["general_abstract_grand_total_inr"]),
             "General Abs. G23"),
            ("Recomputed sum including archived charges",
             display_number(estimate["general_abstract_grand_total_recomputed_inr"]), "General Abs. G11–G23"),
        ]
        match = estimate["line_status"]["MATCH"]
        dimensions = review.get("measurement_review", {}).get("status")
        notes = (
            f"{match} of {estimate['estimate_lines']} lines match within INR 0.01. "
            f"{estimate['line_status']['ZERO QUANTITY']} have zero quantity and a blank source amount.",
            f"Archived technical report (D38) reads “{estimate['technical_report_cost_statement']}”",
            "The technical report statement differs from the estimate totals. Confirm the governing estimate and rate edition.",
        )
        if dimensions:
            notes += (f"Rectangular volume checks: {dimensions['MATCH']} match, "
                      f"{dimensions['REVIEW']} need review. See measurements.csv.",)
    key = f"section-{number}"
    pdf.bookmarkPage(key)
    pdf.addOutlineEntry(f"{number}. {heading}", key)
    header(pdf, f"{number}. BEDACH workbook review", heading)
    pdf.setFont("Helvetica", 10)
    pdf.drawString(MARGIN, TOP - 18, caption)
    y = TOP - 52
    pdf.setFillColor(TEAL)
    pdf.roundRect(MARGIN, y - 9, PAGE_W - MARGIN * 2, 24, 3, fill=1, stroke=0)
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 9)
    for x, col in zip(positions, columns):
        pdf.drawString(x, y, col)
    for index, entry in enumerate(entries):
        y -= 28
        if index % 2 == 0:
            pdf.setFillColor(colors.HexColor("#eef4f4"))
            pdf.rect(MARGIN, y - 10, PAGE_W - MARGIN * 2, 27, fill=1, stroke=0)
        pdf.setFillColor(INK)
        pdf.setFont("Helvetica", 9)
        for x, value in zip(positions, entry):
            pdf.drawString(x, y, value)
    for note in notes:
        y -= 24
        pdf.drawString(MARGIN, y, note)
    pdf.showPage()


def display_number(value, *, decimals=2):
    return f"{value:,.{decimals}f}" if numeric(value) else "Unavailable"


def print_som_bearing_review(pdf, cases):
    header(pdf, "5. Design of Pier Footing | Section 8 abutment bearing included",
           "Current SOM foundation bearing screen")
    pdf.setFont("Helvetica", 9)
    pdf.drawString(MARGIN, TOP - 15,
                   "Linear elastic contact check using the recalculated workbook loads and active SBC.")
    columns = ((MARGIN + 8, "Load case"), (246, "Worksheet peak"),
               (350, "Model peak"), (448, "Model minimum"), (558, "Active SBC"), (650, "Screen"))
    y = TOP - 45
    pdf.setFillColor(TEAL)
    pdf.rect(MARGIN, y - 9, PAGE_W - MARGIN * 2, 23, fill=1, stroke=0)
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 9)
    for x, label in columns:
        pdf.drawString(x, y, label)
    for i, case in enumerate(cases):
        y -= 24
        if i % 2 == 0:
            pdf.setFillColor(colors.HexColor("#eef4f4"))
            pdf.rect(MARGIN, y - 9, PAGE_W - MARGIN * 2, 24, fill=1, stroke=0)
        pdf.setFillColor(INK)
        pdf.setFont("Helvetica", 9)
        pressures = [display_number(case.get(key)) for key in (
            "workbook_max_kpa", "model_max_kpa", "model_min_kpa", "active_sbc_kpa")]
        for (x, _), value in zip(columns, (case["case"], *pressures, case["screen"])):
            pdf.drawString(x, y, value)
    y -= 29
    notes = (
        "Pressures are in kN/m². The abutment uses a one-metre strip and a resultant before workbook rounding.",
        "SOM pier worksheet D225 and D279 deduct 12 kN/m² from the peak. Confirm the basis of the deductions.",
        "Fixed conclusions in the workbook are historical. Sliding, overturning and detailing require separate checks.",
        "See audit.json for load and pressure cell references. Site bearing capacity still requires confirmation.",
    )
    for note in notes:
        pdf.drawString(MARGIN, y, note)
        y -= 15
    pdf.showPage()


def print_arrangement(pdf, geometry):
    project = GeometryProject(**geometry["inputs"])
    pdf.bookmarkPage("section-11")
    pdf.addOutlineEntry("11. General Arrangement Drawing", "section-11")
    header(pdf, "11. General Arrangement Drawing", "Workbook geometry | Schematic plan and elevation")
    length = project.n * project.span
    left = MARGIN + 28
    right = PAGE_W - MARGIN - 45
    scale = (right - left) / length
    pdf.setFont("Helvetica", 9)
    pdf.drawString(MARGIN, TOP - 18,
                   f"{project.n:g} spans at {project.span:g} m c/c | "
                   f"{project.width:g} m wide | {length:.2f} m between end support axes")
    pdf.drawString(MARGIN, TOP - 53, "Plan")
    pdf.drawString(MARGIN, TOP - 206, "Elevation")
    high = max(project.deck, project.hfl)
    low = min(project.deck - project.thickness, project.hfl)
    for lines, base, datum, drawing_scale, waterline in (
        (plan(project), TOP - 150, 0, scale, False),
        (elevation(project), TOP - 245, high, min(scale, 72 / (high - low)), True),
    ):
        for index, (x1, y1, x2, y2) in enumerate(lines):
            is_waterline = waterline and index == len(lines) - 1
            pdf.setStrokeColor(TEAL if is_waterline else INK)
            pdf.setDash([5, 3] if is_waterline else [])
            pdf.line(left + x1 * drawing_scale, base + (y1 - datum) * drawing_scale,
                     left + x2 * drawing_scale, base + (y2 - datum) * drawing_scale)
    pdf.setDash([])
    pdf.drawString(MARGIN, TOP - 334,
                   f"Deck RL {project.deck:.3f} m | HFL {project.hfl:.3f} m | "
                   f"Structural slab thickness {project.thickness:g} m")
    notes = ["Support axes and slab envelope are schematic. The signed arrangement and structural details are unavailable.",
             "Metre-coordinate DXF and SVG files accompany the report. Source cells are listed in audit.json."]
    if "design_notes_span_cc_m" in geometry:
        notes.append(f"The SIRVAL design notes give {geometry['design_notes_span_cc_m']:.2f} m c/c. "
                     f"This drawing uses the worksheet spacing of {project.span:.2f} m c/c.")
    for index, note in enumerate(notes):
        pdf.drawString(MARGIN, TOP - 368 - 15 * index, note)
    pdf.showPage()


def print_sbc_exhibits(pdf, source):
    with ZipFile(source) as package:
        for number, (_, data) in enumerate(archived_sheet_images(package, "SBC"), 1):
            header(pdf, f"10. SBC | Embedded workbook exhibit {number}", "Archived foundation evidence")
            image = ImageReader(BytesIO(data))
            width, height = image.getSize()
            scale = min((PAGE_W - MARGIN * 2) / width, (TOP - BOTTOM) / height)
            pdf.drawImage(image, (PAGE_W - width * scale) / 2, TOP - height * scale,
                          width * scale, height * scale)
            pdf.showPage()


def print_preamble(pdf, book):
    original = Path(__file__).resolve().parent / "sources" / "Untitled.pdf"
    pdf.bookmarkPage("section-1")
    pdf.addOutlineEntry("1. Preamble", "section-1")
    header(pdf, "1. Preamble", "Active workbook inputs")
    pdf.setFont("Helvetica", 11)
    for i, text in enumerate((
        f"High flood level: {book['HYDRAULICS']['F4'].value:.3f} m",
        f"Legacy SBC: {book['STABILITY CHECK FOR PIER']['E17'].value:g} t/m²",
        f"Rock embedment: {book['STABILITY CHECK FOR PIER']['E19'].value:g} m",
        "Historical preamble follows. Its statements reflect the archived design.",
    )):
        pdf.drawString(MARGIN, TOP - 17 * (i + 1), text)
    source = PdfReader(original)
    y = TOP - 96
    for index in range(30, 34):
        text = source.pages[index].extract_text()
        for paragraph in text.splitlines():
            line = paragraph.strip()
            if not line or line == str(index - 29):
                continue
            for wrapped in simpleSplit(line, "Helvetica", 9, PAGE_W - MARGIN * 2):
                if y < BOTTOM:
                    pdf.showPage()
                    header(pdf, "1. Preamble | Historical source, reference pages 31–34", "SOM design preamble")
                    y = TOP
                pdf.setFont("Helvetica", 9)
                pdf.drawString(MARGIN, y, wrapped)
                y -= 12
        y -= 8
    pdf.showPage()


def print_sirval_preamble(pdf, book):
    pdf.bookmarkPage("section-1")
    pdf.addOutlineEntry("1. Preamble", "section-1")
    header(pdf, "1. Preamble | Archived design notes", "SIRVAL design provenance")
    stability = book["STABILITY CHECK FOR PIER"]
    texts = [
        f"Stability workbook E5/E6 uses {stability['E5'].value:g} m effective span "
        f"and {stability['E6'].value:g} m c/c spacing.",
        "The design notes give 9.60 m clear/right effective span and 10.80 m c/c spacing.",
        "The notes also describe 10 m standard slab drawings. The source dimensions require reconciliation.",
        "",
    ]
    source = Path(__file__).resolve().parent / "SIRVAL-PREAMBLE.txt"
    texts.extend(source.read_text(encoding="utf-8").splitlines())
    y = TOP - 12
    for line in texts:
        for wrapped in simpleSplit(line.strip(), "Helvetica", 9, PAGE_W - MARGIN * 2) or [""]:
            if y < BOTTOM:
                pdf.showPage()
                header(pdf, "1. Preamble | Archived design notes", "SIRVAL design provenance")
                y = TOP
            pdf.setFont("Helvetica", 9)
            pdf.drawString(MARGIN, y, wrapped)
            y -= 12
    pdf.showPage()


def print_hydraulic_summary(pdf, book):
    sheet = book["afflux calculation"]
    hydraulic = book["HYDRAULICS"]
    header(pdf, "2. Hydraulic Design | Active result summary", "Flood level, discharge and scour")
    pdf.setFont("Helvetica", 10)
    active = [
        ("HFL", hydraulic["F4"].value, "m", "HYDRAULICS F4"),
        ("Manning roughness coefficient", hydraulic["C32"].value, "", "HYDRAULICS C32"),
        ("Legacy scour silt factor", sheet["G27"].value, "", "afflux calculation G27"),
        ("Unrounded Manning discharge", hydraulic["C35"].value, "m³/s", "HYDRAULICS C35"),
        ("Discharge used in legacy scour", sheet["C14"].value, "m³/s", "afflux calculation C14"),
        ("Mean scour depth", sheet["B33"].value, "m", "afflux calculation B33"),
        ("Afflux", sheet["B78"].value, "m", "afflux calculation B78"),
        ("Flood level with afflux", sheet["F79"].value, "m", "afflux calculation F79"),
        ("Deck top", sheet["B50"].value, "m", "afflux calculation B50"),
    ]
    y = TOP - 20
    for label, value, unit, reference in active:
        pdf.drawString(MARGIN, y, label)
        result = f"{value:.3f} {unit}".rstrip() if type(value) in (float, int) else "UNRESOLVED"
        pdf.drawRightString(390, y, result)
        pdf.drawString(435, y, reference)
        y -= 22
    deck, flood = sheet["B50"].value, sheet["F79"].value
    if type(deck) in (int, float) and type(flood) in (int, float):
        description = "above" if deck > flood else "below" if deck < flood else "at"
        pdf.drawString(MARGIN, y - 10,
                       f"Current deck top is {description} the calculated flood level with afflux.")
    pdf.drawString(MARGIN, y - 29, "Traffic and foundation conclusions in the source are historical and require review.")
    pdf.showPage()


def print_reference_plates(pdf):
    source = PdfReader(Path(__file__).resolve().parent / "sources" / "Untitled.pdf")
    pdf.bookmarkPage("reference-plates")
    pdf.addOutlineEntry("Annexure | Archived slab details", "reference-plates")
    for index, rotation in enumerate((-90, 90, -90, 90, 90), 25):
        header(pdf, f"Annexure | Untitled.pdf, physical page {index + 1}",
               "Archived standard slab drawing")
        plate = source.pages[index].images[0].image.rotate(rotation, expand=True)
        width, height = plate.size
        scale = min((PAGE_W - MARGIN * 2) / width, (TOP - BOTTOM - 19) / height)
        pdf.setFont("Helvetica", 8)
        pdf.drawString(MARGIN, TOP - 9, "Historical design attachment. Drawing dimensions refer to the archived standard detail.")
        pdf.drawImage(ImageReader(plate), (PAGE_W - width * scale) / 2,
                      TOP - 18 - height * scale, width * scale, height * scale)
        pdf.showPage()


def print_reference_profiles(pdf):
    profiles = (
        ("River longitudinal section", 43, (0, 25, 50, 75, 100, 125, 130, 135, 160, 185, 210, 235),
         (94.505, 94.315, 94.280, 94.195, 94.055, 93.305, 95.290, 92.220,
          91.570, 91.490, 91.290, 90.850)),
        ("Road longitudinal section", 53, tuple(range(0, 191, 10)),
         (99.490, 98.400, 97.590, 96.990, 96.610, 96.270, 96.160, 95.920, 95.600,
          95.270, 95.290, 95.240, 95.490, 95.940, 96.330, 97.050, 98.070, 98.750,
          99.170, 99.350)),
    )
    for title, page, chainages, levels in profiles:
        header(pdf, f"9. Archived profile | Untitled.pdf, physical page {page}", title)
        left, right, bottom, top = MARGIN + 35, PAGE_W - MARGIN, 185, TOP - 25
        low, high = min(levels) - .25, max(levels) + .25
        pdf.setFont("Helvetica", 8)
        pdf.drawString(MARGIN, TOP - 12, "Archived ground levels (m). Transcribed from the printed longitudinal section.")
        for i in range(6):
            fraction = i / 5
            yy = bottom + (top - bottom) * fraction
            pdf.setStrokeColor(RULE)
            pdf.line(left, yy, right, yy)
            pdf.drawRightString(left - 4, yy - 3, f"{low + (high - low) * fraction:.1f}")
        line = pdf.beginPath()
        for i, (chainage, level) in enumerate(zip(chainages, levels)):
            xx = left + (right - left) * chainage / chainages[-1]
            yy = bottom + (top - bottom) * (level - low) / (high - low)
            (line.moveTo if i == 0 else line.lineTo)(xx, yy)
        pdf.setStrokeColor(colors.HexColor("#a94432"))
        pdf.setLineWidth(1.4)
        pdf.drawPath(line)
        pdf.setFont("Helvetica", 8)
        for i, (chainage, level) in enumerate(zip(chainages, levels)):
            xx = MARGIN + 60 + (i % 10) * 70
            yy = 142 - (i // 10) * 43
            pdf.drawString(xx, yy, f"{chainage} m")
            pdf.drawString(xx, yy - 12, f"RL {level:.3f}")
        pdf.showPage()


def render(source, output, *, case="som", estimate=None, review=None):
    book = load_workbook(source, data_only=True)
    pdf = ReviewCanvas(output, case)
    pdf.setTitle(f"{CASE_LABELS[case]} bridge | Workbook-derived legacy review")
    with ZipFile(source) as package:
        assets = load_assets(package)
    is_bedach = case.startswith("bedach-")
    labels = (*SECTIONS, ("Technical report and estimate", ())) if is_bedach else SECTIONS
    sections = [
        (title, tuple(name for name in (BEDACH_SECTION_SHEETS.get(number, sheets) if is_bedach else sheets)
                      if name in book))
        for number, (title, sheets) in enumerate(labels, 1)
    ]
    arrangement = (review or {}).get("drawing_geometry")
    print_index(pdf, sections, book, bool(arrangement))
    if not is_bedach:
        (print_preamble if case == "som" else print_sirval_preamble)(pdf, book)
    for number, (title, sheets) in enumerate(sections, 1):
        custom_summary = is_bedach and number in (8, 19)
        if custom_summary:
            bedach_review_summary(pdf, number, review)
        for index, name in enumerate(sheets):
            child = is_bedach and (custom_summary or number == 17 and index > 0)
            bookmark = f"section-{number}-sheet-{index}" if child else (
                f"section-{number}" if index == 0 and not custom_summary else None
            )
            print_sheet(pdf, book, book[name], assets[name], f"{number}. {title}",
                        bookmark, outline_level=int(child))
        if is_bedach and number == 10:
            print_sbc_exhibits(pdf, source)
        if case == "som" and number == 2:
            print_hydraulic_summary(pdf, book)
        if case == "som" and number == 5 and review and "bearing_review" in review:
            print_som_bearing_review(pdf, review["bearing_review"])
        if case == "som" and number == 9:
            print_reference_profiles(pdf)
        if arrangement and number == 11:
            print_arrangement(pdf, arrangement)
    if case == "som":
        print_reference_plates(pdf)
    if estimate:
        estimate_book = load_workbook(estimate, data_only=True)
        with ZipFile(estimate) as package:
            estimate_assets = load_assets(package)
        for index, sheet in enumerate(estimate_book):
            print_sheet(pdf, estimate_book, sheet, estimate_assets[sheet.title],
                        "Annexure | Archived estimate and rates",
                        "estimate" if index == 0 else None)
    page_count = pdf.getPageNumber() - 1
    pdf.save()
    return page_count
