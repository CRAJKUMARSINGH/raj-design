"""Compose the applicable interconnected worksheet set for one project.

This is the master-workbook principle required by PROJECT OBJECTIVE.MD:
one shared revision; sheets selected by bridge type, alignment, abutment
type and whether an estimate is requested; values flow through recorded
inter-sheet links.

It is not a newly authored 100-sheet Excel file. Formulae stay in the
archived workbooks. A sheet enters the composition only when its name
already exists in SECTIONS, BEDACH_SECTION_SHEETS, ESTIMATE_SHEETS or the
Chitorgarh inventory. Missing annexures are withheld.

The archive union (SOM 26 + BEDACH extras + SIRVAL/BEDACH estimate 4 +
Intali 57 + intake 4 + reconstruction donors) is the ~100-tab inventory.
A given project receives the 46-plus applicable subset, not the union.

Not certified for construction use.
"""

from __future__ import annotations

from template_report import BEDACH_SECTION_SHEETS, SECTIONS
from bedach import ESTIMATE_SHEETS

BRIDGE_TYPES = ("submersible", "high_level")
ALIGNMENTS = ("square", "skew")
ABUTMENTS = ("wall", "cantilever_rc", "cantilever_rc_viroli")
CALCULATION_DONOR = {
    "submersible": "SOM Kherwara stability workbook",
    "high_level": "SIRVAL / BEDACH high-level stability workbook",
}

# Map each workbook audit case to its composition axes, so the render
# pipeline can drive sheet selection from this module alone.
CASE_COMPOSITION = {
    "som": ("submersible", "square", "wall"),
    "sirval": ("high_level", "square", "wall"),
    "bedach-high": ("high_level", "skew", "cantilever_rc"),
    "bedach-submersible": ("submersible", "skew", "cantilever_rc"),
}

# Inter-sheet flow from the SOM computational specification.
_FEEDS = {
    "HYDRAULICS": ("afflux calculation", "STABILITY CHECK FOR PIER", "STABILITY CHECK ABUTMENT"),
    "afflux calculation": ("STABILITY CHECK FOR PIER", "STABILITY CHECK ABUTMENT"),
    "CROSS SECTION": ("HYDRAULICS", "Bed Slope"),
    "Bed Slope": ("HYDRAULICS",),
    "LLOAD": ("loadsumm ",),
    "loadsumm ": ("LL-ABSTRACT",),
    "LL-ABSTRACT": ("STABILITY CHECK FOR PIER", "Pier Cap LL tracked vehicle"),
    "STABILITY CHECK FOR PIER": (
        "abstract of stresses", "STEEL IN PIER", "FOOTING DESIGN", "Pier Cap",
    ),
    "STEEL IN FLARED  PIER BASE ": ("STEEL IN PIER",),
    "STEEL IN PIER": ("FOOTING DESIGN",),
    "FOOTING DESIGN": ("Footing STRESS DIAGRAM",),
    "Pier Cap LL tracked vehicle": ("Pier Cap",),
    "STABILITY CHECK ABUTMENT": (
        "ABUTMENT FOOTING DESIGN", "STEEL IN ABUTMENT", "Abutment Cap",
        "DIRT DirectLoad_BM",
    ),
    "ABUTMENT FOOTING DESIGN": ("Abut Footing STRESS DIAGRAM",),
    "DIRT DirectLoad_BM": ("DIRT LL_BM", "DIRT WALL REINFORCEMENT"),
    "DIRT LL_BM": ("DIRT WALL REINFORCEMENT",),
    "Deck Anchorage": (),
    "CAN-ABUTMENT FOOTING DESIGN": ("Abut Footing STRESS DIAGRAM (2)", "STEEL IN CANT-ABUTMENT"),
    "CAN-RETURN FOOTING DESIGN": ("STEEL IN CANT-RETURNS",),
    "Tech Report": ("General Abs. ", "Abstract", "Bridge measurements"),
    "Bridge measurements": ("Abstract", "General Abs. "),
}


def _sheet(name, *, section, source, kind, abutments=None, alignments=None,
           bridge_types=None, estimate=None, status="live_or_replay"):
    return {
        "name": name,
        "section": section,
        "source": source,
        "kind": kind,
        "abutments": abutments,
        "alignments": alignments,
        "bridge_types": bridge_types,
        "estimate": estimate,
        "status": status,
        "feeds": list(_FEEDS.get(name, ())),
    }


def _catalogue():
    rows = []
    som = CALCULATION_DONOR["submersible"]
    for index, (title, names) in enumerate(SECTIONS, 1):
        if names:
            for name in names:
                rows.append(_sheet(name, section=index, source=som, kind="calculation"))
        else:
            status = "withheld_annexure" if index in (10, 14, 18) else "drawing_slot"
            rows.append(_sheet(
                title, section=index, source="18-section index",
                kind="drawing" if status == "drawing_slot" else "annexure",
                status=status,
            ))
    for index, names in BEDACH_SECTION_SHEETS.items():
        if index == 19:
            continue
        for name in names:
            if any(row["name"] == name and row["section"] == index for row in rows):
                continue
            cantilever = name.startswith("CAN-") or "CANT-" in name or name in ("TechNote", "SBC")
            rows.append(_sheet(
                name, section=index,
                source="BEDACH / Viroli stability workbook",
                kind="calculation",
                abutments=("cantilever_rc", "cantilever_rc_viroli") if cantilever else None,
                status="cache_only_until_similitude" if cantilever else "live_or_replay",
            ))
    for name in ESTIMATE_SHEETS:
        rows.append(_sheet(
            name, section=19, source="plus Detailed / BEDACH estimate workbook",
            kind="estimate", estimate=True,
        ))
    for name, kind in (
        ("Project", "intake"), ("Cross-sections", "intake"),
        ("L-section", "intake"), ("Unit Rates", "intake"),
    ):
        rows.append(_sheet(name, section=1, source="User Input intake workbook", kind=kind))
    rows.append(_sheet(
        "Intali estimate family (57 tabs)", section=19,
        source="Intali BHadsoda New.xlsx (inventory count, names not copied here)",
        kind="estimate", estimate=True, status="inventory_count_only",
    ))
    rows.append(_sheet(
        "TROUGH (Aqueduct SOM)", section=4,
        source="AQUEDUCT ACROSS SOM RIVER 181205.xlsx",
        kind="reconstruction_donor", status="donor_only",
    ))
    rows.append(_sheet(
        "STRESS DIAGRAM (Pier footing SOM)", section=5,
        source="design of Pier Footing SOM 060905.xlsx",
        kind="reconstruction_donor", status="donor_only",
    ))
    return tuple(rows)


CATALOGUE = _catalogue()


def _wanted(row, bridge_type, alignment, abutment, include_estimate):
    if row["kind"] == "reconstruction_donor":
        return False
    if row["estimate"] is True and not include_estimate:
        return False
    if row["bridge_types"] and bridge_type not in row["bridge_types"]:
        return False
    if row["alignments"] and alignment not in row["alignments"]:
        return False
    if row["abutments"] and abutment not in row["abutments"]:
        return False
    if abutment == "wall" and row["abutments"] and "wall" not in row["abutments"]:
        return False
    return True


def _normalise_abutment(value):
    if not value:
        return "wall"
    key = str(value).strip().lower().replace(" ", "_").replace("-", "_")
    aliases = {
        "wall": "wall",
        "som": "wall",
        "cantilever": "cantilever_rc",
        "cantilever_rc": "cantilever_rc",
        "berruch": "cantilever_rc",
        "bedach": "cantilever_rc",
        "cantilever_rc_viroli": "cantilever_rc_viroli",
        "viroli": "cantilever_rc_viroli",
    }
    if key not in aliases:
        raise ValueError(
            f"abutment_type must be one of {ABUTMENTS} (or berruch/viroli/wall). Got {value!r}."
        )
    return aliases[key]


def compose(bridge_type="submersible", alignment="square", abutment_type="wall",
            include_estimate=False):
    """Return the applicable interconnected sheet set for one project revision."""
    if bridge_type not in BRIDGE_TYPES:
        raise ValueError(f"bridge_type must be one of {BRIDGE_TYPES}")
    if alignment not in ALIGNMENTS:
        raise ValueError(f"alignment must be one of {ALIGNMENTS}")
    abutment = _normalise_abutment(abutment_type)
    selected, omitted = [], []
    for row in CATALOGUE:
        item = {k: v for k, v in row.items()
                if k not in ("abutments", "alignments", "bridge_types", "estimate")}
        if _wanted(row, bridge_type, alignment, abutment, include_estimate):
            selected.append(item)
        else:
            reason = "not applicable to this combination"
            if row["kind"] == "reconstruction_donor":
                reason = "reconstruction donor — rebound into the target workbook, not copied as a tab"
            elif row["estimate"] is True and not include_estimate:
                reason = "estimate omitted"
            elif row["abutments"] and abutment not in row["abutments"]:
                reason = f"abutment {abutment} does not use this sheet"
            omitted.append({**item, "reason": reason})
    names = {row["name"] for row in selected}
    broken = [
        f"{row['name']} → {target}"
        for row in selected
        for target in row["feeds"]
        if target not in names and not any(
            item["name"] == target and item.get("reason") == "estimate omitted"
            for item in omitted
        )
    ]
    calculation = [row for row in selected if row["kind"] == "calculation"]
    return {
        "bridge_type": bridge_type,
        "alignment": alignment,
        "abutment_type": abutment,
        "include_estimate": include_estimate,
        "calculation_donor": CALCULATION_DONOR[bridge_type],
        "selected": selected,
        "omitted": omitted,
        "counts": {
            "catalogue": len(CATALOGUE),
            "selected": len(selected),
            "calculation": len(calculation),
            "omitted": len(omitted),
            "intali_family_tabs": 57,
            "archive_union_tabs": 26 + 7 + 4 + 57 + 4 + 2,
        },
        "generation_target": (
            "46-plus applicable sheets when drawings, abutment extras and "
            "estimate are required; this result is the applicable subset only"
        ),
        "broken_feeds": broken,
        "basis": (
            "Composition of archived sheets for this project type. "
            "No new formula is authored. Inter-sheet feeds follow the SOM "
            "specification and BEDACH extras. Not certified for construction use."
        ),
    }


def compose_from_project(project, abutment_type=None, include_estimate=False):
    abutment = abutment_type or getattr(project, "abutment_type", None) or "wall"
    return compose(
        bridge_type=project.bridge_type,
        alignment=project.alignment,
        abutment_type=abutment,
        include_estimate=include_estimate,
    )


def compose_for_case(case, include_estimate=False):
    """Compose the applicable sheet set for one workbook audit case.

    The four archived cases each fix a bridge type, alignment and abutment
    type (`CASE_COMPOSITION`), so the render pipeline can select sheets from
    a single call rather than branching on the case name itself.
    """
    if case not in CASE_COMPOSITION:
        raise ValueError(f"case must be one of {tuple(CASE_COMPOSITION)}; got {case!r}.")
    bridge_type, alignment, abutment_type = CASE_COMPOSITION[case]
    return compose(
        bridge_type=bridge_type,
        alignment=alignment,
        abutment_type=abutment_type,
        include_estimate=include_estimate,
    )
