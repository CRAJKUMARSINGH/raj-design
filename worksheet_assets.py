"""Draw the worksheet's line, rectangle and survey chart assets as vectors."""

from openpyxl.utils.cell import range_boundaries
from reportlab.lib import colors
from lxml import etree as ET

from workbook import relationships, sheet_parts

EMU_PER_POINT = 12700


def load_assets(package):
    assets = {}
    for sheet, part in sheet_parts(package):
        anchors = []
        for drawing in relationships(package, part).values():
            if not drawing.startswith("xl/drawings/"):
                continue
            targets = relationships(package, drawing)
            for anchor in ET.fromstring(package.read(drawing)):
                if anchor.find("{*}from") is None or anchor.find("{*}to") is None:
                    continue
                shape = anchor.find("{*}sp")
                chart = anchor.find(".//{*}chart")
                if chart is not None:
                    rid = next(iter(chart.attrib.values()))
                    chart = ET.fromstring(package.read(targets[rid]))
                if shape is not None or chart is not None:
                    anchors.append((marker(anchor, "from"), marker(anchor, "to"), shape, chart))
        assets[sheet] = anchors
    return assets


def archived_sheet_images(package, sheet_name):
    """Read embedded raster objects in worksheet anchor order."""
    part = dict(sheet_parts(package))[sheet_name]
    embed = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
    for drawing in relationships(package, part).values():
        if not drawing.startswith("xl/drawings/"):
            continue
        targets = relationships(package, drawing)
        root = ET.fromstring(package.read(drawing))
        for image in root.findall(".//{*}pic/{*}blipFill/{*}blip"):
            target = targets.get(image.get(embed), "")
            if target.startswith("xl/media/") and target.lower().endswith((".png", ".jpeg", ".jpg")):
                yield target, package.read(target)


def marker(anchor, name):
    node = anchor.find(f"{{*}}{name}")
    return tuple(int(node.findtext(f"{{*}}{key}", "0"))
                 for key in ("col", "row", "colOff", "rowOff"))


def paint_shape(pdf, shape, x, y, width, height, scale):
    props = shape.find("{*}spPr")
    geom = props.find("{*}prstGeom").get("prst")
    transform = props.find("{*}xfrm")
    line = props.find("{*}ln")
    pdf.saveState()
    pdf.setLineWidth(max(.25, float(line.get("w", 12700) if line is not None else 12700)
                         / EMU_PER_POINT * scale))
    pdf.setStrokeColor(shape_color(line, colors.HexColor("#254a60")))
    pdf.setFillColor(shape_color(props, colors.white))
    stroke = line is None or line.find("{*}noFill") is None
    fill = props.find("{*}solidFill") is not None
    if geom == "line" and stroke:
        flip_h = transform is not None and transform.get("flipH") == "1"
        flip_v = transform is not None and transform.get("flipV") == "1"
        x1, x2 = (x + width, x) if flip_h else (x, x + width)
        y1, y2 = (y, y + height) if flip_v else (y + height, y)
        pdf.line(x1, y1, x2, y2)
    if geom == "rect" and (fill or stroke):
        pdf.rect(x, y, width, height, fill=int(fill), stroke=int(stroke))
    paragraphs = shape.findall("{*}txBody/{*}p")
    if paragraphs:
        pdf.setFillColor(colors.HexColor("#1b3445"))
        size = min(9, max(4.5, 10 * scale))
        pdf.setFont("Helvetica", size)
        for i, paragraph in enumerate(paragraphs):
            label = "".join(node.text or "" for node in paragraph.findall(".//{*}t"))
            if label:
                fits = pdf.stringWidth(label, "Helvetica", size)
                if fits > width and width > 2:
                    size = size * width / fits
                    pdf.setFont("Helvetica", size)
                pdf.drawString(x + 1, y + height - size * (i + 1), label)
    pdf.restoreState()


def shape_color(element, default):
    if element is None:
        return default
    rgb = element.find("{*}solidFill/{*}srgbClr")
    return colors.HexColor("#" + rgb.get("val")) if rgb is not None else default


def chart_points(book, series, axis):
    axis_element = series.find(f"{{*}}{axis}")
    if axis_element is None:
        return []
    ref = axis_element.findtext(".//{*}f")
    if not ref:
        return []
    name, bounds = ref.rsplit("!", 1)
    sheet = book[name.strip("'").replace("''", "'")]
    min_col, min_row, max_col, max_row = range_boundaries(bounds)
    return [cell.value for row in sheet.iter_rows(min_row, max_row, min_col, max_col)
            for cell in row]


def paint_chart(pdf, book, title, chart, x, y, width, height):
    series = []
    for node in chart.findall(".//{*}ser"):
        pairs = zip(chart_points(book, node, "xVal"), chart_points(book, node, "yVal"))
        points = [(a, b) for a, b in pairs if type(a) in (int, float) and type(b) in (int, float)]
        if points:
            series.append(points)
    if not series or min(width, height) < 70:
        return
    xs, ys = zip(*(point for points in series for point in points))
    low_x, high_x, low_y, high_y = min(xs), max(xs), min(ys), max(ys)
    if low_x == high_x or low_y == high_y:
        return
    left, bottom, right, top = x + 43, y + 26, x + width - 12, y + height - 25
    pdf.setFillColor(colors.white)
    pdf.setStrokeColor(colors.HexColor("#cad9e1"))
    pdf.rect(x, y, width, height, fill=1)
    pdf.setFillColor(colors.HexColor("#203f52"))
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(x + 10, y + height - 14, title)
    pdf.setFont("Helvetica", 7)
    for index in range(6):
        fraction = index / 5
        yy = bottom + (top - bottom) * fraction
        xx = left + (right - left) * fraction
        pdf.setStrokeColor(colors.HexColor("#dce5ec"))
        pdf.line(left, yy, right, yy)
        pdf.line(xx, bottom, xx, top)
        pdf.drawRightString(left - 3, yy - 2, f"{low_y + (high_y - low_y) * fraction:.2f}")
        pdf.drawCentredString(xx, bottom - 10, f"{low_x + (high_x - low_x) * fraction:.0f}")
    pdf.drawCentredString((left + right) / 2, y + 4, "Chainage (m)")
    for index, points in enumerate(series):
        pdf.setStrokeColor(colors.HexColor(["#21788b", "#bb6834"][index % 2]))
        pdf.setLineWidth(1.2)
        path = pdf.beginPath()
        for i, (a, b) in enumerate(points):
            xx = left + (a - low_x) * (right - left) / (high_x - low_x)
            yy = bottom + (b - low_y) * (top - bottom) / (high_y - low_y)
            (path.moveTo if i == 0 else path.lineTo)(xx, yy)
        pdf.drawPath(path)
