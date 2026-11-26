"""Compatibility edits applied only to generated workbook copies."""

import re
from math import isclose
from zipfile import ZipFile

from lxml import etree as ET

from workbook import load_source_workbook, sheet_parts, write_workbook


def plan_repairs(source, som=False, *, restore_deck_heading=False):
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
                if (restore_deck_heading and sheet == "Deck Anchorage"
                        and address == "A2" and old == "#REF!"):
                    # Both source books repeat the work title in the pier heading.
                    updated = "'STABILITY CHECK FOR PIER'!A2"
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


def bedach_load_summary_repairs(source, high_level, sirval):
    """Recover local links only when both references and BEDACH precedents agree."""
    archive = load_source_workbook(source, data_only=True)
    trial = load_source_workbook(source)
    references = [load_source_workbook(path)["loadsumm "] for path in (high_level, sirval)]
    with ZipFile(source) as package:
        part = dict(sheet_parts(package))["loadsumm "]
    repairs = []
    for row in trial["loadsumm "].iter_rows():
        for cell in row:
            if cell.value != "=#N/A":
                continue
            formula, confirmation = (sheet[cell.coordinate].value for sheet in references)
            if formula != confirmation or not isinstance(formula, str):
                continue
            if not re.fullmatch(r"=LLOAD![A-Z]+\d+(?:\+LLOAD![A-Z]+\d+)*", formula):
                continue
            addresses = re.findall(r"LLOAD!([A-Z]+\d+)", formula)
            inputs = [trial["LLOAD"][address].value for address in addresses]
            expected = archive["loadsumm "][cell.coordinate].value
            if all(type(value) in (int, float) for value in (*inputs, expected)):
                if isclose(sum(inputs), expected, rel_tol=1e-9, abs_tol=1e-9):
                    repairs.append((part, cell.coordinate, "#N/A", formula[1:]))
    return repairs


def bedach_title_array(source):
    """Evaluate the direct Tech Report title array from eight original cells."""
    book = load_source_workbook(source)
    sheet = book["Tech Report"]
    title = sheet["D3"].value
    if (getattr(title, "ref", None), getattr(title, "text", None)) != (
        "D3:K3", "='afflux calculation'!A4:H4"
    ):
        return {}
    cells = book["afflux calculation"]["A4:H4"][0]
    if any(cell.data_type in {"f", "e"} for cell in cells):
        return {}
    return {(sheet.title, f"{column}3"): cell.value if cell.value is not None else 0
            for column, cell in zip("DEFGHIJK", cells)}
