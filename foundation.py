"""Uniaxial rectangular footing contact under a linear compression model."""

from math import isfinite

from design import footing


SOM_PIER_STRESS_ROWS = ((213, 222), (239, 248), (267, 276), (295, 309), (329, 343))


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
    try:
        model = footing(*values)
    except ValueError:
        return {**result, "screen": "Unavailable"}
    if not model["full_contact"]:
        screen = "Withheld: uplift"
    else:
        screen = "Within active SBC" if model["within_sbc"] else "Exceeds active SBC"
    return {**result, "model_max_kpa": model["q_max"], "model_min_kpa": model["q_min"],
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
