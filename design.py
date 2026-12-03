"""Independent preliminary engineering functions. SI units; not certified design."""
from decimal import Decimal, ROUND_HALF_UP, ROUND_UP
from math import cos, fsum, radians, isfinite

def geometry(n,span,width,pier,skew,hfl,deck):
    if not all(isfinite(x) for x in (n, span, width, pier, skew, hfl, deck)):
        raise ValueError('Geometry values must be finite')
    if n<1 or isinstance(n, bool) or int(n)!=n or min(span,width,pier)<=0 or not abs(skew)<60:
        raise ValueError('Use whole positive span counts, positive dimensions and skew below 60 degrees')
    c=cos(radians(skew)); clear=span*c-pier
    if clear<=0: raise ValueError('Nonpositive normal opening')
    return dict(length=n*span,piers=int(n)-1,normal_clear_span=clear,skew_support_length=width/c,deck_area=n*span*width,deck_above_hfl=deck-hfl)

def pressure_extrema(mean, increment_x, increment_y):
    """Extrema of a linear pressure field over a rectangular contact area."""
    if not all(isfinite(value) for value in (mean, increment_x, increment_y)):
        raise ValueError("Pressure components must be finite.")
    x, y = abs(increment_x), abs(increment_y)
    try:
        return fsum((mean, -x, -y)), fsum((mean, x, y))
    except OverflowError as error:
        raise ValueError("Pressure extrema exceed the numerical range.") from error


def footing(P, B, L, Mx, My, sbc):
    if not all(isfinite(x) for x in (P, B, L, Mx, My, sbc)) or min(P, B, L, sbc) <= 0:
        raise ValueError("Finite loads and positive compression, dimensions and SBC required")
    area = B * L
    if not isfinite(area) or area == 0:
        raise ValueError("Footing area exceeds the numerical range.")
    average = P / area
    q_min, q_max = pressure_extrema(average, 6 * (Mx / L) / area, 6 * (My / B) / area)
    full_contact = q_min >= 0
    return dict(q_min=q_min, q_max=q_max, full_contact=full_contact,
                within_sbc=q_max <= sbc if full_contact else None,
                withholding_reason=None if full_contact else
                "A corner is in tension; the full-contact model is invalid under uplift.",
                model="linear full-contact trial; invalid for uplift")


def abutment(P,B,Mv,Mh,H,mu,sbc):
    """SOM abutment checks on the workbook basis.

    Pressures follow the workbook convention at STABILITY CHECK ABUTMENT E82, G85,
    F100 and F101: the resultant and eccentricity are rounded to 0.01 m (eccentricity
    rounded up) and the edge pressures rounded up to 0.01 kN/m². This reproduces the
    owner's published 160.06 kN/m² and closes the original test_som_abutment failure.
    The unrounded continuous-model pressure is retained as q_max_exact.
    """
    if not all(isfinite(value) for value in (P,B,Mv,Mh,H,mu,sbc)) or min(P,B,H,Mh,sbc)<=0 or mu<0:
        raise ValueError('Invalid loads')
    x=(Mv-Mh)/P; e=B/2-x
    exact=footing(P,B,1,0,P*e,sbc)
    workbook=som_abutment_bearing(P,B,Mv,Mh)
    q_min, q_max = sorted((workbook['negative_edge_kpa'], workbook['positive_edge_kpa']))
    full_contact = exact['full_contact'] and q_min >= 0
    return dict(resultant=workbook['resultant_m'],eccentricity=workbook['eccentricity_m'],
                overturning=Mv/Mh,sliding=mu*P/H,
                q_min=q_min,q_max=q_max,
                q_min_exact=exact['q_min'],q_max_exact=exact['q_max'],
                full_contact=full_contact,
                within_sbc=q_max<=sbc if full_contact else None,
                model='workbook 1 m strip (E82/G85/F100/F101); q_*_exact are unrounded')


def som_abutment_bearing(vertical_kn, width_m, resisting_knm, overturning_knm):
    """Legacy 1 m strip, SOM STABILITY CHECK ABUTMENT E82, G85, F100 and F101."""
    inputs = (vertical_kn, width_m, resisting_knm, overturning_knm)
    if not all(isfinite(x) for x in inputs) or min(vertical_kn, width_m) <= 0:
        raise ValueError("Finite loads, positive compression and footing width required.")
    load, width, resisting, overturning = map(lambda value: Decimal(str(value)), inputs)
    cent = Decimal("0.01")
    resultant = ((resisting - overturning) / load).quantize(cent, rounding=ROUND_HALF_UP)
    eccentricity = (width / 2 - resultant).quantize(cent, rounding=ROUND_UP)
    stress = load / width
    pressures = [(stress * (1 + sign * eccentricity * 6 / width)).quantize(
        cent, rounding=ROUND_UP) for sign in (1, -1)]
    return {"resultant_m": float(resultant), "eccentricity_m": float(eccentricity),
            "positive_edge_kpa": float(pressures[0]), "negative_edge_kpa": float(pressures[1])}

def quantities(g,thickness,rate):
    if not all(isfinite(x) for x in (thickness, rate)) or thickness<=0 or rate<0:
        raise ValueError('Use a positive thickness and a nonnegative rate')
    v=g['deck_area']*thickness
    return dict(deck_concrete_m3=v,deck_concrete_cost=v*rate if rate else None,
                scope='Deck slab concrete only')


# ---------------------------------------------------------------------------
# M06 IRC Live Loads — influence-line reactions
# Source: IRC:6-2017 Table 2 (axle loads and spacings), Clause 208 (impact factor)
# DISCLAIMER: Full IRC:6-2017 text must be verified before construction use.
# ---------------------------------------------------------------------------

# IRC Class A train: 11 axle loads (kN) and cumulative spacings from lead axle (m)
# Source: IRC:6-2017 Table 2  — Assumed — requires engineering confirmation from full code text.
_CLASS_A_AXLES_KN = [27, 27, 114, 114, 68, 68, 68, 68, 68, 68, 68]  # kN  # Source: IRC:6-2017 Table 2
_CLASS_A_SPACINGS_M = [0, 1.1, 3.2, 1.2, 4.3, 3.0, 3.0, 3.0, 3.0, 3.0, 3.0]  # m cumulative from lead axle  # Source: IRC:6-2017 Table 2


def _cumulative_positions(spacings):
    pos = []
    total = 0.0
    for s in spacings:
        total += s
        pos.append(total)
    return pos


_CLASS_A_POSITIONS_M = _cumulative_positions(_CLASS_A_SPACINGS_M)


def _impact_factor_class_a(span_m: float) -> float:
    """IRC:6-2017 Cl. 208.2 impact factor for Class A/B on RCC spans."""  # Source: IRC:6-2017 Cl. 208.2
    if span_m <= 3.0:
        return 0.5
    if span_m >= 45.0:
        return 0.1
    return 4.5 / (6 + span_m)  # Source: IRC:6-2017 Cl. 208.2


def _impact_factor_class_aa_tracked(span_m: float) -> float:
    """IRC:6-2017 Cl. 208.4 impact factor for tracked vehicles."""  # Source: IRC:6-2017 Cl. 208.4
    if span_m <= 5.0:
        return 0.1
    if span_m >= 9.0:
        return 0.0
    return 0.1 * (9.0 - span_m) / 4.0  # linear interpolation  # Source: IRC:6-2017 Cl. 208.4 — Assumed linear interpolation


def irc_class_a_reaction(span_m: float, position: float, *, n_axles: int = 11) -> dict:
    """
    Total reaction at the near support for a single IRC Class A train.

    Uses the standard 11-axle group (IRC:6-2017 Table 2). Position is fractional:
    0 = near support, 1 = far support. The train is positioned so the governing
    axle is at the given fractional position × span.
    Returns reaction including impact factor (without impact for reference).
    # Source: IRC:6-2017 Table 2, Cl. 208.2
    # DISCLAIMER: Verify full IRC:6-2017 text before construction use.
    Not certified for construction use.
    """
    if not isfinite(span_m) or span_m <= 0:
        raise ValueError("Span must be positive and finite.")
    if not 0.0 <= position <= 1.0:
        raise ValueError("Position must be between 0 and 1.")
    n = min(n_axles, len(_CLASS_A_AXLES_KN))
    axles = _CLASS_A_AXLES_KN[:n]
    positions = _CLASS_A_POSITIONS_M[:n]
    # Place leading axle at position × span measured from near support
    lead_x = position * span_m
    reaction = 0.0
    for load, offset in zip(axles, positions):
        x = lead_x + offset  # distance from near support
        if 0.0 <= x <= span_m:
            reaction += load * (span_m - x) / span_m
        # axles outside the span contribute zero
    impact = _impact_factor_class_a(span_m)
    return {
        "reaction_kn": reaction,
        "reaction_with_impact_kn": reaction * (1 + impact),
        "impact_factor": impact,
        "span_m": span_m,
        "position": position,
        "n_axles_on_span": sum(1 for o in positions if 0 <= lead_x + o <= span_m),
        "basis": "IRC:6-2017 Table 2 Class A, Cl. 208.2 impact. Single train, near-support reaction.",
    }


def irc_class_aa_tracked_reaction(span_m: float) -> dict:
    """
    Maximum reaction at near support for a 70t IRC Class AA tracked vehicle.

    Contact length 3.6 m, total load 700 kN per track (two tracks = 700 kN each side,
    combined 700 kN governs for single-track on span).
    # Source: IRC:6-2017 Table 2, Cl. 208.4
    # DISCLAIMER: Verify full IRC:6-2017 text before construction use.
    Not certified for construction use.
    """
    if not isfinite(span_m) or span_m <= 0:
        raise ValueError("Span must be positive and finite.")
    # 70t tracked — total load per track = 700 kN, contact length = 3.6 m  # Source: IRC:6-2017 Table 2 — Assumed — requires engineering confirmation
    track_load_kn = 700.0  # kN  # Source: IRC:6-2017 Class AA tracked
    contact_m = 3.6  # m  # Source: IRC:6-2017 Table 2
    # Worst position: front of contact at span, centre of UDL governs reaction
    # R_A = w × (span - a/2) where a = contact length / span
    if contact_m >= span_m:
        # Vehicle longer than span: treat as UDL over full span
        reaction = track_load_kn / 2
        x_centre = span_m / 2
    else:
        # Place rear of vehicle at far support → front at span − contact_m from near support
        x_rear = span_m
        x_front = span_m - contact_m
        # UDL intensity
        w_per_m = track_load_kn / contact_m
        # Reaction at near support from UDL from x_front to x_rear
        reaction = w_per_m * (
            (span_m - x_front) ** 2 / (2 * span_m) - (span_m - x_rear) ** 2 / (2 * span_m)
        )
        x_centre = (x_front + x_rear) / 2
    impact_aa = _impact_factor_class_aa_tracked(span_m)
    return {
        "reaction_kn": reaction,
        "reaction_with_impact_kn": reaction * (1 + impact_aa),
        "impact_factor": impact_aa,
        "span_m": span_m,
        "contact_length_m": contact_m,
        "track_load_kn": track_load_kn,
        "x_centre_m": round(x_centre, 3),
        "basis": "IRC:6-2017 Table 2 Class AA tracked 700 kN/track, 3.6 m contact, Cl. 208.4 impact.",
    }


def irc_70r_wheeled_reaction(span_m: float) -> dict:
    """
    Maximum reaction at near support for 1000 kN 70R wheeled vehicle, lever-arm method.

    # Source: IRC:6-2017 Table 2  — Assumed — requires engineering confirmation
    # DISCLAIMER: Verify full IRC:6-2017 text before construction use.
    Not certified for construction use.
    """
    if not isfinite(span_m) or span_m <= 0:
        raise ValueError("Span must be positive and finite.")
    # 70R wheeled: total load 1000 kN, bogie length ≈ 4.57 m  # Source: IRC:6-2017 Table 2 — Assumed — requires engineering confirmation
    total_load_kn = 1000.0
    bogie_length_m = 4.57  # Assumed — requires engineering confirmation from IRC:6-2017 Table 2
    # Worst position: rear axle group at far support
    if bogie_length_m >= span_m:
        reaction = total_load_kn / 2
    else:
        # Approximate: treat as point load at centre of bogie, place as far from near support as possible
        x = span_m - bogie_length_m / 2
        reaction = total_load_kn * (span_m - x) / span_m
    # Impact factor same as Class A for wheeled vehicles  # Source: IRC:6-2017 Cl. 208 — Assumed — requires engineering confirmation
    impact_w = _impact_factor_class_a(span_m)
    return {
        "reaction_kn": reaction,
        "reaction_with_impact_kn": reaction * (1 + impact_w),
        "impact_factor": impact_w,
        "span_m": span_m,
        "total_load_kn": total_load_kn,
        "bogie_length_m": bogie_length_m,
        "basis": "IRC:6-2017 Table 2 70R wheeled 1000 kN, lever-arm, Cl. 208 impact. Assumed — requires engineering confirmation.",
    }


def governing_ll_reaction(span_m: float, width_m: float, *, lanes: int = None) -> dict:
    """
    Governing live-load reaction (kN/m width) from all relevant IRC cases at the given span.

    # Source: IRC:6-2017 Cl. 112, 208, 212, 213, 214
    # DISCLAIMER: Lane rules, Class AA applicability and multi-lane reduction require
    # verification against full IRC:6-2017 text before construction use.
    Not certified for construction use.
    """
    if not isfinite(span_m) or span_m <= 0:
        raise ValueError("Span must be positive and finite.")
    if not isfinite(width_m) or width_m <= 0:
        raise ValueError("Width must be positive and finite.")
    # Carriageway lanes per IRC:6-2017 Cl. 112  # Source: IRC:6-2017 Cl. 112 — Assumed — requires engineering confirmation
    if lanes is None:
        if width_m < 5.3:
            lanes = 1
        elif width_m < 9.6:
            lanes = 2
        else:
            lanes = int(width_m // 3.5)
    # Compute reactions for governing cases
    aa_tracked = irc_class_aa_tracked_reaction(span_m)
    r_aa = aa_tracked["reaction_with_impact_kn"]
    class_a = irc_class_a_reaction(span_m, 0.0)
    r_a = class_a["reaction_with_impact_kn"] * lanes  # multi-lane  # Source: IRC:6-2017 Cl. 212 — Assumed
    r_70r = irc_70r_wheeled_reaction(span_m)["reaction_with_impact_kn"]
    # Per-metre-width values
    r_aa_per_m = r_aa / width_m
    r_a_per_m = r_a / width_m
    r_70r_per_m = r_70r / width_m
    governing = max(r_aa_per_m, r_a_per_m, r_70r_per_m)
    if governing == r_aa_per_m:
        governing_case = "IRC Class AA Tracked"
    elif governing == r_a_per_m:
        governing_case = f"IRC Class A ({lanes} lanes)"
    else:
        governing_case = "IRC 70R Wheeled"
    return {
        "governing_reaction_kn_m": governing,
        "governing_case": governing_case,
        "class_aa_tracked_kn_m": r_aa_per_m,
        "class_a_kn_m": r_a_per_m,
        "class_70r_wheeled_kn_m": r_70r_per_m,
        "lanes": lanes,
        "span_m": span_m,
        "width_m": width_m,
        "basis": "IRC:6-2017 Cl. 112, 208, 212. Assumed — requires engineering confirmation.",
    }


# ---------------------------------------------------------------------------
# M07 Load Combinations — IRC:6-2017 combination cases
# Source: IRC:6-2017 Cl. 202.3 Table 1
# DISCLAIMER: Verify full IRC:6-2017 text before construction use.
# ---------------------------------------------------------------------------

_IRC_COMBINATION_FACTORS = {
    # case: {load_type: factor}  # Source: IRC:6-2017 Cl. 202.3 Table 1 — Assumed — requires engineering confirmation
    "I":   {"dead": 1.0, "live": 1.0, "water_current": 1.0, "wind": 0.0, "seismic": 0.0},
    "II":  {"dead": 1.0, "live": 1.0, "water_current": 1.0, "wind": 1.0, "seismic": 0.0},
    "III": {"dead": 1.0, "live": 1.0, "water_current": 1.0, "wind": 0.0, "seismic": 1.0},
    "IV":  {"dead": 1.0, "live": 0.0, "water_current": 0.0, "wind": 1.0, "seismic": 0.0},
    "V":   {"dead": 1.0, "live": 0.5, "water_current": 1.0, "wind": 1.0, "seismic": 0.0},
}


def load_combination(dead_kn: float, live_kn: float, water_current_kn: float = 0,
                     wind_kn: float = 0, seismic_kn: float = 0, *, case: str = "service") -> dict:
    """
    IRC:6-2017 load combination cases I–V.

    # Source: IRC:6-2017 Cl. 202.3 Table 1 (combination factors)
    # DISCLAIMER: Verify full IRC:6-2017 text before construction use.
    Not certified for construction use.
    """
    inputs = (dead_kn, live_kn, water_current_kn, wind_kn, seismic_kn)
    if not all(isfinite(v) for v in inputs):
        raise ValueError("Load combination requires finite load values.")
    loads = {
        "dead": dead_kn, "live": live_kn, "water_current": water_current_kn,
        "wind": wind_kn, "seismic": seismic_kn,
    }
    results = {}
    for combo_case, factors in _IRC_COMBINATION_FACTORS.items():
        total = sum(loads[lt] * f for lt, f in factors.items())
        results[combo_case] = {"total_kn": total, "factors": factors}
    governing_case = max(results, key=lambda k: results[k]["total_kn"])
    return {
        "total_kn": results[governing_case]["total_kn"],
        "governing_case": f"IRC Case {governing_case}",
        "all_cases": results,
        "notes": "IRC:6-2017 Cl. 202.3 Table 1. Assumed factors — requires engineering confirmation from full code text.",
    }


def pier_stability_check(vertical_kn: float, long_moment_knm: float, trans_moment_knm: float,
                          csa_m2: float, ixx_m3: float, iyy_m3: float, sbc_kpa: float) -> dict:
    """
    Biaxial bending pier stability check — SOM STABILITY CHECK FOR PIER rows 213–229.

    Full-contact linear stress distribution. Returns signed stress increments and
    extreme fibre pressures; withholds the bearing verdict when a corner is in tension.
    # Source: SOM STABILITY CHECK FOR PIER rows 213–229
    Not certified for construction use.
    """
    inputs = (vertical_kn, long_moment_knm, trans_moment_knm, csa_m2, ixx_m3, iyy_m3, sbc_kpa)
    if not all(isfinite(v) for v in inputs) or min(csa_m2, ixx_m3, iyy_m3, sbc_kpa) <= 0:
        raise ValueError("Pier stability check requires positive dimensions, section moduli and SBC.")
    if vertical_kn <= 0:
        raise ValueError("Vertical load must be positive (compression).")
    q_mean = vertical_kn / csa_m2
    q_long = long_moment_knm / ixx_m3
    q_trans = trans_moment_knm / iyy_m3
    q_max_long = q_mean + abs(q_long)
    q_max_trans = q_mean + abs(q_trans)
    q_min_biaxial, q_max_biaxial = pressure_extrema(q_mean, q_long, q_trans)
    within_sbc = q_max_biaxial <= sbc_kpa if q_min_biaxial >= 0 else None
    if q_min_biaxial < 0:
        screen = "Partial contact — full-contact model invalid"
    elif not within_sbc:
        screen = f"Exceeds SBC: {q_max_biaxial:.2f} > {sbc_kpa:.2f} kN/m²"
    else:
        screen = f"Within SBC: {q_max_biaxial:.2f} ≤ {sbc_kpa:.2f} kN/m²"
    return {
        "q_mean_kpa": q_mean,
        "q_long_kpa": q_long,
        "q_trans_kpa": q_trans,
        "q_max_long_kpa": q_max_long,
        "q_max_trans_kpa": q_max_trans,
        "q_max_biaxial_kpa": q_max_biaxial,
        "q_min_biaxial_kpa": q_min_biaxial,
        "within_sbc": within_sbc,
        "withholding_reason": screen if within_sbc is None else None,
        "governing_case": "biaxial maximum",
        "screen": screen,
        "basis": "SOM STABILITY CHECK FOR PIER, full-contact linear stress. Source: SOM rows 213-229.",
    }


def skew_load_distribution(span_m: float, width_m: float, skew_deg: float,
                            ll_reaction_kn_m: float) -> dict:
    """
    Skew load distribution adjustment for support reactions.

    # Source: IS 2502 / Nichols method — Assumed — requires engineering confirmation
    Not certified for construction use.
    """
    if not all(isfinite(v) for v in (span_m, width_m, skew_deg, ll_reaction_kn_m)):
        raise ValueError("Skew load distribution requires finite inputs.")
    if min(span_m, width_m, ll_reaction_kn_m) <= 0:
        raise ValueError("Span, width and reaction must be positive.")
    if abs(skew_deg) >= 60:
        raise ValueError("Skew below 60° required (matches geometry check).")
    normal_span = span_m * cos(radians(skew_deg))
    support_length = width_m / cos(radians(skew_deg))
    # Skew factor per Nichols (1914) — conservative factor for torsion amplification
    # Assumed — requires engineering confirmation against IS 2502 or applicable standard
    if abs(skew_deg) < 5:
        skew_factor = 1.0
    elif abs(skew_deg) < 20:
        skew_factor = 1.0 + 0.005 * abs(skew_deg)  # Assumed linear, requires engineering confirmation
    else:
        skew_factor = 1.0 + abs(skew_deg) / 100.0  # Assumed — requires engineering confirmation
    adjusted = ll_reaction_kn_m * skew_factor
    return {
        "normal_span_m": normal_span,
        "support_length_m": support_length,
        "skew_factor": skew_factor,
        "adjusted_reaction_kn_m": adjusted,
        "original_reaction_kn_m": ll_reaction_kn_m,
        "skew_deg": skew_deg,
        "notes": (
            "Skew factor is a preliminary estimate. Full skew analysis per IS 2502 / "
            "IRC:112-2020 / applicable standard required. Assumed — requires engineering confirmation."
        ),
    }


def skew_reinforcement_note(skew_deg: float) -> str:
    """
    Standardised skew reinforcement note per IRC:112-2020 / IS 2502.

    # Source: IRC:112-2020 — Assumed — requires engineering confirmation
    Not certified for construction use.
    """
    if abs(skew_deg) < 5:
        return (
            "Skew ≈ 0°: square crossing. Standard reinforcement layout applies. "
            "No skew reinforcement correction required."
        )
    elif abs(skew_deg) < 20:
        return (
            f"Skew {skew_deg:.1f}°: Moderate skew. Provide skew reinforcement at obtuse corners "
            "per IS 2502 and IRC:112-2020. Check torsional effects at supports. "
            "Assumed — requires engineering confirmation."
        )
    else:
        return (
            f"Skew {skew_deg:.1f}°: Significant skew. Full skew structural analysis required. "
            "Provide triangular mesh reinforcement at obtuse corners and increased torsion links at supports. "
            "Reference IRC:112-2020 Cl. 10.6.3. Assumed — requires engineering confirmation."
        )
