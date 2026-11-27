"""Known engineering conflicts in the SOM/SIRVAL source workbooks. Not certified for construction use."""

from __future__ import annotations

KNOWN_CONFLICTS: list[dict] = [
    {
        "id": "CONF-01",
        "location": "plus Stability Analysis HIGH LEVEL BRIDGE - SIRVAL!E6 / DESIGN NOTES",
        "description": "SIRVAL span dimension: 10.80 m c/c in design notes vs 11.20 m c/c in workbook",
        "evidence": (
            "SIRVAL DESIGN NOTES HIGH LEVEL BRIDGE – SIRVAL.doc states 10.80 m c/c. "
            "Workbook STABILITY CHECK FOR PIER!E6 = 11.20 m c/c. Effective span cell E5 = 10.0 m. "
            "SOM workbook uses 10.8 m (afflux calculation!C18 × span). "
            "Both provenance records are preserved in drawing_geometry sources."
        ),
        "alternatives": [
            "10.80 m — from SIRVAL design notes (also matches SOM workbook)",
            "11.20 m — from SIRVAL workbook STABILITY CHECK FOR PIER!E6",
        ],
        "status": "open",
    },
    {
        "id": "CONF-02",
        "location": "afflux calculation!C13 / C14",
        "description": "Scour discharge: rounded approach velocity used in archived workbook vs unrounded Manning velocity",
        "evidence": (
            "som_scour() rounds the approach velocity to 2 decimal places (ROUND_UP) before computing discharge, "
            "matching the C14 archived value. Direct use of the unrounded C34 velocity gives a different discharge. "
            "The rounding branch is reproduced in hydraulics.py decimal_round(approach_velocity, away=True)."
        ),
        "alternatives": [
            "Rounded velocity (archived): matches cell C14 in SOM audit",
            "Unrounded velocity: gives marginally different discharge per unit width",
        ],
        "status": "open",
    },
    {
        "id": "CONF-03",
        "location": "Deck Anchorage!E33",
        "description": "Bar area coefficient: archived coefficient 0.785 vs π/4 ≈ 0.7854",
        "evidence": (
            "Deck Anchorage!E33 = 0.785. This gives bar area = 0.785 × d²/4 for 32 mm bar → 200.96 mm². "
            "Exact π/4 = 0.7854 gives 201.06 mm². The archived result 38.19 kN/bar uses 0.785. "
            "The effective area vs gross area question for stressed bars is not resolved in the workbook."
        ),
        "alternatives": [
            "0.785 — archived coefficient (matches legacy workbook M33)",
            "π/4 ≈ 0.7854 — exact circular area coefficient",
        ],
        "status": "open",
    },
    {
        "id": "CONF-04",
        "location": "STABILITY CHECK FOR PIER!D225 / D279",
        "description": "Pier pressure deduction: −12 kN/m² subtracted from biaxial stress in selected load cases",
        "evidence": (
            "Cells D225 and D279 subtract approximately 12 kN/m² (buoyant unit weight × depth) from the "
            "computed biaxial stress. The deduction logic is not independently documented in the workbook. "
            "The 149.30 kN/m² without-buoyancy result does not include this deduction; "
            "the with-buoyancy result includes it. Engineering basis requires review."
        ),
        "alternatives": [
            "Without deduction: q_max ≈ 149.30 kN/m² (Case 1 without buoyancy)",
            "With −12 kN/m² deduction: used in with-buoyancy cases",
        ],
        "status": "open",
    },
    {
        "id": "CONF-05",
        "location": "FOOTING DESIGN!D65 / ABUTMENT FOOTING DESIGN!D65",
        "description": "Shear conclusion wording: fixed legacy text does not update with computed values",
        "evidence": (
            "Cells D65 (FOOTING DESIGN) and D65 (ABUTMENT FOOTING DESIGN) contain static text strings "
            "stating the shear conclusion. The archived text may not reflect current computed results if "
            "inputs are changed. workbook_shear_review() flags this as an archived statement mismatch."
        ),
        "alternatives": [
            "Treat as fixed historical text (current approach in shear review)",
            "Rewrite as dynamic formula referencing computed shear vs limit",
        ],
        "status": "open",
    },
    {
        "id": "CONF-06",
        "location": "FOOTING DESIGN!D18 / design of Pier Footing SOM 060905.xlsx!D18",
        "description": "Footing width discrepancy: 3.6 m (SOM footing workbook) vs 3.8 m (Ayad comparison) vs 4.2 m (SOM stability)",
        "evidence": (
            "SOM stability worksheet uses a footing width consistent with 4.2 m in bearing calculations. "
            "design of Pier Footing SOM 060905.xlsx!D18 = 3.6 m (from external link repair). "
            "Ayad footing Excel comparison.xlsx named source D18 = value flagged in ayad_footing_comparison. "
            "Three different values exist across the source files; the structural implication is not resolved."
        ),
        "alternatives": [
            "3.6 m — SOM footing design workbook D18",
            "3.8 m — Ayad comparison source D18 (conflicts with SOM replay)",
            "4.2 m — implied by SOM stability worksheet bearing geometry",
        ],
        "status": "open",
    },
    {
        "id": "CONF-07",
        "location": "plus Detailed HL Bridge SIRVAL.xlsx / abstract sheets",
        "description": "Estimate total discrepancy between cost abstract and general abstract",
        "evidence": (
            "BEDACH review_estimate() finds that the quantity × rate subtotal from the cost abstract "
            "differs from the grand total on the general abstract sheet. The difference may arise from "
            "rounding, additional charges, or missing items. The specific magnitude is recorded in "
            "the BEDACH audit.json estimate_review section."
        ),
        "alternatives": [
            "Cost abstract total (quantity × rate recomputed)",
            "General abstract total (includes archived surcharges)",
        ],
        "status": "open",
    },
    {
        "id": "CONF-08",
        "location": "All workbooks — load and reinforcement clauses",
        "description": "Standards applicability: IRC edition year and applicable clauses not confirmed for all references",
        "evidence": (
            "Workbooks reference IRC:6, IRC:21, IRC:78 without edition year on all cells. "
            "IRC:6 was revised in 2000, 2010 and 2017. IRC:21-1987 was superseded by IRC:112-2020 for RCC. "
            "Some clauses cited (e.g. clause 208 impact factor) exist in IRC:6-2000 and IRC:6-2017 "
            "but with different values. Verification against the specific edition used is pending."
        ),
        "alternatives": [
            "IRC:6-2017 / IRC:21-1987 — assumed current at time of original design",
            "IRC:6-2000 — may apply if original design pre-dates 2017 revision",
        ],
        "status": "open",
    },
]


def conflict_register() -> list[dict]:
    """Return the list of known engineering conflicts."""
    return list(KNOWN_CONFLICTS)
