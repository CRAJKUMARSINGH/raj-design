"""Structural sensitivity matrix for BridgeProject parameters. Not certified for construction use."""

from __future__ import annotations

from copy import copy
from dataclasses import fields
from math import isfinite, sqrt


def _scour_estimate(hfl_m: float, bed_level_m: float | None,
                    discharge_m3s: float | None, roughness_n: float | None,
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

    results = []
    for val in values:
        # Build a modified project
        kwargs = project.to_dict()
        kwargs[parameter] = val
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
            trial.hfl_m or 0, trial.bed_level_m,
            trial.discharge_m3s, trial.roughness_n, trial.silt_factor,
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
        # Include discharge for hydraulic parameters
        if parameter in ("roughness_n", "silt_factor") and trial.discharge_m3s is not None:
            result_dict["discharge_m3s"] = trial.discharge_m3s
        results.append(result_dict)

    return {
        "parameter": parameter,
        "values": values,
        "results": results,
        "basis": (
            "Preliminary sensitivity using BridgeProject geometry and Lacey scour formula. "
            "Not certified for construction use."
        ),
    }
