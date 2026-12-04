"""Metre-coordinate schematic drawings for the preliminary geometry model."""

from html import escape
from math import isfinite, radians, tan
from pathlib import Path

import ezdxf
from ezdxf import units

from project import GeometryProject


def plan(project):
    length = project.n * project.span
    shift = project.width * tan(radians(project.skew))
    lines = [(0, 0, length, 0), (shift, project.width, length + shift, project.width)]
    for i in range(int(project.n) + 1):
        station = i * project.span
        lines.append((station, 0, station + shift, project.width))
    return lines


def elevation(project):
    length = project.n * project.span
    soffit = project.deck - project.thickness
    lines = [(0, project.deck, length, project.deck), (0, soffit, length, soffit)]
    for i in range(int(project.n) + 1):
        station = i * project.span
        lines.append((station, soffit, station, project.deck))
    lines.append((0, project.hfl, length, project.hfl))
    return lines


def write_dxf(path, lines, annotation, waterline=False, *, afflux=False, footing_datum=False):
    document = ezdxf.new("R2013")
    document.units = units.M
    document.layers.new("BRIDGE_AXIS", dxfattribs={"color": 4})
    document.linetypes.new("DASHED", dxfattribs={"description": "HFL", "pattern": [1.0, .65, -.35]})
    document.layers.new("HFL", dxfattribs={"color": 5, "linetype": "DASHED"})
    if afflux:
        document.layers.new("FLOOD_WITH_AFFLUX", dxfattribs={"color": 1, "linetype": "DASHED"})
    if footing_datum:
        document.layers.new("PIER_FOOTING_DATUM", dxfattribs={"color": 6, "linetype": "DASHED"})
    document.layers.new("ANNOTATION", dxfattribs={"color": 7})
    model = document.modelspace()
    for i, (x, y, u, v) in enumerate(lines):
        layer = "HFL" if waterline and i == len(lines) - 1 - int(afflux) else "BRIDGE_AXIS"
        if afflux and i == len(lines) - 1:
            layer = "FLOOD_WITH_AFFLUX"
        if footing_datum and i == len(lines) - 2 - int(afflux):
            layer = "PIER_FOOTING_DATUM"
        model.add_line((x, y), (u, v), dxfattribs={"layer": layer})
    model.add_text(annotation, dxfattribs={"layer": "ANNOTATION", "height": .3,
                                           "insert": (0, max(max(y, v) for _, y, _, v in lines) + .8)})
    document.saveas(path)


def write_svg(path, lines, annotation, waterline=False, *, afflux=False, footing_datum=False):
    left = min(min(x, u) for x, _, u, _ in lines)
    right = max(max(x, u) for x, _, u, _ in lines)
    top = max(max(y, v) for _, y, _, v in lines)
    bottom = min(min(y, v) for _, y, _, v in lines)
    scale = min(700 / (right - left), 230 / (top - bottom))
    labels = [annotation]
    if footing_datum:
        labels = (annotation.replace(", flood with afflux RL ", "\nflood with afflux RL ")
                  .replace(", pier footing RL ", "\npier footing RL ").splitlines())
    top_padding = 56 + 19 * (len(labels) - 1)
    svg_height = max(130, (top - bottom) * scale + top_padding + 40)
    markup = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {svg_height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        *(f'<text x="25" y="{24 + 19 * index}" font-family="sans-serif" font-size="15" fill="#173449">'
          f'{escape(label)}</text>' for index, label in enumerate(labels)),
    ]
    for i, (x, y, u, v) in enumerate(lines):
        style = ('stroke="#357db2" stroke-dasharray="7 4"'
                 if waterline and i == len(lines) - 1 - int(afflux) else 'stroke="#166779"')
        if afflux and i == len(lines) - 1:
            style = 'stroke="#a33b26" stroke-dasharray="3 3"'
        if footing_datum and i == len(lines) - 2 - int(afflux):
            style = 'stroke="#705483" stroke-dasharray="8 3 2 3"'
        markup.append(
            f'<line x1="{50 + (x-left)*scale}" y1="{top_padding + (top-y)*scale}" '
            f'x2="{50 + (u-left)*scale}" y2="{top_padding + (top-v)*scale}" {style} stroke-width="1.5"/>'
        )
    markup.append("</svg>")
    path.write_text("".join(markup), encoding="utf-8")


def arrangement_elevation(project, flood_with_afflux_m=None, pier_footing_rl_m=None):
    lines = elevation(project)
    if pier_footing_rl_m is not None:
        # Draw only the referenced level between the outer pier axes.
        lines.insert(-1, (project.span, pier_footing_rl_m,
                          (project.n - 1) * project.span, pier_footing_rl_m))
    if flood_with_afflux_m is not None:
        lines.append((0, flood_with_afflux_m, project.n * project.span, flood_with_afflux_m))
    return lines


def export(inputs, out, *, basis="", flood_with_afflux_m=None, pier_footing_rl_m=None):
    project = GeometryProject(**inputs)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    descriptions = [
        ("plan", plan(project), f"{project.span:g} m c/c, {project.width:g} m wide, skew {project.skew:g}°"),
        ("elevation", arrangement_elevation(project, flood_with_afflux_m, pier_footing_rl_m),
         f"Deck RL {project.deck:g} m, HFL {project.hfl:g} m, span c/c {project.span:g} m"),
    ]
    for name, lines, dimensions in descriptions:
        heading = f"{basis} {name}" if basis else name.capitalize()
        has_afflux = name == "elevation" and flood_with_afflux_m is not None
        if has_afflux:
            dimensions += f", flood with afflux RL {flood_with_afflux_m:.3f} m"
        has_datum = name == "elevation" and pier_footing_rl_m is not None
        if has_datum:
            dimensions += f", pier footing RL {pier_footing_rl_m:.3f} m"
        title = f"{heading} | {dimensions} | NOT FOR CONSTRUCTION"
        write_svg(out / f"{name}.svg", lines, title, name == "elevation", afflux=has_afflux, footing_datum=has_datum)
        write_dxf(out / f"{name}.dxf", lines, title, name == "elevation", afflux=has_afflux, footing_datum=has_datum)
    return project.results()


def trial_outline(out, stem, project_name, width, height, description):
    """Export a supplied rectangular trial outline in metre coordinates."""
    if width <= 0 or height <= 0:
        raise ValueError("A schematic outline requires two positive dimensions.")
    lines = [(0, 0, width, 0), (width, 0, width, height),
             (width, height, 0, height), (0, height, 0, 0)]
    title = f"{project_name} | {description} | {width:g} x {height:g} m | NOT FOR CONSTRUCTION"
    files = [f"{stem}.dxf", f"{stem}.svg"]
    write_dxf(out / files[0], lines, title)
    write_svg(out / files[1], lines, title)
    return files


def export_legacy_geometry(book, case, out):
    """Draw SOM or SIRVAL at the stability workbook geometry, with source locations."""
    sheet = book["STABILITY CHECK FOR PIER"]
    refs = {"span": "E6", "width": "E7", "hfl": "E8", "deck": "E21", "thickness": "H27"}
    values = {key: sheet[cell].value for key, cell in refs.items()}
    sources = {key: f"{sheet.title}!{cell}" for key, cell in refs.items()}
    if case == "som":
        values["n"] = book["afflux calculation"]["C18"].value
        sources["n"] = "afflux calculation!C18"
    else:
        values["n"] = 8
        sources["n"] = "SIRVAL design notes, Decking Arrangement"
    values["pier"] = values["span"] - sheet["E5"].value
    sources["pier"] = f"{sheet.title}!E6 minus E5"
    values["skew"] = 0
    sources["skew"] = f"{case.upper()} preamble, Decking Arrangement (right-angle crossing)"
    flood = book["afflux calculation"]["F79"].value if case == "som" else None
    flood = flood if type(flood) in (int, float) and isfinite(flood) else None
    if flood is not None:
        sources["flood_with_afflux_m"] = "afflux calculation!F79"
    footing = sheet["D109"].value if case == "som" and values["n"] > 2 else None
    footing = footing if type(footing) in (int, float) and isfinite(footing) else None
    if footing is not None:
        sources["pier_footing_rl_m"] = f"{sheet.title}!D109"
    return {
        "pier_footing_rl_m": footing,
        "flood_with_afflux_m": flood,
        "inputs": values,
        "sources": sources,
        "scope": "Schematic deck and support axes. Elevation shows structural slab thickness.",
        "results": export(values, out, basis=f"{case.upper()} workbook", flood_with_afflux_m=flood,
                          pier_footing_rl_m=footing),
    }



# ---------------------------------------------------------------------------
# Item 33 — Pier section, abutment section, pier cap DXF/SVG
# ---------------------------------------------------------------------------

def _title_block_svg(title: str, scale_note: str, width_px: float, y_start: float) -> list[str]:
    parts = [
        f'<text x="25" y="{y_start}" font-family="sans-serif" font-size="13" fill="#173449">'
        f'{escape(title)}</text>',
        f'<text x="25" y="{y_start+18}" font-family="sans-serif" font-size="10" fill="#444">'
        f'{escape(scale_note)}</text>',
        f'<text x="25" y="{y_start+32}" font-family="sans-serif" font-size="9" fill="#b00">'
        "NOT FOR CONSTRUCTION | PRELIMINARY ESTIMATE</text>",
    ]
    return parts


def pier_section(project, out: Path) -> dict:
    """
    DXF and SVG of a typical pier cross-section with key dimensions.

    Draws pier plan (rectangle) and elevation, footing plan, with annotation layer.
    Uses BridgeProject values; falls back to SOM defaults if fields are absent.
    Not certified for construction use.
    """
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    pw = project.pier_width_m          # pier width (along bridge axis)
    pb = project.deck_width_m          # pier breadth ≈ transverse (approximate)
    if project.deck_level_m is not None and project.founding_level_m is not None:
        ph = abs(project.deck_level_m - project.founding_level_m)
    else:
        ph = 9.81  # Assumed from SOM context
    # Footing: 1.2 × pier dimensions  # Assumed — requires engineering confirmation
    fw = pw * 1.2 + 0.6
    fb = pb * 0.14 * 1.5  # footing breadth
    ft = 0.6  # footing thickness  # Assumed

    # --- DXF ---
    doc = ezdxf.new("R2013")
    doc.units = units.M
    doc.layers.new("SECTION", dxfattribs={"color": 4})
    doc.layers.new("FOOTING", dxfattribs={"color": 2})
    doc.layers.new("ANNOTATION", dxfattribs={"color": 7})
    msp = doc.modelspace()

    # Pier elevation (rectangle): origin at foundation level
    msp.add_lwpolyline(
        [(0, 0), (pw, 0), (pw, ph), (0, ph), (0, 0)],
        dxfattribs={"layer": "SECTION", "closed": True},
    )
    # Footing (plan under foundation level)
    footing_x = -(fw - pw) / 2
    msp.add_lwpolyline(
        [(footing_x, -ft), (footing_x + fw, -ft),
         (footing_x + fw, 0), (footing_x, 0), (footing_x, -ft)],
        dxfattribs={"layer": "FOOTING", "closed": True},
    )
    # Annotations
    msp.add_text(f"Pier W={pw:.2f}m H={ph:.2f}m (prelim.)",
                 dxfattribs={"layer": "ANNOTATION", "height": ph / 25,
                             "insert": (pw + 0.3, ph / 2)})
    msp.add_text(f"Footing {fw:.2f}m × {ft:.2f}m (prelim.)",
                 dxfattribs={"layer": "ANNOTATION", "height": ph / 30,
                             "insert": (footing_x, -ft - 0.3)})
    title_txt = (
        f"{getattr(project, 'site_name', 'Bridge')} | Pier section | "
        f"W={pw:.2f}m B≈{pb*0.14:.2f}m H={ph:.2f}m | NOT FOR CONSTRUCTION"
    )
    msp.add_text(title_txt,
                 dxfattribs={"layer": "ANNOTATION", "height": ph / 20,
                             "insert": (0, ph + 1.0)})
    dxf_path = out / "pier-section.dxf"
    doc.saveas(dxf_path)

    # --- SVG ---
    margin = 60
    scale = min(400 / (fw + 2), 400 / (ph + ft + 3))
    svg_w = int((fw + 4) * scale + 2 * margin)
    svg_h = int((ph + ft + 4) * scale + 110)

    def sx(x):
        return margin + (x - footing_x) * scale

    def sy(y):
        return svg_h - margin - 50 - (y + ft) * scale

    lines_svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {svg_w} {svg_h}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
    ]
    lines_svg.extend(_title_block_svg(title_txt, "Scale approximate. Dimensions in metres.",
                                      svg_w, 20))
    # Pier rect
    lines_svg.append(
        f'<rect x="{sx(0):.1f}" y="{sy(ph):.1f}" '
        f'width="{pw*scale:.1f}" height="{ph*scale:.1f}" '
        'fill="none" stroke="#166779" stroke-width="2"/>'
    )
    # Footing rect
    lines_svg.append(
        f'<rect x="{sx(footing_x):.1f}" y="{sy(0):.1f}" '
        f'width="{fw*scale:.1f}" height="{ft*scale:.1f}" '
        'fill="#e8f4fa" stroke="#b05000" stroke-width="1.5"/>'
    )
    # Dimension annotations
    lines_svg.append(
        f'<text x="{sx(pw/2):.1f}" y="{sy(ph/2):.1f}" '
        f'font-family="sans-serif" font-size="11" text-anchor="middle" fill="#173449">'
        f'H={ph:.2f}m</text>'
    )
    lines_svg.append("</svg>")
    svg_path = out / "pier-section.svg"
    svg_path.write_text("".join(lines_svg), encoding="utf-8")
    return {
        "pier_width_m": pw,
        "pier_height_m": ph,
        "footing_width_m": fw,
        "footing_thickness_m": ft,
        "dxf": str(dxf_path),
        "svg": str(svg_path),
        "basis": "Preliminary dimensions from BridgeProject. Not certified for construction use.",
    }


def abutment_section(project, out: Path) -> dict:
    """
    DXF and SVG of a typical abutment section with key dimensions.

    Not certified for construction use.
    """
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    bw = project.deck_width_m
    if project.deck_level_m is not None and project.founding_level_m is not None:
        ah = abs(project.deck_level_m - project.founding_level_m) * 0.7
    else:
        ah = 6.87  # Assumed from SOM context
    at = max(0.5, project.pier_width_m * 0.6)  # Assumed
    fw = at + 1.5   # footing width  # Assumed
    ft = 0.6        # footing thickness  # Assumed

    doc = ezdxf.new("R2013")
    doc.units = units.M
    doc.layers.new("SECTION", dxfattribs={"color": 4})
    doc.layers.new("FOOTING", dxfattribs={"color": 2})
    doc.layers.new("ANNOTATION", dxfattribs={"color": 7})
    msp = doc.modelspace()
    # Abutment body
    msp.add_lwpolyline(
        [(0, 0), (at, 0), (at, ah), (0, ah), (0, 0)],
        dxfattribs={"layer": "SECTION", "closed": True},
    )
    # Footing
    msp.add_lwpolyline(
        [(-0.3, -ft), (-0.3 + fw, -ft), (-0.3 + fw, 0), (-0.3, 0), (-0.3, -ft)],
        dxfattribs={"layer": "FOOTING", "closed": True},
    )
    title_txt = (
        f"{getattr(project, 'site_name', 'Bridge')} | Abutment section | "
        f"H={ah:.2f}m T={at:.2f}m | NOT FOR CONSTRUCTION"
    )
    msp.add_text(title_txt,
                 dxfattribs={"layer": "ANNOTATION", "height": ah / 20,
                             "insert": (0, ah + 0.8)})
    dxf_path = out / "abutment-section.dxf"
    doc.saveas(dxf_path)

    # SVG
    margin = 60
    scale = min(380 / (fw + 2), 380 / (ah + ft + 3))
    svg_w = int((fw + 3) * scale + 2 * margin)
    svg_h = int((ah + ft + 3) * scale + 110)

    def sx(x):
        return margin + (x + 0.3) * scale

    def sy(y):
        return svg_h - margin - 50 - (y + ft) * scale

    lines_svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {svg_w} {svg_h}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
    ]
    lines_svg.extend(_title_block_svg(title_txt, "Scale approximate. Dimensions in metres.", svg_w, 20))
    lines_svg.append(
        f'<rect x="{sx(0):.1f}" y="{sy(ah):.1f}" '
        f'width="{at*scale:.1f}" height="{ah*scale:.1f}" '
        'fill="none" stroke="#166779" stroke-width="2"/>'
    )
    lines_svg.append(
        f'<rect x="{sx(-0.3):.1f}" y="{sy(0):.1f}" '
        f'width="{fw*scale:.1f}" height="{ft*scale:.1f}" '
        'fill="#e8f4fa" stroke="#b05000" stroke-width="1.5"/>'
    )
    lines_svg.append("</svg>")
    svg_path = out / "abutment-section.svg"
    svg_path.write_text("".join(lines_svg), encoding="utf-8")
    return {
        "abutment_height_m": ah,
        "abutment_thickness_m": at,
        "footing_width_m": fw,
        "dxf": str(dxf_path),
        "svg": str(svg_path),
        "basis": "Preliminary dimensions from BridgeProject. Not certified for construction use.",
    }


def pier_cap_detail(project, out: Path) -> dict:
    """
    DXF and SVG of pier cap plan and elevation.

    Not certified for construction use.
    """
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    pw = project.pier_width_m
    cap_w = pw + 0.6    # Assumed
    cap_d = project.deck_width_m
    cap_h = 0.6         # Assumed

    doc = ezdxf.new("R2013")
    doc.units = units.M
    doc.layers.new("CAP_PLAN", dxfattribs={"color": 4})
    doc.layers.new("CAP_ELEV", dxfattribs={"color": 2})
    doc.layers.new("ANNOTATION", dxfattribs={"color": 7})
    msp = doc.modelspace()
    # Plan
    msp.add_lwpolyline(
        [(0, 0), (cap_w, 0), (cap_w, cap_d), (0, cap_d), (0, 0)],
        dxfattribs={"layer": "CAP_PLAN", "closed": True},
    )
    # Elevation below plan (offset -cap_d - 1m)
    ey = -cap_d - 1.5
    msp.add_lwpolyline(
        [(0, ey), (cap_w, ey), (cap_w, ey + cap_h), (0, ey + cap_h), (0, ey)],
        dxfattribs={"layer": "CAP_ELEV", "closed": True},
    )
    title_txt = (
        f"{getattr(project, 'site_name', 'Bridge')} | Pier cap | "
        f"{cap_w:.2f}m × {cap_d:.2f}m × {cap_h:.2f}m | NOT FOR CONSTRUCTION"
    )
    msp.add_text(title_txt,
                 dxfattribs={"layer": "ANNOTATION", "height": cap_d / 20,
                             "insert": (0, cap_d + 0.5)})
    dxf_path = out / "pier-cap-detail.dxf"
    doc.saveas(dxf_path)

    # SVG
    margin = 50
    scale = min(500 / (cap_w + 2), 300 / (cap_d * 2 + 4))
    svg_w = int((cap_w + 3) * scale + 2 * margin)
    svg_h = int((cap_d * 2 + 5) * scale + 110)

    def sx(x):
        return margin + x * scale

    def sy(y):
        return svg_h - margin - 50 - (y - ey) * scale

    lines_svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {svg_w} {svg_h}">',
        '<rect width="100%" height="100%" fill="#fff"/>',
    ]
    lines_svg.extend(_title_block_svg(title_txt, "Scale approximate.", svg_w, 20))
    lines_svg.append(
        f'<rect x="{sx(0):.1f}" y="{sy(cap_d):.1f}" '
        f'width="{cap_w*scale:.1f}" height="{cap_d*scale:.1f}" '
        'fill="none" stroke="#166779" stroke-width="2"/>'
    )
    lines_svg.append(
        f'<rect x="{sx(0):.1f}" y="{sy(ey+cap_h):.1f}" '
        f'width="{cap_w*scale:.1f}" height="{cap_h*scale:.1f}" '
        'fill="#e8f4fa" stroke="#b05000" stroke-width="1.5"/>'
    )
    lines_svg.append("</svg>")
    svg_path = out / "pier-cap-detail.svg"
    svg_path.write_text("".join(lines_svg), encoding="utf-8")
    return {
        "cap_width_m": cap_w,
        "cap_depth_m": cap_d,
        "cap_height_m": cap_h,
        "dxf": str(dxf_path),
        "svg": str(svg_path),
        "basis": "Preliminary dimensions from BridgeProject. Not certified for construction use.",
    }
