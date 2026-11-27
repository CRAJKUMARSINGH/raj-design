"""Annexure register for the 18-section SOM bridge design report. Not certified for construction use."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

AnnexureType = Literal["geotechnical", "drawing", "standard", "calculation"]
AnnexureStatus = str  # "verified" | "reference_only" | "missing"


@dataclass(frozen=True)
class AnnexureStatus:  # type: ignore[no-redef]
    name: str
    section: int
    type: str  # geotechnical | drawing | standard | calculation
    status: str  # verified | reference_only | missing
    notes: str


# ---------------------------------------------------------------------------
# Full register derived from the 18-section SOM index and available sources
# ---------------------------------------------------------------------------

_REGISTER: list[AnnexureStatus] = [
    # Section 1 — Preamble / Project Management
    AnnexureStatus(
        name="Project brief and administrative sanction",
        section=1, type="standard", status="missing",
        notes="Referenced in preamble. Original administrative file not in sources.",
    ),
    # Section 2 — Cross-section and Bed Slope
    AnnexureStatus(
        name="River cross-section survey data",
        section=2, type="geotechnical", status="verified",
        notes="Survey chainage and reduced level data reproduced in HYDRAULICS worksheet.",
    ),
    AnnexureStatus(
        name="Bed slope survey — start and end chainages",
        section=2, type="geotechnical", status="verified",
        notes="Bed Slope worksheet D19:E20 contains survey points used in calculation.",
    ),
    # Section 3 — Hydraulics
    AnnexureStatus(
        name="Discharge estimate and Manning roughness source",
        section=3, type="geotechnical", status="reference_only",
        notes="Manning n=0.030 cited in HYDRAULICS!C32. No independent discharge measurement report attached.",
    ),
    # Section 4 — Afflux and Scour
    AnnexureStatus(
        name="Silt factor and scour calculation basis",
        section=4, type="geotechnical", status="reference_only",
        notes="Silt factor f=1.0 from afflux calculation!G27. Source field investigation report not attached.",
    ),
    # Section 5 — Deck Geometry
    AnnexureStatus(
        name="Span arrangement — SIRVAL notes (10.80 m c/c)",
        section=5, type="drawing", status="reference_only",
        notes="SIRVAL DESIGN NOTES HIGH LEVEL BRIDGE: 10.80 m c/c. Conflicts with workbook 11.20 m c/c.",
    ),
    AnnexureStatus(
        name="Span arrangement — workbook (11.20 m / 10.0 m effective)",
        section=5, type="calculation", status="verified",
        notes="STABILITY CHECK FOR PIER!E5=10.0 m effective, E6=11.2 m c/c (SOM case).",
    ),
    # Section 6 — IRC Live Loads
    AnnexureStatus(
        name="IRC:6-2017 — Standard Specifications and Code of Practice for Road Bridges (Loads)",
        section=6, type="standard", status="reference_only",
        notes="Referenced as load basis. Full code text not embedded in sources.",
    ),
    # Section 7 — Load Combinations
    AnnexureStatus(
        name="IRC:6-2017 combination table",
        section=7, type="standard", status="reference_only",
        notes="Combination cases cited in workbook load summary sheet.",
    ),
    # Section 8 — Pier Stability
    AnnexureStatus(
        name="Pier load summary and stability worksheet",
        section=8, type="calculation", status="verified",
        notes="STABILITY CHECK FOR PIER sheet recalculated with zero unresolved formulas.",
    ),
    # Section 9 — Pier Reinforcement
    AnnexureStatus(
        name="Pier reinforcement calculation sheets",
        section=9, type="calculation", status="verified",
        notes="STEEL IN FLARED PIER BASE and STEEL IN PIER sheets recalculated.",
    ),
    # Section 10 — Footing / Pressure Redistribution
    AnnexureStatus(
        name="Pier footing design calculation",
        section=10, type="calculation", status="verified",
        notes="FOOTING DESIGN and Footing STRESS DIAGRAM sheets recalculated.",
    ),
    AnnexureStatus(
        name="Pier footing design — SOM 060905 external workbook",
        section=10, type="calculation", status="reference_only",
        notes="design of Pier Footing SOM 060905.xlsx used for external link repair. Width conflict: 3.6 m vs 3.8 m.",
    ),
    # Section 11 — Pier Cap
    AnnexureStatus(
        name="Pier cap design calculation",
        section=11, type="calculation", status="verified",
        notes="Pier Cap worksheet recalculated. Working-stress flexure reproduced.",
    ),
    # Section 12 — Abutment Stability
    AnnexureStatus(
        name="Abutment stability calculation",
        section=12, type="calculation", status="verified",
        notes="STABILITY CHECK ABUTMENT worksheet recalculated.",
    ),
    # Section 13 — Abutment Footing / Reinforcement
    AnnexureStatus(
        name="Abutment footing design calculation",
        section=13, type="calculation", status="verified",
        notes="ABUTMENT FOOTING DESIGN and Abut Footing STRESS DIAGRAM recalculated.",
    ),
    # Section 14 — Abutment Cap / Dirt Wall
    AnnexureStatus(
        name="Abutment cap and dirt wall design",
        section=14, type="calculation", status="verified",
        notes="Abutment Cap, DIRT DirectLoad_BM and DIRT LL_BM sheets recalculated.",
    ),
    # Section 15 — Deck Anchorage
    AnnexureStatus(
        name="Deck anchorage calculation",
        section=15, type="calculation", status="verified",
        notes="Deck Anchorage worksheet recalculated. Coefficient 0.785 conflict noted.",
    ),
    # Section 16 — Quantities / Estimation
    AnnexureStatus(
        name="Detailed estimate workbook (plus Detailed HL Bridge SIRVAL.xlsx)",
        section=16, type="calculation", status="verified",
        notes="SIRVAL estimate workbook recalculated and audit CSV generated.",
    ),
    # Section 17 — GAD and Parametric Drawings (DXF/SVG)
    AnnexureStatus(
        name="General arrangement drawing — SOM archived DXF",
        section=17, type="drawing", status="reference_only",
        notes="Parametric plan and elevation DXF/SVG generated. Original signed GAD not in sources.",
    ),
    AnnexureStatus(
        name="Deck slab drawing 1 of 5 — standard slab sheets",
        section=17, type="drawing", status="verified",
        notes="Deck Slab Drawings.pdf from CODE-JUNCTION. 5 sheets, standard slab details.",
    ),
    AnnexureStatus(
        name="Deck slab drawing 2 of 5",
        section=17, type="drawing", status="verified",
        notes="Part of Deck Slab Drawings.pdf.",
    ),
    AnnexureStatus(
        name="Deck slab drawing 3 of 5",
        section=17, type="drawing", status="verified",
        notes="Part of Deck Slab Drawings.pdf.",
    ),
    AnnexureStatus(
        name="Deck slab drawing 4 of 5",
        section=17, type="drawing", status="verified",
        notes="Part of Deck Slab Drawings.pdf.",
    ),
    AnnexureStatus(
        name="Deck slab drawing 5 of 5",
        section=17, type="drawing", status="verified",
        notes="Part of Deck Slab Drawings.pdf.",
    ),
    AnnexureStatus(
        name="SOM archived drawing 1 — plan",
        section=17, type="drawing", status="reference_only",
        notes="From archive_drawings registry. Original signed drawing unavailable.",
    ),
    AnnexureStatus(
        name="SOM archived drawing 2 — elevation",
        section=17, type="drawing", status="reference_only",
        notes="From archive_drawings registry. Original signed drawing unavailable.",
    ),
    AnnexureStatus(
        name="SOM archived drawing 3 — pier section",
        section=17, type="drawing", status="reference_only",
        notes="From archive_drawings registry. Original signed drawing unavailable.",
    ),
    AnnexureStatus(
        name="SOM archived drawing 4 — abutment section",
        section=17, type="drawing", status="reference_only",
        notes="From archive_drawings registry. Original signed drawing unavailable.",
    ),
    AnnexureStatus(
        name="SOM archived drawing 5 — footing detail",
        section=17, type="drawing", status="reference_only",
        notes="From archive_drawings registry. Original signed drawing unavailable.",
    ),
    AnnexureStatus(
        name="SOM archived drawing 6 — reinforcement detail",
        section=17, type="drawing", status="reference_only",
        notes="From archive_drawings registry. Original signed drawing unavailable.",
    ),
    # Section 18 — Complete Report
    AnnexureStatus(
        name="Geotechnical investigation report",
        section=18, type="geotechnical", status="missing",
        notes="Referenced in section 10 (SBC). No verified source attachment present.",
    ),
    AnnexureStatus(
        name="IRC:21-1987 — Standard Specifications and Code of Practice for Road Bridges (Plain and RCC)",
        section=18, type="standard", status="reference_only",
        notes="Reinforcement clauses 306.2 and 306.3 referenced. Full text not embedded.",
    ),
    AnnexureStatus(
        name="IRC:112-2020 — Code of Practice for Concrete Road Bridges",
        section=18, type="standard", status="reference_only",
        notes="Referenced for contemporary design profile. Applicability to this project requires engineering review.",
    ),
    AnnexureStatus(
        name="IS 2502 — Code of Practice for Bending and Fixing of Bars",
        section=18, type="standard", status="reference_only",
        notes="Bar schedule standard. Referenced in takeoff and reinforcement modules.",
    ),
]


def annexure_register() -> list[dict]:
    """Return the full annexure register as a list of dicts."""
    return [asdict(a) for a in _REGISTER]


def annexure_summary() -> dict:
    """Return counts by status."""
    counts: dict[str, int] = {}
    for item in _REGISTER:
        counts[item.status] = counts.get(item.status, 0) + 1
    return {
        "total": len(_REGISTER),
        "by_status": counts,
        "sections_covered": sorted({a.section for a in _REGISTER}),
    }
