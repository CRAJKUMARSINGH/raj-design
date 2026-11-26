"""Map unresolved workbook audit rows to the supplied package's link metadata."""

import csv
from collections import defaultdict
import json
from pathlib import PureWindowsPath
import re
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from lxml import etree as ET
from openpyxl.formula.tokenizer import Tokenizer, TokenizerError
from openpyxl.utils.cell import coordinate_to_tuple, range_boundaries

from workbook import WORKBOOK_PART, relationships, sheet_parts


def linked_filenames(source):
    rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    with ZipFile(source) as package:
        root = ET.fromstring(package.read(WORKBOOK_PART))
        targets = relationships(package, WORKBOOK_PART)
        indexed = {}
        for index, node in enumerate(root.findall("{*}externalReferences/{*}externalReference"), 1):
            part = targets.get(node.get(rid))
            rels = relationships(package, part) if part else {}
            names = [PureWindowsPath(unquote(urlsplit(target).path or target)).name
                     for target in rels.values()]
            indexed[index] = " | ".join(dict.fromkeys(name for name in names if name))
        return indexed


def operands(formula):
    try:
        return [token for token in Tokenizer(formula).items if token.type == "OPERAND"]
    except TokenizerError:
        return []


def source_dependency(formula, filenames):
    tokens = operands(formula)
    references = [token.value for token in tokens if token.subtype == "RANGE"]
    external = [(ref, int(match[1])) for ref in references
                if (match := re.search(r"\[(\d+)\]", ref))]
    if external:
        targets = (filenames.get(index) or f"External workbook [{index}]" for _, index in external)
        return ("External reference", " | ".join(dict.fromkeys(targets)),
                " | ".join(dict.fromkeys(ref for ref, _ in external)))
    if any(token.subtype == "ERROR" for token in tokens):
        return "Source formula error", "", ""
    return "Precedent or evaluator", "", ""


def unresolved_precedents(cell, formula, by_sheet):
    """Find explicit A1 precedents that also lack a fresh result."""
    sheet, _ = cell
    for token in operands(formula):
        if token.subtype != "RANGE" or "[" in token.value:
            continue
        target, separator, reference = token.value.rpartition("!")
        if separator:
            sheet_name = target.strip("'").replace("''", "'")
        else:
            sheet_name = sheet
        if ":" not in reference and not re.fullmatch(r"\$?[A-Z]{1,3}\$?\d+", reference, re.I):
            continue
        try:
            left, top, right, bottom = range_boundaries(reference)
        except ValueError:
            continue
        for precedent, row, column in by_sheet.get(sheet_name.casefold(), ()):
            if ((left is None or left <= column <= right)
                    and (top is None or top <= row <= bottom)):
                yield precedent


def terminal_precedents(cell, graph, direct):
    pending = list(graph[cell])
    visited = {cell}
    roots = set()
    while pending:
        precedent = pending.pop()
        if precedent in visited:
            continue
        visited.add(precedent)
        if direct[precedent][0] != "Precedent or evaluator" or not graph[precedent]:
            roots.add(precedent)
        pending.extend(graph[precedent])
    return sorted(roots)


def source_error_values(source):
    """Find literal error cells while excluding cached errors on formula cells."""
    with ZipFile(source) as package:
        for sheet, part in sheet_parts(package):
            xml = ET.fromstring(package.read(part))
            for cell in xml.findall("{*}sheetData/{*}row/{*}c[@t='e']"):
                if cell.find("{*}f") is None and cell.find("{*}v") is not None:
                    yield (sheet, cell.get("r")), cell.findtext("{*}v")


def write_unresolved(source, audit_csv, output_csv, *, priority_csv=None):
    filenames = linked_filenames(source)
    with audit_csv.open(encoding="utf-8-sig", newline="") as stream:
        formulas = {(row["sheet"], row["cell"]): row["replayed_formula"] or row["formula"]
                    for row in csv.DictReader(stream) if row["status"] == "UNRESOLVED"}
    direct = {cell: source_dependency(formula, filenames) for cell, formula in formulas.items()}
    literal_errors = dict(source_error_values(source))
    direct.update({cell: ("Source error value", "", error)
                   for cell, error in literal_errors.items()})
    by_sheet = {}
    for cell in direct:
        by_sheet.setdefault(cell[0].casefold(), []).append((cell, *coordinate_to_tuple(cell[1])))
    graph = {cell: sorted(set(unresolved_precedents(cell, formula, by_sheet)) - {cell})
             for cell, formula in formulas.items()}
    graph.update({cell: [] for cell in literal_errors})
    counts = {}
    affected = defaultdict(set)
    source_cells = defaultdict(set)
    with output_csv.open("w", encoding="utf-8-sig", newline="") as target_rows:
        writer = csv.writer(target_rows)
        writer.writerow(("sheet", "cell", "category", "linked_workbook", "linked_reference",
                         "unresolved_precedents", "terminal_precedents"))
        for cell in formulas:
            category, filename, refs = direct[cell]
            roots = terminal_precedents(cell, graph, direct)
            if category == "Precedent or evaluator" and any(
                direct[root][0] != "Precedent or evaluator" for root in roots
            ):
                category = "Depends on external reference or source error"
            details = [dict(sheet=root[0], cell=root[1], category=direct[root][0],
                            linked_workbook=direct[root][1], linked_reference=direct[root][2])
                       for root in roots]
            writer.writerow((*cell, category, filename, refs, json.dumps(graph[cell]), json.dumps(details)))
            counts[category] = counts.get(category, 0) + 1
            for root in {cell, *roots}:
                cause, workbook, _ = direct[root]
                if cause == "Precedent or evaluator":
                    continue
                ref = f"{root[0]}!{root[1]}"
                key = cause, workbook or ref
                affected[key].add(cell)
                source_cells[key].add(ref)
    if priority_csv:
        with priority_csv.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("category", "source", "affected_formula_count", "source_cells"))
            for key in sorted(affected, key=lambda item: (-len(affected[item]), item)):
                writer.writerow((*key, len(affected[key]), " | ".join(sorted(source_cells[key]))))
    return counts
