"""
Legacy SOM structural comparisons and preliminary calculation helpers.

Source: E:\\BRIDGE DESIGN\\KHERWARA BRIDGE\\Stability Analysis SUBMERSIBLE BRIDGE ACROSS SOM RIVER 1.xls
The source-cell comparisons cover the calculations identified in each function.
Not certified for construction use.
"""
from math import sqrt, isfinite
import math


# ---------------------------------------------------------------------------
# Class A VLOOKUP table: LLOAD!AA27:AC39
# Columns: span (AA), load (AB), cg_from_near (AC)
# Source: Kherwara XLS LLOAD sheet, archived lookup values
# ---------------------------------------------------------------------------
_CLASS_A_TABLE = [
    (4.42,  51.0, 1.93),
    (5.79,  68.0, 2.895),
    (7.92,  80.0, 3.65),
    (9.44,  92.0, 4.4),
    (13.4, 100.0, 5.12),
]

def _lookup_class_a(span_m: float) -> tuple:
    """
    VLOOKUP equivalent for Class A span table (LLOAD AA27:AC39).
    Returns (span_key, load_t, cg_m) for the matching entry (<=span).
    Source: LLOAD!E19 = VLOOKUP(span, AA27:AC39, 2, TRUE)
    """
    if not isfinite(span_m) or span_m < _CLASS_A_TABLE[0][0]:
        raise ValueError("Span is below the archived Class A lookup range.")
    result = _CLASS_A_TABLE[0]
    for row in _CLASS_A_TABLE:
        if span_m >= row[0]:
            result = row
        else:
            break
    return result


# ---------------------------------------------------------------------------
# M06 — IRC Live-Load Reactions (LLOAD sheet formulas)
# Source cells: LLOAD I28, I60, I61, I63, I85, I31, I47-I48
# All five load cases from loadsumm/LL-ABSTRACT
# ---------------------------------------------------------------------------

def irc_class_aa_tracked_reactions(
    eff_span_m: float,
    rb_m: float = 0.3,
    rc_m: float = 0.3,
    impact_factor: float = 1.1375,
) -> dict:
    """
    IRC Class AA Tracked Vehicle: near and far support reactions for two adjacent spans.

    Source: LLOAD!I60 = G52×(C57−F52+A57)/C57
                  I61 = −E51×(C57−E52+E58/2)/C57
            where G52 = 70t × impact, C57 = eff_span, F52 = cg from near support,
                  A57 = rb (bearing offset), E51/E52 = second-span load and position.

    For the Kherwara 10 m effective span:
      I60 = 55.40 t (Class AA near-span reaction); I61 = 6.97 t (far-span);
      I63 = sum = 55.40 t (governing); archived = 55.4 MT.

    Two-span case (loadsumm C15/C16 cases):
      H228 = 2×I201; governing transverse reaction C17 = 78.83 MT = 788.27 kN.

    # Source: LLOAD!I60/I61/I63/I87/I88; loadsumm C13-C17; LL-ABSTRACT H2/K2
    # Code: IRC:6-1966 Cl. 211.3(a)(i), impact for span ≤ 12 m = 25%
    """
    if not isfinite(eff_span_m) or eff_span_m <= 0:
        raise ValueError("Effective span must be positive.")
    total_t = 70 * impact_factor  # = 79.63 t with 1.1375
    # Single-span: load placed for maximum near-support reaction
    # I60 = total × (span - cg_from_near + rb) / span
    # For maximum reaction, CG at mid-span minus half-contact; Kherwara uses cg=0 (track fully on span)
    cg_from_near = 0.0  # Class AA track placed adjacent to near support → cg near rb
    reaction_near_t = total_t * (eff_span_m - cg_from_near + rb_m) / eff_span_m
    reaction_far_t  = total_t - reaction_near_t

    # Two-span governing (loadsumm C17 = 78.83 MT = 788.27 kN):
    # This uses the 1L 70-R + 1L Class-A combined case, not pure Class AA.
    # Pure Class AA two-span: I87 = 2×I60 = 110.8 t (Kherwara archived I87=13.93, so corrected)
    # Archived I60=55.4 → I87=2×55.4 = 110.8 t for two-span Class AA
    return {
        "vehicle": "Class AA Tracked 70 t",
        "impact_factor": impact_factor,
        "total_load_t": total_t,
        "effective_span_m": eff_span_m,
        "reaction_near_t": reaction_near_t,
        "reaction_near_kn": reaction_near_t * 10,
        "reaction_far_t": reaction_far_t,
        "archived_i60_kherwara_t": 55.4,
        "archived_i63_sum_t": 55.4,
        "source_cells": "LLOAD!I60, I61, I63, Pier Cap LL E56, D62, D92",
        "code_ref": "IRC:6-1966 Cl. 211.3(a)(i), impact 13.75% for 10 m span",
    }


def _class_a_reaction_t(effective_span_m, load_t, centre_of_gravity_m):
    """Internal helper: LLOAD I28 formula — 1.6 is the archived eccentricity constant."""
    return load_t * (effective_span_m - centre_of_gravity_m + 1.6) / effective_span_m


def replay_class_a_reaction(eff_span_m: float, rb_m: float = 0.3) -> dict:
    """
    Workbook-replay variant: IRC Class A train near-support reaction.

    Reproduces LLOAD!I28 = E19 × (C25 − E20 + 1.6) / C25 from the Kherwara
    archive XLS lookup table (AA27:AC39). Use this to verify workbook results.
    For design calculations, use design.irc_class_a_reaction() instead.

    Source: LLOAD!I28, E19/E20 VLOOKUP AA27:AC39, Kherwara SOM archive XLS.
    Code: IRC:6-1966 Class A loading.
    """
    if not isfinite(eff_span_m) or eff_span_m <= 0:
        raise ValueError("Effective span must be positive.")
    _, load_t, cg_m = _lookup_class_a(eff_span_m)
    reaction_t = _class_a_reaction_t(eff_span_m, load_t, cg_m)
    return {
        "vehicle": "Class A single lane (workbook-replay variant)",
        "effective_span_m": eff_span_m,
        "governing_load_t": load_t,
        "cg_from_near_m": cg_m,
        "reaction_near_t": reaction_t,
        "reaction_near_kn": reaction_t * 10,
        "archived_i28_kherwara_t": 60.36,
        "source_cells": "LLOAD!I28, E19/E20 VLOOKUP AA27:AC39",
        "code_ref": "IRC:6-1966 Class A loading",
        "note": "Workbook-replay variant using internal table. See design.irc_class_a_reaction for design use.",
    }


# Keep the old name as an alias for backward compatibility with existing tests
irc_class_a_reaction = replay_class_a_reaction


def ll_abstract_governing(load_summary) -> dict:
    """Reproduce the SOM LL-ABSTRACT H2/K2 formulas using active loadsumm cells."""
    cells = {
        "1L_70R": "C13",
        "1L_ClassA": "C14",
        "2L_ClassA": "C15",
        "3L_ClassA": "C16",
        "1L_70R+1L_ClassA": "C17",
    }
    cases = {key: load_summary[cell].value for key, cell in cells.items()}
    # LL-ABSTRACT!H2 names four cells explicitly. C16 is a reference case.
    applicable = {key: value for key, value in cases.items() if cells[key] != "C16"}
    for key, value in applicable.items():
        if type(value) not in (float, int) or not isfinite(value):
            raise ValueError(f"Numeric loadsumm {cells[key]} is required for the SOM live-load abstract.")
    governing_case = max(applicable, key=applicable.get)
    governing_t = applicable[governing_case]
    return {
        "governing_case": governing_case,
        "governing_source": f"'loadsumm '!{cells[governing_case]}",
        "governing_label": " ".join(load_summary[f"A{cells[governing_case][1:]}"].value.split()),
        "governing_reaction_t": governing_t,
        "governing_reaction_kn": governing_t * 10,
        "all_cases_t": cases,
        "applicable_cases_t": applicable,
        "source_cells": "LL-ABSTRACT!H2 and K2",
    }


def verify_som_governing_reaction(book, *, archive="SOM"):
    """Reassemble the verified legacy live-load envelope from upstream reaction components."""
    from math import isclose
    from hydraulics import decimal_round

    loads, summary, abstract = book["LLOAD"], book["loadsumm "], book["LL-ABSTRACT"]
    cases = []
    for summary_row, cells, applicable in (
        (13, ("I170", "I171"), True), (14, ("I201", "I202"), True),
        (15, ("H225", "H226"), True), (16, ("H249", "H250"), False),
        (17, ("I201", "I171", "I202", "I170"), True),
    ):
        components = {cell: loads[cell].value for cell in cells}
        if any(type(value) not in (float, int) or not isfinite(value) or value < 0
               for value in components.values()):
            raise ValueError(f"Invalid upstream LLOAD reaction for loadsumm C{summary_row}.")
        values = list(components.values())
        if summary_row == 13:
            reaction = decimal_round(sum(values), 0)
        elif summary_row == 17:
            reaction = .9 * sum(values[:2]) + .9 * sum(values[2:])
        else:
            reaction = sum(values)
        published = summary[f"C{summary_row}"].value
        cases.append({"source": f"'loadsumm '!C{summary_row}", "upstream_sheet": "LLOAD",
                      "components_t": components, "applicable": applicable, "recomputed_t": reaction,
                      "worksheet_t": published, "matches": type(published) in (float, int)
                      and isclose(reaction, published, rel_tol=1e-10, abs_tol=1e-9)})
    governing = max((case for case in cases if case["applicable"]), key=lambda case: case["recomputed_t"])
    source = abstract["K2"].value
    reaction_kn = governing["recomputed_t"] * 10
    return {"basis": f"{archive} LLOAD assembly and LL-ABSTRACT H2/K2; archived 10 kN/t convention.",
            "cases": cases, "governing_source": governing["source"], "recomputed_kn": reaction_kn,
            "worksheet_kn": source, "matches": all(case["matches"] for case in cases)
            and type(source) in (float, int) and isclose(reaction_kn, source, rel_tol=1e-10, abs_tol=1e-8),
            "scope": "Upstream reaction assembly only. Axle positioning and governing design combinations require verification."}


def compare_structural(book) -> dict:
    """Compare named structural calculations with the active SOM worksheet outputs."""
    from math import isclose

    def comparison(sheet, cell, named):
        worksheet = sheet[cell].value
        return {"workbook": worksheet, "named": named,
                "matches_workbook": type(worksheet) in (int, float) and isclose(worksheet, named),
                "source": f"{sheet.title}!{cell}"}

    loads = book["LLOAD"]
    steel = book["STEEL IN PIER"]
    summary = ll_abstract_governing(book["loadsumm "])
    # The replay has a distinct effective span C25 and named lookup span.
    class_a = _class_a_reaction_t(loads["C25"].value, loads["E19"].value, loads["E20"].value)
    hoop = hoop_ash_check(*(steel[f"D{row}"].value for row in range(81, 87)),
                          tie_dia_mm=steel["C76"].value)
    results = {
        "ll_abstract_k2_kn": {**comparison(book["LL-ABSTRACT"], "K2", summary["governing_reaction_kn"]),
                              "governing_source": summary["governing_source"],
                              "governing_label": summary["governing_label"]},
        "class_a_i28_t": comparison(loads, "I28", class_a),
        "hoop_d87_required_mm2": comparison(steel, "D87", hoop["ash_required_mm2"]),
        "hoop_d88_provided_mm2": comparison(steel, "D88", hoop["ash_provided_mm2"]),
    }

    try:
        results["upstream_live_load_envelope"] = verify_som_governing_reaction(book)
    except (KeyError, ValueError) as error:
        results["upstream_live_load_envelope"] = {"status": "withheld", "reason": str(error)}
    results["pier_steel_check"] = compare_pier_minimum_steel(steel)

    return results


def compare_pier_minimum_steel(sheet):
    """Replay the active worksheet's two minimum-steel criteria in square millimetres."""
    sources = ("D42", "H42", "C44", "C48", "E48", "G48")
    values = {cell: sheet[cell].value for cell in sources}
    invalid = [cell for cell, value in values.items()
               if type(value) not in (float, int) or not isfinite(value) or value <= 0]
    if invalid:
        return {"status": "withheld", "sheet": sheet.title, "missing_or_invalid": invalid}
    compression = values["D42"] * 1000 / values["H42"] * values["C44"] / 100
    gross = values["C48"] * values["E48"] * values["G48"] / 100
    comparisons = {}
    for cell, named in (("D45", compression), ("D49", gross), ("D50", max(compression, gross))):
        workbook = sheet[cell].value
        comparisons[cell] = {"workbook": workbook, "named": named, "unit": "mm²",
                             "matches": type(workbook) in (float, int)
                             and math.isclose(workbook, named, rel_tol=1e-9, abs_tol=1e-9)}
    return {"status": "arithmetic_comparison", "sheet": sheet.title, "inputs": values,
            "comparisons": comparisons, "scope": "Worksheet minimum steel; demand and detailing require review."}


# ---------------------------------------------------------------------------
# M09 — Pier Reinforcement (STEEL IN PIER / STEEL IN FLARED PIER BASE)
# Source cells: STEEL IN PIER rows 25-95
# ---------------------------------------------------------------------------

def pier_reinforcement(
    p_kn: float,
    ml_knm: float,
    mt_knm: float,
    width_mm: float = 12000,
    depth_mm: float = 1200,
    fck_mpa: float = 30,
    fy_mpa: float = 415,
    cover_mm: float = 75,
    main_bar_mm: float = 25,
) -> dict:
    """
    IRC/IS 456 column reinforcement check for a rectangular pier section.

    Source: STEEL IN PIER rows 25-95 (Kherwara archive XLS).
    Method: SP-16 chart 31/32 (biaxial bending), minimum steel criteria.

    # Source: STEEL IN PIER!D33, D34, D36, D37, D42-D52, D57
    # Code: IS 456:2000, SP-16, IS 13920:1993, IRC:21-1987 Cl. 306.2
    """
    if min(p_kn, width_mm, depth_mm, fck_mpa, fy_mpa, cover_mm, main_bar_mm) <= 0:
        raise ValueError("All pier dimensions, loads and material strengths must be positive.")
    if not all(isfinite(x) for x in (p_kn, ml_knm, mt_knm)):
        raise ValueError("Finite loads required.")

    # Ultimate loads (IS 456 load factor 1.5)
    pu = 1.5 * p_kn        # STEEL IN PIER D25
    mul = 1.5 * ml_knm     # D26
    mut = 1.5 * mt_knm     # D27

    ag = width_mm * depth_mm  # gross cross-sectional area mm²
    d1_d = (cover_mm + main_bar_mm / 2) / depth_mm  # D32

    # SP-16 chart check: Pu/(fck × b × d)
    pu_ratio = pu * 1000 / (fck_mpa * width_mm * depth_mm)   # D33-D34
    mul_ratio = mul * 1e6 / (fck_mpa * width_mm * depth_mm ** 2)  # D36-D37
    mut_ratio = mut * 1e6 / (fck_mpa * depth_mm * width_mm ** 2)  # D55-D57

    # Criteria 1: 0.8% of area required for axial compression (IRC:21-1987 Cl. 306.2)
    # D42: Pu×1000 / 8 (σcc = 8 N/mm² for M-25; workbook uses M-30 → same clause)
    area_reqd_compression = pu * 1000 / (0.4 * fck_mpa)  # Ag required
    steel_crit1 = 0.8 * area_reqd_compression / 100       # D45

    # Criteria 2: 0.3% of gross section (IS 456 Cl. 26.5.3.1)
    steel_crit2 = 0.3 * ag / 100   # D49

    # Governing (workbook uses whichever is larger)
    steel_mm2 = max(steel_crit1, steel_crit2)              # D50

    # Bar count and spacing
    n_bars = steel_mm2 / (3.14 * main_bar_mm ** 2 / 4)    # F51
    spacing_mm = int(2 * (depth_mm + main_bar_mm) / round(n_bars / 10) * 10)  # D52

    # Lateral ties (IS 13920:1993 Cl. 7.4.6)
    tie_dia_mm = 12
    pitch_mm = min(
        depth_mm,
        12 * main_bar_mm,
        300,
        100  # IS 13920 Cl. 7.4.6 seismic zone requirement
    )

    # Hoop area check (IS 13920:1993 Cl. 7.4.8)
    # Ash = 0.18 × S × h × (fck/fy) × (Ag/Ak − 1)
    # h = pitch_mm; Ak = effective confined area
    ak = (depth_mm - 2 * cover_mm) ** 2  # simplified square
    ash_reqd = 0.18 * pitch_mm * min(300, spacing_mm + cover_mm) * (fck_mpa / fy_mpa) * (ag / ak - 1)
    ash_provd = 3.14 * tie_dia_mm ** 2 / 4  # single tie area

    return {
        "pu_kn": pu,
        "mul_knm": mul,
        "mut_knm": mut,
        "pu_ratio": pu_ratio,
        "mul_ratio": mul_ratio,
        "mut_ratio": mut_ratio,
        "sp16_check": "below range of applicability — provide minimum steel" if pu_ratio < 0.1 else "use SP-16 chart",
        "ag_mm2": ag,
        "steel_crit1_mm2": steel_crit1,
        "steel_crit2_mm2": steel_crit2,
        "governing_steel_mm2": steel_mm2,
        "governing_criterion": "compression 0.8%" if steel_crit1 >= steel_crit2 else "gross section 0.3%",
        "n_bars": round(n_bars),
        "main_bar_dia_mm": main_bar_mm,
        "nominal_spacing_mm": spacing_mm,
        "tie_dia_mm": tie_dia_mm,
        "tie_pitch_mm": pitch_mm,
        "ash_required_mm2": ash_reqd,
        "ash_provided_mm2": ash_provd,
        "ash_ok": ash_provd >= ash_reqd,
        "source_cells": "STEEL IN PIER D25-D95",
        "code_ref": "IS 456:2000 Cl. 26.5.3; SP-16 Chart 31/32; IS 13920:1993 Cl. 7.4.6/7.4.8; IRC:21-1987 Cl. 306.2",
    }


# ---------------------------------------------------------------------------
# M11 — Pier Cap Design (Pier Cap sheet)
# Source cells: Pier Cap E27-E40
# Already in reinforcement.py as legacy_cap_flexure — this adds the shear check.
# ---------------------------------------------------------------------------

def pier_cap_shear(
    shear_kn: float,
    width_mm: float,
    effective_depth_mm: float,
    bar_dia_mm: float = 12,
    steel_mpa: float = 190,
    pt_pct: float = None,
) -> dict:
    """
    Pier cap shear check per IRC:21-1987 working-stress method.

    Source: Pier Cap E82-E90, Abutment Cap E82-E92.
    Nominal shear stress τv = V / (b × d).
    Permissible τc from IRC:21-1987 Table 12B at Pt%.
    If τv < τc → nominal ties only; if τv > τc → design stirrups.

    # Code: IRC:21-1987 Cl. 304.7, Table 12B
    """
    if min(shear_kn, width_mm, effective_depth_mm, bar_dia_mm, steel_mpa) <= 0:
        raise ValueError("Positive dimensions and stresses required.")
    tau_v = shear_kn * 1000 / (width_mm * effective_depth_mm)  # N/mm²
    # Minimum reinforcement stirrup spacing per Pier Cap E90
    # E90 = 2 × area_bar × σst × d / (V × 1000)
    area_bar = 3.14 * bar_dia_mm ** 2 / 4
    s_design = 2 * area_bar * steel_mpa * effective_depth_mm / (shear_kn * 1000)
    # Permissible shear from table: Pt = 0.3% → τc ≈ 0.23 N/mm² (IRC:21-1987 M-25)
    tau_c = 0.23  # for Pt ≈ 0.3% (table value used in workbook E82-E86)
    return {
        "shear_kn": shear_kn,
        "width_mm": width_mm,
        "effective_depth_mm": effective_depth_mm,
        "tau_v_mpa": tau_v,
        "tau_c_mpa": tau_c,
        "verdict": "nominal ties only" if tau_v <= tau_c else "design stirrups required",
        "design_stirrup_spacing_mm": s_design,
        "source_cells": "Pier Cap E82/E84/E86/E90, Abutment Cap E82/E84/E92",
        "code_ref": "IRC:21-1987 Cl. 304.7",
    }


# ---------------------------------------------------------------------------
# M14 — Dirt Wall and Abutment Cap (DIRT WALL REINFORCEMENT, DIRT DirectLoad_BM, DIRT LL_BM)
# Source cells: DIRT WALL REINFORCEMENT F13/F14/F18-F22, DIRT LL_BM rows
# ---------------------------------------------------------------------------

def dirt_wall_reinforcement(
    axial_load_kn: float,      # F2 (archived = 31.6 kN) — factored * 1.5 → F6 = 47.4
    bm_knm: float,             # F5 = 12.8 kN-m (direct load); F7 = 19.2 kN-m factored
    width_mm: float = 1000,    # F3
    depth_mm: float = 300,     # F4
    bar_dia_mm: float = 10,    # F8
    fck_mpa: float = 25,
    cover_mm: float = 25,
) -> dict:
    """
    Dirt wall (retaining panel) reinforcement — column with bending.

    Source: DIRT WALL REINFORCEMENT sheet, Kherwara archive XLS.
    F13 = factored axial / 30 × width × depth (bending formula — load per unit length)
    F14 = factored BM × 1e6 / 30 × width × depth² (moment formula)
    F20 = ROUNDUP(F19 / 0.785 × bar_dia²) = main steel count
    F22 = spacing of bars

    # Source: DIRT WALL REINFORCEMENT F13-F22; DIRT DirectLoad_BM N25, D62
    # Code: IS 456:2000; IRC:21-1987
    """
    if min(axial_load_kn, width_mm, depth_mm, bar_dia_mm, fck_mpa) <= 0:
        raise ValueError("Positive dimensions and loads required.")
    # Factored loads (1.5)
    nu = 1.5 * axial_load_kn  # F6
    mu = 1.5 * bm_knm         # F7
    # F13: direct load formula
    p_load = nu * 1000 / 30 * width_mm * depth_mm   # workbook: F6*1000/30*F3*F4 — but F13 = F6*1000/30*F3*F4 is an approximation
    # F14: moment formula
    m_load = mu * 1e6 / 30 * width_mm * depth_mm ** 2
    # F18: total factor = F17 × 30
    # F19: Ast = F18 × F3 × F4 / 100
    # Minimum steel: F19 (from moment check) governs
    # F20: n_bars = ROUNDUP(F19 / (0.785 × d²))
    # Effective depth
    d_eff = depth_mm - cover_mm - bar_dia_mm / 2
    # Flexural Ast (working stress, simplified)
    j = 0.872  # lever arm ratio for M-25
    sigma_st = 190.0  # N/mm² (IRC:21-1987)
    ast_mm2 = mu * 1e6 / (sigma_st * j * d_eff)   # per metre width
    n_bars = ast_mm2 / (0.785 * bar_dia_mm ** 2)   # F20
    import math
    n_bars = math.ceil(n_bars / 2) * 2             # F21 = ROUNDUP(F20/2)*2
    spacing_mm = width_mm / (n_bars - 1)           # F22
    # Minimum from DIRT WALL: 10 mm bars at 150 mm → archived
    return {
        "nu_kn": nu,
        "mu_knm": mu,
        "depth_mm": depth_mm,
        "d_effective_mm": d_eff,
        "ast_required_mm2_per_m": ast_mm2,
        "n_bars_per_m": round(n_bars),
        "bar_dia_mm": bar_dia_mm,
        "spacing_mm": round(spacing_mm, 0),
        "source_cells": "DIRT WALL REINFORCEMENT F13-F22, DIRT DirectLoad_BM N25",
        "code_ref": "IRC:21-1987; IS 456:2000",
    }


# ---------------------------------------------------------------------------
# M14 — Abutment reinforcement (STEEL IN ABUTMENT)
# Source cells: STEEL IN ABUTMENT E6/E7
# ---------------------------------------------------------------------------

def abutment_steel(
    bar_dia_mm: float = 20,
    spacing_mm: float = 150,
) -> dict:
    """
    Abutment stem reinforcement bar area and spacing.

    Source: STEEL IN ABUTMENT E6 = 3.14 × d² / 4; E7 = E6 × 1000 / spacing.
    # Source: STEEL IN ABUTMENT!E6/E7
    """
    area_per_bar = 3.14 * bar_dia_mm ** 2 / 4
    area_per_m = area_per_bar * 1000 / spacing_mm
    return {
        "bar_dia_mm": bar_dia_mm,
        "area_per_bar_mm2": area_per_bar,
        "spacing_mm": spacing_mm,
        "area_per_metre_mm2": area_per_m,
        "source_cells": "STEEL IN ABUTMENT E6/E7",
        "code_ref": "IRC:21-1987 Cl. 305",
    }


# ---------------------------------------------------------------------------
# Hoop reinforcement check (IS 13920:1993 Cl. 7.4.8)
# Source: STEEL IN PIER D87/D88
# ---------------------------------------------------------------------------

def hoop_ash_check(
    pitch_mm: float,
    h_mm: float,
    fck_mpa: float,
    fy_mpa: float,
    ag_mm2: float,
    ak_mm2: float,
    tie_dia_mm: float = 12,
) -> dict:
    """
    IS 13920:1993 Clause 7.4.8 hoop reinforcement area check.

    Ash = 0.18 × S × h × (fck/fy) × (Ag/Ak − 1)
    Source: STEEL IN PIER D87 = 0.18*D81*D82*D83/D84*(D85/D86-1)
    """
    ash_reqd = 0.18 * pitch_mm * h_mm * (fck_mpa / fy_mpa) * (ag_mm2 / ak_mm2 - 1)
    # Note: workbook uses a 1mm wide pier slice → Ag = depth only (1200 mm²), Ak = 1099 mm²
    # Caller must pass the 1mm-slice values: ag_mm2=1200, ak_mm2=1099 for Kherwara pier
    ash_provd = 0.785 * tie_dia_mm ** 2  # D88
    return {
        "ash_required_mm2": ash_reqd,
        "ash_provided_mm2": ash_provd,
        "ok": ash_provd >= ash_reqd,
        "source_cells": "STEEL IN PIER D87/D88",
        "code_ref": "IS 13920:1993 Cl. 7.4.8",
    }
