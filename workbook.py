"""Read and patch workbook packages without reserializing drawings or styles."""

from collections import Counter
import csv
from io import BytesIO
import json
import posixpath
import re
from zipfile import ZipFile

from lxml import etree as ET
from openpyxl import load_workbook
from openpyxl.formula.tokenizer import Tokenizer, TokenizerError

WORKBOOK_PART = "xl/workbook.xml"


def compatible_print_metadata(data):
    root = ET.fromstring(data)
    invalid = [node for node in root.findall("{*}definedNames/{*}definedName")
               if node.get("name") in ("_xlnm.Print_Area", "_xlnm.Print_Titles")
               and (node.text or "").strip() == "#N/A"]
    if not invalid:
        return data, []
    removed = [dict(node.attrib, formula=node.text) for node in invalid]
    for node in invalid:
        node.getparent().remove(node)
    return ET.tostring(root, encoding="UTF-8", xml_declaration=True, standalone=True), removed


def load_source_workbook(source, *, data_only=False):
    with ZipFile(source) as package:
        xml, removed = compatible_print_metadata(package.read(WORKBOOK_PART))
        if removed:
            buffer = BytesIO()
            with ZipFile(buffer, "w") as compatible:
                for item in package.infolist():
                    data = xml if item.filename == WORKBOOK_PART else package.read(item)
                    compatible.writestr(item, data)
            buffer.seek(0)
            return load_workbook(buffer, data_only=data_only)
    return load_workbook(source, data_only=data_only)


def relationships(package, part):
    folder, filename = posixpath.split(part)
    rels = f"{folder}/_rels/{filename}.rels"
    if rels not in package.namelist():
        return {}
    nodes = ET.fromstring(package.read(rels))
    return {
        node.get("Id"): (
            node.get("Target") if node.get("TargetMode") == "External"
            else posixpath.normpath(posixpath.join(folder, node.get("Target"))).lstrip("/")
        )
        for node in nodes
    }


def sheet_parts(package):
    part = WORKBOOK_PART
    book = ET.fromstring(package.read(part))
    targets = relationships(package, part)
    for sheet in book.findall("{*}sheets/{*}sheet"):
        rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
        yield sheet.get("name"), targets[sheet.get(rid)]


def write_workbook(source, destination, overrides, computed=None, repairs=(), *, array_values=None):
    """Write input cells, known compatibility repairs and fresh formula caches."""
    if source.resolve() == destination.resolve():
        raise ValueError("The output workbook must have a different path from the source.")
    removed = []
    array_values = array_values or {}
    with ZipFile(source) as original, ZipFile(destination, "w") as result:
        parts = dict(sheet_parts(original))
        input_cells = {}
        for key, value in overrides.items():
            sheet, coordinate = key.rsplit("!", 1)
            input_cells.setdefault(parts[sheet], {})[coordinate] = value
        formula_repairs = {(part, cell): formula for part, cell, _, formula in repairs}
        sheets = {part: sheet for sheet, part in parts.items()}
        for item in original.infolist():
            data = original.read(item)
            name = item.filename
            if name == WORKBOOK_PART:
                data, removed = compatible_print_metadata(data)
            if name in sheets:
                values = input_cells.get(name, {})
                root = ET.fromstring(data)
                changed = False
                for cell in root.findall("{*}sheetData/{*}row/{*}c"):
                    reference = cell.get("r")
                    formula = cell.find("{*}f")
                    cache = cell.find("{*}v")
                    if reference in values:
                        if formula is not None or cache is None or cell.get("t", "n") != "n":
                            raise ValueError(f"Expected a numeric input at {sheets[name]}!{reference}")
                        cache.text = str(values[reference])
                        changed = True
                    key = (sheets[name], reference)
                    repair = formula_repairs.get((name, reference))
                    if formula is None and key not in array_values and repair is None:
                        continue
                    if repair is not None:
                        if formula is None:
                            formula = ET.Element(f"{{{ET.QName(cell).namespace}}}f")
                            if cache is None:
                                cell.append(formula)
                            else:
                                cell.insert(cell.index(cache), formula)
                        formula.text = repair
                        changed = True
                    if computed is not None:
                        if cache is None:
                            cache = ET.SubElement(cell, f"{{{ET.QName(cell).namespace}}}v")
                        value = array_values[key] if key in array_values else computed.get(key)
                        if value is None:
                            cell.set("t", "e")
                            cache.text = "#N/A"
                        elif isinstance(value, bool):
                            cell.set("t", "b")
                            cache.text = str(int(value))
                        elif isinstance(value, str):
                            cell.set("t", "str")
                            cache.text = value
                        else:
                            cell.set("t", "n")
                            cache.text = str(value)
                        changed = True
                if changed:
                    data = ET.tostring(root, encoding="UTF-8", xml_declaration=True, standalone=True)
            result.writestr(item, data)
    return removed


def inventory(source, output, writer):
    """Record formulas and their direct reference tokens beside layout metadata."""
    book = load_source_workbook(source)
    cached = load_source_workbook(source, data_only=True)
    with ZipFile(source) as package:
        workbook = ET.fromstring(package.read("xl/workbook.xml"))
        report = {
            "workbook": source.name,
            "defined_names": [dict(node.attrib, formula=node.text)
                              for node in workbook.findall("{*}definedNames/{*}definedName")],
            "external_links": {
                name: relationships(package, name)
                for name in package.namelist()
                if re.fullmatch(r"xl/externalLinks/externalLink\d+\.xml", name)
            },
            "assets": [name for name in package.namelist()
                       if name.startswith(("xl/charts/", "xl/drawings/", "xl/media/",
                                           "xl/embeddings/", "xl/printerSettings/"))],
            "sheets": [],
        }
        for title, part in sheet_parts(package):
            sheet = book[title]
            root = ET.fromstring(package.read(part))
            kinds = Counter()
            for cell in root.findall("{*}sheetData/{*}row/{*}c"):
                formula = cell.find("{*}f")
                if formula is None:
                    continue
                kind = formula.get("t", "normal")
                kinds[kind] += 1
                address = cell.get("r")
                expanded = sheet[address].value
                expression = expanded if isinstance(expanded, str) else getattr(expanded, "text", None)
                if expression is None and formula.text:
                    expression = "=" + formula.text
                try:
                    refs = [token.value for token in Tokenizer(expression).items
                            if token.type == "OPERAND" and token.subtype == "RANGE"]
                except (TokenizerError, TypeError, IndexError):
                    refs = []
                writer.writerow((source.name, title, address, kind, formula.get("si"),
                                 formula.get("ref"), expression, json.dumps(refs),
                                 cached[title][address].value, cell.findtext("{*}v"),
                                 sheet[address].data_type == "f"))
            report["sheets"].append({
                "name": title, "state": sheet.sheet_state, "part": part,
                "dimensions": sheet.dimensions, "formulas": dict(kinds),
                "print_area": str(sheet.print_area), "print_titles": sheet.print_titles,
                "page_setup": dict(sheet.page_setup), "page_margins": dict(sheet.page_margins),
                "row_breaks": [dict(item) for item in sheet.row_breaks.brk],
                "column_breaks": [dict(item) for item in sheet.col_breaks.brk],
                "sheet_format": dict(sheet.sheet_format),
                "row_dimensions": {key: dict(value) for key, value in sheet.row_dimensions.items()},
                "column_dimensions": {key: dict(value) for key, value in sheet.column_dimensions.items()},
                "merged_cells": [str(item) for item in sheet.merged_cells.ranges],
                "drawing_relationships": relationships(package, part),
                "style_counts": dict(Counter(cell.get("s", "0") for cell in root.findall(".//{*}c"))),
            })
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


def inventory_sources(sources, output, *, additional=()):
    output.mkdir(parents=True, exist_ok=True)
    with (output / "formulas.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("workbook", "sheet", "cell", "kind", "shared_index",
                         "formula_range", "formula", "direct_reference_tokens", "original_cache",
                         "raw_ooxml_cache", "visible_to_openpyxl"))
        for source in sorted((*sources.glob("*.xlsx"), *additional)):
            if source.name.startswith("~$"):
                continue
            inventory(source, output / f"{source.stem}.json", writer)


if __name__ == "__main__":
    from pathlib import Path
    inventory_sources(Path("sources"), Path("output/source-inventory"),
                      additional=Path("sources/legacy").glob("*.xlsx"))
