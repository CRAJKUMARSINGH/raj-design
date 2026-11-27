"""Seed intake workbooks with preserved Chittorgarh BEDACH estimate evidence."""

from hashlib import sha256
from io import BytesIO
from math import ceil
import re

from openpyxl import load_workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, PatternFill

from bedach import numeric
from intake import PROJECT_FIELDS, template_bytes
from integration import BEDACH_SOURCES, ROOT
from workbook import load_source_workbook


SEED_CASES = {
    "bedach-high": ("High-level", "HIGH-LEVEL", "BED-HL"),
    "bedach-submersible": ("Submersible", "SUBMERSIBLE", "BED-SUB"),
}
RATE_UNITS = {
    "Cum": ("m3", 1), "Per Cum": ("m3", 1), "MT": ("kg", 1000),
    "Rmt": ("m", 1), "M": ("m", 1), "Per RM": ("m", 1),
    "Sqm": ("m2", 1), "Per Sqm": ("m2", 1), "Each": ("each", 1),
}


def bedach_seed_bytes(case):
    bridge_type, title_type, prefix = SEED_CASES[case]
    path = BEDACH_SOURCES[case]
    manifest = {key: digest for digest, key in (
        line.split(maxsplit=1) for line in (ROOT / "SOURCE-SHA256.txt").read_text(encoding="utf-8").splitlines()
        if line.strip()
    )}
    if sha256(path.read_bytes()).hexdigest() != manifest.get(path.relative_to(ROOT).as_posix()):
        raise ValueError("The BEDACH source workbook hash does not match the registered archive.")
    source = load_source_workbook(path, data_only=True)
    try:
        seed = load_workbook(BytesIO(template_bytes()))
        report, pier, note = source["Tech Report"], source["STABILITY CHECK FOR PIER"], source["TechNote"]
        title = f"DESIGN OF {title_type} SKEW BRIDGE ACROSS BEDACH RIVER"
        basis = " ".join(str(report["D41"].value).split())
        if report["D3"].value != title or pier["A2"].value != title or "PWD BSR Road 2022" not in basis:
            raise ValueError("The BEDACH project title or archived rate basis changed.")
        geometry = {key: pier[cell].value for key, cell in (
            ("hfl_m", "E8"), ("deck_m", "E21"), ("span_cc", "E6"),
        )}
        if not all(numeric(value) for value in geometry.values()):
            raise ValueError("Source geometry has an unavailable level or dimension.")
        deck_cell, note_span_cell = ("A11", "A18") if case == "bedach-high" else ("A12", "A19")
        deck = re.search(r"deck slabs each (\d+) mm wide", note[deck_cell].value or "")
        note_span = re.search(r"distance shall be (\d+) mm", note[note_span_cell].value or "")
        if not deck or not note_span or note["L8"].value != geometry["hfl_m"] or note["M8"].value != geometry["deck_m"]:
            raise ValueError("The BEDACH preamble does not corroborate the seeded geometry.")
        project = seed["Project"]
        values = {**geometry, "name": f"Chittorgarh BEDACH River - {bridge_type}", "bridge_type": bridge_type,
                  "deck_width_m": int(deck[1]) / 1000, "currency": "INR", "alignment": "Skew",
                  "spans": f"{geometry['span_cc']:.2f} m worksheet / {int(note_span[1]) / 1000:.2f} m notes"}
        for row, (_, key) in enumerate(PROJECT_FIELDS, 2):
            project.cell(row, 2).value = values.get(key)
        project["C8"] = "BEDACH rates are undated archive references. Add confirmed revision dates and an estimate date."
        project["C11"] = "Confirm the skew angle and the drawing convention before design."
        project["C6"] = "Confirm the selected abutment type for this project."
        project["C5"] = "Enter the applicable datum and its supporting survey reference."
        project["C7"] = f"TechNote {deck_cell} gives the overall deck slab width."
        project["C16"] = f"Confirm the revision. Stability E6 differs from TechNote {note_span_cell}."
        rates = seed["Unit Rates"]
        rates["E1"].comment = Comment(
            "The estimate cites Rajasthan PWD BSR Road 2022 without a verified effective date. "
            "Undated lines are excluded from price selection.",
            "RAJ-DESIGN",
        )
        abstract = source["Abstract"]
        description = ""
        for row in range(5, abstract.max_row + 1):
            code, text, quantity, rate, original_unit = (abstract[f"{col}{row}"].value for col in "ABCEF")
            if code is not None and isinstance(text, str):
                description = " ".join(text.split())
            if not numeric(quantity) or not numeric(rate):
                continue
            if original_unit not in RATE_UNITS or rate < 0 or not description:
                raise ValueError(f"Unexpected archived rate data at Abstract!E{row}.")
            unit, divisor = RATE_UNITS[original_unit]
            reference = f"{path.name} | Abstract!E{row}/F{row} | Rajasthan PWD BSR Road 2022"
            if divisor != 1:
                reference += f" | {rate:g} INR/{original_unit} converted to INR/{unit}"
            rates.append((f"{prefix}-{row:03}", description, unit, rate / divisor, None, reference))
            record = rates.max_row
            for cell in rates[record]:
                cell.alignment = Alignment(wrap_text=cell.column in (2, 6), vertical="top")
                if record % 2 == 0:
                    cell.fill = PatternFill("solid", fgColor="E9F4F5")
            rates.cell(record, 5).number_format = "yyyy-mm-dd"
            rates.row_dimensions[record].height = 16 * max(ceil(len(description) / 55),
                                                            ceil(len(reference) / 61), 2)
        rates.column_dimensions["B"].width = 62
        rates.column_dimensions["F"].width = 69
        if rates.max_row != 36:
            raise ValueError("The BEDACH archive rate register count changed.")
        stream = BytesIO()
        seed.save(stream)
        return stream.getvalue()
    finally:
        source.close()
