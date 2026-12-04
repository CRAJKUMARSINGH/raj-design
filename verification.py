"""Mode A — Trial dimension verification for BridgeProject inputs. Not certified for construction use."""

from __future__ import annotations

from datetime import datetime, timezone

from design_evidence import design_evidence


def _safe(func, *args, **kwargs):
    """Call func and return (result, None) or (None, error_string)."""
    try:
        return func(*args, **kwargs), None
    except Exception as exc:  # noqa: BLE001
        return None, str(exc)


def verify_trial_design(project, structural_demands=None) -> dict:
    """
    Run all independent checks for the BridgeProject input set.

    For each check: {name, status, value, limit, units, notes}.
    Returns {project_name, checks, governing_case, all_pass, timestamp}.
    Structural demand checks run only when the caller supplies
    ``structural_demands``; nothing here invents a load.
    Not certified for construction use.
    """
    from design import geometry, governing_ll_reaction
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
        checks.append({
            "name": "Deck above HFL",
            "status": "review",
            "value": round(deck_above, 3), "limit": None, "units": "m",
            "notes": f"Deck RL {project.deck_level_m} − HFL {project.hfl_m} = {deck_above:.3f} m. "
                     "Confirm the applicable flood level and clearance criterion.",
        })
    else:
        checks.append({
            "name": "Deck above HFL", "status": "withheld",
            "value": None, "limit": None, "units": None,
            "notes": "HFL or deck level not supplied.",
        })

    # 3. Hydraulic checks (scour estimate)
    if (project.discharge_m3s is not None and project.discharge_m3s > 0
            and project.silt_factor is not None and project.silt_factor > 0
            and project.span_cc_m and project.n_spans and project.pier_width_m):
        n_piers = max(project.n_spans - 1, 0)
        net_w = project.n_spans * project.span_cc_m - n_piers * project.pier_width_m
        intensity = project.discharge_m3s / net_w if net_w > 0 else None
        if intensity:
            mean_scour = 1.34 * (intensity ** 2 / project.silt_factor) ** (1 / 3)
            checks.append({
                "name": "Mean scour depth (Lacey)",
                "status": "review",
                "value": round(mean_scour, 3), "limit": None, "units": "m",
                "notes": f"Q/L = {intensity:.3f} m²/s, f = {project.silt_factor}. "
                         "Review against founding level.",
            })
            if project.bed_level_m is not None:
                scour_level = project.bed_level_m - mean_scour
                checks.append({
                    "name": "Scour level vs founding level",
                    "status": "withheld" if project.founding_level_m is None else "review",
                    "value": round(scour_level, 3),
                    "limit": project.founding_level_m,
                    "units": "m RL",
                    "notes": "Mean scour level only. Confirm the founding level and governing scour case.",
                })
        else:
            checks.append({
                "name": "Hydraulic checks", "status": "withheld",
                "value": None, "limit": None, "units": None,
                "notes": "A positive net waterway opening is required.",
            })
    else:
        checks.append({
            "name": "Hydraulic checks", "status": "withheld",
            "value": None, "limit": None, "units": None,
            "notes": "Positive discharge, silt factor and waterway dimensions are required.",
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
                "status": "review",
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
    checks.append({
        "name": "Footing bearing", "status": "withheld",
        "value": None, "limit": project.sbc_kpa, "units": "kN/m²",
        "notes": "Supply footing dimensions, governing forces and moments, and the approved bearing basis.",
    })
    if project.alignment == "skew" or project.skew_deg:
        checks.append({
            "name": "Structural effects of skew", "status": "withheld",
            "value": None, "limit": None, "units": None,
            "notes": "Supply verified skew load distribution and governing structural load cases.",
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
                "status": "review",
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

    # 7. Governing structural checks — design path, not archive replay.
    if structural_demands:
        from structural_governing import from_demands
        sg_result, err = _safe(from_demands, structural_demands)
        if err:
            checks.append({
                "name": "Governing structural checks", "status": "fail",
                "value": None, "limit": None, "units": None,
                "notes": err,
            })
        else:
            worst = sg_result["governing"]
            exceeds = sg_result["report"]["exceeding"]
            status = "fail" if exceeds else "review"
            checks.append({
                "name": "Governing structural checks",
                "status": status,
                "value": worst.get("utilisation"),
                "limit": 1.0,
                "units": None,
                "notes": (
                    f"Governing: {worst.get('governing')}. "
                    f"Method: {worst.get('method')}. "
                    f"Exceeding: {', '.join(exceeds) or 'none'}. "
                    "CONF-05 wording and CONF-08 edition remain open."
                ),
                "detail": sg_result,
            })
    else:
        checks.append({
            "name": "Governing structural checks", "status": "withheld",
            "value": None, "limit": None, "units": None,
            "notes": ("Supply cap shear, flexure or footing demands. "
                      "Archive replay in structural.py is not a demand check."),
        })

    # Determine overall result
    statuses = [c["status"] for c in checks]
    all_pass = bool(statuses) and all(s == "pass" for s in statuses)
    failing = [c["name"] for c in checks if c["status"] == "fail"]
    governing_case = failing[0] if failing else (
        "All pass" if all_pass else "Review required"
    )
    return {
        "project_name": getattr(project, "site_name", "") or "Bridge project",
        "checks": checks,
        "governing_case": governing_case,
        "all_pass": all_pass,
        "archive_design_evidence": design_evidence(bridge_type=project.bridge_type, alignment=project.alignment),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "basis": "Preliminary verification. Not certified for construction use.",
    }
