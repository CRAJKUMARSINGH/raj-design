"""
Chitorgarh PWD project data: abutment types, BBS marks, and base estimate framework.

Source: E:\\BRIDGE DESIGN\\CHITORGARH PWD
  - bedach bridge\\DISPATCH 21 NOV 2025\\  (cantilever abutment drawings, BBS, dispatch PDFs)
  - DISPATCH 06 JAN 2026\\  (latest abutment section drawings ABUT_BEDACH01-04.pdf)
  - Intali BHadsoda New.xlsx  (base estimate — Bridge Berrruch Revised, Bridge Viroli Revised)
  - BAR BENDING SCHEDULE BEDACH BRIDGE.xls  (pier footing/pier/abutment BBS)

Not certified for construction use.
"""

from __future__ import annotations
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Abutment type catalogue (from Chitorgarh PWD drawings)
# ---------------------------------------------------------------------------

ABUTMENT_TYPES = {
    "cantilever_rc": {
        "name": "Reinforced concrete cantilever abutment (BEDACH Bridge, Berruch)",
        "description": (
            "Working reference: 06 January 2026 BEDACH dispatch. "
            "Sheet 01 gives a provisional base plan dimension of 14,300 mm. "
            "Confirm the axis before using the paired callout for quantities. "
            "Sheet 02 shows 16 mm TOR @ 150 mm c/c."
        ),
        "source_drawings": ["ABUT_BEDACH01.pdf", "ABUT_BEDACH02.pdf",
                            "ABUT_BEDACH03.pdf", "ABUT_BEDACH04.pdf"],
        "dispatch": "2026-01-06",
        "base_plan_dimension_m": 14.3,
        "status": "engineering_review_required",
        "main_bar_dia_mm": 16,
        "main_bar_spacing_mm": 150,
    },
    "cantilever_rc_viroli": {
        "name": "Reinforced concrete cantilever abutment (Viroli Bridge, 6-span)",
        "description": (
            "Abutment wall: 12.0 m × 1.1 m × 3.75 m average height. "
            "Returns: 4 steps (0.5, 1.0, 1.5, 2.0, 2.5 m depth) × 7 m length. "
            "Footing per FOOTING REINFORCEMEN.pdf: lf=14.14 m, lb=4.0 m. "
            "Vertical load P=6531.48 kN; footing shear τ=0.06 N/mm² < Tc=0.23 N/mm². "
        ),
        "source_drawings": ["FOOTING REINFORCEMEN.pdf", "WINGWALL.pdf", "DIRT WALL.pdf"],
        "footing_plan_m": (14.14, 4.0),
        "vertical_load_kn": 6531.48,
        "footing_shear_mpa": 0.06,
        "tc_mpa": 0.23,
        "abutment_wall_m": (12.0, 1.1, 3.75),
        "return_steps": 5,
        "return_step_depths_m": [0.5, 1.0, 1.5, 2.0, 2.5],
        "return_length_m": 7.0,
    },
}


# ---------------------------------------------------------------------------
# Standard Bar Bending Schedule marks
# Source: BAR BENDING SCHEDULE BEDACH BRIDGE.xls (Chitorgarh PWD)
# Sheets: PIER FOOTING & PIER, ABUT FOOTING & ABUT, PIER ABUT CAP
# ---------------------------------------------------------------------------

PIER_BBS_MARKS = [
    # Footing bars
    {"mark": "J",  "shape": "straight",  "dim_h_mm": 16225, "dim_v_mm": 750,  "location": "FOOTING BOTTOM", "direction": "LONGITUDINAL", "dia_mm": 20},
    {"mark": "K",  "shape": "straight",  "dim_h_mm": 3900,  "dim_v_mm": 750,  "location": "FOOTING BOTTOM", "direction": "TRANSVERSE",   "dia_mm": 25},
    {"mark": "L",  "shape": "straight",  "dim_h_mm": 16225, "dim_v_mm": 750,  "location": "FOOTING TOP",    "direction": "LONGITUDINAL", "dia_mm": 12},
    {"mark": "M",  "shape": "straight",  "dim_h_mm": 3900,  "dim_v_mm": 750,  "location": "FOOTING TOP",    "direction": "TRANSVERSE",   "dia_mm": 12},
    {"mark": "N",  "shape": "stirrup",   "dim_h_mm": 900,   "dim_v_mm": 900,  "location": "FOOTING STIRRUPS","direction": "TRANSVERSE",  "dia_mm": 16},
    # Pier bars
    {"mark": "O",  "shape": "slant_45",  "dim_h_mm": 2265,  "dim_v_mm": 1000, "location": "PIER FLARED BOTTOM", "direction": "VERTICAL", "dia_mm": 25},
    {"mark": "P",  "shape": "straight",  "dim_h_mm": 1250,  "dim_v_mm": None, "location": "PIER STRAIGHT",   "direction": "VERTICAL",   "dia_mm": 25, "note": "variable length > 2000mm"},
    {"mark": "Q",  "shape": "lateral",   "dim_h_mm": 13750, "dim_v_mm": 1100, "location": "PIER",             "direction": "LATERAL",    "dia_mm": 12},
    {"mark": "R",  "shape": "lateral",   "dim_h_mm": 13750, "dim_v_mm": None, "location": "PIER FLARED BOTTOM","direction": "LATERAL",   "dia_mm": 12, "note": "h varies 1100-4500mm"},
    {"mark": "S",  "shape": "closed_tie","dim_h_mm": 1160,  "dim_v_mm": 1100, "location": "PIER",             "direction": "CLOSED TIES","dia_mm": 12},
    {"mark": "T",  "shape": "open_tie",  "dim_h_mm": 1100,  "dim_v_mm": None, "location": "PIER",             "direction": "OPEN TIES",  "dia_mm": 8,  "note": "every 3rd bar both sides"},
]

ABUTMENT_BBS_MARKS = [
    # Abutment footing bars
    {"mark": "J1", "shape": "straight",  "dim_h_mm": 15500, "dim_v_mm": 750,  "location": "FOOTING BOTTOM", "direction": "LONGITUDINAL", "dia_mm": 16},
    {"mark": "K1", "shape": "straight",  "dim_h_mm": 7850,  "dim_v_mm": 750,  "location": "FOOTING BOTTOM", "direction": "TRANSVERSE",   "dia_mm": 16},
    {"mark": "L1", "shape": "straight",  "dim_h_mm": 15500, "dim_v_mm": 750,  "location": "FOOTING TOP",    "direction": "LONGITUDINAL", "dia_mm": 16},
    {"mark": "M1", "shape": "straight",  "dim_h_mm": 3900,  "dim_v_mm": 750,  "location": "FOOTING TOP",    "direction": "TRANSVERSE",   "dia_mm": 16},
    {"mark": "N1", "shape": "stirrup",   "dim_h_mm": 900,   "dim_v_mm": 900,  "location": "FOOTING STIRRUPS","direction": "TRANSVERSE",  "dia_mm": 16},
    # Abutment body bars
    {"mark": "O1", "shape": "slant_45",  "dim_h_mm": 2265,  "dim_v_mm": 1000, "location": "FLARED BOTTOM",  "direction": "VERTICAL",    "dia_mm": 16},
    {"mark": "P1", "shape": "straight",  "dim_h_mm": 1250,  "dim_v_mm": None, "location": "STRAIGHT",       "direction": "VERTICAL",    "dia_mm": 16, "note": "variable length > 2000mm"},
    {"mark": "Q1", "shape": "lateral",   "dim_h_mm": 13750, "dim_v_mm": 1100, "location": "ABUTMENT",       "direction": "LATERAL",     "dia_mm": 12},
    {"mark": "R1", "shape": "lateral",   "dim_h_mm": 13750, "dim_v_mm": None, "location": "FLARED BOTTOM",  "direction": "LATERAL",     "dia_mm": 12, "note": "variable height"},
]

WINGWALL_DETAIL = {
    "description": "Return wall (WINGWALL.pdf — SECTION OF RETURN WALLS)",
    "section_dimensions_mm": {"variable": True, "width_toe": 600, "width_base": 3200, "note": "150 mm cover"},
    "vertical_bars": "12 mm TOR @ 100 mm c/c both faces",
    "horizontal_bars": "12 mm TOR @ 100 mm c/c both faces",
    "source": "DIRT WALL.pdf / ABUT_BEDACH04.pdf",
}

DIRT_WALL_DETAIL = {
    "description": "Dirt wall reinforcement (DIRT WALL.pdf / ABUT_BEDACH04.pdf)",
    "vertical_bars_dia_mm": 12,
    "vertical_bars_spacing_mm": 100,
    "horizontal_bars_dia_mm": 12,
    "horizontal_bars_spacing_mm": 100,
    "faces": "both",
    "source": "DIRT WALL.pdf",
}


# ---------------------------------------------------------------------------
# Base Estimate Framework
# Source: Intali BHadsoda New.xlsx — Bridge Berrruch Revised + Bridge Viroli Revised
# This is the INITIAL BASE EXCEL shared for latest estimate rates (Chitorgarh PWD project)
# ---------------------------------------------------------------------------

BSR_RATES = {
    # Foundation
    "13.1.1.4": {"description": "Earthwork excavation ordinary soil ≤3m depth (mechanical)",
                 "unit": "Cum", "rate_inr": 68},
    "13.1.1.5": {"description": "Earthwork excavation ordinary soil ≤5m depth (mechanical)",
                 "unit": "Cum", "rate_inr": 80},
    "13.1.3.2": {"description": "Earthwork soft rock (not requiring blasting, mechanical)",
                 "unit": "Cum", "rate_inr": 103},
    "13.1.4.1": {"description": "Earthwork hard rock",
                 "unit": "Cum", "rate_inr": 364},
    "14.6.1.2": {"description": "PCC M-15 (foundation filling/blinding)",
                 "unit": "Cum", "rate_inr": 3863},
    "14.6.1.3": {"description": "PCC M-20 (levelling course)",
                 "unit": "Cum", "rate_inr": 4356},
    "14.6.1.6": {"description": "RCC M-25 open foundations (design mix, with formwork)",
                 "unit": "Cum", "rate_inr": 4708},
    "14.13.1":  {"description": "HYSD reinforcement in foundation (supply + fixing)",
                 "unit": "MT",  "rate_inr": 85000},  # Berruch K63, Viroli K51
    # Substructure
    "15.5.1.1.1": {"description": "RCC M-25 substructure plain/reinforced (design mix)",
                   "unit": "Cum", "rate_inr": 4596},
    "15.9.1":   {"description": "Steel reinforcement in substructure",
                 "unit": "MT",  "rate_inr": 85000},  # Berruch K83, Viroli K71
    "15.16":    {"description": "AC pipe weep holes 150 mm",
                 "unit": "Rm",  "rate_inr": 129},
    "15.17.2":  {"description": "Granular fill in foundation",
                 "unit": "Cum", "rate_inr": 548},  # Berruch K91, Viroli K79
    "15.18":    {"description": "Filter media laying",
                 "unit": "Cum", "rate_inr": 793},
    # Superstructure
    "16.1.1.3.1": {"description": "RCC superstructure (deck slab upto any height)",
                   "unit": "Cum", "rate_inr": 5625},
    "16.2":     {"description": "HYSD bars in superstructure (supply + fixing)",
                 "unit": "MT",  "rate_inr": 85000},
    "16.4":     {"description": "RCC wearing coat",
                 "unit": "Cum", "rate_inr": 8743},  # Berruch K111, Viroli K99
}

STEEL_PCT = {
    "foundation": 0.015,     # 1.50% of foundation RCC → MT (item 14.13.1)
    "substructure": 0.0145,  # 1.45% of substructure RCC → MT (item 15.9.1)
    "superstructure": 0.015, # 1.50% of deck RCC → MT (item 16.2)
    "steel_density_kg_m3": 7850,
}

WEEP_HOLE_SPACING = {
    "abutment_rm": 0.95,   # AC pipe weep holes at 0.95 m spacing (item 15.16)
    "returns_rm": 0.65,    # At 0.65 m spacing on returns
}


# ---------------------------------------------------------------------------
# Reference quantities from the two Chitorgarh bridge designs
# ---------------------------------------------------------------------------

BERRUCH_BRIDGE_REF = {
    "name": "Submersible Bridge across Berruch River (CH-18/400–18/600)",
    "type": "submersible_skew",
    "spans": 12,
    "span_cc_m": 10.80,
    "skew_deg": 30,
    "piers": 11,
    "abutments": 2,
    "bsr_ref": "Bridge Berrruch Revised (Intali BHadsoda New.xlsx)",
    "key_quantities": {
        "excavation_hard_rock_cum": 2288.99,
        "pcc_m15_cum": 1213.74,
        "pcc_m20_cum": 350.85,
        "rcc_foundation_m25_cum": 1410.58,
        "rcc_substructure_m25_cum": 1639.77,
        "deck_slab_rcc_cum": 1646.295,  # Bridge Berrruch Revised I103
        "steel_foundation_mt": 166.1,
        "steel_substructure_mt": 186.65,
        "weep_holes_total_rm": 200.4,
    },
    "bsr_totals_inr": {
        "hard_rock_excavation": 833192.36,
        "pcc_m15": 4688677.62,
        "pcc_m20": 1528302.60,
        "rcc_foundation": 6641010.64,
        "rcc_substructure": 7536382.92,
        "deck_slab": 9260409.375,  # Bridge Berrruch Revised L103
    },
    "source": "Intali BHadsoda New.xlsx, Bridge Berrruch Revised sheet",
}

VIROLI_BRIDGE_REF = {
    "name": "Submersible Bridge across Viroli River (CH-26/850–26/950)",
    "type": "submersible",
    "spans": 6,
    "span_cc_m": 10.80,
    "skew_deg": 0,
    "piers": 5,
    "abutments": 2,
    "bsr_ref": "Bridge Viroli Revised (Intali BHadsoda New.xlsx)",
    "key_quantities": {
        "excavation_soft_rock_cum": 493.99,
        "excavation_hard_rock_cum": 1039.17,
        "pcc_m15_cum": 574.41,
        "pcc_m20_cum": 145.57,
        "rcc_foundation_m25_cum": 596.04,
        "rcc_substructure_m25_cum": 759.12,
        "deck_slab_rcc_cum": 719.17,
        "steel_foundation_mt": 70.18,
        "steel_substructure_mt": 86.41,
        "anchorage_bars_25mm_mt": 1.77,
        "weep_holes_total_rm": 200.4,
    },
    "bsr_totals_inr": {
        "soft_rock_excavation": 50880.97,
        "hard_rock_excavation": 378257.88,
        "pcc_m15": 2218945.83,
        "pcc_m20": 634102.92,
        "rcc_foundation": 2806156.32,
        "rcc_substructure": 3488915.52,
        "deck_slab": 4045345.31,
    },
    "source": "Intali BHadsoda New.xlsx, Bridge Viroli Revised sheet",
}


def abutment_type(bridge_type: str = "submersible") -> dict:
    """Return the standard abutment type details for a bridge type."""
    if bridge_type in ("submersible", "submersible_skew"):
        return ABUTMENT_TYPES["cantilever_rc"]
    return ABUTMENT_TYPES["cantilever_rc_viroli"]


def bsr_rate(item_code: str) -> dict:
    """Return the BSR rate entry for a given item code."""
    if item_code not in BSR_RATES:
        raise KeyError(f"BSR item {item_code!r} not in rate schedule. "
                       f"Available: {sorted(BSR_RATES)}")
    return BSR_RATES[item_code]


def estimate_substructure(
    n_piers: int,
    n_abutments: int,
    pier_rcc_cum: float,
    abutment_rcc_cum: float,
    pier_height_m: float,
    *,
    include_returns: bool = True,
    return_rcc_cum: float = 0.0,
) -> dict:
    """
    Estimate substructure RCC and steel quantities using Chitorgarh base rates.

    Uses BSR rates from Intali BHadsoda New.xlsx (Bridge Berrruch + Viroli).
    Steel at 1.45% of RCC quantity (item 15.9.1 convention from base estimate).

    Source: Bridge Berrruch Revised row 82-83, Bridge Viroli Revised row 70-71.
    """
    total_rcc = (n_piers * pier_rcc_cum + n_abutments * abutment_rcc_cum
                 + (return_rcc_cum if include_returns else 0))
    steel_mt = STEEL_PCT["substructure"] * total_rcc * STEEL_PCT["steel_density_kg_m3"] / 1000
    rcc_rate = BSR_RATES["15.5.1.1.1"]["rate_inr"]
    steel_rate = BSR_RATES["15.9.1"]["rate_inr"]
    # Weep holes: 48 no. abutment × spacing + 42 no. returns × spacing
    abutment_weep_rm = n_abutments * 48 * WEEP_HOLE_SPACING["abutment_rm"]
    return_weep_rm   = n_abutments * 2 * 42 * WEEP_HOLE_SPACING["returns_rm"]
    total_weep_rm = abutment_weep_rm + return_weep_rm
    weep_rate = BSR_RATES["15.16"]["rate_inr"]

    return {
        "total_rcc_cum": round(total_rcc, 2),
        "steel_mt": round(steel_mt, 2),
        "weep_holes_rm": round(total_weep_rm, 2),
        "rcc_cost_inr": round(total_rcc * rcc_rate, 2),
        "steel_cost_inr": round(steel_mt * steel_rate, 2),
        "weep_cost_inr": round(total_weep_rm * weep_rate, 2),
        "total_substructure_cost_inr": round(
            total_rcc * rcc_rate + steel_mt * steel_rate + total_weep_rm * weep_rate, 2
        ),
        "rates_source": "Intali BHadsoda New.xlsx (Chitorgarh PWD base estimate)",
        "bsr_items": {"rcc": "15.5.1.1.1", "steel": "15.9.1", "weep_holes": "15.16"},
        "steel_pct": STEEL_PCT["substructure"],
    }


def estimate_foundation(
    n_piers: int,
    n_abutments: int,
    pier_foundation_cum: float,
    abutment_foundation_cum: float,
    *,
    rock_type: str = "hard",
) -> dict:
    """
    Estimate foundation RCC, PCC blinding and excavation quantities.

    Source: Bridge Berrruch Revised rows 9-47, Bridge Viroli Revised rows 9-35.
    """
    total_rcc = n_piers * pier_foundation_cum + n_abutments * abutment_foundation_cum
    steel_mt = STEEL_PCT["foundation"] * total_rcc * STEEL_PCT["steel_density_kg_m3"] / 1000
    pcc_blinding = total_rcc * 0.25   # Approx. PCC M-20 blinding as 25% of RCC
    rock_items = {"soft": "13.1.3.2", "hard": "13.1.4.1",
                  "ordinary_3m": "13.1.1.4", "ordinary_5m": "13.1.1.5"}
    exc_item = rock_items.get(rock_type, "13.1.4.1")
    exc_volume = total_rcc * 2.0   # Excavation volume approx. 2× RCC (net overcut + working space)

    return {
        "total_rcc_foundation_cum": round(total_rcc, 2),
        "steel_mt": round(steel_mt, 2),
        "pcc_blinding_cum": round(pcc_blinding, 2),
        "excavation_cum": round(exc_volume, 2),
        "excavation_bsr_item": exc_item,
        "rcc_cost_inr": round(total_rcc * BSR_RATES["14.6.1.6"]["rate_inr"], 2),
        "steel_cost_inr": round(steel_mt * BSR_RATES["14.13.1"]["rate_inr"], 2),
        "pcc_cost_inr": round(pcc_blinding * BSR_RATES["14.6.1.3"]["rate_inr"], 2),
        "excavation_cost_inr": round(exc_volume * BSR_RATES[exc_item]["rate_inr"], 2),
        "bsr_items": {"rcc": "14.6.1.6", "steel": "14.13.1",
                      "blinding": "14.6.1.3", "excavation": exc_item},
        "steel_pct": STEEL_PCT["foundation"],
        "rates_source": "Intali BHadsoda New.xlsx (Chitorgarh PWD base estimate)",
    }


def reference_payload() -> dict:
    """Full Chitorgarh PWD reference as one structure for the app and report.

    Single source of truth for the abutment catalogue, BBS marks, BSR rate
    schedule and both reference bridges, so no surface hard-codes these values.
    """
    return {
        "summary": chitorgarh_summary(),
        "abutment_types": ABUTMENT_TYPES,
        "bsr_rates": BSR_RATES,
        "pier_bbs_marks": PIER_BBS_MARKS,
        "abutment_bbs_marks": ABUTMENT_BBS_MARKS,
        "berruch": BERRUCH_BRIDGE_REF,
        "viroli": VIROLI_BRIDGE_REF,
    }


def chitorgarh_summary() -> dict:
    """Return a summary of the Chitorgarh PWD project data for the report."""
    return {
        "project": "Chitorgarh PWD — BEDACH Bridge (Berruch River) + Viroli Bridge",
        "source": "E:\\BRIDGE DESIGN\\CHITORGARH PWD",
        "initial_base_estimate": "Intali BHadsoda New.xlsx",
        "abutment_types": list(ABUTMENT_TYPES.keys()),
        "bsr_rate_items": len(BSR_RATES),
        "bbs_pier_marks": [m["mark"] for m in PIER_BBS_MARKS],
        "bbs_abutment_marks": [m["mark"] for m in ABUTMENT_BBS_MARKS],
        "reference_bridges": ["Berruch (12-span, 30° skew)", "Viroli (6-span, square)"],
        "note": (
            "plus* workbooks are devoid of formulas; engineering logic deduced by "
            "similarity with Kherwara SOM XLS (2,295 formulas, all traced). "
            "BBS marks and dimensions read directly from BAR BENDING SCHEDULE BEDACH BRIDGE.xls. "
            "Base rates from Bridge Berrruch Revised and Bridge Viroli Revised sheets."
        ),
    }
