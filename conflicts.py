"""Known engineering conflicts in the SOM/SIRVAL source workbooks. Not certified for construction use."""

from __future__ import annotations

# The decision record preserves selected options pending independent engineering review.
# Full decision text is in DESIGN-DECISIONS.md.

KNOWN_CONFLICTS: list[dict] = [
    {
        "id": "CONF-01",
        "location": "plus Stability Analysis HIGH LEVEL BRIDGE - SIRVAL!E6 / DESIGN NOTES",
        "description": "SIRVAL span dimension: 10.80 m c/c in design notes vs 11.20 m c/c in workbook",
        "evidence": (
            "SIRVAL DESIGN NOTES HIGH LEVEL BRIDGE – SIRVAL.doc states 10.80 m c/c. "
            "Workbook STABILITY CHECK FOR PIER!E6 = 11.20 m c/c. Effective span cell E5 = 10.0 m. "
            "Both provenance records preserved in drawing_geometry sources."
        ),
        "alternatives": [
            "10.80 m — from SIRVAL design notes",
            "11.20 m — from SIRVAL workbook STABILITY CHECK FOR PIER!E6",
        ],
        "decision": "11.20 m c/c (Option A — stability worksheet values govern)",
        "decision_date": "2026-11-27",
        "status": "open",
        "decision_status": "recorded_for_review",
    },
    {
        "id": "CONF-02",
        "location": "afflux calculation!C13 / C14",
        "description": "Scour discharge: rounded approach velocity vs unrounded Manning velocity",
        "evidence": (
            "Manning formula gives 899.93 m³/s (HYDRAULICS!C35, unrounded velocity). "
            "Afflux C14 uses 902.15 m³/s (rounded up to 1.84 m/s). Both branches reproduced."
        ),
        "alternatives": [
            "899.93 m³/s — HYDRAULICS!C35, unrounded velocity",
            "902.15 m³/s — afflux calculation C14, rounded velocity",
        ],
        "decision": "899.93 m³/s governs (Option A); afflux sheet rounded branch retained for downstream use",
        "decision_date": "2026-11-27",
        "status": "open",
        "decision_status": "recorded_for_review",
    },
    {
        "id": "CONF-03",
        "location": "Deck Anchorage!E33",
        "description": "Bar area coefficient: 0.785 (archived) vs π/4 (exact)",
        "evidence": (
            "Deck Anchorage!E33 = 0.785. Bar area = 0.785 × 32² / 4 = 200.96 mm². "
            "Gives 38.19 kN/bar, total 687.42 kN, FOS = 34.59 >> 2.0. "
            "18 bars per slab at 1,500 mm c/c confirmed by archived slab anchorage detail."
        ),
        "alternatives": [
            "0.785 — archived coefficient (38.19 kN/bar)",
            "π/4 ≈ 0.7854 — exact circular area",
        ],
        "decision": "0.785 coefficient retained (Option A) — 38.19 kN/bar, FOS = 34.59 confirmed",
        "decision_date": "2026-11-27",
        "status": "open",
        "decision_status": "recorded_for_review",
    },
    {
        "id": "CONF-04",
        "location": "STABILITY CHECK FOR PIER!D225 / D279",
        "description": "Pier pressure deduction: −12 kN/m² subtracted from biaxial stress",
        "evidence": (
            "D279 = 149.30 − 12 = 137.30 kN/m². "
            "Physical basis: half-buoyant footing self-weight per unit plan area "
            "(12.0 × 3.8 × 1.0 × 24 × 0.5) / (12.0 × 3.8) ≈ 12 kN/m². "
            "Net subgrade contact stress is used for footing reinforcement design. "
            "Larathi bridge (COMPLETE DESIGN.pdf) does not apply this deduction — confirming "
            "it is a site-specific convention in the main SOM workbook."
        ),
        "alternatives": [
            "137.30 kN/m² — with deduction (net subgrade contact stress)",
            "149.30 kN/m² — without deduction (gross biaxial stress)",
        ],
        "decision": "137.30 kN/m² (Option A) — net subgrade contact stress basis confirmed",
        "decision_date": "2026-11-27",
        "status": "open",
        "decision_status": "recorded_for_review",
    },
    {
        "id": "CONF-05",
        "location": "FOOTING DESIGN!D65 / ABUTMENT FOOTING DESIGN!D65",
        "description": "Shear conclusion wording: fixed legacy text; actual shear below Tc",
        "evidence": (
            "Footing shear stress = 0.056 N/mm² (at confirmed 3.80 m width). "
            "Abutment footing shear = 0.0113 N/mm². Both << Tc = 0.23 N/mm². "
            "Legacy text '< Actual Shear Stress hence Shear Reinforcement should be provided' "
            "is factually reversed but is a template wording issue. "
            "Report now shows computed comparison alongside archived wording."
        ),
        "alternatives": [
            "Treat as fixed historical text (shear review shows computed verdict)",
            "Rewrite as dynamic formula",
        ],
        "decision": "Computed comparison published in report (Option A); legacy text retained in workbook",
        "decision_date": "2026-11-27",
        "status": "open",
        "decision_status": "recorded_for_review",
    },
    {
        "id": "CONF-06",
        "location": "FOOTING DESIGN!E56 / STRESS DIAGRAM!D18",
        "description": "Footing shear-check width: 3.60 m (external source) vs 3.80 m (pier footing plan) vs 4.20 m (Ayad)",
        "evidence": (
            "SOM pier footing plan from STABILITY CHECK FOR PIER!G52 = 3.80 m. "
            "Archived pier section drawing confirms 3.80 m transverse footing width. "
            "Original workbook E56 used 3.60 m from an external aqueduct footing file (different project). "
            "Ayad footing (design of Pier Footing ayad bridge.xls) uses 4.20 m — different bridge. "
            "At confirmed 3.80 m: pier shear = 0.056 N/mm²; at 3.60 m = 0.050 N/mm²; "
            "both are well below Tc = 0.23 N/mm². Reinforcement conclusion is unaffected."
        ),
        "alternatives": [
            "3.80 m — SOM pier footing plan and archived drawing (confirmed correct)",
            "3.60 m — original workbook value from external aqueduct source",
            "4.20 m — Ayad bridge footing (different project, rejected)",
        ],
        "decision": "3.80 m (Option A) — confirmed by pier footing plan and archived drawing",
        "decision_date": "2026-11-27",
        "status": "open",
        "decision_status": "recorded_for_review",
    },
    {
        "id": "CONF-07",
        "location": "BEDACH general abstract sheets / technical report cost statement",
        "description": "INR 987.60 lakh in technical report vs 1,264.83 and 1,158.30 lakh in general abstract",
        "evidence": (
            "BEDACH high-level general abstract grand total = INR 1,264.83 lakhs. "
            "BEDACH submersible general abstract grand total = INR 1,158.30 lakhs. "
            "Both technical reports state INR 987.60 lakh — a stale figure from an earlier draft. "
            "All 35/34 priced abstract line items reconcile within INR 0.01."
        ),
        "alternatives": [
            "General abstract totals correct (1,264.83 and 1,158.30 lakh)",
            "987.60 lakh correct (technical report governs)",
        ],
        "decision": "General abstract totals govern (Option A); 987.60 lakh is a stale draft figure",
        "decision_date": "2026-11-27",
        "status": "open",
        "decision_status": "recorded_for_review",
    },
    {
        "id": "CONF-08",
        "location": "All workbooks — load and reinforcement clauses",
        "description": "Design code basis: original IRC working-stress editions vs contemporary limit-state editions",
        "evidence": (
            "Workbooks use IRC:21-1987, IRC:6-1966 and IRC:78-1983 throughout. "
            "Contemporary equivalents: IRC:112-2020, IRC:6-2017, IRC:78-2024. "
            "Project uses working-stress method consistently. Seismic zone confirmed as Zone II "
            "(seismic forces do not govern; wind governs) per COMPLETE DESIGN.pdf and workbook."
        ),
        "alternatives": [
            "IRC:21-1987 / IRC:6-1966 / IRC:78-1983 — original working-stress basis",
            "IRC:112-2020 / IRC:6-2017 / IRC:78-2024 — contemporary limit-state basis",
        ],
        "decision": (
            "Original working-stress basis confirmed (Option A). "
            "Contemporary codes are reference only. "
            "Seismic Zone II — wind governs. Live load: Class AA Tracked + Class A, one lane."
        ),
        "decision_date": "2026-11-27",
        "status": "open",
        "decision_status": "recorded_for_review",
    },
]


# Owner-authorised computational basis, 1 December 2026.
# These bind the software and the project team. They do not close
# construction review and they do not write reviews.json.

OWNER_BINDINGS = {
    "CONF-01": {
        "governs": "11.20 m c/c and 10.00 m effective (STABILITY CHECK FOR PIER E6/E5)",
        "reason": (
            "The stability worksheet is the computational specification. "
            "Design notes 10.80 / 9.60 m are a provenance record only. "
            "Bearing seat implied by E6−E5 is 1.20 m; do not mix note spans into the checks."
        ),
    },
    "CONF-02": {
        "governs": "899.93 m³/s from HYDRAULICS!C35 (unrounded Manning)",
        "reason": (
            "Rounding velocity to 1.84 m/s before Q=VA is display rounding, not a hydraulic method. "
            "Named functions and published discharge use 899.93 m³/s. "
            "Afflux C14 = 902.15 m³/s remains as archived worksheet arithmetic for replay only."
        ),
    },
    "CONF-03": {
        "governs": "Deck Anchorage!E33 as written: 0.785 × d² / 4 (200.96 mm² at 32 mm)",
        "reason": (
            "That expression is not gross circular area (πd²/4 ≈ 804 mm²). "
            "Substituting π/4 into the same expression, or dropping the /4, is a different check. "
            "The archived coefficient is conservative (FOS 34.59 >> 2). Retain it; do not 'correct' it."
        ),
    },
    "CONF-04": {
        "governs": "SOM submersible pier net contact = biaxial − 12 kN/m² (D279 = 137.30)",
        "reason": (
            "12 kN/m² is exactly 0.5 × 24 kN/m³ × 1.0 m footing thickness: submerged self-weight. "
            "It applies to the SOM submersible pier only. Do not apply it to high-level SIRVAL/Larathi."
        ),
    },
    "CONF-05": {
        "governs": "Computed shear verdict; D65 template text is not the conclusion",
        "reason": (
            "At 3.80 m, pier τ = 0.056 N/mm² and abutment τ ≈ 0.011 N/mm², both << Tc = 0.23. "
            "The fixed sentence at D65 is reversed. shear_verdict() and the report govern."
        ),
    },
    "CONF-06": {
        "governs": "SOM pier footing width 3.80 m for design; 3.60 m is replay of a foreign link; 4.20 m is Ayad",
        "reason": (
            "G52 and the archived pier drawing are this pier. "
            "3.60 m is an aqueduct STRESS DIAGRAM link; 4.20 m is another bridge. "
            "Workbook E56 may still replay 3.60 m until that link is rebound; the design path uses 3.80 m."
        ),
    },
    "CONF-07": {
        "governs": "General abstract: 1,264.83 lakh (HL) and 1,158.30 lakh (submersible)",
        "reason": (
            "Priced abstract lines reconcile within INR 0.01. "
            "987.60 lakh in the technical-report sentence is a stale draft and must not be republished as the total."
        ),
    },
    "CONF-08": {
        "governs": "IRC:21-1987, IRC:6-1966, IRC:78-1983 working stress",
        "reason": (
            "IRC:112-2020 / IRC:6-2017 is a method change, not a citation swap. "
            "Contemporary editions run only as a parallel unranked column. "
            "Seismic Zone II; wind governs in the archived cases."
        ),
    },
}

ADDITIONAL_BINDINGS = (
    {
        "id": "BIND-E5",
        "location": "SOM STABILITY CHECK FOR PIER!E5",
        "governs": "Archived worksheet E5 (Right effective span). E6 = 8.80 m c/c.",
        "reason": (
            "Q1 prose of 8.00 m and the annexure schematic of 7.60 m are not independent "
            "span surveys. 7.60 m is 8.80 − 1.20 m seating; 8.00 m implies 0.80 m seating. "
            "Read E5 from the SOM workbook. Do not substitute either prose figure."
        ),
    },
    {
        "id": "BIND-E20",
        "location": "SOM STABILITY CHECK FOR PIER!E20 / E19",
        "governs": "Calculation model uses E20 = 91.97 m RL with E19 = 1.50 m embedment",
        "reason": (
            "88.19 m RL is an investigation figure on an unconfirmed datum. "
            "Overwriting E20 with 88.19 would mix datums. Keep 88.19 as a withheld field record."
        ),
    },
)


def conflict_register() -> list[dict]:
    """Return the eight conflicts with the owner binding attached. Status stays open."""
    out = []
    for conflict in KNOWN_CONFLICTS:
        item = dict(conflict)
        bound = OWNER_BINDINGS[item["id"]]
        item["owner_binding"] = {**bound, "date": "2026-12-01", "scope": "computational_basis",
                                 "construction": "not certified"}
        item["decision_status"] = "owner_bound"
        item["decision"] = bound["governs"]
        out.append(item)
    return out


def open_conflicts() -> list[dict]:
    """Return conflicts still open for construction review (all eight until PE sign-off)."""
    return [c for c in conflict_register() if c["status"] == "open"]


def all_decisions_recorded() -> bool:
    """Return True when every conflict has a decision date and selected option."""
    return all("decision" in c and "decision_date" in c for c in conflict_register())


def all_closed() -> bool:
    """Return True when every registered conflict is closed after independent engineering review."""
    return all(c["status"] == "closed" for c in conflict_register())


def decisions_pending_review() -> list[dict]:
    """Owner-bound items still open for PE stamp."""
    return [c for c in conflict_register() if c["status"] == "open"]


def owner_binding(conflict_id: str) -> dict:
    """Return the binding computational basis for one conflict."""
    if conflict_id in OWNER_BINDINGS:
        return OWNER_BINDINGS[conflict_id]
    extra = {item["id"]: item for item in ADDITIONAL_BINDINGS}
    if conflict_id in extra:
        return extra[conflict_id]
    raise KeyError(conflict_id)
