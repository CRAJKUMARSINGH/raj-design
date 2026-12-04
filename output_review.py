"""Cross-check current workbook outputs using lessons from archived reviews."""

from math import isclose, isfinite


def number(sheet, cell):
    value = sheet[cell].value
    return value if type(value) in (int, float) and isfinite(value) else None


def report_checks(book, case, review):
    sections = {}
    if case == "som":
        sheet = book["afflux calculation"]
        hfl = number(book["HYDRAULICS"], "F4")
        head, published = (number(sheet, cell) for cell in ("B78", "F79"))
        if None in (hfl, head, published):
            flood = "Flood-level reconciliation withheld. One or more worksheet results are unavailable."
        else:
            expected = hfl + head
            flood = (f"HFL {hfl:.3f} m plus afflux {head:.3f} m gives RL {expected:.3f} m. "
                     f"The worksheet reports RL {published:.3f} m.")
            if isclose(expected, published, rel_tol=0, abs_tol=.005):
                flood += " The values agree within 0.005 m."
            else:
                flood += " Reconcile the difference before relying on the elevation."
        sections[2] = [
            flood,
            "Workbook references are HYDRAULICS F4 and afflux calculation B78/F79.",
            "Use the stated discharge for each hydraulic stage. Confirm any separate scour or afflux discharge "
            "against its flood event and survey datum.",
        ]

    if case == "sirval":
        geometry = review.get("drawing_geometry", {})
        spacing = geometry.get("inputs", {}).get("span")
        notes_spacing = geometry.get("design_notes_span_cc_m")
        if spacing is not None and notes_spacing is not None:
            sections[11] = [
                f"The worksheet arrangement uses {spacing:.2f} m between supports. "
                f"The archived design notes record {notes_spacing:.2f} m.",
                "Confirm the spacing and measurement axis on the issued arrangement before releasing dependent "
                "slab details, bar lengths or quantities.",
            ]

    anchorage = review.get("anchorage_review")
    if anchorage:
        sections[16] = [
            f"The workbook area expression gives {anchorage['archived_area_expression_mm2']:.2f} mm2 per bar. "
            f"The gross circular area is {anchorage['gross_circular_area_mm2']:.2f} mm2.",
            "Confirm effective steel area, loaded width, load path and the applicable issued anchorage detail. "
            "Anchorage adequacy remains under engineering review.",
        ]
    elif review.get("withheld_checks"):
        sections[16] = [
            "The anchorage worksheet contains reconstructed inputs. Its acceptance statements are withheld.",
            "Confirm the loaded width, effective steel area, bar layout and load path on the issued drawing.",
        ]

    estimate = review.get("estimate_review")
    if estimate:
        sections[19] = [
            "This estimate uses the archived measurement and rate basis shown in this section.",
            "Before issuing a revised estimate, reconcile bar marks and cut lengths with the issued drawings, "
            "and check the rate schedule date, item scope and units.",
        ]
    return sections
