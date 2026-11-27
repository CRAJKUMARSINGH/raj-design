"""Legacy working-stress flexure used in the SOM pier and abutment caps."""

from math import isfinite, sqrt

CAP_OUTPUT_ROWS = {
    "modular_ratio": 27, "neutral_axis_ratio": 29, "lever_arm_ratio": 30,
    "resistance_mpa": 31, "required_depth_mm": 32, "trial_effective_depth_mm": 36,
    "legacy_adopted_depth_mm": 37, "required_flexural_steel_mm2": 38,
    "area_per_bar_mm2": 39, "flexure_only_spacing_mm": 40,
}

# Values are the worksheet's recalculated stresses in N/mm².
SHEAR_CELLS = {
    "FOOTING DESIGN": (("D65", "E60", "E64"),),
    "ABUTMENT FOOTING DESIGN": (("D65", "E60", "E64"),),
    "CAN-ABUTMENT FOOTING DESIGN": (("D65", "E60", "E64"),),
    "CAN-RETURN FOOTING DESIGN": (("D67", "E62", "E66"),),
    "Pier Cap": (("D87", "E82", "E86"), ("D105", "E100", "E104")),
    "Abutment Cap": (("D89", "E84", "E88"), ("D107", "E102", "E106")),
}


def review_legacy_shear(sheet, conclusion, actual, limit):
    demand, threshold = (sheet[address].value for address in (actual, limit))
    demand = demand if type(demand) in (int, float) and isfinite(demand) else None
    threshold = threshold if type(threshold) in (int, float) and isfinite(threshold) else None
    if demand is None or threshold is None or threshold <= 0:
        result = "Shear comparison withheld"
    elif demand < 0:
        result = "Shear sign requires review"
    elif demand > threshold:
        result = "Shear exceeds worksheet limit"
    elif demand == threshold:
        result = "Shear equals worksheet limit"
    else:
        result = "Shear below worksheet limit"
    return {
        "sheet": sheet.title,
        "conclusion_cell": conclusion,
        "actual_cell": actual,
        "limit_cell": limit,
        "actual_mpa": demand,
        "limit_mpa": threshold,
        "archived_statement": sheet[conclusion].value,
        "comparison": result,
    }


def workbook_shear_review(book):
    return [review_legacy_shear(book[name], *cells)
            for name, groups in SHEAR_CELLS.items() if name in book
            for cells in groups]


def legacy_cap_flexure(moment_knm, strip_width_mm, concrete_stress_mpa, steel_stress_mpa,
                       depth_mm, cover_mm, bar_diameter_mm):
    inputs = (moment_knm, strip_width_mm, concrete_stress_mpa, steel_stress_mpa,
              depth_mm, cover_mm, bar_diameter_mm)
    if not all(isfinite(value) for value in inputs) or min(inputs) <= 0:
        raise ValueError("Cap flexure requires finite, positive moments, dimensions and stresses.")
    actual_depth = depth_mm - cover_mm - bar_diameter_mm / 2
    if actual_depth <= 0:
        raise ValueError("Cover and half the bar diameter must be less than the total depth.")
    # Workbook E27/E29 uses 280/(3*scbc) and approximates pi as 3.14.
    modular_ratio = 280 / (3 * concrete_stress_mpa)
    product = modular_ratio * concrete_stress_mpa
    neutral_axis_ratio = product / (product + steel_stress_mpa)
    lever_arm_ratio = 1 - neutral_axis_ratio / 3
    resistance = .5 * concrete_stress_mpa * lever_arm_ratio * neutral_axis_ratio
    moment_nmm = moment_knm * 1_000_000
    required_depth = sqrt(moment_nmm / (resistance * strip_width_mm))
    adopted = max(actual_depth, required_depth)
    steel = moment_nmm / (steel_stress_mpa * lever_arm_ratio * adopted)
    area_per_bar = 3.14 * bar_diameter_mm ** 2 / 4
    return {
        "modular_ratio": modular_ratio,
        "neutral_axis_ratio": neutral_axis_ratio,
        "lever_arm_ratio": lever_arm_ratio,
        "resistance_mpa": resistance,
        "required_depth_mm": required_depth,
        "trial_effective_depth_mm": actual_depth,
        "legacy_adopted_depth_mm": adopted,
        "required_flexural_steel_mm2": steel,
        "area_per_bar_mm2": area_per_bar,
        "flexure_only_spacing_mm": area_per_bar * strip_width_mm / steel,
        "trial_depth_reaches_legacy_requirement": actual_depth >= required_depth,
    }


def compare_som_caps(book):
    comparison = {}
    for sheet_name, offset in (("Pier Cap", 0), ("Abutment Cap", 2)):
        sheet = book[sheet_name]
        inputs = [sheet[f"E{row + offset}"].value for row in (24, 26, 28, 33, 34, 35)]
        moment, concrete, steel, depth, cover, bar = inputs
        model = legacy_cap_flexure(moment, 1000, concrete, steel, depth, cover, bar)
        values = {}
        for key, row in CAP_OUTPUT_ROWS.items():
            cell = f"E{row + offset}"
            values[key] = {"cell": f"{sheet_name}!{cell}", "named": model[key], "workbook": sheet[cell].value}
        comparison[sheet_name] = {
            "inputs": dict(zip(("moment_knm", "concrete_stress_mpa", "steel_stress_mpa",
                                "depth_mm", "cover_mm", "bar_diameter_mm"), inputs)),
            "trial_depth_reaches_legacy_requirement": model["trial_depth_reaches_legacy_requirement"],
            "comparisons": values,
            "scope": "Working-stress flexure for a 1 m strip. Shear, detailing and load cases require separate checks.",
        }
    return comparison
