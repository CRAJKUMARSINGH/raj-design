"""Uniaxial rectangular footing contact under a linear compression model."""

from math import isfinite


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
