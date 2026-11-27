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


# ---------------------------------------------------------------------------
# Item 27 — Pier minimum steel, lateral ties, bar schedule (IRC:21-1987)
# ---------------------------------------------------------------------------

from math import pi as _pi


def pier_minimum_steel(ag_mm2: float, fck_mpa: float = 25, fy_mpa: float = 415) -> dict:
    """
    Minimum and maximum longitudinal steel in a pier column.

    # Source: IRC:21-1987 Cl. 306.2
    # DISCLAIMER: Verify clause 306.2 against full IRC:21-1987 text before use.
    Not certified for construction use.
    """
    if not all(isfinite(v) and v > 0 for v in (ag_mm2, fck_mpa, fy_mpa)):
        raise ValueError("Gross area, fck and fy must be positive and finite.")
    min_pct = 0.8   # % per IRC:21-1987 Cl. 306.2  # Source: IRC:21-1987 Cl. 306.2
    max_pct = 8.0   # % per IRC:21-1987 Cl. 306.2  # Source: IRC:21-1987 Cl. 306.2
    return {
        "min_pct": min_pct,
        "max_pct": max_pct,
        "min_area_mm2": ag_mm2 * min_pct / 100,
        "max_area_mm2": ag_mm2 * max_pct / 100,
        "gross_area_mm2": ag_mm2,
        "basis": "IRC:21-1987 Cl. 306.2. Verify full code text before construction use.",
    }


def pier_lateral_ties(main_bar_mm: float, least_dimension_mm: float) -> dict:
    """
    Lateral tie diameter and pitch for pier columns.

    # Source: IRC:21-1987 Cl. 306.3
    # DISCLAIMER: Verify clause 306.3 against full IRC:21-1987 text before use.
    Not certified for construction use.
    """
    if not all(isfinite(v) and v > 0 for v in (main_bar_mm, least_dimension_mm)):
        raise ValueError("Bar diameter and least dimension must be positive and finite.")
    # Tie diameter: not less than 1/4 × main bar or 6 mm  # Source: IRC:21-1987 Cl. 306.3
    tie_dia = max(main_bar_mm / 4, 6.0)  # Source: IRC:21-1987 Cl. 306.3
    # Pitch: not more than least of (300 mm, 12 × main_bar, least dimension)  # Source: IRC:21-1987 Cl. 306.3
    pitch = min(300.0, 12 * main_bar_mm, least_dimension_mm)  # Source: IRC:21-1987 Cl. 306.3
    return {
        "tie_dia_mm": tie_dia,
        "pitch_mm": pitch,
        "main_bar_mm": main_bar_mm,
        "least_dimension_mm": least_dimension_mm,
        "basis": "IRC:21-1987 Cl. 306.3. Verify full code text before construction use.",
    }


def bar_schedule_line(mark: str, dia_mm: float, shape: str, dimensions: list,
                      count: int, *, extra_length_pct: float = 25.0) -> dict:
    """
    Bar schedule line with cutting length and mass.

    Shape codes: "straight", "L-bend", "U-stirrup", "crank"
    Length allowance: extra_length_pct% of nominal length (IS 2502 / standard practice).
    # Source: IS 2502 (standard bar bending and cutting lengths)
    Not certified for construction use.
    """
    if not isinstance(mark, str) or not mark.strip():
        raise ValueError("Bar mark must be a non-empty string.")
    if not isfinite(dia_mm) or dia_mm <= 0:
        raise ValueError("Bar diameter must be positive and finite.")
    if shape not in ("straight", "L-bend", "U-stirrup", "crank"):
        raise ValueError("Shape must be one of: straight, L-bend, U-stirrup, crank.")
    if not isinstance(dimensions, list) or not dimensions:
        raise ValueError("Dimensions list must be non-empty.")
    if not isinstance(count, int) or count <= 0:
        raise ValueError("Count must be a positive integer.")
    if not isfinite(extra_length_pct) or extra_length_pct < 0:
        raise ValueError("extra_length_pct must be non-negative.")
    # Nominal length from dimensions
    nominal_length_mm = sum(float(d) for d in dimensions)
    # Cutting length with allowance
    cutting_length_mm = nominal_length_mm * (1 + extra_length_pct / 100)
    # Unit mass: standard formula d²/162 for Fe bar (kg/m for d in mm)
    # Source: IS 1786 — standard bar mass formula  # Assumed — requires engineering confirmation
    unit_mass_kg_m = dia_mm ** 2 / 162.0
    total_length_m = cutting_length_mm * count / 1000
    total_mass_kg = total_length_m * unit_mass_kg_m
    return {
        "mark": mark,
        "dia_mm": dia_mm,
        "shape": shape,
        "dimensions_mm": dimensions,
        "nominal_length_mm": round(nominal_length_mm, 1),
        "cutting_length_mm": round(cutting_length_mm, 1),
        "count": count,
        "unit_mass_kg_m": round(unit_mass_kg_m, 4),
        "total_length_m": round(total_length_m, 3),
        "total_mass_kg": round(total_mass_kg, 2),
        "basis": "IS 2502 bar bending. Mass d²/162. Assumed — requires engineering confirmation.",
    }


def generate_bar_schedule(project, structural_data: dict = None) -> list:
    """
    Preliminary bar schedule for major structural elements.

    Returns a list of bar_schedule_line dicts for pier, abutment and deck anchorage.
    All lines are marked as preliminary minimum steel estimates, not detailed design.
    Not certified for construction use.
    """
    from project import BridgeProject  # noqa: PLC0415
    schedule = []
    # Pier height estimate: deck level to founding level, or fallback
    if project.deck_level_m is not None and project.founding_level_m is not None:
        pier_h_m = abs(project.deck_level_m - project.founding_level_m)
    else:
        # Fallback: assumed typical pier height from SOM workbook context
        pier_h_m = 9.81  # Assumed — requires engineering confirmation (SOM workbook context)
    n_piers = max(project.n_spans - 1, 0)
    pier_w_mm = project.pier_width_m * 1000
    pier_d_mm = project.deck_width_m * 1000  # pier breadth assumed = deck width in workbook
    pier_ag_mm2 = pier_w_mm * pier_d_mm
    pier_steel = pier_minimum_steel(pier_ag_mm2)
    # Main bars: 32 mm in 2 layers
    main_dia = 32.0
    bar_area = _pi * main_dia ** 2 / 4
    n_bars_per_pier = max(2, int(pier_steel["min_area_mm2"] / bar_area) + 1)
    pier_bar_length_mm = pier_h_m * 1000
    if n_piers > 0:
        schedule.append({
            **bar_schedule_line(
                "P1", main_dia, "straight",
                [pier_bar_length_mm],
                n_bars_per_pier * n_piers,
            ),
            "member": "Pier longitudinal",
            "basis": "preliminary_minimum_steel_estimate",
        })
        # Stirrups: 12 mm at 150 mm pitch
        ties = pier_lateral_ties(main_dia, min(pier_w_mm, pier_d_mm))
        stir_dia = max(12.0, ties["tie_dia_mm"])
        stir_pitch = ties["pitch_mm"]
        n_stir = max(1, int(pier_h_m * 1000 / stir_pitch))
        perimeter_mm = 2 * (pier_w_mm + pier_d_mm - 4 * stir_dia)
        schedule.append({
            **bar_schedule_line(
                "P2", stir_dia, "U-stirrup",
                [pier_w_mm, pier_d_mm, pier_w_mm],
                n_stir * n_piers,
            ),
            "member": "Pier stirrups",
            "basis": "preliminary_minimum_steel_estimate",
        })
    # Abutment: 2 abutments, 0.6% steel
    abut_w_mm = project.deck_width_m * 1000
    abut_h_m = pier_h_m * 0.7  # Assumed — requires engineering confirmation
    abut_thick_mm = max(500, pier_w_mm * 0.6)  # Assumed — requires engineering confirmation
    abut_ag_mm2 = abut_w_mm * abut_thick_mm
    abut_min_steel_mm2 = abut_ag_mm2 * 0.6 / 100  # Assumed — requires engineering confirmation
    abut_dia = 20.0
    abut_bar_area = _pi * abut_dia ** 2 / 4
    n_abut_bars = max(2, int(abut_min_steel_mm2 / abut_bar_area) + 1)
    schedule.append({
        **bar_schedule_line(
            "A1", abut_dia, "straight",
            [abut_h_m * 1000],
            n_abut_bars * 2,  # 2 abutments
        ),
        "member": "Abutment longitudinal",
        "basis": "preliminary_minimum_steel_estimate",
    })
    # Deck anchorage: 32 mm bars at 1500 mm centres (from SOM archived drawing)
    # Source: SOM Deck Anchorage worksheet
    n_anchor_bars = project.n_spans  # one per span interface
    anchor_length_mm = 1500.0  # Assumed from SOM context — requires engineering confirmation
    schedule.append({
        **bar_schedule_line(
            "DA1", 32.0, "L-bend",
            [anchor_length_mm, 300.0],  # Assumed bend allowance — requires engineering confirmation
            n_anchor_bars,
        ),
        "member": "Deck anchorage",
        "basis": "preliminary_minimum_steel_estimate",
    })
    return schedule
