"""Map unresolved workbook audit rows to the supplied package's link metadata."""

import csv
from pathlib import PureWindowsPath
import re
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from lxml import etree as ET
from openpyxl.formula.tokenizer import Tokenizer, TokenizerError

from workbook import WORKBOOK_PART, relationships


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


def source_dependency(formula, filenames):
    try:
        tokens = [token for token in Tokenizer(formula).items if token.type == "OPERAND"]
    except TokenizerError:
        return "Precedent or evaluator", "", ""
    references = [token.value for token in tokens if token.subtype == "RANGE"]
    external = [(ref, int(match[1])) for ref in references
                if (match := re.search(r"\[(\d+)\]", ref))]
    if external:
        targets = (filenames.get(index) or f"External workbook [{index}]" for _, index in external)
        return "External reference", " | ".join(dict.fromkeys(targets)), " | ".join(ref for ref, _ in external)
    if any(token.subtype == "ERROR" for token in tokens):
        return "Source formula error", "", ""
    return "Precedent or evaluator", "", ""


def write_unresolved(source, audit_csv, output_csv):
    filenames = linked_filenames(source)
    counts = {}
    with audit_csv.open(encoding="utf-8-sig", newline="") as source_rows, output_csv.open(
        "w", encoding="utf-8-sig", newline=""
    ) as target_rows:
        writer = csv.writer(target_rows)
        writer.writerow(("sheet", "cell", "category", "linked_workbook", "linked_reference"))
        for row in csv.DictReader(source_rows):
            if row["status"] == "UNRESOLVED":
                category, filenames_found, refs = source_dependency(row["replayed_formula"] or row["formula"], filenames)
                writer.writerow((row["sheet"], row["cell"], category, filenames_found, refs))
                counts[category] = counts.get(category, 0) + 1
    return counts
