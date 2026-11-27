"""Preliminary seismic assessment for bridge structures. Not certified for construction use."""

from math import isfinite

# IS 1893 (Part 3) / IRC:SP:114-2018 zone factor table
# Source: IS 1893 (Part 1) Table 2 / IRC:SP:114-2018 Table 5.1
# DISCLAIMER: Full seismic analysis per IRC:SP:114-2018 required. This module provides
# preliminary estimates only. Not certified for construction use.

_ZONE_FACTORS = {
    2: 0.10,  # Zone II   # Source: IS 1893 Table 2 / IRC:SP:114-2018
    3: 0.16,  # Zone III  # Source: IS 1893 Table 2 / IRC:SP:114-2018
    4: 0.24,  # Zone IV   # Source: IS 1893 Table 2 / IRC:SP:114-2018
    5: 0.36,  # Zone V    # Source: IS 1893 Table 2 / IRC:SP:114-2018
}

# Minimum horizontal seismic coefficient per IRC:SP:114-2018 Cl. 5.3
# Assumed — requires engineering confirmation
_MIN_AH = 0.02


def seismic_zone_factor(zone: int) -> float:
    """
    Return the zone factor Z from IS 1893 / IRC:SP:114-2018 Table.

    # Source: IS 1893 (Part 1) Table 2 / IRC:SP:114-2018 Table 5.1
    Not certified for construction use.
    """
    if zone not in _ZONE_FACTORS:
        raise ValueError(f"Zone must be one of {sorted(_ZONE_FACTORS)}. Got {zone!r}.")
    return _ZONE_FACTORS[zone]


def seismic_base_shear(weight_kn: float, zone: int, importance: float = 1.0,
                       response_reduction: float = 2.5, sa_g: float = 2.5) -> dict:
    """
    Preliminary seismic base shear by the seismic coefficient method.

    Ah = Z/2 × (Sa/g) / (R/I) per IS 1893 Cl. 6.4.2 / IRC:SP:114-2018 Cl. 5.3.
    Vb = Ah × W

    # Source: IS 1893 (Part 1) Cl. 6.4.2 / IRC:SP:114-2018 Cl. 5.3
    # DISCLAIMER: Preliminary estimate only. Full dynamic analysis per IRC:SP:114-2018 required.
    Not certified for construction use.
    """
    if not isfinite(weight_kn) or weight_kn <= 0:
        raise ValueError("Weight must be a positive finite number.")
    if not isfinite(importance) or importance <= 0:
        raise ValueError("Importance factor must be positive.")
    if not isfinite(response_reduction) or response_reduction <= 0:
        raise ValueError("Response reduction factor must be positive.")
    if not isfinite(sa_g) or sa_g <= 0:
        raise ValueError("Sa/g must be positive.")
    z = seismic_zone_factor(zone)
    ah = max(z / 2.0 * sa_g / (response_reduction / importance), _MIN_AH)
    vb = ah * weight_kn
    return {
        "zone_factor_z": z,
        "importance_factor": importance,
        "response_reduction_r": response_reduction,
        "sa_g": sa_g,
        "ah": ah,
        "base_shear_vb_kn": vb,
        "weight_kn": weight_kn,
        "zone": zone,
        "notes": (
            "Preliminary seismic assessment only. Full analysis per IRC:SP:114-2018 required. "
            "Sa/g assumed 2.5 (peak, medium soil) unless overridden. "
            "Source: IS 1893 Cl. 6.4.2 / IRC:SP:114-2018 Cl. 5.3. "
            "Assumed — requires engineering confirmation."
        ),
    }


def seismic_applicability_note(bridge_type: str, span_m: float, zone: int) -> str:
    """
    Note on whether seismic governs over wind for the given parameters.

    # Source: IRC:SP:114-2018 guidance — Assumed — requires engineering confirmation.
    Not certified for construction use.
    """
    z = _ZONE_FACTORS.get(zone, 0)
    if zone <= 2:
        governs = "Wind likely governs over seismic in Zone II for typical bridges."
    elif zone == 3:
        governs = "Seismic and wind may be comparable in Zone III; check both. Assumed."
    else:
        governs = f"Seismic likely governs in Zone {zone} (Z={z:.2f}). Assumed."
    span_note = ""
    if span_m > 60:
        span_note = " Spans > 60 m may require site-specific response spectra per IRC:SP:114-2018."
    submersible_note = ""
    if bridge_type == "submersible":
        submersible_note = " For submersible bridges, hydrodynamic seismic effects must be assessed."
    return (
        f"{governs}{span_note}{submersible_note} "
        "Preliminary assessment only. Full IRC:SP:114-2018 analysis required. "
        "Assumed — requires engineering confirmation."
    )
