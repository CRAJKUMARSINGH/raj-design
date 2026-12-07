"""Uniaxial rectangular footing contact under a linear compression model."""

from math import fsum, isclose, isfinite, pi, sqrt

from design import footing


SOM_PIER_STRESS_ROWS = ((213, 222), (239, 248), (267, 276), (295, 309), (329, 343))


def legacy_shear_strip(width_m, projection_m, edge_kpa, depth_mm, bar_mm, steel_mpa):
    """Reproduce SOM E56:E68 for a one-metre strip and a zero B21 link."""
    values = (width_m, projection_m, edge_kpa, depth_mm, bar_mm, steel_mpa)
    if any(finite_number(value) is None for value in values):
        raise ValueError("Footing shear sensitivity requires finite worksheet inputs.")
    if min(width_m, depth_mm, bar_mm, steel_mpa) <= 0 or edge_kpa < 0:
        raise ValueError("Footing shear sensitivity requires positive dimensions and steel stress, and nonnegative pressure.")
    if not 0 <= projection_m <= width_m:
        raise ValueError("The shear projection must lie inside the interpolation width.")
    section_kpa = edge_kpa * (1 - projection_m / width_m)
    average_kpa = (edge_kpa + section_kpa) / 2
    shear_kn = average_kpa * projection_m
    bar_area_mm2 = 3.14 * bar_mm ** 2 / 4  # Workbook approximation in E67.
    return {
        "E56": section_kpa, "E57": average_kpa, "E58": shear_kn,
        "E60": shear_kn / depth_mm, "E67": bar_area_mm2,
        "E68": 2 * bar_area_mm2 * steel_mpa * depth_mm / (1000 * shear_kn) if shear_kn else None,
    }


def review_som_shear_width(book, replay, ayad=None):
    """Compare source widths with active loads held fixed.

    Compare the pier-plan width and external source widths in the legacy interpolation.
    These scenarios are sensitivity checks for both sheets and require engineering review.
    """
    if replay["B21"] != 0 or (ayad and ayad["B21"] != 0):
        raise ValueError("The width-only review requires zero B21 in both sources.")
    pier_plan_width = book["STABILITY CHECK FOR PIER"]["F53"].value
    widths = [
        ("SOM replay source (3.60 m — external aqueduct, different project)", replay["D18"]),
        ("SOM pier plan width (STABILITY CHECK FOR PIER!F53)", pier_plan_width),
    ]
    if ayad:
        widths.append(("Named Ayad source (different bridge)", ayad["D18"]))
    sections = []
    for name, steel_cell in (("FOOTING DESIGN", "E29"), ("ABUTMENT FOOTING DESIGN", "E30")):
        sheet = book[name]
        addresses = ("E54", "E55", "E53", "E66", steel_cell)
        inputs = {cell: sheet[cell].value for cell in addresses}
        scenarios = [{"source": source, "width_m": width,
                      "outputs": legacy_shear_strip(width, *inputs.values())}
                     for source, width in widths]
        baseline = scenarios[0]["outputs"]
        comparison = {}
        for cell, named in baseline.items():
            worksheet = finite_number(sheet[cell].value)
            comparison[cell] = {
                "worksheet": worksheet,
                "named": named,
                "matches": worksheet is not None and named is not None
                           and isclose(worksheet, named, rel_tol=1e-10, abs_tol=1e-10),
                "note": "The comparison uses the SOM replay source width.",
            }
        sections.append({"sheet": name, "inputs": inputs, "scenarios": scenarios,
                         "baseline_comparison": comparison})
    return {"status": "engineering_review_required", "sections": sections}


def review_som_bearing(book):
    """Check the archived SOM foundation load cases with linear full-contact pressures."""
    pier = book["STABILITY CHECK FOR PIER"]
    cases = []
    for case, stress_rows in enumerate(SOM_PIER_STRESS_ROWS, 1):
        for buoyancy, row in zip(("with buoyancy", "without buoyancy"), stress_rows):
            addresses = (f"D{row}", "F209", "D209", f"L{row}", f"H{row}", "G17")
            cases.append(bearing_case(pier, f"Pier case {case}, {buoyancy}", addresses,
                                      f"D{row + 3}", f"D{row + 6}"))
    abutment = book["STABILITY CHECK ABUTMENT"]
    # C85 is the half-width. F134 and G134 are about the toe.
    addresses = ("C134", "C85", "F134", "G134", "E138")
    cases.append(bearing_case(abutment, "Abutment, span loaded", addresses, "F100", "F101",
                              strip=True))
    return cases


def bearing_case(sheet, label, addresses, maximum, minimum, *, strip=False):
    values = [sheet[address].value for address in addresses]
    peak, low = (sheet[address].value for address in (maximum, minimum))
    result = {
        "case": label, "sheet": sheet.title, "input_cells": list(addresses),
        "workbook_max_cell": maximum, "workbook_min_cell": minimum,
        "workbook_max_kpa": finite_number(peak), "workbook_min_kpa": finite_number(low),
        "active_sbc_kpa": finite_number(values[-1]),
    }
    if any(finite_number(value) is None for value in values):
        return {**result, "screen": "Unavailable"}
    if strip:
        force, half_width, resisting, overturning, sbc = values
        values = (force, 2 * half_width, 1, 0, force * half_width - (resisting - overturning), sbc)
    force, width, length, moment_x, moment_y, sbc = values
    try:
        model = footing(*values)
        contact = footing_contact_evidence(force, width, length, moment_x, moment_y, model["full_contact"])
    except ValueError:
        return {**result, "screen": "Unavailable"}
    if not model["full_contact"]:
        screen = "Withheld: uplift"
    else:
        screen = "Within active SBC" if model["within_sbc"] else "Exceeds active SBC"
    return {**result,
            "service_actions": {"compression_kn": force, "moment_x_knm": moment_x, "moment_y_knm": moment_y,
                                "width_m": width, "length_m": length,
                                "basis": "SOM toe moments transformed to the centre of a unit strip"
                                if strip else "SOM archived signed moments about footing axes"},
            "contact_evidence": contact,
            "sbc_utilisation": model["q_max"] / sbc if model["full_contact"] else None,
            "model_max_kpa": model["q_max"], "model_min_kpa": model["q_min"],
            "peak_difference_kpa": model["q_max"] - peak if finite_number(peak) is not None else None,
            "screen": screen}


def finite_number(value):
    return value if type(value) in (int, float) and isfinite(value) else None


def uniaxial_contact(force_kn, length_m, breadth_m, moment_knm):
    """Use one bending axis and a rigid footing with soil carrying compression only."""
    inputs = (force_kn, length_m, breadth_m, moment_knm)
    if not all(isfinite(value) for value in inputs) or min(force_kn, length_m, breadth_m) <= 0:
        raise ValueError("Contact requires finite loads and positive force, length and breadth.")
    eccentricity = abs(moment_knm / force_kn)
    relative_eccentricity = eccentricity / length_m
    result = {
        "eccentricity_m": eccentricity,
        "contact_length_m": None,
        "q_min_kpa": None,
        "q_max_kpa": None,
    }
    if relative_eccentricity >= .5:
        return {**result, "state": "resultant_at_or_beyond_edge"}
    if relative_eccentricity <= 1 / 6:
        average = force_kn / (length_m * breadth_m)
        ratio = 6 * relative_eccentricity
        return {**result, "state": "full_contact", "contact_length_m": length_m,
                "q_min_kpa": average * (1 - ratio), "q_max_kpa": average * (1 + ratio)}
    contact = 3 * (length_m / 2 - eccentricity)
    return {**result, "state": "partial_contact", "contact_length_m": contact,
            "q_min_kpa": 0.0, "q_max_kpa": 2 * force_kn / (breadth_m * contact)}


def footing_contact_evidence(force, width, length, moment_x, moment_y, full_contact):
    """Classify the available contact model for the submitted service-load case."""
    # Moment about Y displaces the resultant along the footing width.
    ex, ey = moment_y / force, moment_x / force
    width_fraction, length_fraction = abs(ex) / width, abs(ey) / length
    kern_ratio = 6 * (width_fraction + length_fraction)
    if not all(isfinite(value) for value in (ex, ey, kern_ratio)):
        raise ValueError("Footing resultant exceeds the numerical range.")
    outside = max(width_fraction, length_fraction) >= .5
    resultant = {"eccentricity_along_width_m": ex, "eccentricity_along_length_m": ey,
                 "kern_ratio": kern_ratio, "at_or_beyond_edge": outside}
    if full_contact:
        return {"status": "linear_full_contact", "basis": "SOM biaxial linear pressure screen.",
                "resultant": resultant}
    if moment_x != 0 and moment_y != 0:
        return {"status": "withheld", "resultant": resultant,
                "reason": ("Resultant at or beyond the footprint edge. A finite compression-only contact area "
                           "cannot equilibrate these actions." if outside else
                           "Biaxial uplift requires a verified two-axis contact model.")}
    axis = "x" if moment_x != 0 else "y"
    span, breadth, moment = (length, width, moment_x) if axis == "x" else (width, length, moment_y)
    return {
        "status": "uniaxial_diagnostic", "moment_axis": axis, "resultant": resultant,
        "basis": "BEDACH CAN-ABUTMENT FOOTING DESIGN D5:D10, compression-only one-axis model.",
        **uniaxial_contact(force, span, breadth, moment),
    }


def pile_group_loads(vertical_kn, moment_x_knm, moment_y_knm, pile_positions):
    """Axial load on each pile by biaxial distribution.

    P_i = V/n + Mx * y_i / Σy_i² + My * x_i / Σx_i²

    pile_positions: list of (x, y) coordinate pairs in metres (≥ 4 entries, no duplicates).

    Returns a dict with pile_loads_kn, max_load_kn, min_load_kn, governing_pile_index,
    review_status, and disclaimer.

    Not certified for construction use.
    """
    inputs = (vertical_kn, moment_x_knm, moment_y_knm)
    if not all(isfinite(v) for v in inputs):
        raise ValueError("pile_group_loads requires finite vertical_kn, moment_x_knm, moment_y_knm.")
    if len(pile_positions) < 4:
        raise ValueError(
            f"pile_group_loads requires at least 4 pile positions; {len(pile_positions)} supplied."
        )
    for i, (xi, yi) in enumerate(pile_positions):
        if not (isfinite(xi) and isfinite(yi)):
            raise ValueError(f"pile_positions[{i}] contains a non-finite coordinate.")
    for i in range(len(pile_positions)):
        for j in range(i + 1, len(pile_positions)):
            xi, yi = pile_positions[i]
            xj, yj = pile_positions[j]
            dist = sqrt((xi - xj) ** 2 + (yi - yj) ** 2)
            if dist < 1e-6:
                raise ValueError(
                    f"pile_positions[{i}] and pile_positions[{j}] are closer than 1e-6 m "
                    f"(distance = {dist:.2e} m); duplicate positions are not permitted."
                )
    n = len(pile_positions)
    xs = [pos[0] for pos in pile_positions]
    ys = [pos[1] for pos in pile_positions]
    sum_x2 = fsum(x ** 2 for x in xs)
    sum_y2 = fsum(y ** 2 for y in ys)
    if sum_x2 == 0 and moment_y_knm != 0:
        raise ValueError(
            "Moment arm is zero in x — pile layout requires review "
            "(all piles share the same x-coordinate but moment_y_knm is non-zero)."
        )
    if sum_y2 == 0 and moment_x_knm != 0:
        raise ValueError(
            "Moment arm is zero in y — pile layout requires review "
            "(all piles share the same y-coordinate but moment_x_knm is non-zero)."
        )
    v_per_pile = vertical_kn / n
    loads = []
    for x, y in pile_positions:
        mx_term = (moment_x_knm * y / sum_y2) if sum_y2 != 0 else 0.0
        my_term = (moment_y_knm * x / sum_x2) if sum_x2 != 0 else 0.0
        loads.append(fsum([v_per_pile, mx_term, my_term]))
    max_load = max(loads)
    min_load = min(loads)
    governing_index = loads.index(max_load)
    return {
        "pile_loads_kn": loads,
        "max_load_kn": max_load,
        "min_load_kn": min_load,
        "governing_pile_index": governing_index,
        "review_status": "engineering_review_required",
        "disclaimer": "Not certified for construction use.",
    }


def pile_group_capacity(pile_load_kn, pile_diameter_mm, embedded_length_m,
                        unit_skin_friction_kpa, end_bearing_kpa):
    """Preliminary single-pile capacity by unit friction and end bearing.

    Capacity = π × d × L × fs + (π/4) × d² × fb

    All inputs must be finite and positive. Returns capacity_kn, utilisation_ratio,
    review_status, and disclaimer.

    Not validated against IS 2911; requires independent geotechnical review.
    """
    inputs = (pile_load_kn, pile_diameter_mm, embedded_length_m,
              unit_skin_friction_kpa, end_bearing_kpa)
    if not all(isfinite(v) for v in inputs):
        raise ValueError(
            "pile_group_capacity requires finite pile_load_kn, pile_diameter_mm, "
            "embedded_length_m, unit_skin_friction_kpa, end_bearing_kpa."
        )
    if min(inputs) <= 0:
        raise ValueError(
            "pile_group_capacity requires all inputs to be positive: "
            "pile_load_kn, pile_diameter_mm, embedded_length_m, "
            "unit_skin_friction_kpa, and end_bearing_kpa must each be > 0."
        )
    d_m = pile_diameter_mm / 1000.0
    skin_area_m2 = pi * d_m * embedded_length_m
    end_area_m2 = pi / 4 * d_m ** 2
    skin_friction_kn = skin_area_m2 * unit_skin_friction_kpa
    end_bearing_kn = end_area_m2 * end_bearing_kpa
    capacity_kn = skin_friction_kn + end_bearing_kn
    utilisation = pile_load_kn / capacity_kn
    return {
        "capacity_kn": capacity_kn,
        "skin_friction_kn": skin_friction_kn,
        "end_bearing_kn": end_bearing_kn,
        "utilisation_ratio": utilisation,
        "pile_diameter_mm": pile_diameter_mm,
        "embedded_length_m": embedded_length_m,
        "review_status": "engineering_review_required",
        "source_workbook_sha256": None,
        "source_sheet": None,
        "source_cell": None,
        "disclaimer": (
            "Not certified for construction use — preliminary pile capacity estimate only. "
            "Requires independent geotechnical review per IS 2911."
        ),
    }
