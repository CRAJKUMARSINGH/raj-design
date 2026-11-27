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



def anchorage_capacity_check(bar_dia_mm: float, n_bars: int, n_spans: int,
                              fy_mpa: float = 415.0, yield_strength_coeff: float = 0.785) -> dict:
    """
    Anchorage capacity check using archived SOM coefficient.

    Uses coefficient 0.785 (Deck Anchorage!E33) to compute bar area, matching the
    legacy workbook. The gross-area vs net-area issue is documented as CONF-03.
    # Source: SOM Deck Anchorage!E33, M33, H35
    Not certified for construction use.
    """
    if not all(isfinite(v) and v > 0 for v in (bar_dia_mm, fy_mpa, yield_strength_coeff)):
        raise ValueError("Bar diameter, fy and coefficient must be positive and finite.")
    if not isinstance(n_bars, int) or n_bars <= 0:
        raise ValueError("n_bars must be a positive integer.")
    if not isinstance(n_spans, int) or n_spans <= 0:
        raise ValueError("n_spans must be a positive integer.")
    # Area using archived coefficient: A = coeff × d²/4  # Source: Deck Anchorage!E33
    bar_area_mm2 = yield_strength_coeff * bar_dia_mm ** 2 / 4
    # Capacity per bar: A × fy / 1000 (kN)  # Source: Deck Anchorage!M33
    bar_capacity_kn = round(bar_area_mm2 * fy_mpa / 1000, 2)
    total_capacity_kn = round(bar_capacity_kn * n_bars, 2)
    # Uplift bars estimate: n_spans × n_bars (from SOM uplift area factor F9 = C18 = n_spans)
    uplift_bars_estimate = n_spans * n_bars
    total_uplift_capacity_kn = round(bar_capacity_kn * uplift_bars_estimate, 2)
    # Gross circular area for reference
    from math import pi
    gross_area_mm2 = pi * bar_dia_mm ** 2 / 4
    return {
        "bar_dia_mm": bar_dia_mm,
        "bar_area_mm2": round(bar_area_mm2, 2),
        "gross_circular_area_mm2": round(gross_area_mm2, 2),
        "area_coefficient": yield_strength_coeff,
        "fy_mpa": fy_mpa,
        "bar_capacity_kn": bar_capacity_kn,
        "n_bars": n_bars,
        "total_capacity_kn": total_capacity_kn,
        "n_spans": n_spans,
        "uplift_bars_estimate": uplift_bars_estimate,
        "total_uplift_capacity_kn": total_uplift_capacity_kn,
        "basis": (
            "Archived coefficient 0.785 from Deck Anchorage!E33. "
            "CONF-03: 0.785 vs π/4 ≈ 0.7854. "
            "Engineering review required for effective bar area. "
            "Source: SOM Deck Anchorage worksheet."
        ),
        "status": "engineering_review_required",
    }
