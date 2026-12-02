"""One-time evidence check for newly supplied CODE-JUNCTION legacy sources."""

from collections import Counter
import json
import math
from pathlib import Path
import re
import struct
from urllib.parse import unquote
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import olefile
import xlrd
from openpyxl import load_workbook
from openpyxl.utils.cell import coordinate_to_tuple
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "sources" / "legacy"
SOM = next((ROOT / "sources").glob("Stability Analysis SUBMERSIBLE*.xlsx"))
PAIRS = (
    "AQUEDUCT ACROSS SOM RIVER 181205",
    "design of Pier Footing SOM 060905",
)
CLASSIFICATIONS = {
    "AQUEDUCT ACROSS SOM RIVER 181205.xls": (
        "Original SOM aqueduct workbook; supplies the requisite TROUGH sheet"
    ),
    "design of Pier Footing SOM 060905.xls": (
        "Original SOM aqueduct footing workbook; supplies the requisite STRESS DIAGRAM chain"
    ),
    "design of Pier Footing JAKHAM 060905.xls": (
        "Jakham aqueduct footing workbook; different project and does not corroborate the SOM Ayad link cache"
    ),
    "design of Pier Footing ayad bridge.xls": (
        "Exact Ayad filename named by SOM; archived revision has a 4.2 m width that conflicts with the SOM 3.6 m cache"
    ),
    "BAR SCHEDULE SOM AQUEDUCT.xls": (
        "SOM aqueduct reinforcement schedule; related attachment, not the submersible bridge source"
    ),
    "Estimate Som Aqueduct 181205.xls": (
        "SOM aqueduct estimate; related attachment, not the submersible bridge estimate"
    ),
    "PIER HFL.xls": (
        "Jakham aqueduct pier and HFL workbook; different project, not a SOM bridge source"
    ),
    "COMPLETE DESIGN.pdf": (
        "Larathi to Larathi B Road submersible bridge printout; different bridge provenance"
    ),
    "Deck Slab Drawings.pdf": (
        "Five scanned standard RCC slab drawing sheets; reference detail, not project-specific anchorage"
    ),
    "SOM archive river longitudinal section.pdf": "Kherwara SOM survey; vector match to Untitled.pdf page 43",
    "SOM archive road longitudinal section.pdf": "Kherwara SOM survey; vector match to Untitled.pdf page 53",
    "SOM archive GAD CAD plot.pdf": (
        "Archived SOM arrangement plot; 8.8 m bays, HFL 100.600 m and deck RL 101.600 m"
    ),
    "SOM archive GAD.pdf": (
        "Alternate SOM arrangement print; contains conflicting deck RL 104.430 m and 101.600 m labels"
    ),
    "SOM archive pier section.pdf": (
        "Archived SOM pier section and 12.0 m by 3.8 m foundation plan; conflicts with the 3.6 m replay source"
    ),
    "SOM archive slab anchorage detail.pdf": (
        "Archived SOM slab anchorage detail; 32 mm bars at 1,500 mm centres"
    ),
    "SOM archive abutment sections.pdf": (
        "Archived SOM abutment sections; deck and lower-layer widths require drawing-basis confirmation"
    ),
    "SOM archive abutment reinforcement.pdf": (
        "Archived SOM abutment reinforcement sketch; engineering review required"
    ),
    "CODEX.txt": "Project implementation instructions; non-engineering provenance",
}


def error_text(code):
    return xlrd.error_text_from_code.get(code, f"#ERROR_{code}")


def xls_value(sheet, row, col):
    if row >= sheet.nrows or col >= sheet.ncols:
        return None
    cell = sheet.cell(row, col)
    value = cell.value
    if cell.ctype == xlrd.XL_CELL_DATE:
        return xlrd.xldate_as_datetime(value, sheet.book.datemode)
    if cell.ctype == xlrd.XL_CELL_BOOLEAN:
        return bool(value)
    if cell.ctype == xlrd.XL_CELL_ERROR:
        return error_text(value)
    if cell.ctype in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK):
        return None
    return value


def same_value(left, right):
    if type(left) in (int, float) and type(right) in (int, float):
        return math.isclose(left, right, rel_tol=1e-12, abs_tol=1e-12)
    return left == right


def compare_pair(stem):
    legacy_path = SOURCE / f"{stem}.xls"
    modern_path = SOURCE / f"{stem}.xlsx"
    legacy = xlrd.open_workbook(legacy_path)
    modern = load_workbook(modern_path, data_only=True)
    formulas = load_workbook(modern_path, data_only=False)
    differences = []
    compared = 0
    for legacy_sheet in legacy.sheets():
        modern_sheet = modern[legacy_sheet.name]
        for row in range(legacy_sheet.nrows):
            for col in range(legacy_sheet.ncols):
                left = xls_value(legacy_sheet, row, col)
                right = modern_sheet.cell(row + 1, col + 1).value
                if left is None and right is None:
                    continue
                compared += 1
                if not same_value(left, right):
                    differences.append({
                        "sheet": legacy_sheet.name,
                        "cell": xlrd.formula.cellname(row, col),
                        "xls": left,
                        "xlsx": right,
                    })
    records = formula_records(legacy_path)
    return {
        "xls": legacy_path.name,
        "xlsx": modern_path.name,
        "sheet_names_match": legacy.sheet_names() == modern.sheetnames,
        "xls_nonempty_cells": sum(
            1 for sheet in legacy.sheets() for row in range(sheet.nrows)
            for col in range(sheet.ncols)
            if xls_value(sheet, row, col) is not None
        ),
        "xlsx_nonempty_cells": sum(
            1 for sheet in modern for row in sheet for cell in row if cell.value is not None
        ),
        "xls_formula_records": len(records),
        "xlsx_formula_cells": sum(
            1 for sheet in formulas for row in sheet for cell in row if cell.data_type == "f"
        ),
        "formula_text_comparison": (
            "BIFF formula text is not used for acceptance because the decompiler does not "
            "preserve every precedence parenthesis; requisite simple formulas are checked separately"
        ),
        "compared_cells": compared,
        "cached_value_differences": len(differences),
        "difference_examples": differences[:20],
    }


def compare_legacy_sources(left_path, right_path):
    left = xlrd.open_workbook(left_path)
    right = xlrd.open_workbook(right_path)
    left_records = formula_records(left_path)
    right_records = formula_records(right_path)
    differences = []
    compared = 0
    for left_sheet in left.sheets():
        right_sheet = right.sheet_by_name(left_sheet.name)
        for row in range(max(left_sheet.nrows, right_sheet.nrows)):
            for col in range(max(left_sheet.ncols, right_sheet.ncols)):
                left_value = xls_value(left_sheet, row, col)
                right_value = xls_value(right_sheet, row, col)
                if left_value is None and right_value is None:
                    continue
                compared += 1
                if not same_value(left_value, right_value):
                    differences.append({
                        "sheet": left_sheet.name,
                        "cell": xlrd.formula.cellname(row, col),
                        "left": left_value,
                        "right": right_value,
                    })
    left_positions = set(left_records)
    right_positions = set(right_records)
    return {
        "left": left_path.name,
        "right": right_path.name,
        "sheet_names_match": left.sheet_names() == right.sheet_names(),
        "left_nonempty_cells": sum(
            1 for sheet in left.sheets() for row in range(sheet.nrows)
            for col in range(sheet.ncols) if xls_value(sheet, row, col) is not None
        ),
        "right_nonempty_cells": sum(
            1 for sheet in right.sheets() for row in range(sheet.nrows)
            for col in range(sheet.ncols) if xls_value(sheet, row, col) is not None
        ),
        "left_formula_records": len(left_records),
        "right_formula_records": len(right_records),
        "common_formula_positions": len(left_positions & right_positions),
        "formula_positions_only_left": [
            f"{sheet}!{cell}" for sheet, cell in sorted(left_positions - right_positions)
        ],
        "formula_positions_only_right": [
            f"{sheet}!{cell}" for sheet, cell in sorted(right_positions - left_positions)
        ],
        "compared_cells": compared,
        "cached_value_differences": len(differences),
        "difference_examples": differences[:20],
    }


def matching_text_cells(path, term):
    book = xlrd.open_workbook(path)
    matches = []
    for sheet in book.sheets():
        for row in range(sheet.nrows):
            for col in range(sheet.ncols):
                cell = sheet.cell(row, col)
                if cell.ctype == xlrd.XL_CELL_TEXT and term.upper() in cell.value.upper():
                    matches.append({
                        "sheet": sheet.name,
                        "cell": xlrd.formula.cellname(row, col),
                        "text": cell.value,
                    })
    return matches


def som_footing_link_evidence():
    targets = set()
    cached = {}
    with ZipFile(SOM) as package:
        for index in (2, 7):
            relationship_part = f"xl/externalLinks/_rels/externalLink{index}.xml.rels"
            relationships = ET.fromstring(package.read(relationship_part))
            for relationship in relationships:
                target = unquote(relationship.attrib["Target"])
                if target.casefold().endswith("design of pier footing ayad bridge.xls"):
                    targets.add(target)
            root = ET.fromstring(package.read(f"xl/externalLinks/externalLink{index}.xml"))
            sheet_names = [node.attrib["val"] for node in root.findall(".//{*}sheetName")]
            for sheet_data in root.findall(".//{*}sheetData"):
                sheet_name = sheet_names[int(sheet_data.attrib["sheetId"])]
                for cell in sheet_data.findall(".//{*}cell"):
                    reference = cell.attrib["r"]
                    value = cell.find("{*}v")
                    if sheet_name == "STRESS DIAGRAM" and reference in {"D18", "B21"} and value is not None:
                        cached[f"{sheet_name}!{reference}"] = float(value.text)
    return sorted(targets), cached


def review_ayad_candidate():
    candidate = SOURCE / "design of Pier Footing JAKHAM 060905.xls"
    som_footing = SOURCE / "design of Pier Footing SOM 060905.xls"
    comparison = compare_legacy_sources(candidate, som_footing)
    records = formula_records(candidate)
    book = xlrd.open_workbook(candidate)
    cells = {}
    for sheet_name, reference in (
        ("FOOTING DESIGN", "D13"), ("FOOTING DESIGN", "D22"),
        ("FOOTING DESIGN", "E23"), ("STRESS DIAGRAM", "D18"),
        ("STRESS DIAGRAM", "B21"),
    ):
        row, col = coordinate_to_tuple(reference)
        key = f"{sheet_name}!{reference}"
        cells[key] = {
            "value": xls_value(book.sheet_by_name(sheet_name), row - 1, col - 1),
            "formula_record": records.get((sheet_name, reference)),
        }
    targets, cached = som_footing_link_evidence()
    cache_matches = {
        key: same_value(cells[key]["value"], value) for key, value in cached.items()
    }
    jakham_titles = matching_text_cells(candidate, "JAKHAM")
    ayad_titles = matching_text_cells(candidate, "AYAD")
    identity_matches = candidate.name.casefold() == "design of pier footing ayad bridge.xls"
    return {
        "requested_filename": "design of Pier Footing ayad bridge.xls",
        "supplied_filename": candidate.name,
        "identity_matches_requested_filename": identity_matches,
        "supplied_internal_jakham_titles": jakham_titles,
        "supplied_internal_ayad_titles": ayad_titles,
        "companion_jakham_titles": matching_text_cells(SOURCE / "PIER HFL.xls", "JAKHAM"),
        "external_link_targets": targets,
        "external_link_cached_values": cached,
        "candidate_requisite_cells": cells,
        "som_cache_matches": cache_matches,
        "comparison_to_som_footing": comparison,
        "accepted_for_som_repairs": (
            identity_matches and not ayad_titles and all(cache_matches.values())
            and comparison["cached_value_differences"] == 0
        ),
        "reason": (
            "The supplied workbook identifies itself as Jakham, differs from the SOM footing source, "
            "and its STRESS DIAGRAM B21 value does not match the SOM Ayad external-link cache."
        ),
    }


def review_linked_ayad_original():
    candidate = SOURCE / "design of Pier Footing ayad bridge.xls"
    som_footing = SOURCE / "design of Pier Footing SOM 060905.xls"
    comparison = compare_legacy_sources(candidate, som_footing)
    records = formula_records(candidate)
    book = xlrd.open_workbook(candidate)
    cells = {}
    for sheet_name, reference in (
        ("FOOTING DESIGN", "D13"), ("FOOTING DESIGN", "D22"),
        ("FOOTING DESIGN", "E23"), ("STRESS DIAGRAM", "D18"),
        ("STRESS DIAGRAM", "B21"),
    ):
        row, col = coordinate_to_tuple(reference)
        key = f"{sheet_name}!{reference}"
        cells[key] = {
            "value": xls_value(book.sheet_by_name(sheet_name), row - 1, col - 1),
            "formula_record": records.get((sheet_name, reference)),
        }
    targets, cached = som_footing_link_evidence()
    cache_matches = {
        key: same_value(cells[key]["value"], value) for key, value in cached.items()
    }
    return {
        "requested_filename": candidate.name,
        "supplied_filename": candidate.name,
        "identity_matches_requested_filename": True,
        "internal_titles": matching_text_cells(candidate, "DESIGN OF PIER FOOTING"),
        "external_link_targets": targets,
        "external_link_cached_values": cached,
        "candidate_requisite_cells": cells,
        "som_cache_matches": cache_matches,
        "comparison_to_som_footing": comparison,
        "accepted_for_som_repairs": False,
        "reason": (
            "The exact archived Ayad filename matches the SOM relationship and B21 agrees, "
            "but STRESS DIAGRAM D18 is 4.2 m versus the SOM cache of 3.6 m."
        ),
    }


def returning_decompile():
    """Use xlrd's BIFF decompiler, which returns its final operand text."""
    import xlrd.formula as formula
    return formula.decompile_formula


def formula_records(path):
    book = xlrd.open_workbook(path, on_demand=True)
    decompile = returning_decompile()
    records = {}
    for sheet_index, sheet_name in enumerate(book.sheet_names()):
        book._position = book._sh_abs_posn[sheet_index]
        book.getbof(xlrd.biffh.XL_WORKSHEET)
        while True:
            code, length, data = book.get_record_parts()
            if code == xlrd.biffh.XL_EOF:
                break
            if code not in xlrd.biffh.XL_FORMULA_OPCODES:
                continue
            row, col = struct.unpack("<HH", data[:4])
            token_length = struct.unpack("<H", data[20:22])[0]
            tokens = data[22:22 + token_length]
            text = None
            if tokens:
                try:
                    text = decompile(
                        book, tokens, token_length, xlrd.formula.FMLA_TYPE_CELL,
                        browx=row, bcolx=col, r1c1=0,
                    )
                except Exception as error:
                    text = f"#DECOMPILE_ERROR:{type(error).__name__}:{error}"
            records[sheet_name, xlrd.formula.cellname(row, col)] = {
                "formula": text,
                "token_length": token_length,
            }
    return records


def legacy_inventory(path):
    book = xlrd.open_workbook(path)
    records = formula_records(path)
    formula_counts = Counter(sheet for sheet, _ in records)
    with olefile.OleFileIO(path) as package:
        streams = ["/".join(item) for item in package.listdir()]
    return {
        "name": path.name,
        "classification": CLASSIFICATIONS[path.name],
        "bytes": path.stat().st_size,
        "ole_compound_file": True,
        "has_vba": any("VBA" in item.upper() for item in streams),
        "embedded_ole_objects": sum("WordDocument" in item for item in streams),
        "sheets": [
            {
                "name": sheet.name,
                "rows": sheet.nrows,
                "columns": sheet.ncols,
                "nonempty_cells": sum(
                    1 for row in range(sheet.nrows) for col in range(sheet.ncols)
                    if xls_value(sheet, row, col) is not None
                ),
                "formula_records": formula_counts[sheet.name],
            }
            for sheet in book.sheets()
        ],
    }


def review_bar_schedule(path):
    book = xlrd.open_workbook(path)
    result = {"name": path.name, "length_allowance_factor": 1.25, "sheets": []}
    for sheet in book.sheets():
        lines = []
        for row in range(3, sheet.nrows):
            values = [sheet.cell_value(row, col) for col in range(6, 11)]
            if not all(type(value) in (int, float) for value in values):
                continue
            count, length, total_length, unit_weight, total_weight = values
            lines.append({
                "row": row + 1,
                "count": count,
                "length_each_m": length,
                "total_length_m": total_length,
                "unit_weight_kg_m": unit_weight,
                "total_weight_kg": total_weight,
                "length_matches": math.isclose(count * length * 1.25, total_length,
                                                rel_tol=1e-9, abs_tol=1e-9),
                "weight_matches": math.isclose(total_length * unit_weight, total_weight,
                                                rel_tol=1e-9, abs_tol=1e-9),
            })
        totals = [
            {"row": row + 1, "total_weight_kg": sheet.cell_value(row, 10)}
            for row in range(sheet.nrows)
            if any(isinstance(sheet.cell_value(row, col), str)
                   and "TOTAL" in sheet.cell_value(row, col).upper() for col in range(sheet.ncols))
            and type(sheet.cell_value(row, 10)) in (int, float)
        ]
        detail_sum = sum(line["total_weight_kg"] for line in lines)
        total_sum = sum(item["total_weight_kg"] for item in totals)
        result["sheets"].append({
            "name": sheet.name,
            "numeric_lines": len(lines),
            "length_arithmetic_matches": sum(line["length_matches"] for line in lines),
            "weight_arithmetic_matches": sum(line["weight_matches"] for line in lines),
            "difference_examples": [line for line in lines
                                    if not line["length_matches"] or not line["weight_matches"]][:10],
            "detail_weight_sum_kg": detail_sum,
            "archived_totals": totals,
            "archived_total_sum_kg": total_sum,
            "total_matches": math.isclose(detail_sum, total_sum, rel_tol=1e-9, abs_tol=1e-9),
        })
    return result


def review_estimate(path):
    book = xlrd.open_workbook(path)
    general = book.sheet_by_name("General Abstract Estimate")
    archived = {
        "aqueduct_work_inr": xls_value(general, 8, 6),
        "tender_premium_inr": xls_value(general, 10, 6),
        "total_inr": xls_value(general, 11, 6),
        "quality_assurance_inr": xls_value(general, 13, 6),
        "grand_total_inr": xls_value(general, 14, 6),
        "say": xls_value(general, 16, 6),
    }
    checks = []
    for name, actual, expected in (
        ("tender_premium", archived["tender_premium_inr"], archived["aqueduct_work_inr"] * .5),
        ("total", archived["total_inr"], archived["aqueduct_work_inr"] + archived["tender_premium_inr"]),
        ("quality_assurance", archived["quality_assurance_inr"], archived["total_inr"] * .045),
        ("grand_total", archived["grand_total_inr"], archived["total_inr"] + archived["quality_assurance_inr"]),
    ):
        checks.append({
            "name": name, "archived_inr": actual, "recomputed_inr": expected,
            "matches": math.isclose(actual, expected, rel_tol=1e-12, abs_tol=.01),
        })
    abstract = book.sheet_by_name("ABSTRACT")
    matches = 0
    differences = []
    for row in range(5, abstract.nrows):
        quantity, rate, amount = (xls_value(abstract, row, col) for col in (2, 4, 6))
        if not all(type(value) in (int, float) for value in (quantity, rate, amount)):
            continue
        expected = quantity * rate
        if math.isclose(amount, expected, rel_tol=1e-12, abs_tol=.01):
            matches += 1
        else:
            differences.append({
                "row": row + 1, "quantity": quantity, "rate": rate,
                "archived_amount_inr": amount, "recomputed_amount_inr": expected,
            })
    return {
        "name": path.name,
        "general_abstract": archived,
        "general_abstract_checks": checks,
        "abstract_numeric_lines": matches + len(differences),
        "abstract_amount_matches": matches,
        "abstract_amount_differences": len(differences),
        "abstract_difference_examples": differences[:10],
    }


def som_trough_references():
    book = load_workbook(SOM, data_only=False)
    references = set()
    for sheet_name in ("STEEL IN FLARED  PIER BASE ", "STEEL IN PIER"):
        for row in book[sheet_name]:
            for cell in row:
                match = re.fullmatch(r"=\[1\]TROUGH!([A-Z]+\d+)", str(cell.value), flags=re.I)
                if match:
                    references.add(match[1].upper())
    return sorted(references)


def main():
    report = {
        "status": "engineering_review_required",
        "pair_comparisons": [compare_pair(stem) for stem in PAIRS],
        "legacy_files": [],
        "pdfs": [],
    }
    for path in sorted(SOURCE.glob("*.xls")):
        report["legacy_files"].append(legacy_inventory(path))
    for path in sorted(SOURCE.glob("*.pdf")):
        reader = PdfReader(path)
        report["pdfs"].append({
            "name": path.name,
            "classification": CLASSIFICATIONS[path.name],
            "bytes": path.stat().st_size,
            "pages": len(reader.pages),
            "text_pages": sum(bool((page.extract_text() or "").strip()) for page in reader.pages),
            "metadata": {key: str(value) for key, value in (reader.metadata or {}).items()},
        })
    report["bar_schedule_review"] = review_bar_schedule(SOURCE / "BAR SCHEDULE SOM AQUEDUCT.xls")
    report["estimate_review"] = review_estimate(SOURCE / "Estimate Som Aqueduct 181205.xls")
    references = som_trough_references()
    trough_records = formula_records(SOURCE / f"{PAIRS[0]}.xls")
    footing_records = formula_records(SOURCE / f"{PAIRS[1]}.xls")
    trough_xlsx = load_workbook(SOURCE / f"{PAIRS[0]}.xlsx", data_only=False)["TROUGH"]
    footing_xlsx = load_workbook(SOURCE / f"{PAIRS[1]}.xlsx", data_only=False)
    report["som_requisite_cells"] = {
        "trough_references": references,
        "trough_cells": {
            ref: {
                "xls_formula_record": trough_records.get(("TROUGH", ref)),
                "xlsx_formula": trough_xlsx[ref].value,
                "xlsx_data_type": trough_xlsx[ref].data_type,
            }
            for ref in references
        },
        "footing_cells": {
            f"{sheet}!{cell}": {
                "xls_formula_record": footing_records.get((sheet, cell)),
                "xlsx_formula": footing_xlsx[sheet][cell].value,
                "xlsx_data_type": footing_xlsx[sheet][cell].data_type,
            }
            for sheet, cell in (
                ("FOOTING DESIGN", "D13"), ("FOOTING DESIGN", "D22"),
                ("FOOTING DESIGN", "E23"), ("STRESS DIAGRAM", "D18"),
                ("STRESS DIAGRAM", "B21"),
            )
        },
    }
    report["ayad_link_check"] = review_ayad_candidate()
    report["linked_ayad_original_check"] = review_linked_ayad_original()
    target = ROOT / "output" / "verified" / "code-junction" / "source-check.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote CODE-JUNCTION evidence to {target}")


if __name__ == "__main__":
    main()
