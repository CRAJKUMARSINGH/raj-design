"""Read lookup tables and structural data from the Kherwara archive."""
import xlrd
from pathlib import Path

src = Path(r"E:\BRIDGE DESIGN\KHERWARA BRIDGE\Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER 1.xls")
wb = xlrd.open_workbook(src)

def safe_cell(ws, r, c):
    if r >= ws.nrows or c >= ws.ncols:
        return None, None
    return ws.cell_type(r, c), ws.cell_value(r, c)

def dump_range(sheet_name, r0, r1, c0, c1, label=""):
    ws = wb.sheet_by_name(sheet_name)
    r1 = min(r1, ws.nrows)
    c1 = min(c1, ws.ncols)
    if label:
        print(f"\n=== {sheet_name} {label} rows {r0+1}-{r1} cols {c0+1}-{c1} ===")
    for r in range(r0, r1):
        row_data = []
        for c in range(c0, c1):
            ct, cv = safe_cell(ws, r, c)
            if ct in (1, 2) and str(cv).strip():
                row_data.append(f"{chr(65+c) if c<26 else 'A'+chr(65+c-26)}{r+1}={cv!r}")
        if row_data:
            print("  " + "  ".join(row_data[:10]))

# LLOAD span lookup table: cols AA=26, AB=27, AC=28, rows 27-39
dump_range("LLOAD", 26, 40, 26, 30, "span lookup AA27:AC39")

# LLOAD named constants
ws_ll = wb.sheet_by_name("LLOAD")
print("\n=== LLOAD key archived values ===")
for r, c, label in [
    (5,2,'Rb(C6)'), (6,2,'Rc(C7)'), (24,2,'span(C25)'), (32,8,'Rg(I33)'),
    (27,8,'I28/ClassA_reaction'), (28,8,'I29/ClassA_ra'), (30,8,'I31/sum'),
    (31,8,'I32/braking_force'), (36,8,'I37/design_horiz'),
    (59,8,'I60/ClassAA_reaction'), (60,8,'I61/ClassAA_ra'), (62,8,'I63/sum'),
    (84,8,'I85/2ClassA_max'), (107,8,'I108/90pct_3ClassA'), (131,8,'I132/90pct_mix'),
    (169,8,'I170/70R'), (200,8,'I201/70R_plus_A'),
]:
    ct, cv = safe_cell(ws_ll, r, c)
    if ct in (1, 2):
        print(f"  {label}: {cv!r}")

# loadsumm key values
ws_ls = wb.sheet_by_name("loadsumm ")
print("\n=== loadsumm archived reactions (all cases) ===")
# Row 5-9 = cases 1-5 for Class 70R, ClassA etc
for r in range(4, 10):
    row_data = []
    for c in range(0, 10):
        ct, cv = safe_cell(ws_ls, r, c)
        if ct in (1, 2) and str(cv).strip():
            row_data.append(f"{chr(65+c)}{r+1}={cv!r}")
    if row_data:
        print("  " + "  ".join(row_data[:8]))
# Row 13-18 = 70R wheeled and other cases
for r in range(12, 18):
    row_data = []
    for c in range(0, 10):
        ct, cv = safe_cell(ws_ls, r, c)
        if ct in (1, 2) and str(cv).strip():
            row_data.append(f"{chr(65+c)}{r+1}={cv!r}")
    if row_data:
        print("  " + "  ".join(row_data[:8]))

# LL-ABSTRACT governing values
ws_la = wb.sheet_by_name("LL-ABSTRACT")
print("\n=== LL-ABSTRACT governing reactions ===")
dump_range("LL-ABSTRACT", 0, 15, 0, 12, "")

# Pier Cap LL tracked vehicle: reaction calculations
print("\n=== Pier Cap LL: tracked vehicle reaction summary ===")
ws_pcc = wb.sheet_by_name("Pier Cap LL tracked vehicle")
for r in range(55, 95):
    row_data = []
    for c in range(0, 10):
        ct, cv = safe_cell(ws_pcc, r, c)
        if ct in (1, 2) and str(cv).strip():
            row_data.append(f"{chr(65+c)}{r+1}={cv!r}")
    if row_data:
        print("  " + "  ".join(row_data[:8]))

# loadsumm G6-G9 external links
print("\n=== loadsumm G6-G9 (external link values) ===")
for r in range(5, 10):
    for c in range(0, 10):
        ct, cv = safe_cell(ws_ls, r, c)
        if ct in (1, 2) and str(cv).strip():
            print(f"  {chr(65+c)}{r+1}(type{ct})={cv!r}")
