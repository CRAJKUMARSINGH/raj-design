"""Verified Rajasthan PWD 2025-26 rates for the measured trial items."""

from decimal import Decimal

PDF = "PWD-Unified-Roads-and-Bridges-BSR-2025.pdf"
SHA256 = "18846b4fe32845847a1f8ff81034c6037989fec2d37cf2c37c62f40bd13e95b8"
EFFECTIVE = "2025-04-01"
LAST_DATE = "2026-03-31"
ROWS = {
    "11.4-v": ("Providing M25 reinforced concrete in open foundations", "Cum", "3940.00", 61, "R-45", "11.4 V"),
    "11.7": ("Supplying, fitting and placing HYSD reinforcement in foundation", "Tonne", "92000.00", 61, "R-45", "11.7"),
    "13.1-ii": ("Providing and laying M25 reinforced concrete in superstructure", "Cum", "4794.00", 66, "R-50", "13.1 II"),
}


def resolve_bsr_rate(code, estimate_date, currency):
    """Resolve an explicitly selected BSR code within its stated schedule year."""
    key = code.casefold()
    if currency != "INR" or not estimate_date or not EFFECTIVE <= estimate_date <= LAST_DATE:
        return None
    item = ROWS.get(key.removeprefix("raj-bsr:")) if key.startswith("raj-bsr:") else None
    if not item:
        return None
    description, printed_unit, printed_rate, page, printed_page, item_number = item
    rate = Decimal(printed_rate) / (1000 if printed_unit == "Tonne" else 1)
    return {
        "item_code": key, "description": description,
        "unit": "kg" if printed_unit == "Tonne" else "m3", "unit_rate": float(rate),
        "source": f"{PDF}, PDF page {page} ({printed_page}), item {item_number}",
        "source_pdf": PDF, "source_sha256": SHA256, "pdf_page": page, "printed_page": printed_page,
        "source_item": item_number, "printed_unit": printed_unit, "printed_rate_inr": printed_rate,
        "schedule_year": "2025-26", "effective_date": EFFECTIVE, "schedule_year_end": LAST_DATE,
        "applicability": "Rajasthan PWD road and bridge works other than NH and PMGSY",
    }
