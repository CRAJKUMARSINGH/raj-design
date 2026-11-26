"""Arithmetic and input checks for the archived SOM deck anchorage."""

from math import isfinite, pi

from hydraulics import decimal_round


def review_som_anchorage(book):
    sheet = book["Deck Anchorage"]
    diameter, stress, coefficient, count, drag = (
        sheet[cell].value for cell in ("C31", "C32", "E33", "C34", "M29"))
    values = (diameter, stress, coefficient, count, drag)
    if not all(type(value) in (int, float) and isfinite(value) and value > 0 for value in values):
        raise ValueError("Anchorage arithmetic requires positive source values.")
    archive_area = coefficient * diameter**2 / 4
    legacy_per_bar = decimal_round(archive_area * stress / 1000, away=True)
    legacy_total = legacy_per_bar * count
    results = {
        "legacy_per_bar_kn": (legacy_per_bar, "M33"),
        "legacy_total_kn": (legacy_total, "H35"),
        "legacy_ratio": (decimal_round(legacy_total / drag, away=True), "H36"),
    }
    return {
        "comparisons": {name: {"named": value, "workbook": sheet[cell].value,
                               "cell": f"{sheet.title}!{cell}"}
                        for name, (value, cell) in results.items()},
        "archived_area_expression_mm2": archive_area,
        "gross_circular_area_mm2": pi * diameter**2 / 4,
        "area_coefficient_reference": "Deck Anchorage!E33",
        "uplift_area_factor": {
            "cell": "Deck Anchorage!F9", "value": sheet["F9"].value,
            "source": "afflux calculation!C18", "source_meaning": "Number of spans",
        },
        "status": "engineering_review_required",
        "basis": "Legacy arithmetic uses the archived coefficient. Confirm the effective bar area, "
                 "uplift width and load path against the original anchorage detail.",
    }
