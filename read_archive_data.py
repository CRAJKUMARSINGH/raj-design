"""Read constant data from LLOAD, Pier Cap LL and STEEL sheets in Kherwara archive XLS."""
import xlrd
from pathlib import Path

src = Path(r"E:\BRIDGE DESIGN\KHERWARA BRIDGE\Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER 1.xls")
wb = xlrd.open_workbook(src, formatting_info=False)

def dump_sheet(sheet_name, max_rows=None):
    ws = wb.sheet_by_name(sheet_name)
    rows = ws.nrows if max_rows is None else min(ws.nrows, max_rows)
    print(f"\n=== {sheet_name} constants (rows 1-{rows}) ===")
    for r in range(rows):
        row_data = []
        for c in range(ws.ncols):
            ct = ws.cell_type(r, c)
            cv = ws.cell_value(r, c)
            if ct in (1, 2) and str(cv).strip():  # text or number
                row_data.append(f"{chr(65+c)}{r+1}={cv!r}")
        if row_data:
            print("  " + "  ".join(row_data[:8]))

# LLOAD: show named ranges, span lookup tables, load tables
dump_sheet("LLOAD", 50)

# Pier Cap LL tracked vehicle: show input data
dump_sheet("Pier Cap LL tracked vehicle", 100)

# STEEL IN PIER rows 25-100 (reinforcement design)
ws = wb.sheet_by_name("STEEL IN PIER")
print("\n=== STEEL IN PIER constants rows 25-100 ===")
for r in range(24, min(100, ws.nrows)):
    row_data = []
    for c in range(ws.ncols):
        ct = ws.cell_type(r, c)
        cv = ws.cell_value(r, c)
        if ct in (1, 2) and str(cv).strip():
            row_data.append(f"{chr(65+c)}{r+1}={cv!r}")
    if row_data:
        print("  " + "  ".join(row_data[:8]))

# DIRT WALL REINFORCEMENT input data
dump_sheet("DIRT WALL REINFORCEMENT", 60)
