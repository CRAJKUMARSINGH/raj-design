"""Structural sensitivity matrix for BridgeProject parameters. Not certified for construction use."""

from __future__ import annotations

from sys import float_info


def _scour_estimate(discharge_m3s: float | None,
                    silt_factor: float | None, span_cc_m: float,
                    n_spans: int, pier_width_m: float) -> float | None:
    """Rough mean scour depth estimate using Lacey / Regime formula."""
    # Needs discharge and silt factor
    if discharge_m3s is None or silt_factor is None or not (discharge_m3s > 0 and silt_factor > 0):
        return None
    # Net waterway = (n_spans × span_cc_m) − n_piers × pier_width_m
    n_piers = max(n_spans - 1, 0)
    net_w = n_spans * span_cc_m - n_piers * pier_width_m
    if net_w <= 0:
        return None
    intensity = discharge_m3s / net_w  # q (m²/s)
    # Lacey mean scour formula: D = 1.34 × (q²/f)^(1/3)  # Source: IRC:6-2000 and workbook afflux calc C33
    try:
        scour = 1.34 * (intensity ** 2 / silt_factor) ** (1 / 3)
    except (ArithmeticError, ValueError):
        return None
    return round(scour, 3)


def sensitivity_matrix(project, parameter: str, values: list) -> dict:
    """
    Compute geometry and hydraulic outputs at each value of `parameter`.

    Supported parameters: hfl_m, span_cc_m, deck_width_m, sbc_kpa, rock_embedment_m,
    skew_deg, roughness_n, silt_factor.

    Returns {parameter, values, results: list[dict]}.
    Not certified for construction use.
    """
    # Avoid circular import — import here
    from project import BridgeProject  # noqa: PLC0415

    _SUPPORTED = {
        "hfl_m", "span_cc_m", "deck_width_m", "sbc_kpa", "rock_embedment_m",
        "skew_deg", "roughness_n", "silt_factor",
    }
    if parameter not in _SUPPORTED:
        raise ValueError(f"Parameter must be one of {sorted(_SUPPORTED)}.")
    if not isinstance(values, list) or not values:
        raise ValueError("values must be a non-empty list.")
    if any(type(value) not in (int, float) or not abs(value) <= float_info.max for value in values):
        raise ValueError("Sensitivity values must be finite numbers.")

    unresolved = {
        "sbc_kpa": "Footing loads, moments and dimensions are needed to check bearing.",
        "rock_embedment_m": "A founded level and foundation resistance model are needed.",
        "roughness_n": "Discharge sensitivity to roughness requires adopted section geometry and hydraulic slope.",
    }
    results = []
    for val in values:
        # Build a modified project
        kwargs = project.to_dict()
        kwargs[parameter] = val
        if parameter == "skew_deg":
            kwargs["alignment"] = "skew" if val else "square"
        try:
            trial = BridgeProject.parse(kwargs)
            errs = trial.validate()
        except (TypeError, ValueError) as exc:
            results.append({
                "value": val,
                "status": "error",
                "error": str(exc),
            })
            continue
        if errs:
            results.append({
                "value": val,
                "status": "invalid",
                "errors": errs,
            })
            continue

        # Geometry outputs
        from math import radians, cos as _cos
        try:
            normal_span = trial.span_cc_m * _cos(radians(trial.skew_deg))
            clear_span = normal_span - trial.pier_width_m
            deck_area = trial.n_spans * trial.span_cc_m * trial.deck_width_m
            deck_concrete = deck_area * trial.deck_thickness_m
            deck_above_hfl = (
                (trial.deck_level_m - trial.hfl_m)
                if trial.deck_level_m is not None and trial.hfl_m is not None
                else None
            )
        except (ArithmeticError, TypeError):
            results.append({"value": val, "status": "error", "error": "Geometry computation failed."})
            continue

        # Hydraulic outputs
        mean_scour = _scour_estimate(
            trial.discharge_m3s, trial.silt_factor,
            trial.span_cc_m, trial.n_spans, trial.pier_width_m,
        )

        result_dict: dict = {
            "value": val,
            "status": "ok",
            "clear_span_m": round(clear_span, 3) if clear_span > 0 else None,
            "deck_area_m2": round(deck_area, 3),
            "deck_concrete_m3": round(deck_concrete, 3),
        }
        if deck_above_hfl is not None:
            result_dict["deck_above_hfl_m"] = round(deck_above_hfl, 3)
        if mean_scour is not None:
            result_dict["mean_scour_m"] = mean_scour
        if trial.discharge_m3s is not None:
            result_dict["discharge_m3s"] = trial.discharge_m3s
            result_dict["discharge_status"] = "held_fixed"
        if parameter in unresolved:
            result_dict.update(status="withheld", reason=unresolved[parameter])
        results.append(result_dict)

    return {
        "parameter": parameter,
        "values": values,
        "results": results,
        "basis": (
            "Preliminary geometry and mean scour screen at supplied discharge. "
            "Skew changes the geometry projection. Governing structural effects require review."
        ),
    }
