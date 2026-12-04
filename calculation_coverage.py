"""Measure live worksheet formulas without treating stored cells as live."""
from zipfile import ZipFile

from lxml import etree as ET
from openpyxl.formula.tokenizer import Tokenizer, TokenizerError
from openpyxl.utils.cell import coordinate_to_tuple
from openpyxl.worksheet.cell_range import CellRange

from workbook import sheet_parts


def has_reference(text):
    try:
        return bool(text) and any(token.type == "OPERAND" and token.subtype == "RANGE"
                                  for token in Tokenizer("=" + text).items)
    except TokenizerError:
        return False


def sheet_calculation_coverage(path, fresh, arrays):
    rows = []
    with ZipFile(path) as package:
        for sheet, part in sheet_parts(package):
            root = ET.fromstring(package.read(part))
            cells = root.findall("{*}sheetData/{*}row/{*}c")
            formulas = [(cell.get("r"), tag) for cell in cells for tag in cell.findall("{*}f")]
            shared = {tag.get("si"): has_reference(tag.text) for _, tag in formulas
                      if tag.get("t") == "shared" and tag.text}
            merges = [CellRange(node.get("ref")) for node in root.findall("{*}mergeCells/{*}mergeCell")]
            dependent = fresh_dependent = 0
            unresolved, merged = [], []
            for address, tag in formulas:
                if any(address in area and coordinate_to_tuple(address) != (area.min_row, area.min_col)
                       for area in merges):
                    merged.append(address)
                    continue
                linked = (has_reference(tag.text) if tag.text else
                          tag.get("t") == "shared" and shared.get(tag.get("si"), False))
                dependent += int(linked)
                key = sheet, address
                value = arrays.get(key, fresh.get(key))
                if value is None or (isinstance(value, str) and value in {
                    "#REF!", "#N/A", "#DIV/0!", "#VALUE!", "#NAME?", "#NUM!", "#NULL!", "#SPILL!", "#CALC!"
                }):
                    unresolved.append(address)
                else:
                    fresh_dependent += int(linked)
            numeric = sum(cell.find("{*}f") is None and cell.get("t", "n") == "n"
                          and cell.findtext("{*}v") is not None and (sheet, cell.get("r")) not in arrays
                          for cell in cells)
            rows.append(dict(sheet=sheet, formula_cells=len(formulas), input_linked_formulas=dependent,
                             fresh_input_linked_formulas=fresh_dependent, stored_numeric_cells=numeric,
                             unresolved_formula_cells=unresolved, merged_non_anchor_formulas=merged))
    return rows
