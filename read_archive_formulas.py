"""Read all formula records from the Kherwara archive XLS for untraced sections."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from code_junction_check import formula_records

SRC = Path(r"E:\BRIDGE DESIGN\KHERWARA BRIDGE\Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER 1.xls")

UNTRACED = [
    "STEEL IN FLARED  PIER BASE ",
    "STEEL IN PIER",
    "LLOAD",
    "loadsumm ",
    "LL-ABSTRACT",
    "Pier Cap LL tracked vehicle",
    "Pier Cap",
    "DIRT WALL REINFORCEMENT",
    "DIRT DirectLoad_BM",
    "DIRT LL_BM",
    "STEEL IN ABUTMENT",
    "Abutment Cap",
    "DIRT WALL REINFORCEMENT",
]

records = formula_records(SRC)
print("Total formula records in Kherwara XLS:", len(records))

for sheet_name in UNTRACED:
    sheet_recs = sorted(
        [(cell, rec) for (sn, cell), rec in records.items() if sn == sheet_name]
    )
    if not sheet_recs:
        print("\n=== " + sheet_name + ": 0 formulas (may use cached values only) ===")
        continue
    print("\n=== " + sheet_name + " (" + str(len(sheet_recs)) + " formulas) ===")
    for cell, rec in sheet_recs:
        formula = rec.get("formula", "")
        result = rec.get("result", "")
        print("  " + cell + ": " + str(formula) + "  [=" + str(result) + "]")
