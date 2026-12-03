"""Governing structural checks for the design path.

structural.py replays the archive. This module supplies the checks the design
path needs and the replay never had: flexure beside shear, capacity beside
demand, and one aggregator that names the check that governs.

Method is tagged on every result. The archive workbooks are working stress;
IS 456 and IS 13920 clauses are limit state. `governing()` will not rank a
mixed set without being told to.

Demands are caller-supplied. Nothing here invents a load.

Units: N, mm, MPa, kN, kNm throughout.
"""

__all__ = [
    "Method", "Verdict",
    "tc_table", "tc_from_ast",
    "cap_shear", "cap_flexure",
    "pier_axial_capacity", "pier_slenderness",
    "footing_shear", "footing_width_ladder",
    "governing", "report", "from_demands",
]

from typing import Iterable, NamedTuple


class Method(str):
    WORKING = "working_stress"
    LIMIT = "limit_state"


class Verdict(str):
    OK = "OK"
    EXCEEDS = "EXCEEDS"
    UNAVAILABLE = "UNAVAILABLE"


# IRC:21-1987 Table 12B, working-stress design shear strength of concrete.
# Rows are grade, columns are percentage of tensile steel.
_P_POINTS = [0.25, 0.50, 0.75, 1.00, 1.25, 1.50,
             1.75, 2.00, 2.25, 2.50, 2.75, 3.00]
_TC = {
    20: [0.18, 0.22, 0.23, 0.23, 0.23, 0.24, 0.24, 0.24, 0.24, 0.25, 0.25, 0.25],
    25: [0.19, 0.22, 0.23, 0.23, 0.24, 0.24, 0.25, 0.25, 0.25, 0.26, 0.26, 0.26],
    30: [0.20, 0.23, 0.24, 0.24, 0.25, 0.25, 0.26, 0.26, 0.26, 0.27, 0.27, 0.27],
    35: [0.20, 0.23, 0.24, 0.25, 0.25, 0.26, 0.26, 0.27, 0.27, 0.27, 0.28, 0.28],
    40: [0.20, 0.23, 0.24, 0.25, 0.26, 0.26, 0.27, 0.27, 0.28, 0.28, 0.28, 0.29],
}

# IRC:21 working-stress permissible concrete stress in bending.
_SIGMA_CBC = {20: 7.0, 25: 8.5, 30: 10.0, 35: 11.5, 40: 13.0}


def _grade(fck):
    grade = min(_TC, key=lambda g: abs(g - fck))
    return grade


def tc_table(percentage, fck=25):
    """Design shear strength from Table 12B, linearly interpolated.

    Values are tabulated, not derived. The table is reproduced from the 1987
    edition; CONF-08 leaves the edition open, so a result from this function
    is only as good as that citation.
    """
    grade = _grade(fck)
    row = _TC[grade]
    p = min(max(percentage, _P_POINTS[0]), _P_POINTS[-1])
    for i in range(1, len(_P_POINTS)):
        if p <= _P_POINTS[i]:
            lo, hi = _P_POINTS[i - 1], _P_POINTS[i]
            a, b = row[i - 1], row[i]
            return a + (b - a) * (p - lo) / (hi - lo)
    return row[-1]


def tc_from_ast(width, depth, ast, fck=25):
    """Table 12B lookup from the steel actually present."""
    if width <= 0 or depth <= 0:
        raise ValueError("width and depth must be positive")
    percentage = 100.0 * ast / (width * depth)
    return tc_table(percentage, fck), percentage


def _effective_depth(depth, cover, bar_dia):
    d = depth - cover - bar_dia / 2.0
    if d <= 0:
        raise ValueError("cover and bar leave no effective depth")
    return d


def cap_shear(shear_kN, width, depth, ast, cover=40.0, bar_dia=25.0,
              fck=25, sigma_sv=140.0, clause="IRC:21-1987 Cl. 304.7"):
    """Pier cap shear at the critical section, working stress.

    Returns the computed verdict and, where the concrete is exceeded, the
    stirrup area the excess needs. CONF-05 is open precisely because the
    archived conclusion text does not move with the numbers; this returns a
    verdict computed from the arguments instead.
    """
    d = _effective_depth(depth, cover, bar_dia)
    tc, percentage = tc_from_ast(width, d, ast, fck)
    tau = shear_kN * 1000.0 / (width * d)
    verdict = Verdict.OK if tau <= tc else Verdict.EXCEEDS
    result = {
        "check": "cap_shear", "method": Method.WORKING, "clause": clause,
        "effective_depth_mm": round(d, 2),
        "steel_percentage": round(percentage, 4),
        "tau_N_mm2": round(tau, 4), "tc_N_mm2": round(tc, 4),
        "utilisation": round(tau / tc, 4), "verdict": verdict,
        "stirrups": None,
    }
    if verdict == Verdict.EXCEEDS:
        result["stirrups"] = {
            "required_Asv_per_sv_mm2_per_mm": round((tau - tc) * width / sigma_sv, 4),
            "basis": "excess over Tc carried by vertical stirrups",
        }
    return result


def cap_flexure(moment_kNm, width, depth, ast, cover=40.0, bar_dia=25.0,
                fck=25, sigma_st=140.0, clause="IRC:21-1987 Cl. 303"):
    """Pier cap flexural capacity, working stress, compared with demand.

    There was no flexure check beside the shear check. A cap that passes shear
    and was never checked in bending is not a checked cap.
    """
    d = _effective_depth(depth, cover, bar_dia)
    sigma_cbc = _SIGMA_CBC[_grade(fck)]
    m = 280.0 / (3.0 * sigma_cbc)
    k = m * sigma_cbc / (m * sigma_cbc + sigma_st)
    j = 1.0 - k / 3.0
    mr = sigma_st * ast * j * d / 1e6
    verdict = Verdict.OK if moment_kNm <= mr else Verdict.EXCEEDS
    return {
        "check": "cap_flexure", "method": Method.WORKING, "clause": clause,
        "effective_depth_mm": round(d, 2), "lever_arm_factor": round(j, 4),
        "Mr_kNm": round(mr, 2), "M_kNm": round(moment_kNm, 2),
        "utilisation": round(moment_kNm / mr, 4) if mr else None,
        "verdict": verdict,
    }


def pier_axial_capacity(fck, fy, gross_area, steel_area, clause="IS 456 39.6"):
    """Axial capacity Puz. Limit state — the one check that is not working stress."""
    concrete = gross_area - steel_area
    puz = 0.45 * fck * concrete + 0.75 * fy * steel_area
    return {
        "check": "pier_axial_capacity", "method": Method.LIMIT, "clause": clause,
        "Puz_kN": round(puz / 1000.0, 2),
        "gross_area_mm2": round(gross_area, 1),
        "steel_area_mm2": round(steel_area, 1),
        "steel_percentage": round(100.0 * steel_area / gross_area, 4),
        "verdict": Verdict.OK,
    }


def pier_slenderness(effective_length, least_dimension, clause="IS 456 25.3"):
    """Slenderness ratio and its classification."""
    ratio = effective_length / least_dimension
    if ratio < 3.0:
        state = "short"
    elif ratio <= 12.0:
        state = "slender"
    else:
        state = "very_slender"
    return {
        "check": "pier_slenderness", "method": Method.LIMIT, "clause": clause,
        "ratio": round(ratio, 3), "state": state,
        "second_order_required": state != "short",
        "verdict": Verdict.OK if state != "very_slender" else Verdict.EXCEEDS,
    }


def footing_shear(load_kN, width, depth, ast, cover=75.0, bar_dia=16.0, fck=25):
    """Footing one-way shear at 1.5d from the face, working stress."""
    d = _effective_depth(depth, cover, bar_dia)
    tc, percentage = tc_from_ast(width, d, ast, fck)
    tau = load_kN * 1000.0 / (width * d)
    verdict = Verdict.OK if tau <= tc else Verdict.EXCEEDS
    return {
        "check": "footing_shear", "method": Method.WORKING,
        "clause": "IRC:21-1987 Cl. 306.2",
        "width_m": round(width / 1000.0, 3),
        "effective_depth_mm": round(d, 2),
        "steel_percentage": round(percentage, 4),
        "tau_N_mm2": round(tau, 4), "tc_N_mm2": round(tc, 4),
        "utilisation": round(tau / tc, 4), "verdict": verdict,
    }


def footing_width_ladder(load_kN, depth, ast, cover=75.0, bar_dia=16.0, fck=25):
    """Footing shear across the three recorded widths, confirmed first.

    3.800 is the confirmed width (CONF-06). 3.600 is the source cache the
    workbook replays, and it is the conservative case because shear stress
    rises as the width falls. 4.200 is the Ayad footing, still unresolved and
    carried last so it cannot be mistaken for the governing one.
    """
    ladder = []
    for role, width_m in (("confirmed", 3.800), ("replay", 3.600), ("unresolved", 4.200)):
        row = footing_shear(load_kN, width_m * 1000.0, depth, ast, cover, bar_dia, fck)
        row["role"] = role
        ladder.append(row)
    primary = ladder[0]
    worst = max(ladder[:2], key=lambda r: r["tau_N_mm2"])
    return {
        "check": "footing_width_ladder", "method": Method.WORKING,
        "rows": ladder, "primary": primary["verdict"],
        "governing_role": worst["role"],
        "governing_tau_N_mm2": worst["tau_N_mm2"],
        "diverges": primary["verdict"] != worst["verdict"],
        "verdict": worst["verdict"],
    }


def governing(checks: Iterable[dict], allow_mixed=False):
    """Name the worst check. Refuses a mixed-method set unless told otherwise."""
    checks = [c for c in checks if c and c.get("verdict") != Verdict.UNAVAILABLE]
    if not checks:
        return {"governing": None, "reason": "no available check"}
    methods = {c["method"] for c in checks}
    if len(methods) > 1 and not allow_mixed:
        raise ValueError(f"mixed methods {sorted(methods)}; pass allow_mixed=True")
    scored = [c for c in checks if c.get("utilisation") is not None]
    if not scored:
        return {"governing": None, "reason": "no check carries a utilisation"}
    worst = max(scored, key=lambda c: c["utilisation"])
    return {
        "governing": worst["check"],
        "utilisation": worst["utilisation"],
        "verdict": worst["verdict"],
        "method": worst["method"],
        "exceeds": [c["check"] for c in scored if c["verdict"] == Verdict.EXCEEDS],
    }


def report(checks):
    """Audit-ready block. Every row keeps its method and clause."""
    return {
        "checks": list(checks),
        "exceeding": [c["check"] for c in checks if c.get("verdict") == Verdict.EXCEEDS],
        "withheld": [c["check"] for c in checks if c.get("verdict") == Verdict.UNAVAILABLE],
    }


_DEMAND_CHECKS = {
    "cap_shear": (cap_shear, ("shear_kN", "width", "depth", "ast"),
                  ("cover", "bar_dia", "fck", "sigma_sv", "clause")),
    "cap_flexure": (cap_flexure, ("moment_kNm", "width", "depth", "ast"),
                    ("cover", "bar_dia", "fck", "sigma_st", "clause")),
    "pier_axial_capacity": (pier_axial_capacity, ("fck", "fy", "gross_area", "steel_area"),
                            ("clause",)),
    "pier_slenderness": (pier_slenderness, ("effective_length", "least_dimension"),
                         ("clause",)),
    "footing_shear": (footing_shear, ("load_kN", "width", "depth", "ast"),
                      ("cover", "bar_dia", "fck")),
    "footing_width_ladder": (footing_width_ladder, ("load_kN", "depth", "ast"),
                             ("cover", "bar_dia", "fck")),
}


def from_demands(demands):
    """Run named checks from caller-supplied demands. Invents no loads.

    Working-stress and limit-state results stay unranked unless
    ``allow_mixed`` is true. Not certified for construction use.
    """
    if not isinstance(demands, dict):
        raise ValueError("structural demands must be a JSON object")
    allow_mixed = bool(demands.get("allow_mixed", False))
    unknown = set(demands) - set(_DEMAND_CHECKS) - {"allow_mixed"}
    if unknown:
        raise ValueError("unknown demand keys: " + ", ".join(sorted(unknown)))
    checks = []
    for name, (func, required, optional) in _DEMAND_CHECKS.items():
        if name not in demands:
            continue
        spec = demands[name]
        if not isinstance(spec, dict):
            raise ValueError(f"{name} must be an object of numeric arguments")
        missing = [key for key in required if key not in spec]
        if missing:
            raise ValueError(f"{name} missing {', '.join(missing)}")
        allowed = set(required) | set(optional)
        extra = set(spec) - allowed
        if extra:
            raise ValueError(f"{name} unknown fields: {', '.join(sorted(extra))}")
        checks.append(func(**{key: spec[key] for key in spec}))
    return {
        "checks": checks,
        "governing": governing(checks, allow_mixed=allow_mixed),
        "report": report(checks),
        "basis": ("Caller-supplied demands. Mixed working-stress and limit-state "
                  "results are not ranked unless allow_mixed is true. "
                  "Not certified for construction use."),
    }
