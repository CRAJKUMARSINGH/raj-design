"""Publish A4 landscape design reviews from recalculated workbooks."""

from bisect import bisect_right
from io import BytesIO
from itertools import accumulate
import re
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZipFile

from openpyxl import load_workbook
from openpyxl.cell.rich_text import CellRichText
from openpyxl.utils import column_index_from_string
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas
from pdf_layout import (CONTENT_WIDTH, MARGIN_PT, PAGE_H, PAGE_SIZE, PAGE_W,
                        SUBHEADER_Y, page_furniture)
from reportlab.platypus import Paragraph

from archive_drawings import available_drawings, merge_archive_drawings
from bedach import ESTIMATE_SHEETS, numeric
from design_evidence import workbook_design_evidence
from drawings import arrangement_elevation, plan
from project import CASE_LABELS, GeometryProject
from reinforcement import SHEAR_CELLS, review_legacy_shear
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

MARGIN = MARGIN_PT
TOP = PAGE_H - MARGIN_PT
BOTTOM = MARGIN_PT
INK = colors.HexColor("#18364b")
RULE = colors.HexColor("#d4dfe6")
TEAL = colors.HexColor("#156d73")
RECONSTRUCTED_CHECK_MESSAGE = "Check withheld: reconstructed inputs require engineering review"


class ReviewCanvas(Canvas):
    def __init__(self, path, case):
        super().__init__(path if isinstance(path, BytesIO) else str(path), pagesize=PAGE_SIZE)
        self.case = case


def header(pdf, section, title):
    page_furniture(pdf, title, subtitle=section)
    pdf.setFont("Helvetica", 8)
    pdf.setFillColor(INK)
    river = pdf.case.split("-")[0].upper()
    pdf.drawRightString(PAGE_W - MARGIN, SUBHEADER_Y, f"{river} RIVER | LEGACY REVIEW")

def withheld_check_keys(checks):
    return {tuple(item.rsplit("!", 1)) if isinstance(item, str) else item for item in checks}


def text_value(cell, withheld_checks=()):
    if (cell.parent.title, cell.coordinate) in withheld_checks:
        return RECONSTRUCTED_CHECK_MESSAGE
    value = str(cell.value) if isinstance(cell.value, CellRichText) else cell.value
    if isinstance(value, str):
        for cells in SHEAR_CELLS.get(cell.parent.title, ()):
            if cell.coordinate == cells[0] and "actual shear stress" in value.casefold():
                return review_legacy_shear(cell.parent, *cells)["comparison"]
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


def script_paragraph(value, alignment, font, size):
    """Render the OOXML superscript and subscript runs without changing their text."""
    if not isinstance(value, CellRichText):
        return None
    markup = []
    has_script = False
    for run in value:
        if isinstance(run, str):
            markup.append(escape(run).replace("\n", "<br/>"))
            continue
        text = escape(run.text).replace("\n", "<br/>")
        tag = {"superscript": "super", "subscript": "sub"}.get(run.font.vertAlign)
        has_script |= tag is not None
        markup.append(f"<{tag}>{text}</{tag}>" if tag else text)
    if not has_script:
        return None
    style = ParagraphStyle(
        "Cell script", fontName=font, fontSize=size, leading=size * 1.16, textColor=INK,
        alignment={"center": TA_CENTER, "centerContinuous": TA_CENTER,
                   "right": TA_RIGHT}.get(alignment, TA_LEFT),
    )
    return Paragraph("".join(markup), style)


def prepare_rows(sheet, assets, withheld_checks=()):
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
                value = text_value(cell, withheld_checks)
                script = None
                if isinstance(cell.value, CellRichText) and value == str(cell.value):
                    script = script_paragraph(cell.value, cell.alignment.horizontal, font, size)
                if script:
                    _, script_height = script.wrap(available, TOP - BOTTOM)
                    height = max(height, script_height + 4)
                    entries.append((cell, stop, script, font, size, 0))
                    continue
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


def print_sheet(pdf, book, sheet, assets, section, bookmark=None, *, outline_level=0,
                withheld_checks=()):
    xs, ys, content, scale = prepare_rows(sheet, assets, withheld_checks)
    drawing_sheet = sheet.title.casefold() == "abutment drawing"
    limits = [(0, len(ys) - 1)] if drawing_sheet else page_limits(sheet, ys, assets)
    fit = min(1, (TOP - BOTTOM) / ys[-1]) if drawing_sheet and ys[-1] else 1
    for start, stop in limits:
        if bookmark is not None:
            pdf.bookmarkPage(bookmark)
            pdf.addOutlineEntry(sheet.title.strip() if outline_level else section, bookmark, level=outline_level)
            bookmark = None
        header(pdf, section, sheet.title.strip())
        pdf.saveState()
        if fit < 1:
            pdf.translate(MARGIN, TOP)
            pdf.scale(fit, fit)
            pdf.translate(-MARGIN, -TOP)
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
                if isinstance(lines, Paragraph):
                    lines.drawOn(pdf, x + 2, top - lines.height - 2)
                    continue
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
        floor = TOP - (TOP - BOTTOM) / fit
        clip_bottom = max(floor, offset - ys[stop])
        clip.rect(MARGIN, clip_bottom, CONTENT_WIDTH, TOP - clip_bottom)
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
        pdf.restoreState()
        pdf.showPage()


def point(marker, xs, ys, scale, offset):
    col, row, dx, dy = marker
    return xs[col] + dx / EMU_PER_POINT * scale, offset - ys[row] - dy / EMU_PER_POINT * scale


def print_index(pdf, sections, book, has_arrangement, *, reconstructed=False, archive_sections=(),
                composition=None):
    if pdf.case == "som":
        subtitle = "Kherwara - Jawas - Suveri Road | Km 9/000"
        title = "Design of submersible bridge across SOM River"
    elif pdf.case == "sirval":
        subtitle = "High-level bridge | Original stability and estimate workbooks"
        title = "Design of high-level bridge across SIRVAL River"
    else:
        bedach_type = "high-level" if pdf.case == "bedach-high" else "submersible"
        title = f"Design of {bedach_type} skew bridge across BEDACH River"
        subtitle = "Design, abutment details and estimate | archived BEDACH workbook"
    header(pdf, subtitle, title)
    is_bedach = pdf.case.startswith("bedach-")
    if is_bedach:
        note = book["TechNote"]
        preamble_text = " ".join(str(cell.value) for cell in note["A"]
                                 if isinstance(cell.value, (str, CellRichText)))
        spans = re.search(r"\b(\d+)\s+(?:Nos?\.?\s+of\s+)?spans\b", preamble_text, re.I)
        for index, (label, value) in enumerate((
            ("High flood level (m)", display_number(note["L8"].value, decimals=3)),
            ("Deck level (m)", display_number(note["M8"].value, decimals=3)),
            ("Spans in preamble", spans[1] if spans else "Unavailable"),
        )):
            card_step = CONTENT_WIDTH / 3
            x = MARGIN + index * card_step
            pdf.setFillColor(colors.HexColor("#eaf3f3"))
            pdf.roundRect(x, TOP - 46, card_step - 10, 42, 4, fill=1, stroke=0)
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
        if sheets or number == 1 or (number == 11 and (has_arrangement or is_bedach)) or number in archive_sections:
            pdf.linkRect("", f"section-{number}", (MARGIN, y - 3, 355, y + 9), relative=0)
        note = AVAILABILITY.get(number) if pdf.case == "som" else None
        if pdf.case == "sirval" and not sheets and number != 1:
            note = "Referenced annexure unavailable in the supplied SIRVAL source files."
        if pdf.case == "sirval" and number == 9:
            note = "Available bed slope worksheet. Original complete survey unavailable."
        if number == 11 and has_arrangement:
            note = "Schematic plan and elevation from workbook geometry."
        if number in archive_sections:
            note = {
                9: "Workbook charts and original SOM survey profiles.",
                11: "Workbook geometry and archived arrangement drawings.",
                12: "Archived pier section and foundation plan.",
                16: "Worksheet calculation and archived slab anchorage detail.",
                17: "Worksheet calculations and archived abutment drawings.",
            }[number]
        if is_bedach:
            note = {
                8: "Archived footing inputs and cantilever/return wall checks.",
                10: "SBC worksheet and embedded exhibits.",
                11: "Archived drawing notes and applicability review.",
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
    pdf.drawString(MARGIN, 96, "Shear comparisons use worksheet limits. Reinforcement and detailing require separate review.")
    if reconstructed:
        pdf.drawString(MARGIN, 79, "Recovered links are listed on the formula reconstruction evidence page; acceptance checks are withheld.")
    if composition:
        counts = composition["counts"]
        axes = (f"bridge {composition['bridge_type']} | alignment {composition['alignment']} | "
                f"abutment {composition['abutment_type']} | estimate "
                f"{'included' if composition['include_estimate'] else 'omitted'}")
        pdf.setFillColor(TEAL)
        pdf.setFont("Helvetica-Bold", 8)
        pdf.drawString(MARGIN, 62, f"Applicable sheet composition | {axes}")
        pdf.drawString(MARGIN, 51, f"Selected {counts['selected']} of {counts['catalogue']} catalogued sheets "
                       f"({counts['calculation']} calculation). Sheets outside this set are omitted.")
    pdf.setFont("Helvetica-Bold", 8)
    pdf.setFillColor(TEAL)
    pdf.drawRightString(PAGE_W - MARGIN, 51, "Archive findings and project checks")
    pdf.linkRect("", "archive-design-evidence", (PAGE_W - MARGIN - 165, 48, PAGE_W - MARGIN, 61), relative=0)
    pdf.showPage()


def print_reconstruction_evidence(pdf, evidence):
    if not evidence:
        return
    header(pdf, "Formula reconstruction evidence", "Recovered worksheet links")
    pdf.bookmarkPage("reconstruction-evidence")
    pdf.addOutlineEntry("Formula reconstruction evidence", "reconstruction-evidence")
    columns = (("Cell", 100), ("Original", 205), ("Replayed formula", 150),
               ("Local source evidence", 165), ("Basis", 160))
    scale = CONTENT_WIDTH / sum(width for _, width in columns)
    columns = tuple((label, width * scale) for label, width in columns)
    xs = list(accumulate((width for _, width in columns), initial=MARGIN))
    y = TOP - 18
    pdf.setFont("Helvetica", 9)
    pdf.drawString(MARGIN, y, "Reconstructed links are computational aids, not independently validated design conclusions.")
    y -= 18
    pdf.drawString(MARGIN, y, "Related acceptance statements remain subject to qualified engineering review.")
    y -= 24
    for x, (label, _) in zip(xs, columns):
        pdf.setFont("Helvetica-Bold", 7.2)
        pdf.drawString(x + 4, y, label)
    y -= 10
    for index, item in enumerate(evidence):
        sources = "; ".join(
            f"{source} = {value:g}" if type(value) in (int, float) else f"{source} = {value}"
            for source, value in zip(item["source_cells"], item["source_values"].values())
        )
        basis = item["basis"]
        if "archived_value" in item:
            archived = item["archived_value"]
            value = f"{archived:g}" if type(archived) in (int, float) else str(archived)
            basis = f"{basis.rstrip('.')}. Archived result {value}"
        values = (f"{item['sheet']}!{item['cell']}", item["original"],
                  item["replayed_formula"], sources, basis)
        lines = []
        for value, (_, width) in zip(values, columns):
            lines.append(simpleSplit(str(value), "Helvetica", 7.2, width - 8) or [""])
        height = max(24, max(map(len, lines)) * 8.6 + 8)
        if y - height < BOTTOM:
            pdf.showPage()
            header(pdf, "Formula reconstruction evidence | Continued", "Recovered worksheet links")
            y = TOP - 18
            for x, (label, _) in zip(xs, columns):
                pdf.setFont("Helvetica-Bold", 7.2)
                pdf.drawString(x + 4, y, label)
            y -= 10
        if index % 2 == 0:
            pdf.setFillColor(colors.HexColor("#eef4f4"))
            pdf.rect(MARGIN, y - height, PAGE_W - MARGIN * 2, height, fill=1, stroke=0)
        pdf.setFillColor(INK)
        for x, wrapped in zip(xs, lines):
            pdf.setFont("Helvetica", 7.2)
            for line_index, line in enumerate(wrapped):
                pdf.drawString(x + 4, y - 10 - line_index * 8.6, line)
        pdf.setStrokeColor(RULE)
        pdf.line(MARGIN, y - height, PAGE_W - MARGIN, y - height)
        y -= height
    pdf.showPage()


def bedach_review_summary(pdf, number, review):
    if number == 8:
        heading = "Cantilever abutments and return walls"
        caption = "Eccentricity screen using the archived axial load, longitudinal moment and footing length."
        columns = ("Worksheet", "Length (m)", "Ecc. (m)", "Source pressure", "Contact screen", "Model peak")
        positions = (MARGIN + 8, 265, 328, 393, 512, 733)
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
        positions = (MARGIN + 8, 425, 595)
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


def print_shear_width_review(pdf, review):
    title = "Footing shear arithmetic | Source width comparison"
    pdf.bookmarkPage("som-shear-width")
    pdf.addOutlineEntry(title, "som-shear-width")
    header(pdf, "5. Design of Pier Footing | Section 8 abutment included", title)
    pdf.setFont("Helvetica", 9)
    pdf.drawString(MARGIN, TOP - 18, "Each row varies the legacy stress interpolation width and holds the active worksheet inputs fixed.")
    if "sections" not in review:
        pdf.drawString(MARGIN, TOP - 40, review["reason"])
        pdf.showPage()
        return
    columns = ((MARGIN, "Width evidence"), (270, "Width (m)"), (362, "Stress (kN/m²)"),
               (480, "Shear (kN)"), (590, "Shear (N/mm²)"), (706, "Spacing (mm)"))
    y = TOP - 58
    for section in review["sections"]:
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(MARGIN, y, section["sheet"])
        y -= 23
        pdf.setFont("Helvetica-Bold", 9)
        for x, label in columns:
            pdf.drawString(x, y, label)
        pdf.setFont("Helvetica", 9)
        for scenario in section["scenarios"]:
            y -= 22
            values = scenario["outputs"]
            for (x, _), value in zip(columns, (
                scenario["source"], f"{scenario['width_m']:.2f}", display_number(values["E56"], decimals=3),
                display_number(values["E58"], decimals=3), display_number(values["E60"], decimals=5),
                display_number(values["E68"], decimals=1),
            )):
                pdf.drawString(x, y, value)
        passed = sum(row["matches"] for row in section["baseline_comparison"].values())
        count = len(section["baseline_comparison"])
        y -= 25
        pdf.drawString(MARGIN, y, f"Active replay cross-check | {passed} of {count} worksheet values match.")
        y -= 34
    pdf.drawString(MARGIN, y, "Spacing is the result of worksheet formula E68. Detailing limits and applicability require review.")
    pdf.drawString(MARGIN, y - 17, "The pier drawing and Ayad widths are sensitivity inputs. Adopted geometry requires approval.")
    pdf.showPage()


def print_som_bearing_review(pdf, cases):
    header(pdf, "5. Design of Pier Footing | Section 8 abutment bearing included",
           "Current SOM foundation bearing screen")
    pdf.setFont("Helvetica", 9)
    pdf.drawString(MARGIN, TOP - 15,
                   "Linear elastic contact check using the recalculated workbook loads and active SBC.")
    columns = ((MARGIN + 8, "Load case"), (211, "Worksheet peak"),
               (310, "Model peak"), (405, "Model minimum"), (508, "Active SBC"),
               (586, "Demand / SBC"), (684, "Screen"))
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
        use = case.get("sbc_utilisation")
        utilisation = display_number(use, decimals=3) if use is not None else "Withheld"
        for (x, _), value in zip(columns, (case["case"], *pressures, utilisation, case["screen"])):
            pdf.drawString(x, y, value)
    y -= 29
    notes = (
        "Pressures are in kN/m². The abutment uses a one-metre strip and a resultant before workbook rounding.",
        "SOM pier worksheet D225 and D279 deduct 12 kN/m² from the peak. Confirm the basis of the deductions.",
        "Fixed conclusions in the workbook are historical. Sliding, overturning and detailing require separate checks.",
        "See audit.json for signed service actions, pressure cell references, contact geometry and SBC utilisation.",
        "Contact ratios and bearing comparisons are preliminary. Settlement and biaxial redistribution remain open.",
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
    flood = geometry.get("flood_with_afflux_m")
    footing = geometry.get("pier_footing_rl_m")
    profile = arrangement_elevation(project, flood, footing)
    high = max(line[1] for line in profile)
    low = min(line[1] for line in profile)
    waterline_count = 2 if flood is not None else 1
    for lines, base, datum, drawing_scale, waterline in (
        (plan(project), TOP - 150, 0, scale, False),
        (profile, TOP - 245, high, min(scale, 72 / (high - low)), True),
    ):
        for index, (x1, y1, x2, y2) in enumerate(lines):
            is_waterline = waterline and index >= len(lines) - waterline_count
            is_afflux = is_waterline and flood is not None and index == len(lines) - 1
            is_footing = waterline and footing is not None and index == len(lines) - waterline_count - 1
            pdf.setStrokeColor(colors.HexColor("#705483") if is_footing else
                               colors.HexColor("#a33b26") if is_afflux else TEAL if is_waterline else INK)
            pdf.setDash([8, 3, 2, 3] if is_footing else [2, 3] if is_afflux else [5, 3] if is_waterline else [])
            pdf.line(left + x1 * drawing_scale, base + (y1 - datum) * drawing_scale,
                     left + x2 * drawing_scale, base + (y2 - datum) * drawing_scale)
    pdf.setDash([])
    pdf.drawString(MARGIN, TOP - 334,
                   f"Deck RL {project.deck:.3f} m | HFL {project.hfl:.3f} m | "
                   f"Structural slab thickness {project.thickness:g} m")
    if flood is not None:
        pdf.drawString(MARGIN, TOP - 350, f"Flood with afflux RL {flood:.3f} m (short dash); HFL (long dash).")
    notes = ["Support axes and slab envelope are schematic. The signed arrangement and structural details are unavailable.",
             "Metre-coordinate DXF and SVG files accompany the report. Source cells are listed in audit.json."]
    if footing is not None:
        notes.insert(0, f"Pier footing datum RL {footing:.3f} m (dash-dot) | SOM pier stability worksheet D109.")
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
    headings = {"PREAMBLE", "Type of Bridge", "Decking Arrangement", "Design Loads",
                "Safe Bearing Capacity", "Depth of Foundation/Founding Level", "Scour Depth",
                "Reinforcement Detail & other Detail of Deck slab", "Bearing detail",
                "Approach slab", "Pier Cap Detail"}
    for group, indices in enumerate(((30,), (31,), (32, 33))):
        if group:
            header(pdf, "1. Preamble | Historical source, reference pages 31–34", "SOM design preamble")
        y = TOP - (96 if group == 0 else 14)
        for index in indices:
            blocks = []
            paragraph = []
            for raw in source.pages[index].extract_text().splitlines():
                line = " ".join(raw.split())
                heading = line in headings
                starts_item = bool(re.match(r"^(?:[IVX]+\.|[1-9]\.|[a-z]\)|\[[A-Z]\]) ", line))
                if not line or heading or starts_item:
                    if paragraph:
                        blocks.append((" ".join(paragraph), False))
                        paragraph = []
                if heading:
                    blocks.append((line, True))
                elif line and line != str(index - 29):
                    paragraph.append(line)
            if paragraph:
                blocks.append((" ".join(paragraph), False))
            for text, heading in blocks:
                font = "Helvetica-Bold" if heading else "Helvetica"
                for line in simpleSplit(text, font, 11, CONTENT_WIDTH):
                    if y < BOTTOM + 3:
                        pdf.showPage()
                        header(pdf, "1. Preamble | Historical source, reference pages 31–34", "SOM design preamble")
                        y = TOP - 14
                    pdf.setFont(font, 11)
                    pdf.drawString(MARGIN, y, line)
                    y -= 15
                y -= 5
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


def print_som_live_load_evidence(pdf, evidence):
    header(pdf, "3. Stability Check for Pier in Different Load Cases", "SOM live-load reaction assembly")
    pdf.setFont("Helvetica", 10)
    if evidence.get("status") == "withheld":
        pdf.drawString(MARGIN, TOP - 18, "Verification withheld: " + evidence["reason"])
        pdf.showPage()
        return
    pdf.drawString(MARGIN, TOP - 18, evidence["basis"])
    pdf.drawString(MARGIN, TOP - 33, evidence["scope"])
    columns = (MARGIN, MARGIN + 140, MARGIN + 370, MARGIN + 500, MARGIN + 620)
    pdf.setFont("Helvetica-Bold", 9)
    for x, label in zip(columns, ("Worksheet", "Upstream LLOAD components", "Recomputed (t)",
                                  "Worksheet (t)", "Envelope status")):
        pdf.drawString(x, TOP - 61, label)
    pdf.setFont("Helvetica", 9)
    for index, cell in enumerate(evidence["cases"]):
        entries = (cell["source"], ", ".join(cell["components_t"]),
                   display_number(cell["recomputed_t"], decimals=4), display_number(cell["worksheet_t"], decimals=4),
                   "Reference only" if not cell["applicable"] else "Included")
        for x, field in zip(columns, entries):
            pdf.drawString(x, TOP - 82 - index * 18, field)
    pdf.drawString(MARGIN, TOP - 184,
                   f"Recomputed maximum: {evidence['recomputed_kn']:.3f} kN from {evidence['governing_source']}.")
    pdf.drawString(MARGIN, TOP - 200,
                   "Assembly agrees with worksheet" if evidence["matches"] else "Assembly discrepancy requires review")
    pdf.showPage()


def print_bedach_skew_evidence(pdf, evidence):
    header(pdf, "3. Stability Check for Pier in Different Load Cases", "BEDACH archived skew and live-load evidence")
    pdf.setFont("Helvetica", 10)
    lines = [
        f"{evidence['sheet']} | E5 right effective span: {evidence['right_effective_span_m']} m; "
        f"E6 centre spacing: {evidence['span_cc_m']} m; J5 skew: {evidence['skew_deg']} degrees.",
        f"J7 archived cosine: {display_number(evidence['archived_cosine'], decimals=9)}; "
        f"recomputed: {display_number(evidence['recomputed_cosine'], decimals=9)}; "
        f"archived minus recomputed: {display_number(evidence['cosine_delta'], decimals=9)}.",
        evidence["structural_skew"]["reason"],
    ]
    assembly = evidence["live_load_assembly"]
    if assembly.get("status") == "withheld":
        lines.append(assembly["reason"])
    else:
        status = "matches LL-ABSTRACT K2" if assembly["matches"] else "differs from the archived summary"
        lines.append(f"Archived reaction assembly: {assembly['recomputed_kn']:.3f} kN; {status}.")
    for row, line in enumerate(lines, 1):
        pdf.drawString(MARGIN, TOP - 18 * row, line)
    pdf.showPage()


def print_bedach_drawing_notes(pdf):
    from word_archive import BEDACH_NOTES

    pdf.bookmarkPage("section-11")
    pdf.addOutlineEntry("11. General Arrangement Drawing", "section-11")
    header(pdf, "11. General Arrangement Drawing", "BEDACH archived drawing applicability")
    pdf.setFont("Helvetica", 10)
    y = TOP - 22
    for note in BEDACH_NOTES:
        for line in simpleSplit(note, "Helvetica", 10, CONTENT_WIDTH):
            pdf.drawString(MARGIN, y, line)
            y -= 15
        y -= 9
    pdf.showPage()


def print_output_review(pdf, number, title, notes):
    header(pdf, f"{number}. {title}", "Drawing and calculation review")
    pdf.setFont("Helvetica", 10)
    y = TOP - 20
    for note in notes:
        for line in simpleSplit(note, "Helvetica", 10, CONTENT_WIDTH):
            if y < BOTTOM + 12:
                pdf.showPage()
                header(pdf, f"{number}. {title}", "Drawing and calculation review (continued)")
                pdf.setFont("Helvetica", 10)
                y = TOP - 20
            pdf.drawString(MARGIN, y, line)
            y -= 15
        y -= 8
    pdf.showPage()


def print_archive_design_evidence(pdf, findings, coverage=()):
    title = "Archive findings and project checks"
    pdf.bookmarkPage("archive-design-evidence")
    pdf.addOutlineEntry(title, "archive-design-evidence")
    header(pdf, "Design review annexure", title)
    y = TOP - 21
    if coverage:
        live = sum(row["fresh_input_linked_formulas"] > 0 for row in coverage)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(MARGIN, y, f"{live} of {len(coverage)} workbook sheets have freshly evaluated reference formulas.")
        pdf.drawString(MARGIN, y - 12, "See audit.json for sheet-level coverage, stored numeric cells and unresolved formulas.")
        y -= 32
    for row in findings:
        blocks = [
            (f"{row['topic']} | {row['sections']}", "Helvetica-Bold", 10),
            (f"Source: {row['reference']}", "Helvetica", 8),
            (row["finding"], "Helvetica", 9),
            ("Project check: " + row["current_project_action"], "Helvetica", 9),
        ]
        lines = [(line, font, size) for value, font, size in blocks
                 for line in simpleSplit(value, font, size, CONTENT_WIDTH)]
        if y - len(lines) * 12 < BOTTOM + 6:
            pdf.showPage()
            header(pdf, "Design review annexure", title)
            y = TOP - 21
        for line, font, size in lines:
            pdf.setFont(font, size)
            pdf.drawString(MARGIN, y, line)
            y -= 12
        y -= 7
    pdf.showPage()


def render(source, output, *, case="som", estimate=None, review=None, withheld_checks=(),
           composition=None):
    book = load_workbook(source, data_only=True, rich_text=True)
    withheld_checks = withheld_check_keys(withheld_checks)
    evidence = (review or {}).get("reconstruction_evidence", ())
    active_variant = bool((review or {}).get("archive_drawings_withheld"))
    archive = available_drawings() if case == "som" and not active_variant else ()
    report_buffer = BytesIO() if archive else None
    pdf = ReviewCanvas(report_buffer if archive else output, case)
    pdf.setTitle(f"{CASE_LABELS[case]} bridge | Workbook-derived legacy review")
    with ZipFile(source) as package:
        assets = load_assets(package)
    is_bedach = case.startswith("bedach-")
    if composition is None:
        from sheet_composition import compose_for_case
        composition = compose_for_case(case, include_estimate=bool(estimate) or is_bedach)
    # A sheet prints only when the applicable composition selects it. The
    # archived tabs remain the sole source; composition decides the subset.
    selected = {row["name"] for row in composition["selected"]}
    labels = (*SECTIONS, ("Technical report and estimate", ())) if is_bedach else SECTIONS
    sections = [
        (title, tuple(name for name in (BEDACH_SECTION_SHEETS.get(number, sheets) if is_bedach else sheets)
                      if name in book and name in selected))
        for number, (title, sheets) in enumerate(labels, 1)
    ]
    arrangement = (review or {}).get("drawing_geometry")
    archive_sections = {drawing.section for drawing in archive}
    print_index(pdf, sections, book, bool(arrangement), reconstructed=bool(evidence),
                archive_sections=archive_sections, composition=composition)
    print_reconstruction_evidence(pdf, evidence)
    if not is_bedach:
        (print_preamble if case == "som" else print_sirval_preamble)(pdf, book)
    if active_variant:
        header(pdf, "Drawing applicability", "Historical drawing plates withheld for this revision")
        pdf.setFont("Helvetica", 10)
        pdf.drawString(MARGIN, TOP - 19, "Use the active schematic in section 11. Detailed pier, abutment and slab drawings require project-specific evidence.")
        pdf.showPage()
    placements = []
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
                        bookmark, outline_level=int(child), withheld_checks=withheld_checks)
        if is_bedach and number == 3 and (review or {}).get("skew_load_benchmark"):
            print_bedach_skew_evidence(pdf, review["skew_load_benchmark"])
        if is_bedach and number == 10:
            print_sbc_exhibits(pdf, source)
        if case == "som" and number == 2:
            print_hydraulic_summary(pdf, book)
        if case == "som" and number == 3:
            load_evidence = (review or {}).get("structural_comparison", {}).get("upstream_live_load_envelope")
            if load_evidence:
                print_som_live_load_evidence(pdf, load_evidence)
        if case == "som" and number == 5 and review and "bearing_review" in review:
            print_som_bearing_review(pdf, review["bearing_review"])
            if "shear_width_review" in review:
                print_shear_width_review(pdf, review["shear_width_review"])
        if arrangement and number == 11:
            print_arrangement(pdf, arrangement)
        notes = (review or {}).get("output_review", {}).get(number)
        if notes:
            print_output_review(pdf, number, title, notes)
        elif is_bedach and number == 11:
            print_bedach_drawing_notes(pdf)
        archive_bookmark = not sheets and not (arrangement and number == 11)
        for drawing in archive:
            if drawing.section != number:
                continue
            bookmark = f"section-{number}" if archive_bookmark else drawing.filename
            archive_bookmark = False
            pdf.bookmarkPage(bookmark)
            pdf.addOutlineEntry(drawing.title, bookmark)
            header(pdf, f"{number}. {title} | Archive reference", drawing.title)
            pdf.setFont("Helvetica", 9)
            pdf.drawString(MARGIN, TOP - 13, f"Embedded original file | {drawing.filename}")
            for i, note in enumerate(drawing.notes, 1):
                pdf.drawString(MARGIN, TOP - 13 - 14 * i, note)
            reserved = 53
            if number == 11:
                pier = book["STABILITY CHECK FOR PIER"]
                hfl = display_number(pier["E8"].value, decimals=3)
                deck = display_number(pier["E21"].value, decimals=3)
                pdf.drawString(MARGIN, TOP - 55, f"Active worksheet levels | HFL {hfl} m | Deck RL {deck} m")
                reserved += 16
            placements.append((pdf.getPageNumber() - 1, drawing,
                               (MARGIN, BOTTOM, PAGE_W - 2 * MARGIN, TOP - BOTTOM - reserved)))
            pdf.showPage()
    if case == "som" and not active_variant:
        print_reference_plates(pdf)
    if estimate:
        estimate_book = load_workbook(estimate, data_only=True, rich_text=True)
        with ZipFile(estimate) as package:
            estimate_assets = load_assets(package)
        for index, sheet in enumerate(estimate_book):
            print_sheet(pdf, estimate_book, sheet, estimate_assets[sheet.title],
                        "Annexure | Archived estimate and rates",
                        "estimate" if index == 0 else None)
    coverage = (review or {}).get("sheet_calculation_coverage", ())
    print_archive_design_evidence(pdf, workbook_design_evidence(case, composition), coverage)
    page_count = pdf.getPageNumber() - 1
    pdf.save()
    if archive:
        report_buffer.seek(0)
        merge_archive_drawings(report_buffer, output, placements)
    return page_count
