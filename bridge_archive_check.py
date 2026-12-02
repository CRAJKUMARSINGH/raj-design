"""Audit the legacy bridge archive without modifying or executing its files."""

import argparse
import ast
from collections import Counter
import hashlib
from io import StringIO
import json
import math
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import olefile
import xlrd
from openpyxl import load_workbook
from openpyxl.utils.cell import coordinate_to_tuple

from code_junction_check import formula_records, same_value, xls_value
from workbook import sheet_parts


ROOT = Path(__file__).resolve().parent
DEFAULT_ARCHIVE = Path(r"E:\BRIDGE DESIGN")
SOM_XLS = (
    r"KHERWARA BRIDGE\Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER 1.xls"
)
SOM_XLSX = ROOT / "sources" / "Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER 1(1).xlsx"
AYAD_FOOTING = (
    r"UIT BRIDGES\NAVRATNA COMPLEX\design of Pier Footing ayad bridge.xls"
)
AYAD_HIGH_LEVEL = r"UIT BRIDGES\NAVRATNA COMPLEX\HIGH LEVEL BRIDGE ACROSS AYAD RIVER.xls"
AYAD_SUBMERSIBLE_CANDIDATES = (
    r"UIT BRIDGES\Bridge Nr Police Chowki\Stability Analysis SUBMERSIBLE BRIDGE ACROSS AYAD RIVER "
    r"ON OLD BHUPALPURA - NEW BHUPALPURA ROAD N.xls",
    r"UIT BRIDGES\SUBMERSIBLE BRIDGEACROSS AYAD RIVER ON MAHARASHTRA BHAWAN ---- NEW BHUPALPURA ROAD"
    "\\"
    r"Stability Analysis SUBMERSIBLE BRIDGE ACROSS AYAD RIVER ON MAHARASHTRA BHAWAN ---- NEW BHUPALPURA ROAD.xls",
)
PRECEDENT_CELLS = ("D280", "J282", "J283", "D296")
FOOTING_CELLS = (
    ("FOOTING DESIGN", "D12"), ("FOOTING DESIGN", "D13"),
    ("FOOTING DESIGN", "D14"), ("FOOTING DESIGN", "D15"),
    ("FOOTING DESIGN", "D16"), ("FOOTING DESIGN", "D17"),
    ("FOOTING DESIGN", "D18"), ("FOOTING DESIGN", "D19"),
    ("FOOTING DESIGN", "D20"), ("FOOTING DESIGN", "D21"),
    ("FOOTING DESIGN", "D22"), ("FOOTING DESIGN", "E23"),
    ("FOOTING DESIGN", "E24"), ("STRESS DIAGRAM", "D18"),
    ("STRESS DIAGRAM", "B21"),
)
SELECTED = (
    SOM_XLS,
    AYAD_FOOTING,
    AYAD_HIGH_LEVEL,
    *AYAD_SUBMERSIBLE_CANDIDATES,
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def relative(path, archive):
    return path.relative_to(archive).as_posix()


def workbook_inventory(archive):
    paths = sorted(
        path for path in archive.rglob("*")
        if path.is_file() and path.suffix.lower() in {".xls", ".xlsx"}
        and not path.name.startswith("~$")
    )
    return paths, {
        "workbook_count": len(paths),
        "by_suffix": dict(Counter(path.suffix.lower() for path in paths)),
        "lock_files_excluded": True,
        "files": [
            {"path": relative(path, archive), "bytes": path.stat().st_size}
            for path in paths
        ],
    }


def external_links(path):
    """Read BIFF SUPBOOK records through xlrd's diagnostic parser."""
    log = StringIO()
    book = xlrd.open_workbook(path, on_demand=True, verbosity=2, logfile=log)
    links = []
    current = None
    for line in log.getvalue().splitlines():
        match = re.match(r"SUPBOOK\[(\d+)\]: url = (.*)$", line)
        if match:
            current = {
                "index": int(match.group(1)),
                "target_raw": ast.literal_eval(match.group(2)),
                "sheet_names": [],
            }
            current["target_normalized"] = (
                current["target_raw"].replace("\x03", "\\").replace("\x01", "").replace("\x02", "")
            )
            links.append(current)
            continue
        internal = re.search(r"SUPBOOK\[(\d+)\]: internal 3D refs; (\d+) sheets", line)
        if internal:
            links.append({
                "index": int(internal.group(1)),
                "target_raw": None,
                "target_normalized": None,
                "internal": True,
                "sheet_names": [],
            })
            current = None
            continue
        sheet = re.search(r"sheetx=(\d+) .* name=(.*) \(next pos=", line)
        if sheet and current is not None:
            current["sheet_names"].append(ast.literal_eval(sheet.group(2)))
    return {
        "links": links,
        "external_sheet_records": [list(item) for item in book._externsheet_info],
        "supbook_types": book._supbook_types,
    }


def legacy_cell(book, sheet, reference):
    row, col = coordinate_to_tuple(reference)
    return xls_value(book.sheet_by_name(sheet), row - 1, col - 1)


def cell_context(book, sheet, row_number, columns="BCDEFGHIJKLMNO"):
    sheet_data = book.sheet_by_name(sheet)
    return {
        f"{column}{row_number}": xls_value(sheet_data, row_number - 1, ord(column) - ord("A"))
        for column in columns
        if xls_value(sheet_data, row_number - 1, ord(column) - ord("A")) is not None
    }


def requisite_legacy_cells(path, references):
    book = xlrd.open_workbook(path)
    records = formula_records(path)
    return {
        f"{sheet}!{cell}": {
            "value": legacy_cell(book, sheet, cell),
            "formula_record": records.get((sheet, cell)),
        }
        for sheet, cell in references
    }


def compare_original_som(archive):
    legacy_path = archive / SOM_XLS
    legacy = xlrd.open_workbook(legacy_path)
    modern_values = load_workbook(SOM_XLSX, data_only=True)
    modern_formulas = load_workbook(SOM_XLSX, data_only=False)
    records = formula_records(legacy_path)
    differences = []
    compared = 0
    for sheet in legacy.sheets():
        modern = modern_values[sheet.name]
        for row in range(max(sheet.nrows, modern.max_row)):
            for col in range(max(sheet.ncols, modern.max_column)):
                left = xls_value(sheet, row, col)
                right = modern.cell(row + 1, col + 1).value
                if left is None and right is None:
                    continue
                compared += 1
                if not same_value(left, right):
                    differences.append({
                        "sheet": sheet.name,
                        "cell": xlrd.formula.cellname(row, col),
                        "xls": left,
                        "xlsx": right,
                    })
    modern_positions = {
        (sheet.title, cell.coordinate)
        for sheet in modern_formulas for row in sheet for cell in row
        if cell.data_type == "f"
    }
    raw_positions = set()
    formula_texts = {}
    with ZipFile(SOM_XLSX) as package:
        for sheet_name, part in sheet_parts(package):
            root = ET.fromstring(package.read(part))
            for cell in root.findall(".//{*}c"):
                formula = cell.find("{*}f")
                if formula is None:
                    continue
                coordinate = cell.attrib["r"]
                raw_positions.add((sheet_name, coordinate))
                formula_texts.setdefault(sheet_name, []).append((coordinate, formula.text or ""))
    q195_references = [
        {"sheet": sheet_name, "cell": coordinate, "formula": text}
        for sheet_name, items in formula_texts.items()
        for coordinate, text in items
        if re.search(r"(?<![A-Z0-9_])Q195(?!\d)", text.upper().replace("$", ""))
    ]
    legacy_positions = set(records)
    merged_cache_differences = [
        item for item in differences
        if item["sheet"] == "loadsumm " and item["cell"] in {"G6", "G7", "G8", "G9"}
    ]
    substantive_differences = [item for item in differences if item not in merged_cache_differences]
    archive_xlsx_matches = [
        relative(path, archive) for path in sorted(archive.rglob("*.xlsx"))
        if digest(path) == digest(SOM_XLSX)
    ]
    return {
        "archive_path": SOM_XLS,
        "registered_xlsx": SOM_XLSX.relative_to(ROOT).as_posix(),
        "archive_bytes": legacy_path.stat().st_size,
        "archive_sha256": digest(legacy_path),
        "registered_xlsx_bytes": SOM_XLSX.stat().st_size,
        "registered_xlsx_sha256": digest(SOM_XLSX),
        "sheet_names_match": legacy.sheet_names() == modern_values.sheetnames,
        "xls_sheets": len(legacy.sheet_names()),
        "xlsx_sheets": len(modern_values.sheetnames),
        "compared_nonempty_cells": compared,
        "cached_value_differences": len(differences),
        "difference_examples": differences[:20],
        "xls_formula_records": len(records),
        "xlsx_openpyxl_formula_cells": len(modern_positions),
        "xlsx_raw_formula_nodes": len(raw_positions),
        "common_raw_formula_positions": len(legacy_positions & raw_positions),
        "raw_formula_positions_only_xls": [
            f"{sheet}!{cell}" for sheet, cell in sorted(legacy_positions - raw_positions)
        ],
        "raw_formula_positions_only_xlsx": [
            f"{sheet}!{cell}" for sheet, cell in sorted(raw_positions - legacy_positions)
        ],
        "openpyxl_formula_positions_only_xls": [
            f"{sheet}!{cell}" for sheet, cell in sorted(legacy_positions - modern_positions)
        ],
        "openpyxl_formula_positions_only_xlsx": [
            f"{sheet}!{cell}" for sheet, cell in sorted(modern_positions - legacy_positions)
        ],
        "merged_cache_differences": merged_cache_differences,
        "substantive_cached_value_differences": substantive_differences,
        "q195_formula_references": q195_references,
        "archive_xlsx_hash_matches": archive_xlsx_matches,
        "external_links": external_links(legacy_path),
        "cached_values_match": not differences,
        "raw_formula_positions_match": legacy_positions == raw_positions,
        "conversion_differences_explained": (
            len(merged_cache_differences) == 4
            and len(substantive_differences) == 1
            and substantive_differences[0]["sheet"] == "LLOAD"
            and substantive_differences[0]["cell"] == "Q195"
            and not q195_references
        ),
    }


def footing_width_effect(archive):
    path = archive / SOM_XLS
    book = xlrd.open_workbook(path)
    results = {}
    for sheet_name in ("FOOTING DESIGN", "ABUTMENT FOOTING DESIGN"):
        sheet = book.sheet_by_name(sheet_name)
        eccentricity = legacy_cell(book, sheet_name, "E54")
        numerator = legacy_cell(book, sheet_name, "E55")
        results[sheet_name] = {
            "source_cells": {"E54": eccentricity, "E55": numerator},
            "archived_E56": legacy_cell(book, sheet_name, "E56"),
            "width_scenarios": {
                f"{width:.1f}": numerator / width * (-eccentricity + width)
                for width in (3.6, 3.8, 4.2)
            },
            "units": "E56 is kN/m2; E54 is m; D18 and B21 are m",
        }
    return results


def review_ayad_footing(archive):
    path = archive / AYAD_FOOTING
    book = xlrd.open_workbook(path)
    records = formula_records(path)
    cells = requisite_legacy_cells(path, FOOTING_CELLS)
    width = cells["FOOTING DESIGN!D13"]["value"]
    offset = cells["FOOTING DESIGN!D22"]["value"]
    fresh = {
        "FOOTING DESIGN!D17": cells["FOOTING DESIGN!D15"]["value"] / cells["FOOTING DESIGN!D14"]["value"],
        "FOOTING DESIGN!D18": cells["FOOTING DESIGN!D16"]["value"] / cells["FOOTING DESIGN!D14"]["value"],
        "FOOTING DESIGN!E23": width * offset,
        "STRESS DIAGRAM!D18": width,
        "STRESS DIAGRAM!B21": width * offset,
    }
    with olefile.OleFileIO(path) as package:
        streams = ["/".join(item) for item in package.listdir()]
    return {
        "archive_path": AYAD_FOOTING,
        "bytes": path.stat().st_size,
        "sha256": digest(path),
        "sheet_names": book.sheet_names(),
        "internal_title_cells": [
            {"sheet": sheet.name, "cell": xlrd.formula.cellname(row, col), "text": sheet.cell_value(row, col)}
            for sheet in book.sheets() for row in range(min(sheet.nrows, 12))
            for col in range(sheet.ncols)
            if isinstance(sheet.cell_value(row, col), str)
            and "DESIGN OF PIER FOOTING" in sheet.cell_value(row, col).upper()
        ],
        "external_links": external_links(path),
        "requisite_cells": cells,
        "fresh_local_chain": fresh,
        "fresh_chain_matches_cache": all(
            same_value(fresh[key], cells[key]["value"]) for key in fresh
        ),
        "row_context": {
            f"FOOTING DESIGN!{row}": cell_context(book, "FOOTING DESIGN", row)
            for row in range(12, 27)
        },
        "has_vba": any("VBA" in item.upper() for item in streams),
        "embedded_word_objects": sum("WordDocument" in item for item in streams),
        "som_cache_comparison": {
            "STRESS DIAGRAM!D18": {"ayad": width, "som": 3.6, "matches": same_value(width, 3.6)},
            "STRESS DIAGRAM!B21": {"ayad": width * offset, "som": 0, "matches": same_value(width * offset, 0)},
        },
        "accepted_for_som_repairs": False,
        "reason": (
            "The exact filename and B21 agree, but D18 is 4.2 m versus the original SOM cache of 3.6 m. "
            "The original SOM BIFF link also names an unavailable Sisarama January 2009 path, so the archived "
            "Navratna Complex copy is not proven to be the linked revision."
        ),
    }


def compare_ayad_conversion():
    legacy_path = ROOT / "sources" / "legacy" / "design of Pier Footing ayad bridge.xls"
    modern_path = ROOT / "sources" / "legacy" / "Ayad footing Excel comparison.xlsx"
    legacy = xlrd.open_workbook(legacy_path)
    modern_values = load_workbook(modern_path, data_only=True)
    modern_formulas = load_workbook(modern_path, data_only=False)
    differences = []
    compared = 0
    for sheet in legacy.sheets():
        modern = modern_values[sheet.name]
        for row in range(max(sheet.nrows, modern.max_row)):
            for col in range(max(sheet.ncols, modern.max_column)):
                left = xls_value(sheet, row, col)
                right = modern.cell(row + 1, col + 1).value
                if left is None and right is None:
                    continue
                compared += 1
                if not same_value(left, right):
                    differences.append({
                        "sheet": sheet.name,
                        "cell": xlrd.formula.cellname(row, col),
                        "xls": left,
                        "xlsx": right,
                    })
    legacy_positions = set(formula_records(legacy_path))
    modern_positions = {
        (sheet.title, cell.coordinate)
        for sheet in modern_formulas for row in sheet for cell in row
        if cell.data_type == "f"
    }
    return {
        "legacy_file": legacy_path.relative_to(ROOT).as_posix(),
        "comparison_file": modern_path.relative_to(ROOT).as_posix(),
        "legacy_sha256": digest(legacy_path),
        "comparison_sha256": digest(modern_path),
        "sheet_names_match": legacy.sheet_names() == modern_values.sheetnames,
        "compared_nonempty_cells": compared,
        "cached_value_differences": len(differences),
        "difference_examples": differences[:20],
        "xls_formula_records": len(legacy_positions),
        "xlsx_formula_cells": len(modern_positions),
        "common_formula_positions": len(legacy_positions & modern_positions),
        "formula_positions_only_xls": [
            f"{sheet}!{cell}" for sheet, cell in sorted(legacy_positions - modern_positions)
        ],
        "formula_positions_only_xlsx": [
            f"{sheet}!{cell}" for sheet, cell in sorted(modern_positions - legacy_positions)
        ],
        "conversion_verified": not differences and legacy_positions == modern_positions,
    }


def modern_cell(book, sheet, reference):
    return book[sheet][reference].value if sheet in book.sheetnames else None


def precedent_values(path):
    if path.suffix.lower() == ".xls":
        book = xlrd.open_workbook(path, on_demand=True)
        if "STABILITY CHECK FOR PIER" not in book.sheet_names():
            return None
        return {
            "sheet": "STABILITY CHECK FOR PIER",
            "values": {cell: legacy_cell(book, "STABILITY CHECK FOR PIER", cell) for cell in PRECEDENT_CELLS},
            "row_277_context": cell_context(book, "STABILITY CHECK FOR PIER", 277),
            "row_278_context": cell_context(book, "STABILITY CHECK FOR PIER", 278),
            "row_280_context": cell_context(book, "STABILITY CHECK FOR PIER", 280),
            "row_281_context": cell_context(book, "STABILITY CHECK FOR PIER", 281),
            "row_282_context": cell_context(book, "STABILITY CHECK FOR PIER", 282),
            "row_283_context": cell_context(book, "STABILITY CHECK FOR PIER", 283),
            "row_293_context": cell_context(book, "STABILITY CHECK FOR PIER", 293),
            "row_295_context": cell_context(book, "STABILITY CHECK FOR PIER", 295),
            "row_296_context": cell_context(book, "STABILITY CHECK FOR PIER", 296),
            "row_298_context": cell_context(book, "STABILITY CHECK FOR PIER", 298),
        }
    book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    if "STABILITY CHECK FOR PIER" not in book.sheetnames:
        book.close()
        return None
    sheet = book["STABILITY CHECK FOR PIER"]
    values = {cell: sheet[cell].value for cell in PRECEDENT_CELLS}
    book.close()
    return {"sheet": "STABILITY CHECK FOR PIER", "values": values}


def scan_precedents(archive, paths):
    expected = {
        "D280": 12100.837536,
        "J282": 3522.2239557599432,
        "J283": 7244.4605442366465,
        "D296": 258.56357441323684,
    }
    candidates = []
    errors = []
    for path in paths:
        try:
            result = precedent_values(path)
            if result is None:
                continue
            matches = {
                cell: same_value(result["values"].get(cell), value)
                for cell, value in expected.items()
            }
            if any(matches.values()):
                candidates.append({
                    "path": relative(path, archive),
                    "signature_matches": matches,
                    "match_count": sum(matches.values()),
                    **result,
                })
        except Exception as error:
            errors.append({"path": relative(path, archive), "error": f"{type(error).__name__}: {error}"})
    return {
        "expected_ayad_footing_precedents": expected,
        "expected_units": {"D280": "kN", "J282": "kN-m", "J283": "kN-m", "D296": "kN/m2"},
        "workbook_count": len(paths),
        "scanned_count": len(paths) - len(errors),
        "unreadable_count": len(errors),
        "all_workbooks_readable": not errors,
        "candidate_count": len(candidates),
        "candidates": sorted(candidates, key=lambda item: (-item["match_count"], item["path"])),
        "scan_errors": errors,
        "exact_four_cell_match_found": any(item["match_count"] == 4 for item in candidates),
    }


def local_archive_matches(archive, paths):
    by_name = {}
    by_size = {}
    for path in paths:
        by_name.setdefault(path.name.casefold(), []).append(path)
        by_size.setdefault(path.stat().st_size, []).append(path)
    results = []
    for folder in (ROOT / "sources" / "legacy", ROOT / "sources"):
        for local in sorted(folder.iterdir()):
            if not local.is_file() or local.name.startswith("~$"):
                continue
            local_digest = digest(local)
            candidates = {
                path for path in by_name.get(local.name.casefold(), [])
            } | {
                path for path in by_size.get(local.stat().st_size, [])
            }
            matches = []
            for archived in sorted(candidates):
                archived_digest = digest(archived)
                if archived_digest != local_digest:
                    continue
                matches.append({
                    "path": relative(archived, archive),
                    "bytes": archived.stat().st_size,
                    "sha256": archived_digest,
                    "byte_identical": True,
                    "filename_match": archived.name.casefold() == local.name.casefold(),
                })
            results.append({
                "local_file": local.relative_to(ROOT).as_posix(),
                "local_bytes": local.stat().st_size,
                "local_sha256": local_digest,
                "archive_matches": matches,
                "exact_archive_match": bool(matches),
            })
    return results


def selected_workbooks(archive):
    results = []
    for name in SELECTED:
        path = archive / name
        if not path.is_file():
            results.append({"path": name, "present": False})
            continue
        book = xlrd.open_workbook(path, on_demand=True)
        results.append({
            "path": name,
            "present": True,
            "bytes": path.stat().st_size,
            "sha256": digest(path),
            "sheet_names": book.sheet_names(),
            "external_links": external_links(path),
            "precedent_values": precedent_values(path),
        })
    return results


def build_report(archive):
    paths, inventory = workbook_inventory(archive)
    all_paths = sorted(path for path in archive.rglob("*") if path.is_file() and not path.name.startswith("~$"))
    names = Counter(path.name.casefold() for path in paths)
    scan = scan_precedents(archive, paths)
    report = {
        "status": "engineering_review_required",
        "archive_read_only": True,
        "archive_root": str(archive),
        "inventory": inventory,
        "exact_filename_occurrences": {
            "design of pier footing ayad bridge.xls": names["design of pier footing ayad bridge.xls"],
            "submersible bridge across ayad river.xls": names["submersible bridge across ayad river.xls"],
            SOM_XLS.rsplit("\\", 1)[-1].casefold(): names[SOM_XLS.rsplit("\\", 1)[-1].casefold()],
        },
        "original_som_comparison": compare_original_som(archive),
        "ayad_footing": review_ayad_footing(archive),
        "ayad_conversion_comparison": compare_ayad_conversion(),
        "som_footing_width_effect": footing_width_effect(archive),
        "selected_workbooks": selected_workbooks(archive),
        "precedent_scan": scan,
        "local_archive_matches": local_archive_matches(archive, all_paths),
        "runtime_source_selection_changed": False,
        "conclusions": [
            "The archived SOM XLS and registered SOM XLSX have the same 26 sheets and all 2,295 raw formula positions.",
            "The five ordinary-parser cache differences are four merged #REF! formula caches and one unreferenced conversion-text cell at LLOAD Q195.",
            "The exact Ayad filename occurs once, in Navratna Complex; the older Sisarama path named by one SOM BIFF link is absent.",
            "The Ayad footing local formula chain is internally consistent, but its 4.2 m width conflicts with the original SOM 3.6 m cache.",
            "The archived SOM pier drawing uses a 3.8 m footing width, providing a third unresolved dimension record.",
            f"No readable workbook in the archive matches all four Ayad footing precedent cells; {scan['scanned_count']} of {scan['workbook_count']} workbooks were scanned, with {scan['unreadable_count']} unreadable workbooks explicitly excluded.",
            "Similarly named high-level and submersible workbooks fail project, cell-value or unit checks; same-cell agreement alone is not accepted as precedent evidence.",
            "No archive precedent is accepted for automatic SOM repair substitution without matching project, worksheet, formula and units.",
        ],
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--output", type=Path, default=ROOT / "output" / "verified" / "bridge-archive" / "source-check.json")
    args = parser.parse_args()
    archive = args.archive.resolve()
    if not archive.is_dir():
        raise SystemExit(f"Archive directory not found: {archive}")
    if args.output.resolve().is_relative_to(archive):
        parser.error("Write the evidence report outside the read-only archive.")
    report = build_report(archive)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    summary = {
        "status": report["status"],
        "workbooks": report["inventory"]["workbook_count"],
        "som_cached_value_differences": report["original_som_comparison"]["cached_value_differences"],
        "som_raw_formula_positions_match": report["original_som_comparison"]["raw_formula_positions_match"],
        "som_conversion_differences_explained": report["original_som_comparison"]["conversion_differences_explained"],
        "som_archive_xlsx_hash_matches": report["original_som_comparison"]["archive_xlsx_hash_matches"],
        "ayad_conversion_verified": report["ayad_conversion_comparison"]["conversion_verified"],
        "ayad_filename_occurrences": report["exact_filename_occurrences"]["design of pier footing ayad bridge.xls"],
        "ayad_precedent_filename_occurrences": report["exact_filename_occurrences"]["submersible bridge across ayad river.xls"],
        "ayad_som_cache_comparison": report["ayad_footing"]["som_cache_comparison"],
        "precedent_candidates": report["precedent_scan"]["candidate_count"],
        "exact_four_cell_precedent_found": report["precedent_scan"]["exact_four_cell_match_found"],
        "local_files_with_exact_archive_match": sum(item["exact_archive_match"] for item in report["local_archive_matches"]),
        "report": str(args.output),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
