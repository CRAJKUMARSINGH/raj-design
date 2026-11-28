"""Read Chitorgarh PWD project data: abutment types, estimate, PDFs."""
import sys
sys.path.insert(0, '.')
from pathlib import Path
import openpyxl
from pypdf import PdfReader

CHIT = Path(r"E:\BRIDGE DESIGN\CHITORGARH PWD")
BEDACH = CHIT / "bedach bridge"
DISPATCH = BEDACH / "DISPATCH 21 NOV 2025"
DISPATCH2 = CHIT / "DISPATCH 06 JAN 2026"

# ── 1. Base estimate ──────────────────────────────────────────────────────
print("=== INTALI BHADSODA BASE ESTIMATE ===")
wb = openpyxl.load_workbook(CHIT / "Intali BHadsoda New.xlsx", read_only=True, data_only=True)
for sname in ["Bridge Berrruch Revised", "Bridge Viroli Revised"]:
    if sname not in wb.sheetnames:
        print(f"  Sheet {sname!r} not found")
        continue
    ws = wb[sname]
    print(f"\n--- {sname} ---")
    for i, row in enumerate(ws.iter_rows(min_row=1, max_row=100, values_only=True)):
        vals = [str(v)[:40] if v is not None else "" for v in row]
        vals = [v for v in vals if v.strip()]
        if vals:
            print(f"  R{i+1}: {vals[:6]}")
wb.close()

# ── 2. Bar bending schedules ──────────────────────────────────────────────
print("\n=== BAR BENDING SCHEDULES ===")
for xls_path in BEDACH.glob("*.xls"):
    try:
        import xlrd
        wb2 = xlrd.open_workbook(str(xls_path))
        print(f"\n{xls_path.name}: sheets={wb2.sheet_names()}")
        for sn in wb2.sheet_names():
            ws2 = wb2.sheet_by_name(sn)
            print(f"  {sn}: {ws2.nrows}r x {ws2.ncols}c")
            for r in range(min(20, ws2.nrows)):
                row_vals = []
                for c in range(min(10, ws2.ncols)):
                    ct = ws2.cell_type(r, c)
                    cv = ws2.cell_value(r, c)
                    if ct in (1, 2) and str(cv).strip():
                        row_vals.append(str(cv)[:20])
                if row_vals:
                    print(f"    R{r+1}: {row_vals[:6]}")
    except Exception as e:
        print(f"  {xls_path.name}: ERROR {e}")

# ── 3. PDFs from dispatch folders ─────────────────────────────────────────
print("\n=== PDFs IN DISPATCH FOLDERS ===")
for pdf_dir in [DISPATCH, DISPATCH2]:
    if not pdf_dir.exists():
        continue
    for pdf_path in sorted(pdf_dir.glob("*.pdf")):
        try:
            reader = PdfReader(str(pdf_path))
            print(f"\n{pdf_path.name}: {len(reader.pages)} pages")
            for i, page in enumerate(reader.pages[:4]):
                text = page.extract_text() or ""
                first = next((l.strip() for l in text.splitlines() if l.strip()), "(no text)")
                print(f"  p{i+1}: {first[:80]}")
        except Exception as e:
            print(f"  {pdf_path.name}: {e}")

# ── 4. Main abutment design PDFs ──────────────────────────────────────────
print("\n=== ABUTMENT DESIGN PDFs ===")
for pdf_name in ["ABUTMENT DESIGN CORRECTION.pdf", "ABUT_BEDACH01.pdf", "ABUT_BEDACH02.pdf",
                  "cantilever abutment DETAILS 01.pdf", "cantilever abutment DETAILS 02.pdf",
                  "WINGWALL.pdf", "DIRT WALL.pdf", "FOOTING REINFORCEMEN.pdf"]:
    for base in [BEDACH, DISPATCH, DISPATCH2, CHIT]:
        pdf_path = base / pdf_name
        if pdf_path.exists():
            try:
                reader = PdfReader(str(pdf_path))
                print(f"\n{pdf_name}: {len(reader.pages)} pages")
                for i, page in enumerate(reader.pages[:3]):
                    text = page.extract_text() or ""
                    lines = [l.strip() for l in text.splitlines() if l.strip()][:5]
                    for l in lines:
                        print(f"  p{i+1}: {l[:100]}")
            except Exception as e:
                print(f"  {pdf_name}: {e}")
            break
