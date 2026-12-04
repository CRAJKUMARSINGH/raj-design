"""Publish archive findings applicable to a bridge output's design scope."""

# Each cited precedent describes the archived observation. The action identifies
# evidence still needed for the current project.
FINDINGS = {
    "hydraulics": (
        "Hydraulics and deck level", "2, 9, 11", "CHAP hydraulic calculation pp. 1-5; Bedla Imperical Discharge",
        "CHAP's printed inputs give 0.03844 m afflux. The intermediate print says 0.383 m and the flood-level addition uses 0.04 m.",
        "Reconcile the adopted discharge, net opening, afflux and flood level before using deck clearance."),
    "loading": (
        "Vehicle placement and reactions", "3, 6, 7", "Typical Loads, LL ABUT (2), LLOAD and loadsumm",
        "The archive includes separate pier and three-lane abutment reaction examples under legacy loading.",
        "Check the carriageway width, lane arrangement and governing reactions for the selected bridge."),
    "skew": (
        "Skew geometry and detailing", "3, 11, 13, 15", "BEDACH drawing notes and working/dispatch BBS",
        "The two BBS copies agree across 781 populated stored cells. The drawing notes contain a 25 MPa / M30 grade conflict.",
        "Confirm the controlling drawing revision, structural skew response, concrete grade and issued bar details."),
    "bedach": (
        "BEDACH workbook provenance", "3, 5, 8, 16", "BEDACH high-level original XLS and registered XLSX",
        "Ten selected tabs agree at 2,078 stored cells and 405 formula locations across the two source formats.",
        "Trace units, external references and load cases before relying on any recovered equation."),
    "larathi": (
        "Submersible bridge precedent", "1, 2, 5, 9", "Larathi original XLS and registered XLSX",
        "Four selected tabs agree at 2,990 stored cells and 1,071 formula locations. Larathi has its own survey and founding basis.",
        "Keep the two SOM River project datums and founding evidence distinct in the report."),
    "viroli": (
        "High-level bridge precedent", "3, 7, 8, 11", "Viroli LLOAD, LL-ABSTRACT, footing and measurement tabs",
        "The archive contains two hydraulics tabs and separate cantilever and return-footing records.",
        "Identify the governing hydraulic revision and trace reactions through the selected abutment model."),
    "footing": (
        "Footing contact and shear", "5, 7, 8, 10", "Parwan pier and footing; Bedla revised footing",
        "Parwan's circular and rectangular section records yield different stress bases. The legacy strip shear is about 0.369 MPa against its 0.23 MPa limit.",
        "Confirm footing shape, load axis and soil contact model before passing bearing or publishing footing reinforcement."),
    "seismic": (
        "Foundation and seismic scope", "3, 5, 7, 8, 10", "Kumbhalgarh SEISMIC and Kherka metric pile-group sheets",
        "Kumbhalgarh provides an open-foundation abutment example. Kherka provides distinct pile reactions and pile-cap records.",
        "Confirm the applicable earthquake actions and site model. Use dedicated pile and pile-cap checks where piles apply."),
    "ayad": (
        "Agreeing design inputs", "2, 3, 5, 8, 16, 17", "Ayad Police Chowki peer review p. 1",
        "The review identified conflicting widths, bearing capacities, wearing-coat units and missing anchorage calculations.",
        "Check the same dimensions, units and bearing capacity across the report, drawings and calculations."),
    "estimate": (
        "Quantity and rate reconciliation", "BOQ and BBS", "Larathi historical estimate pp. 3-8; Intali and Kharka rate workbooks",
        "Larathi's priced abstract reconciles. The joint-filler factors give 65.52 m2 against 5.04 m2 in the BOQ.",
        "Check the measurement factors against drawings, and cite the rate schedule, date and unit for each priced line."),
}


def design_evidence(*, bridge_type=None, alignment=None, case=None, estimate=False, scope="bridge"):
    """Select references by explicit output scope and project configuration."""
    if scope == "abutment":
        keys = ["footing", "seismic", "ayad"]
    else:
        keys = ["hydraulics", "loading", "footing", "seismic", "ayad"]
        if bridge_type == "high_level":
            keys.append("viroli")
        elif bridge_type == "submersible":
            keys.append("larathi")
        if alignment == "skew":
            keys.append("skew")
        if case in {"bedach-high", "bedach-submersible"}:
            keys.append("bedach")
    if estimate:
        keys.append("estimate")
    return [
        dict(zip(("topic", "sections", "reference", "finding", "current_project_action"), FINDINGS[key]),
             id=key, basis="historical_precedent", status="current_project_review_required")
        for key in keys
    ]


def workbook_design_evidence(case, composition):
    return design_evidence(
        case=case, bridge_type=composition["bridge_type"], alignment=composition["alignment"],
        estimate=composition["include_estimate"],
    )
