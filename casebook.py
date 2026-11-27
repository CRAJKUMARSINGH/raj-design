"""Read project-identified precedent values from the preserved workbook set."""

from hashlib import sha256
from io import BytesIO
from math import isfinite

from integration import BEDACH_SOURCES, ROOT, SIRVAL, SOM
from project import CASE_LABELS
from workbook import load_source_workbook


PRECEDENTS = (
    ("som", SOM, "ON KHERWARA - JAWAS - SUVERI ROAD IN KM 9/000, ACROSS RIVER SOM"),
    ("sirval", SIRVAL, "HIGH LEVEL BRIDGE - ACROSS SIRVAL RIVER"),
    ("bedach-high", BEDACH_SOURCES["bedach-high"], "HIGH-LEVEL SKEW BRIDGE ACROSS BEDACH RIVER"),
    ("bedach-submersible", BEDACH_SOURCES["bedach-submersible"],
     "SUBMERSIBLE SKEW BRIDGE ACROSS BEDACH RIVER"),
)
PIER = "STABILITY CHECK FOR PIER"
FOOTING = "FOOTING DESIGN"
FIELDS = (
    ("Right effective span", PIER, 5, "RIGHT EFFECTIVE SPAN", "M", "m"),
    ("Pier spacing c/c", PIER, 6, "SPAN C/C OF PIERS", "M", "m"),
    ("High flood level", PIER, 8, "H.F.L.", "M", "m"),
    ("Deck level", PIER, 21, "DECK LEVEL OF THE BRIDGE", "M", "m"),
    ("Stress at footing shear-check section", FOOTING, 56,
     "Stress at the Section for Shear Check", "kN/m2", "kN/m²"),
)


def read_precedent(book, project_title):
    readings = []
    for label, name, row, source_label, source_unit, unit in FIELDS:
        sheet = book[name]
        title = sheet["A2"].value
        reference = f"{name}!E{row}"
        if not isinstance(title, str) or project_title not in title:
            raise ValueError(f"Project identity mismatch at {name}!A2.")
        if sheet[f"B{row}"].value != source_label or sheet[f"F{row}"].value != source_unit:
            raise ValueError(f"Worksheet label or units changed at {reference}.")
        value = sheet[f"E{row}"].value
        if type(value) not in (int, float) or not isfinite(value):
            raise ValueError(f"Archived number unavailable at {reference}.")
        readings.append({
            "quantity": label, "value": value, "unit": unit, "reference": reference,
            "source_label": f"{name}!B{row}", "unit_reference": f"{name}!F{row}",
            "worksheet_title": title,
        })
    return readings


def load_casebook():
    lines = (ROOT / "SOURCE-SHA256.txt").read_text(encoding="utf-8").splitlines()
    manifest = {path: digest for digest, path in (line.split(maxsplit=1) for line in lines if line.strip())}
    records = []
    for case, path, title in PRECEDENTS:
        payload = path.read_bytes()
        digest = sha256(payload).hexdigest()
        relative = path.relative_to(ROOT).as_posix()
        if manifest.get(relative) != digest:
            raise ValueError(f"Source hash mismatch for {relative}.")
        with BytesIO(payload) as buffer:
            book = load_source_workbook(buffer, data_only=True)
            try:
                readings = read_precedent(book, title)
            finally:
                book.close()
        records.append({
            "case": CASE_LABELS[case], "file": relative, "sha256": digest,
            "basis": "archived workbook values", "readings": readings,
        })
    return records
