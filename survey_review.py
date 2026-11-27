"""Review measured survey geometry submitted in the project intake."""

from math import fsum, hypot


METHOD_REFERENCE = "https://pubs.usgs.gov/publication/wri854335"


def section_at_level(points, hfl):
    """Integrate each straight surveyed segment below the supplied water level."""
    widths, areas, perimeters = [], [], []
    for start, end in zip(points, points[1:]):
        depth_a = hfl - start["level_m"]
        depth_b = hfl - end["level_m"]
        deepest = max(depth_a, depth_b)
        if deepest <= 0:
            continue
        shallowest = min(depth_a, depth_b)
        fraction = deepest / (deepest - shallowest) if shallowest < 0 else 1
        dx = end["distance_m"] - start["distance_m"]
        wet_width = dx * fraction
        widths.append(wet_width)
        areas.append(wet_width * (deepest + max(shallowest, 0)) / 2)
        perimeters.append(hypot(dx, end["level_m"] - start["level_m"]) * fraction)
    width, area, perimeter = fsum(widths), fsum(areas), fsum(perimeters)
    wet_ends = [side for side, point in (("first", points[0]), ("last", points[-1]))
                if point["level_m"] < hfl]
    if wet_ends:
        status = "survey_truncated"
    elif area:
        status = "within_surveyed_bounds"
    else:
        status = "dry"
    return {
        "status": status,
        "ends_below_hfl": wet_ends,
        "surveyed_wetted_width_m": width,
        "surveyed_flow_area_m2": area,
        "surveyed_wetted_perimeter_m": perimeter,
        "hydraulic_radius_m": area / perimeter if perimeter and not wet_ends else None,
    }


def profile_gradients(points):
    segments = []
    for start, end in zip(points, points[1:]):
        distance = end["distance_m"] - start["distance_m"]
        rise = end["level_m"] - start["level_m"]
        segments.append({
            "start_chainage_m": start["distance_m"], "end_chainage_m": end["distance_m"],
            "length_m": distance, "level_change_m": rise, "grade_percent": rise / distance * 100,
        })
    span = points[-1]["distance_m"] - points[0]["distance_m"]
    level_change = points[-1]["level_m"] - points[0]["level_m"]
    return {"length_m": span, "level_change_m": level_change,
            "end_to_end_grade_percent": level_change / span * 100, "segments": segments}


def review_intake_survey(intake):
    project = intake["project"]
    hfl = project["hfl_m"]
    return {
        "status": "engineering_review_required",
        "hfl_m": hfl, "datum": project["datum"],
        "method": "Linear interpolation between surveyed points. Areas and perimeters are limited to measured extents.",
        "method_reference": METHOD_REFERENCE,
        "profile_basis": "Signed grades follow increasing chainage. Adoption of a hydraulic slope requires review.",
        "cross_sections": {key: section_at_level(points, hfl)
                           for key, points in intake["cross_sections"].items()},
        "longitudinal_profiles": {key: profile_gradients(points)
                                  for key, points in intake["longitudinal_profiles"].items()},
    }
