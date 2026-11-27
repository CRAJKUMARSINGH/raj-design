"""Mode B — Semi-automatic dimension proposals for a bridge site. Not certified for construction use."""

from __future__ import annotations

from math import isfinite, sqrt


def _lacey_regime_width(discharge_m3s: float) -> float:
    """Lacey regime width: L = 4.8 √Q  (m). Source: IRC:5-1998 / Lacey 1929 — Assumed."""
    # Source: IRC:5 / Lacey regime formula — Assumed — requires engineering confirmation
    return 4.8 * sqrt(discharge_m3s)


def _mean_scour(discharge_m3s: float, net_waterway_m: float, silt_factor: float = 1.0) -> float:
    """Lacey mean scour depth. Source: workbook afflux calculation."""
    q_per_m = discharge_m3s / net_waterway_m
    # D = 1.34 × (q²/f)^(1/3)  # Source: afflux calculation!C33
    return 1.34 * (q_per_m ** 2 / silt_factor) ** (1 / 3)


def screening_site(site):
    """Read the site fields shared by preliminary span screens."""
    if not isinstance(site, dict):
        raise ValueError("Site must be a JSON object.")
    required_keys = {"hfl_m", "bed_level_m", "discharge_m3s", "road_width_m", "bridge_type"}
    missing = required_keys - set(site.keys())
    if missing:
        raise ValueError(f"Site dict missing required keys: {', '.join(sorted(missing))}")
    hfl_m = float(site["hfl_m"])
    bed_m = float(site["bed_level_m"])
    q = float(site["discharge_m3s"])
    rw = float(site["road_width_m"])
    bridge_type = str(site["bridge_type"])
    silt_f = float(site.get("silt_factor", 1.0))
    afflux = float(site.get("afflux_m", 0.0))

    if not all(isfinite(v) for v in (hfl_m, bed_m, q, rw, silt_f, afflux)):
        raise ValueError("Site values must be finite numbers.")
    if q <= 0:
        raise ValueError("discharge_m3s must be positive.")
    if rw <= 0:
        raise ValueError("road_width_m must be positive.")
    if silt_f <= 0:
        raise ValueError("silt_factor must be positive.")
    if bed_m >= hfl_m:
        raise ValueError("bed_level_m must be below hfl_m.")
    if bridge_type not in ("high_level", "submersible"):
        raise ValueError("bridge_type must be 'high_level' or 'submersible'.")
    return hfl_m, bed_m, q, rw, bridge_type, silt_f, afflux


def propose_dimensions(site: dict) -> dict:
    """Propose trial bridge dimensions using the shared preliminary site inputs."""
    hfl_m, bed_m, q, rw, bridge_type, silt_f, afflux = screening_site(site)
    proposals = {}
    basis = {}
    review_required = []

    # Number of spans: Lacey regime width / target span ≈ 10 m, round to even
    regime_w = _lacey_regime_width(q)
    target_span = 10.0  # Assumed target span — requires engineering confirmation
    n_raw = max(1, round(regime_w / target_span))
    # Round to nearest even number, minimum 2
    n_spans = max(2, n_raw + (n_raw % 2))
    # Adjust: pick n so span ≈ 8–12 m
    span_raw = regime_w / n_spans
    while span_raw < 8.0 and n_spans > 2:
        n_spans -= 2
        span_raw = regime_w / n_spans
    while span_raw > 12.0:
        n_spans += 2
        span_raw = regime_w / n_spans
    proposals["n_spans"] = n_spans
    basis["n_spans"] = (
        f"Lacey regime width = 4.8 × √{q:.1f} = {regime_w:.2f} m. "
        f"Target span 8–12 m → {n_spans} spans. "
        "Assumed — requires engineering confirmation."
    )

    # Span c/c: round to nearest 0.4 m (standard slab increment)
    span_cc = round(span_raw / 0.4) * 0.4
    span_cc = max(8.0, min(12.4, span_cc))
    proposals["span_cc_m"] = span_cc
    basis["span_cc_m"] = (
        f"Regime width / n_spans = {span_raw:.2f} m, rounded to 0.4 m increment → {span_cc} m. "
        "Assumed — requires engineering confirmation."
    )

    # Deck level
    if bridge_type == "submersible":
        deck_level = hfl_m + max(afflux, 0) + 0.3  # 0.3 m freeboard for submersible
        basis["deck_level_m"] = (
            f"HFL {hfl_m} + max(afflux {afflux:.3f}, 0) + 0.3 m freeboard (submersible). "
            "Assumed — requires engineering confirmation."
        )
    else:
        deck_level = hfl_m + 1.5  # 1.5 m clearance for high level  # Assumed
        basis["deck_level_m"] = (
            f"HFL {hfl_m} + 1.5 m (high-level clearance). "
            "Assumed — requires engineering confirmation."
        )
    proposals["deck_level_m"] = round(deck_level, 3)

    # Pier width: 1.0 + span/30, rounded to 0.05 m, capped at 2.0 m  # Assumed
    pier_w = min(2.0, round((1.0 + span_cc / 30) / 0.05) * 0.05)
    proposals["pier_width_m"] = pier_w
    basis["pier_width_m"] = (
        f"1.0 + span/30 = {1.0 + span_cc/30:.3f} m, rounded to 0.05 m, max 2.0 m. "
        "Assumed — requires engineering confirmation."
    )

    # Deck thickness: span/14 for solid slab, min 0.5 m  # Assumed
    deck_t = max(0.5, span_cc / 14)
    deck_t = round(deck_t / 0.05) * 0.05  # round to 0.05 m
    proposals["deck_thickness_m"] = deck_t
    basis["deck_thickness_m"] = (
        f"span/14 = {span_cc/14:.3f} m, min 0.5 m, rounded to 0.05 m. "
        "Assumed — requires engineering confirmation."
    )

    # Deck width = road width (no footpath subtracted here — requires engineering decision)
    proposals["deck_width_m"] = rw
    basis["deck_width_m"] = "Road width used directly. Kerb and footpath deductions require engineering decision."
    review_required.append("deck_width_m: confirm kerb and footpath allowances.")

    # Foundation level: bed_level − 2 × mean_scour  # Assumed
    net_w = n_spans * span_cc - max(n_spans - 1, 0) * pier_w
    mean_scour = _mean_scour(q, net_w, silt_f)
    foundation_level = bed_m - 2 * mean_scour
    proposals["foundation_level_m"] = round(foundation_level, 3)
    proposals["mean_scour_m"] = round(mean_scour, 3)
    basis["foundation_level_m"] = (
        f"Bed level {bed_m} − 2 × mean scour {mean_scour:.3f} m. "
        "Assumed 2× factor for safety on Lacey scour. "
        "Assumed — requires engineering confirmation from full geotechnical investigation."
    )

    # Flag items needing engineer confirmation
    review_required.extend([
        "n_spans: check against site survey and channel width.",
        "span_cc_m: confirm slab capacity and standard dimensions.",
        "deck_level_m: confirm clearance and flood return period.",
        "foundation_level_m: confirm against geotechnical investigation and scour.",
        "All proposals are preliminary estimates. Full engineering design required.",
    ])

    return {
        "proposals": proposals,
        "basis": basis,
        "review_required": review_required,
        "regime_width_m": round(regime_w, 3),
        "mean_scour_m": round(mean_scour, 3),
        "disclaimer": (
            "Preliminary proposals only. Not certified for construction use. "
            "Assumed — requires engineering confirmation for all values."
        ),
    }
