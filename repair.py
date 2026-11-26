"""Compatibility edits applied only to generated workbook copies."""

import re
from zipfile import ZipFile

from lxml import etree as ET

from workbook import sheet_parts, write_workbook


def plan_repairs(source, som=False):
    changes = []
    workbook_names = "xl/workbook.xml"
    with ZipFile(source) as package:
        book = ET.fromstring(package.read(workbook_names))
        scoped = {}
        for name in book.findall("{*}definedNames/{*}definedName"):
            if name.get("localSheetId") is not None and re.fullmatch(
                r"(?:'[^']+'|\w+)!\$?[A-Z]+\$?\d+", name.text or ""
            ):
                scoped.setdefault(int(name.get("localSheetId")), {})[name.get("name")] = name.text
        for index, (sheet, part) in enumerate(sheet_parts(package)):
            root = ET.fromstring(package.read(part))
            for cell in root.findall("{*}sheetData/{*}row/{*}c"):
                formula = cell.find("{*}f")
                if formula is None or not formula.text:
                    continue
                address = cell.get("r")
                old = formula.text
                parts = re.split(r'("(?:[^"]|"")*"|\'(?:[^\']|\'\')*\')', old)
                for position in range(0, len(parts), 2):
                    for name, reference in scoped.get(index, {}).items():
                        parts[position] = re.sub(
                            r"(?<![\w.])" + re.escape(name) + r"(?![\w.!])",
                            lambda match: reference, parts[position], flags=re.I,
                        )
                updated = "".join(parts)
                if som and sheet == "Pier Cap":
                    # Historical substitutions from repairs.json, pending engineering review.
                    updated = updated.replace("'[6]STABILITY CHECK FOR PIER'!",
                                              "'STABILITY CHECK FOR PIER'!")
                    updated = updated.replace("'[6]STABILITY CHECK ABUTMENT'!",
                                              "'STABILITY CHECK ABUTMENT'!")
                if address in {"A1", "A2"}:
                    # Scalar heading formulas over a single-row, merged source range.
                    updated = re.sub(r"^(.+!\$?A\$?\d+):\$?[A-Z]+\$?(\d+)$",
                                     heading_intersection, updated)
                if updated != old:
                    changes.append((part, address, old, updated))
    return changes


def heading_intersection(match):
    first = match[1]
    return first if re.search(r"\d+$", first)[0] == match[2] else match[0]


def prepare(source, dest):
    changes = plan_repairs(source)
    write_workbook(source, dest, {}, repairs=changes)
    return changes
