"""Named translations of selected SOM workbook calculations for comparison."""

from dataclasses import asdict, dataclass
from decimal import Decimal, ROUND_HALF_UP, ROUND_UP
from math import fsum, hypot, isfinite, sqrt


def decimal_round(value, places=2, away=False):
    return float(Decimal(str(value)).quantize(
        Decimal(1).scaleb(-places), rounding=ROUND_UP if away else ROUND_HALF_UP))


@dataclass(frozen=True)
class RiverSection:
    area_m2: float
    perimeter_m: float


def som_river_section(stations, hfl_m):
    """Legacy clipped-depth trapezoids, HYDRAULICS A6:G27."""
    if len(stations) < 2 or not isfinite(hfl_m):
        raise ValueError("A finite water level and at least two survey stations are required.")
    if not all(isfinite(x) and isfinite(level) for x, level in stations):
        raise ValueError("Survey stations must be finite.")
    areas, perimeters = [], []
    for (x0, z0), (x1, z1) in zip(stations, stations[1:]):
        dx = x1 - x0
        if dx <= 0:
            raise ValueError("Survey chainages must be in increasing order.")
        a, b = max(hfl_m - z0, 0), max(hfl_m - z1, 0)
        areas.append(dx * (a + b) / 2)
        # The legacy sheet also counts the full width of segments above HFL.
        perimeters.append(hypot(dx, b - a))
    return RiverSection(fsum(areas), fsum(perimeters))


def som_bed_slope(start, end):
    """Slope reciprocal rounded up to an integer, Bed Slope J24."""
    distance, fall = end[0] - start[0], start[1] - end[1]
    if not isfinite(distance) or not isfinite(fall) or min(distance, fall) <= 0:
        raise ValueError("Bed slope requires positive chainage distance and fall.")
    return decimal_round(distance / fall, 0, away=True)


def manning_flow(section, roughness, slope_reciprocal):
    """HYDRAULICS C31, C34 and C35, with slope expressed as 1 in N."""
    if not all(isfinite(value) for value in
               (section.area_m2, section.perimeter_m, roughness, slope_reciprocal)):
        raise ValueError("Manning inputs must be finite.")
    if section.area_m2 < 0 or min(section.perimeter_m, roughness, slope_reciprocal) <= 0:
        raise ValueError("Flow area must be nonnegative and perimeter, roughness and slope reciprocal positive.")
    radius = section.area_m2 / section.perimeter_m
    velocity = radius ** (2 / 3) / roughness / sqrt(slope_reciprocal)
    return {"hydraulic_radius_m": radius, "velocity_m_s": velocity,
            "discharge_m3_s": section.area_m2 * velocity}


def som_scour(section, approach_velocity, net_waterway_m, silt_factor):
    """Rounded-velocity discharge and legacy mean scour, afflux calculation C13:B33."""
    if not all(isfinite(v) and v > 0 for v in
               (section.area_m2, approach_velocity, net_waterway_m, silt_factor)):
        raise ValueError("Scour calculation requires positive flow and waterway inputs.")
    velocity = decimal_round(approach_velocity, away=True)
    discharge = decimal_round(section.area_m2 * velocity)
    intensity = decimal_round(discharge / net_waterway_m, away=True)
    return {"scour_discharge_m3_s": discharge, "discharge_per_m_m2_s": intensity,
            "mean_scour_m": decimal_round(1.34 * (intensity ** 2 / silt_factor) ** (1 / 3), away=True)}


def compare_som_hydraulics(book):
    """Cross-check named functions against fresh workbook outputs from the current run."""
    sheets = book["HYDRAULICS"], book["Bed Slope"], book["afflux calculation"]
    hydro, bed, afflux = sheets
    survey = [(hydro[f"A{row}"].value, hydro[f"B{row}"].value) for row in range(6, 26)]
    section = som_river_section(survey, hydro["F4"].value)
    start = tuple(bed[f"{col}19"].value for col in "DE")
    end = tuple(bed[f"{col}20"].value for col in "DE")
    slope = som_bed_slope(start, end)
    flow = manning_flow(section, hydro["C32"].value, slope)
    named = {**asdict(section), "slope_reciprocal": slope, **flow}
    workbook_cells = {
        "area_m2": (hydro, "C29"), "perimeter_m": (hydro, "C30"),
        "slope_reciprocal": (bed, "J24"), "hydraulic_radius_m": (hydro, "C31"),
        "velocity_m_s": (hydro, "C34"), "discharge_m3_s": (hydro, "C35"),
    }
    if flow["velocity_m_s"] > 0:
        named.update(som_scour(section, flow["velocity_m_s"], afflux["B30"].value, afflux["G27"].value))
        workbook_cells.update(
            scour_discharge_m3_s=(afflux, "C14"), discharge_per_m_m2_s=(afflux, "C32"),
            mean_scour_m=(afflux, "B33"))
    return {
        field: {"cell": f"{sheet.title}!{cell}", "named": named[field], "workbook": sheet[cell].value}
        for field, (sheet, cell) in workbook_cells.items()
    }
