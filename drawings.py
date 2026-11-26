"""Metre-coordinate schematic drawings for the preliminary geometry model."""

from html import escape
from math import radians, tan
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


def write_dxf(path, lines, annotation, waterline=False):
    document = ezdxf.new("R2013")
    document.units = units.M
    document.layers.new("BRIDGE_AXIS", dxfattribs={"color": 4})
    document.linetypes.new("DASHED", dxfattribs={"description": "HFL", "pattern": [1.0, .65, -.35]})
    document.layers.new("HFL", dxfattribs={"color": 5, "linetype": "DASHED"})
    document.layers.new("ANNOTATION", dxfattribs={"color": 7})
    model = document.modelspace()
    for i, (x, y, u, v) in enumerate(lines):
        layer = "HFL" if waterline and i == len(lines) - 1 else "BRIDGE_AXIS"
        model.add_line((x, y), (u, v), dxfattribs={"layer": layer})
    model.add_text(annotation, dxfattribs={"layer": "ANNOTATION", "height": .3,
                                           "insert": (0, max(max(y, v) for _, y, _, v in lines) + .8)})
    document.saveas(path)


def write_svg(path, lines, annotation, waterline=False):
    left = min(min(x, u) for x, _, u, _ in lines)
    right = max(max(x, u) for x, _, u, _ in lines)
    top = max(max(y, v) for _, y, _, v in lines)
    bottom = min(min(y, v) for _, y, _, v in lines)
    scale = min(700 / (right - left), 230 / (top - bottom))
    svg_height = max(130, (top - bottom) * scale + 96)
    markup = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {svg_height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="25" y="24" font-family="sans-serif" font-size="15" fill="#173449">'
        f'{escape(annotation)}</text>',
    ]
    for i, (x, y, u, v) in enumerate(lines):
        style = ('stroke="#357db2" stroke-dasharray="7 4"'
                 if waterline and i == len(lines) - 1 else 'stroke="#166779"')
        markup.append(
            f'<line x1="{50 + (x-left)*scale}" y1="{56 + (top-y)*scale}" '
            f'x2="{50 + (u-left)*scale}" y2="{56 + (top-v)*scale}" {style} stroke-width="1.5"/>'
        )
    markup.append("</svg>")
    path.write_text("".join(markup), encoding="utf-8")


def export(inputs, out):
    project = GeometryProject(**inputs)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    descriptions = [
        ("plan", plan(project), f"{project.span:g} m c/c, {project.width:g} m wide, skew {project.skew:g}°"),
        ("elevation", elevation(project),
         f"Deck RL {project.deck:g} m, HFL {project.hfl:g} m, span c/c {project.span:g} m"),
    ]
    for name, lines, dimensions in descriptions:
        title = f"{name.capitalize()} | {dimensions} | NOT FOR CONSTRUCTION"
        write_svg(out / f"{name}.svg", lines, title, name == "elevation")
        write_dxf(out / f"{name}.dxf", lines, title, name == "elevation")
    return project.results()
