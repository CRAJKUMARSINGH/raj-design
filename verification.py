"""Mode A — Trial dimension verification for BridgeProject inputs. Not certified for construction use."""

from __future__ import annotations

from datetime import datetime, timezone
from math import isfinite, radians, cos


def _safe(func, *args, **kwargs):
    """Call func and return (result, None) or (None, error_string)."""
    try:
        return func(*args, **kwargs), None
    except Exception as exc:  # noqa: BLE001
        return None, str(exc)


def verify_trial_design(project) -> dict:
    """
    Run all independent checks for the BridgeProject input set.

    For each check: {name, status, value, limit, units, notes}.
    Returns {project_name, checks, governing_case, all_pass, timestamp}.
    Not certified for construction use.
    """
    from design import geometry, footing, pier_stability_check, governing_ll_reaction
    from hydraulics import manning_flow, som_scour, som_river_section
    from seismic import seismic_base_shear

    checks = []

    # 1. Geometry check
    if (project.span_cc_m and project.deck_width_m and project.pier_width_m
            and project.n_spans and project.hfl_m is not None
            and project.deck_level_m is not None):
        result, err = _safe(
            geometry,
            project.n_spans, project.span_cc_m, project.deck_width_m,
            project.pier_width_m, project.skew_deg,
            project.hfl_m, project.deck_level_m,
        )
        if err:
            checks.append({
                "name": "Geometry", "status": "fail",
                "value": None, "limit": None, "units": None,
                "notes": err,
            })
        else:
            clear = result["normal_clear_span"]
            checks.append({
                "name": "Geometry — clear span",
                "status": "pass" if clear > 0 else "fail",
                "value": round(clear, 3), "limit": 0, "units": "m",
                "notes": f"Normal clear span = {clear:.3f} m.",
            })
    else:
        checks.append({
            "name": "Geometry", "status": "withheld",
            "value": None, "limit": None, "units": None,
            "notes": "Geometry inputs unavailable.",
        })

    # 2. Deck-above-HFL check
    if project.hfl_m is not None and project.deck_level_m is not None:
        deck_above = project.deck_level_m - project.hfl_m
        min_clearance = 0.15  # Assumed minimum freeboard — requires engineering confirmation
        status = "pass" if deck_above >= min_clearance else "fail"
        checks.append({
            "name": "Deck above HFL",
            "status": status,
            "value": round(deck_above, 3), "limit": min_clearance, "units": "m",
            "notes": f"Deck RL {project.deck_level_m} − HFL {project.hfl_m} = {deck_above:.3f} m. "
                     f"Min freeboard {min_clearance} m. Assumed — requires engineering confirmation.",
        })
    else:
        checks.append({
            "name": "Deck above HFL", "status": "withheld",
            "value": None, "limit": None, "units": None,
            "notes": "HFL or deck level not supplied.",
        })

    # 3. Hydraulic checks (scour estimate)
    if (project.discharge_m3s and project.silt_factor
            and project.span_cc_m and project.n_spans and project.pier_width_m):
        n_piers = max(project.n_spans - 1, 0)
        net_w = project.n_spans * project.span_cc_m - n_piers * project.pier_width_m
        intensity = project.discharge_m3s / net_w if net_w > 0 else None
        if intensity:
            mean_scour = 1.34 * (intensity ** 2 / project.silt_factor) ** (1 / 3)
            checks.append({
                "name": "Mean scour depth (Lacey)",
                "status": "pass",
                "value": round(mean_scour, 3), "limit": None, "units": "m",
                "notes": f"Q/L = {intensity:.3f} m²/s, f = {project.silt_factor}. "
                         "Review against founding level.",
            })
            if project.bed_level_m is not None:
                scour_level = project.bed_level_m - mean_scour
                checks.append({
                    "name": "Scour level vs founding level",
                    "status": "pass" if (project.founding_level_m is None
                                         or project.founding_level_m <= scour_level) else "review",
                    "value": round(scour_level, 3),
                    "limit": project.founding_level_m,
                    "units": "m RL",
                    "notes": "Scour level = bed level − mean scour. Founding level should be at or below.",
                })
    else:
        checks.append({
            "name": "Hydraulic checks", "status": "withheld",
            "value": None, "limit": None, "units": None,
            "notes": "discharge_m3s or silt_factor not supplied.",
        })

    # 4. Live load reaction
    if project.span_cc_m and project.deck_width_m:
        result, err = _safe(governing_ll_reaction, project.span_cc_m, project.deck_width_m)
        if err:
            checks.append({
                "name": "Governing LL reaction", "status": "review",
                "value": None, "limit": None, "units": "kN/m",
                "notes": err,
            })
        else:
            checks.append({
                "name": "Governing LL reaction",
                "status": "pass",
                "value": round(result["governing_reaction_kn_m"], 2),
                "limit": None, "units": "kN/m",
                "notes": f"Governing: {result['governing_case']}. With impact.",
            })
    else:
        checks.append({
            "name": "Governing LL reaction", "status": "withheld",
            "value": None, "limit": None, "units": None,
            "notes": "Span or width not supplied.",
        })

    # 5. Footing bearing check
    if project.sbc_kpa and project.span_cc_m and project.deck_width_m:
        # Approximate: use deck slab weight + live load as vertical
        deck_area = project.n_spans * project.span_cc_m * project.deck_width_m
        dl = deck_area * project.deck_thickness_m * project.unit_weight_concrete_kn_m3
        ll_per_m = checks[3].get("value") or 100.0
        ll = ll_per_m * project.span_cc_m
        n_piers = max(project.n_spans - 1, 0)
        if n_piers > 0:
            p_per_pier = (dl + ll) / n_piers
        else:
            p_per_pier = dl + ll
        # Approximate footing size
        fw = project.pier_width_m * 1.2 + 0.6
        fb = project.deck_width_m * 0.14 * 1.5
        result, err = _safe(footing, p_per_pier, fw, fb, 0, 0, project.sbc_kpa)
        if err:
            checks.append({
                "name": "Footing bearing (preliminary)", "status": "review",
                "value": None, "limit": project.sbc_kpa, "units": "kN/m²",
                "notes": err,
            })
        else:
            within = result.get("within_sbc")
            checks.append({
                "name": "Footing bearing (preliminary)",
                "status": "pass" if within else ("fail" if within is False else "review"),
                "value": round(result["q_max"], 2),
                "limit": project.sbc_kpa,
                "units": "kN/m²",
                "notes": f"Approximate P={p_per_pier:.1f} kN, fw={fw:.2f}m, fb={fb:.2f}m. "
                         "Preliminary estimate — requires structural design.",
            })
    else:
        checks.append({
            "name": "Footing bearing", "status": "withheld",
            "value": None, "limit": None, "units": None,
            "notes": "SBC or geometry not supplied.",
        })

    # 6. Seismic base shear estimate
    if project.hfl_m is not None and project.deck_level_m is not None:
        deck_area = project.n_spans * project.span_cc_m * project.deck_width_m
        total_weight = (deck_area * project.deck_thickness_m * project.unit_weight_concrete_kn_m3
                        * 1.3)  # Approximate 30% for substructure — Assumed
        result, err = _safe(seismic_base_shear, total_weight, project.seismic_zone)
        if err:
            checks.append({
                "name": "Seismic base shear", "status": "review",
                "value": None, "limit": None, "units": "kN",
                "notes": err,
            })
        else:
            checks.append({
                "name": "Seismic base shear (preliminary)",
                "status": "pass",
                "value": round(result["base_shear_vb_kn"], 1),
                "limit": None, "units": "kN",
                "notes": f"Zone {project.seismic_zone}, Ah={result['ah']:.4f}. "
                         "Preliminary estimate. Full IRC:SP:114-2018 analysis required.",
            })
    else:
        checks.append({
            "name": "Seismic base shear", "status": "withheld",
            "value": None, "limit": None, "units": None,
            "notes": "Weight estimate unavailable.",
        })

    # Determine overall result
    statuses = [c["status"] for c in checks]
    all_pass = all(s in ("pass", "withheld") for s in statuses)
    failing = [c["name"] for c in checks if c["status"] == "fail"]
    governing_case = failing[0] if failing else (
        "All pass" if all_pass else "Review required"
    )
    return {
        "project_name": getattr(project, "site_name", "") or "Bridge project",
        "checks": checks,
        "governing_case": governing_case,
        "all_pass": all_pass,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "basis": "Preliminary verification. Not certified for construction use.",
    }
