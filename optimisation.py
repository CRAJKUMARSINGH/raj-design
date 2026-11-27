"""Preliminary span and cost comparison pending complete design checks."""

from __future__ import annotations

from math import sqrt


def _scour(q: float, n: int, s: float, pw: float, f: float) -> float:
    n_piers = max(n - 1, 0)
    net_w = n * s - n_piers * pw
    if net_w <= 0:
        return float("inf")
    q_per_m = q / net_w
    return 1.34 * (q_per_m ** 2 / f) ** (1 / 3)


def optimise_span_arrangement(site: dict, constraints: dict) -> dict:
    """
    Vary n_spans from 6 to 20 and show available screening calculations.

    site keys: hfl_m, bed_level_m, discharge_m3s, road_width_m, bridge_type,
               silt_factor (default 1.0), afflux_m (default 0).
    constraints keys: min_freeboard_m, sbc_kpa, min_span_m, max_span_m,
                      rate_deck_m3, rate_pier_each,
                      max_total_cost (optional), deck_thickness_m (optional).

    Recommendations stay blocked until all governing design checks can run.
    """
    required_site = {"hfl_m", "bed_level_m", "discharge_m3s", "road_width_m", "bridge_type"}
    missing = required_site - set(site.keys())
    if missing:
        raise ValueError(f"Site dict missing: {', '.join(sorted(missing))}")
    required_c = {"min_freeboard_m", "sbc_kpa", "min_span_m", "max_span_m",
                  "rate_deck_m3", "rate_pier_each"}
    missing_c = required_c - set(constraints.keys())
    if missing_c:
        raise ValueError(f"Constraints dict missing: {', '.join(sorted(missing_c))}")

    hfl = float(site["hfl_m"])
    bed = float(site["bed_level_m"])
    q = float(site["discharge_m3s"])
    rw = float(site["road_width_m"])
    bt = str(site["bridge_type"])
    silt_f = float(site.get("silt_factor", 1.0))
    afflux = float(site.get("afflux_m", 0.0))

    min_fb = float(constraints["min_freeboard_m"])
    min_span = float(constraints["min_span_m"])
    max_span = float(constraints["max_span_m"])
    rate_deck = float(constraints["rate_deck_m3"])
    rate_pier = float(constraints["rate_pier_each"])
    max_cost = constraints.get("max_total_cost")
    deck_t = float(constraints.get("deck_thickness_m", 0.75))

    # Deck level (submersible vs high level)
    if bt == "submersible":
        deck_level = hfl + max(afflux, 0) + 0.3
    else:
        deck_level = hfl + 1.5
    freeboard = deck_level - hfl

    candidates = []
    for n in range(6, 21):
        regime_w = 4.8 * sqrt(q)  # Lacey  # Assumed
        span = regime_w / n
        if not (min_span <= span <= max_span):
            continue
        # Span rounded to nearest 0.4 m
        span_r = round(span / 0.4) * 0.4
        if not (min_span <= span_r <= max_span):
            continue
        pier_w = min(2.0, round((1.0 + span_r / 30) / 0.05) * 0.05)
        # Scour
        mean_scour = _scour(q, n, span_r, pier_w, silt_f)
        foundation_level = bed - 2 * mean_scour
        # Deck concrete cost
        deck_vol = n * span_r * rw * deck_t
        deck_cost = deck_vol * rate_deck
        # Pier cost
        n_piers = max(n - 1, 0)
        pier_cost = n_piers * rate_pier
        total_cost = deck_cost + pier_cost
        # Freeboard check
        fb_ok = freeboard >= min_fb
        notes = []
        if not fb_ok:
            notes.append(f"Freeboard {freeboard:.3f} m < min {min_fb} m.")
        if max_cost is not None and total_cost > max_cost:
            notes.append(f"Cost {total_cost:.0f} > max {max_cost:.0f}.")
        candidates.append({
            "n_spans": n,
            "span_m": span_r,
            "pier_width_m": pier_w,
            "deck_vol_m3": round(deck_vol, 2),
            "mean_scour_m": round(mean_scour, 3),
            "foundation_level_m": round(foundation_level, 3),
            "total_cost": round(total_cost, 2),
            "freeboard_m": round(freeboard, 3),
            "freeboard_ok": fb_ok,
            "notes": "; ".join(notes) if notes else "Freeboard and cost screens passed.",
        })

    return {
        "status": "blocked",
        "candidates": candidates,
        "feasible": [],
        "passing": [],
        "optimal": None,
        "search_space": len(candidates),
        "blocking_checks": [
            "Governing load combinations, including applicable skew and seismic effects",
            "Foundation bearing, sliding and overturning under governing cases",
            "Structural resistance, reinforcement and serviceability",
            "Applicable hydraulic and scour criteria",
        ],
        "disclaimer": (
            "Cost assumptions are user-supplied. Engineering quantities require verified design. "
            "Not certified for construction use. Assumed — requires engineering confirmation."
        ),
    }
