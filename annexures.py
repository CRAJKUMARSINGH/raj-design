"""Source and attachment register in the original SOM report index order."""

from archive_drawings import SOM_DRAWINGS, available_drawings
from template_report import SECTIONS


def annexure_register() -> list[dict]:
    """Record the available source evidence for each report section."""
    records = []

    def add(section, name, kind, status, notes):
        records.append({
            "section": section,
            "section_title": SECTIONS[section - 1][0],
            "name": name,
            "type": kind,
            "status": status,
            "notes": notes,
        })

    for number, (_, sheets) in enumerate(SECTIONS, 1):
        for sheet in sheets:
            add(number, sheet, "calculation", "verified",
                "Worksheet in the original SOM workbook. Design acceptance requires engineering review.")

    add(1, "SOM preamble", "document", "verified",
        "Preamble reproduced from physical pages 31–34 of Untitled.pdf.")
    add(1, "Administrative sanction and project brief", "document", "missing",
        "Referenced in the preamble. Original administrative file unavailable.")
    add(2, "Field basis for roughness and silt factor", "geotechnical", "missing",
        "Archived settings are recorded in HYDRAULICS!C32 and afflux calculation!G27.")
    add(5, "Independent footing width confirmation", "geotechnical", "missing",
        "The SOM replay, archived SOM detail and Ayad comparison give 3.60, 3.80 and 4.20 m respectively.")
    add(10, "Project geotechnical investigation", "geotechnical", "missing",
        "SOM-specific investigation and approved bearing recommendations unavailable.")
    add(11, "Workbook geometry plan and elevation", "drawing", "reference_only",
        "Schematic plan and elevation from STABILITY CHECK FOR PIER. "
        "E6 = 8.80 m c/c. E5 is the archived Right effective span — read the cell; "
        "do not substitute 8.00 m from Q1 prose or 7.60 m from 8.80−1.20 seating.")
    add(13, "Complete pier reinforcement detail", "drawing", "missing",
        "See section 4 for the archived reinforcement calculations.")
    add(14, "Complete bottom anchorage detail", "drawing", "missing",
        "A complete plot suitable for dimensional comparison is unavailable.")
    add(15, "Complete pier cap reinforcement detail", "drawing", "missing",
        "See section 6 for the archived cap calculations.")
    add(16, "Archived standard slab details", "drawing", "reference_only",
        "Related drawings from physical pages 26–30 of Untitled.pdf appear in the report annexure.")
    add(18, "Approach slab detail", "drawing", "reference_only",
        "Related geometry in the AbutMENT Drawing worksheet in section 17. A separate approved detail is unavailable.")

    available = {drawing.filename for drawing in available_drawings()}
    for drawing in SOM_DRAWINGS:
        status = "reference_only" if drawing.filename in available else "missing"
        notes = f"{drawing.filename}. " + " ".join(drawing.notes)
        add(drawing.section, drawing.title, "drawing", status, notes)

    return sorted(records, key=lambda item: item["section"])


def annexure_summary() -> dict:
    """Return counts of available, referenced and missing source records."""
    records = annexure_register()
    counts = {}
    for item in records:
        status = item["status"]
        counts[status] = counts.get(status, 0) + 1
    return {
        "total": len(records),
        "by_status": counts,
        "sections_covered": sorted({item["section"] for item in records}),
    }
