"""Verify and compare locally approved bridge workbook evidence."""

import argparse
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import shutil

from openpyxl import load_workbook
from openpyxl.utils.cell import coordinate_to_tuple
import xlrd

from bedach_issue import compare_bbs
from code_junction_check import formula_records, same_value, xls_value

ROOT = Path(__file__).resolve().parent
APPROVED = ROOT / "sources" / "archive" / "approved"
COMPARISON_WORKBOOKS = {
    71: ROOT / "sources/legacy/plus Stability Analysis HIGH LEVEL BRIDGE - BEDACH.xlsx",
    132: ROOT / "sources/legacy/Stability Analysis SUBMERSIBLE BRIDGE ACROSS LARATHI SOM RIVER.xlsx",
}


def verified_xls(approved_dir: Path, relative_path: str, expected_sha256: str) -> "xlrd.Book":
    """Open an XLS workbook only after verifying its SHA-256.

    Parameters
    ----------
    approved_dir:
        Absolute path to the approved archive directory (trust boundary).
    relative_path:
        Path to the workbook, relative to *approved_dir*.
    expected_sha256:
        Lower-case hex SHA-256 that the file must match before it is opened.

    Returns
    -------
    xlrd.Book
        The opened workbook (``on_demand=True``).

    Raises
    ------
    ValueError
        If *relative_path* resolves outside *approved_dir*, or if the
        computed SHA-256 does not equal *expected_sha256*.
    """
    approved_dir = Path(approved_dir).resolve()
    path = (approved_dir / relative_path).resolve()
    if not path.is_relative_to(approved_dir):
        raise ValueError(
            f"Path {relative_path!r} resolves outside approved_dir {approved_dir}"
        )
    actual = sha256(path.read_bytes()).hexdigest()
    if actual != expected_sha256:
        raise ValueError(
            f"Hash mismatch for {relative_path}: expected {expected_sha256}, got {actual}"
        )
    return xlrd.open_workbook(path, on_demand=True)


def verified_xlsx(approved_dir: Path, relative_path: str, expected_sha256: str):
    """Open an XLSX workbook only after verifying its SHA-256.

    Parameters
    ----------
    approved_dir:
        Absolute path to the approved archive directory (trust boundary).
    relative_path:
        Path to the workbook, relative to *approved_dir*.
    expected_sha256:
        Lower-case hex SHA-256 that the file must match before it is opened.

    Returns
    -------
    openpyxl.Workbook
        Read-only, data-only workbook (``keep_links=False``).

    Raises
    ------
    ValueError
        If *relative_path* resolves outside *approved_dir*, or if the
        computed SHA-256 does not equal *expected_sha256*.
    """
    approved_dir = Path(approved_dir).resolve()
    path = (approved_dir / relative_path).resolve()
    if not path.is_relative_to(approved_dir):
        raise ValueError(
            f"Path {relative_path!r} resolves outside approved_dir {approved_dir}"
        )
    actual = sha256(path.read_bytes()).hexdigest()
    if actual != expected_sha256:
        raise ValueError(
            f"Hash mismatch for {relative_path}: expected {expected_sha256}, got {actual}"
        )
    return load_workbook(path, read_only=True, data_only=True, keep_links=False)


def check_register(directory):
    directory = directory.resolve()
    groups = json.loads((directory / "register.json").read_text(encoding="utf-8-sig"))
    sources = {}
    for group in groups:
        for entry in group["sources"]:
            path = (directory / entry["path"]).resolve()
            source_id = entry["id"]
            if source_id in sources or not path.is_relative_to(directory):
                raise ValueError(f"Invalid archive entry {source_id}")
            # Reuse the named helpers so hash verification is centralised.
            if path.suffix.casefold() == ".xls":
                try:
                    book = verified_xls(directory, entry["path"], entry["sha256"])
                except ValueError as exc:
                    raise ValueError(f"Source hash mismatch for archive entry {source_id}") from exc
                try:
                    names = book.sheet_names()
                finally:
                    book.release_resources()
            elif path.suffix.casefold() == ".xlsx":
                try:
                    book = verified_xlsx(directory, entry["path"], entry["sha256"])
                except ValueError as exc:
                    raise ValueError(f"Source hash mismatch for archive entry {source_id}") from exc
                try:
                    names = book.sheetnames
                finally:
                    book.close()
            else:
                raise ValueError(f"Unsupported workbook format for archive entry {source_id}")
            missing = set(entry["selected_sheets"]) - set(names)
            if missing:
                raise ValueError(f"Missing sheets in archive entry {source_id}: {sorted(missing)}")
            sources[source_id] = (path, entry, group["group"])
    return sources


def compare_selected_sheets(legacy_path, modern_path, requested):
    legacy = xlrd.open_workbook(legacy_path)
    modern_values = load_workbook(modern_path, read_only=True, data_only=True, keep_links=False)
    try:
        modern_formulas = load_workbook(modern_path, read_only=True, keep_links=False)
        try:
            legacy_by_sheet = defaultdict(set)
            for sheet, coordinate in formula_records(legacy_path):
                legacy_by_sheet[sheet].add(coordinate_to_tuple(coordinate))
            result = []
            for name in requested:
                if name not in modern_values:
                    result.append({"sheet": name, "status": "absent_from_comparison_workbook"})
                    continue
                old_sheet = legacy.sheet_by_name(name)
                old_values = {}
                for row in range(old_sheet.nrows):
                    for col in range(old_sheet.ncols):
                        value = xls_value(old_sheet, row, col)
                        if value is not None:
                            old_values[row + 1, col + 1] = value
                new_values = {
                    (cell.row, cell.column): cell.value
                    for row in modern_values[name].iter_rows() for cell in row
                    if cell.value is not None
                }
                new_formulas = {
                    (cell.row, cell.column)
                    for row in modern_formulas[name].iter_rows() for cell in row if cell.data_type == "f"
                }
                old_formulas = legacy_by_sheet[name]
                coordinates = old_values.keys() | new_values.keys()
                result.append({
                    "sheet": name,
                    "stored_cells_compared": len(coordinates),
                    "stored_value_differences": sum(
                        not same_value(old_values.get(key), new_values.get(key)) for key in coordinates
                    ),
                    "xls_formula_coordinates": len(old_formulas),
                    "xlsx_formula_coordinates": len(new_formulas),
                    "shared_formula_coordinates": len(old_formulas & new_formulas),
                    "status": "comparison_requires_engineering_review",
                })
            return result
        finally:
            modern_formulas.close()
    finally:
        modern_values.close()
        legacy.release_resources()


def generate_archive_audit(directory, outputs):
    sources = check_register(directory)
    ist = timezone(timedelta(hours=5, minutes=30))
    when = datetime.now(ist)
    while True:
        run = outputs / f"{when:%Y-%m-%d_%H%M%S}_IST_approved-workbook-evidence"
        try:
            run.mkdir(parents=True)
            break
        except FileExistsError:
            when += timedelta(seconds=1)
    inputs, out = run / "input", run / "output"
    shutil.copytree(directory, inputs / "approved")
    out.mkdir()
    comparisons = []
    for source_id, comparison in COMPARISON_WORKBOOKS.items():
        path, entry, _ = sources[source_id]
        shutil.copy2(comparison, inputs / comparison.name)
        comparisons.append({
            "id": source_id,
            "comparison": comparison.name,
            "comparison_sha256": sha256(comparison.read_bytes()).hexdigest(),
            "sheets": compare_selected_sheets(path, comparison, entry["selected_sheets"]),
        })
    schedules = compare_bbs(sources[65][0].read_bytes(), sources[68][0].read_bytes())
    audit = {
        "status": "engineering_review_required",
        "sources": [
            {"id": entry["id"], "group": group, "path": entry["path"], "sha256": entry["sha256"],
             "selected_sheets": entry["selected_sheets"], "status": "hash_and_sheet_names_verified"}
            for _, entry, group in sources.values()
        ],
        "cached_value_and_formula_coordinate_comparisons": comparisons,
        "bedach_bbs_working_vs_dispatch": schedules,
        "comparison_scope": "Stored values and formula cell positions only. No recalculation or formula equivalence verdict.",
    }
    (out / "audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
    return run


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=APPROVED)
    parser.add_argument("--outputs", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    print(generate_archive_audit(args.archive, args.outputs))
