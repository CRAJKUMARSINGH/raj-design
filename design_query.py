"""Generate an offline abutment trial report and retain the submitted design basis."""

import json
from datetime import datetime, timedelta, timezone
from html import escape
from math import isfinite
from pathlib import Path
import re
from uuid import uuid4

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import LongTable, PageBreak, Paragraph, Spacer, TableStyle

from design import footing
from design_evidence import design_evidence
from drawings import trial_outline
from foundation import footing_contact_evidence
from pdf_layout import CONTENT_WIDTH, review_document
from takeoff import calculate, expand_footing_volume, export_takeoff


IST = timezone(timedelta(hours=5, minutes=30), "IST")
RUN_PATTERN = r"\d{4}-\d{2}-\d{2}_\d{6}_IST_[a-z0-9-]+"
FOOTING_INPUTS = {
    "compression_kn": "Service compression (kN)",
    "width_m": "Footing width (m)",
    "length_m": "Footing length (m)",
    "moment_x_knm": "Service moment about X (kN m)",
    "moment_y_knm": "Service moment about Y (kN m)",
    "sbc_kpa": "Applicable allowable bearing pressure (kPa)",
}
REFERENCES = {
    "som": "SOM workbook, STABILITY CHECK ABUTMENT and ABUTMENT FOOTING DESIGN",
    "bedach": "BEDACH dispatch 21 Nov 2025 (GAD and cantilever details); dispatch 06 Jan 2026 (ABUT_BEDACH01–04 and footing reinforcement). See the BEDACH drawing issue check for the revision evidence.",
}


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")


def run_design_query(root, request, *, bridge_sections=None, rate_diagnostics=()):
    if not isinstance(request, dict):
        raise ValueError("Submit a JSON object.")
    query = request.get("query", "")
    if not isinstance(query, str) or not query.strip() or len(query) > 2000:
        raise ValueError("Enter a query of 1 to 2,000 characters.")
    project = request.get("project") or "Abutment enquiry"
    if not isinstance(project, str) or len(project) > 100:
        raise ValueError("Use a project name of up to 100 characters.")
    estimate_requested = request.get("estimate_requested", True)
    if type(estimate_requested) is not bool:
        raise ValueError("Estimate requested must be true or false.")
    if not estimate_requested and any(request.get(key) is not None for key in ("takeoff", "footing_measurement")):
        raise ValueError("Request an estimate before submitting takeoff items.")
    slug = re.sub(r"[^a-z0-9]+", "-", project.lower()).strip("-")[:45] or "abutment"
    run = Path(root) / (datetime.now(IST).strftime("%Y-%m-%d_%H%M%S_IST_") + slug + "-" + uuid4().hex[:12])
    (run / "input").mkdir(parents=True)
    output = run / "output"
    output.mkdir()
    write_json(run / "input" / "query.json", request)

    gaps = []
    dimensions = request.get("footing")
    dimensions = {} if dimensions is None else dimensions
    if not isinstance(dimensions, dict) or dimensions.keys() - FOOTING_INPUTS.keys():
        gaps.append("Use the six named footing fields with their stated units.")
        dimensions = {}
    missing = [label for field, label in FOOTING_INPUTS.items() if dimensions.get(field) is None]
    gaps.extend(f"Supply {label.lower()}." for label in missing)
    abutment = request.get("abutment_type")
    supported = abutment in ("cantilever", "gravity")
    if not supported:
        gaps.append("Select a cantilever or gravity trial, or provide a verified model for another type.")
    bearing = None
    contact = {"status": "withheld", "reason": "Validated service-load and footing inputs are due."}
    settlement = {"status": "withheld", "reason":
                  "Site-specific ground profile, stiffness and settlement criteria are due."}
    if supported and not missing:
        values = [dimensions[field] for field in FOOTING_INPUTS]
        try:
            if any(type(value) not in (int, float) or not isfinite(value) for value in values):
                raise ValueError("Footing inputs must be finite numbers.")
            bearing = footing(*values)
            contact = footing_contact_evidence(*values[:-1], bearing["full_contact"])
            if not all(isfinite(bearing[key]) for key in ("q_min", "q_max")):
                raise ValueError("The submitted footing inputs exceed the numerical range.")
            if not bearing["full_contact"]:
                gaps.append(bearing["withholding_reason"] + " Supply a verified contact and stability assessment.")
                bearing["q_min"] = bearing["q_max"] = None
            elif not bearing["within_sbc"]:
                gaps.append("Calculated bearing demand exceeds the supplied allowable pressure.")
        except (ValueError, ArithmeticError) as error:
            bearing = None
            gaps.append(str(error))

    estimate = None
    measured_footing = None
    footing_quantity_withheld = False
    try:
        if estimate_requested and request.get("takeoff") is None:
            gaps.append("Supply measured estimate items and the applicable rates.")
        elif estimate_requested:
            takeoff = request["takeoff"]
            if request.get("footing_measurement") is not None:
                try:
                    takeoff = expand_footing_volume(takeoff, dimensions, request["footing_measurement"])
                    measured_footing = takeoff["volumes"][-1]
                except ValueError as error:
                    footing_quantity_withheld = True
                    gaps.append(f"Footing quantity withheld: {error}")
            estimate = calculate(takeoff)
            if estimate[0]["Project"] != project:
                raise ValueError("Use the same project name for the query and the estimate.")
            if footing_quantity_withheld:
                estimate[0]["Total"] = None
                estimate[0]["Footing quantity"] = "Withheld"
            if estimate[0]["Unpriced lines"]:
                gaps.append("Supply rates for the unpriced estimate lines.")
            if rate_diagnostics:
                estimate[0]["Unavailable scheduled rates"] = list(rate_diagnostics)
                gaps.extend(item["reason"] for item in rate_diagnostics)
            export_takeoff(output, estimate)
    except (ValueError, ArithmeticError, TypeError, KeyError) as error:
        estimate = None
        gaps.append(f"Estimate input: {error}")
    drawings = []
    footprint = [dimensions.get(key) for key in ("width_m", "length_m")]
    if all(type(value) in (int, float) and isfinite(value) and value > 0 for value in footprint):
        drawings = trial_outline(output, "abutment-footing-plan", project, *footprint, "Trial footing plan")
        if measured_footing and estimate:
            drawings.extend(trial_outline(output, "abutment-footing-section", project,
                                          measured_footing["length_m"], measured_footing["depth_m"],
                                          "Gross footing section along length"))
    reference = request.get("reference_case")
    answer = {
        "run_id": run.name, "project": project, "abutment_type": abutment,
        "status": ("inputs_or_checks_due" if gaps else "trial_and_estimate_ready_for_review"
                   if estimate_requested else "trial_ready_for_review"),
        "bearing": bearing, "estimate": estimate[0] if estimate else None, "open_items": gaps,
        "drawings": drawings,
        "footing_measurement_used": measured_footing if estimate else None,
        "foundation_review": {"contact": contact, "settlement": settlement},
        "archive_design_evidence": design_evidence(scope="abutment", estimate=estimate_requested),
        "reference": REFERENCES.get(reference) if isinstance(reference, str) else None,
        "release_status": "engineering_review_required",
    }
    write_json(output / "answer.json", answer)
    report(output / "design-report.pdf", request, answer, estimate[1] if estimate else [], bridge_sections)
    return answer


def report(path, request, answer, boq, bridge_sections=None):
    styles = getSampleStyleSheet()
    styles["Heading3"].keepWithNext = True
    doc = review_document(path, "RAJ-DESIGN | Abutment trial")
    def paragraph(value, style="BodyText"):
        return Paragraph(escape(str(value)), styles[style])

    def table(headers, rows, widths):
        cells = [[paragraph(value) for value in row] for row in [headers, *rows]]
        scale = CONTENT_WIDTH / sum(widths)
        return LongTable(cells, colWidths=[width * scale for width in widths], repeatRows=1, style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#CFE2EA")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F1F6F8"), colors.white]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))

    story = [paragraph("RAJ-DESIGN", "Title"), paragraph(answer["project"], "Heading1"),
             paragraph("Abutment trial and estimate | Engineering review required"),
             Spacer(1, 18), paragraph("Index", "Heading2"),
             paragraph("1. Technical report and design basis")]
    if bridge_sections is not None:
        story.append(paragraph("Original 18-section index and preliminary bridge evidence"))
    story.extend([paragraph("2. Estimate and bill of quantities"),
             paragraph("Annexure. Archive findings and project checks"),
             PageBreak(), paragraph("1. Technical report and design basis", "Heading1"),
             paragraph(request["query"]), paragraph(f"Abutment type: {answer['abutment_type'] or 'Awaiting selection'}")])
    if answer["reference"]:
        story.append(paragraph(answer["reference"]))
    if answer["bearing"]:
        story.append(paragraph("Biaxial linear full-contact footing model at the supplied service loads.", "Heading2"))
        dimensions = request["footing"]
        story.append(table(["Submitted input", "Value"],
                           [(label, f"{dimensions[key]:.8g}") for key, label in FOOTING_INPUTS.items()], [350, 170]))
        bearing = answer["bearing"]
        story.append(paragraph(
            f"Calculated edge pressures: {bearing['q_min']:.3f} to {bearing['q_max']:.3f} kPa."
            if bearing["full_contact"] else "Bearing verdict withheld because the footing loses contact."
        ))
    foundation = answer["foundation_review"]
    contact = foundation["contact"]
    if "resultant" in contact:
        offset = contact["resultant"]
        story.append(paragraph(f"Resultant offsets along width and length: "
                               f"{offset['eccentricity_along_width_m']:.3f} m, "
                               f"{offset['eccentricity_along_length_m']:.3f} m. "
                               f"Full-contact kern ratio: {offset['kern_ratio']:.3f} (limit 1.000)."))
    if contact["status"] == "uniaxial_diagnostic":
        story.append(paragraph(contact["basis"]))
        if contact["q_max_kpa"] is None:
            story.append(paragraph("One-axis resultant at or beyond the footing edge."))
        else:
            story.append(paragraph(f"One-axis diagnostic: {contact['contact_length_m']:.3f} m contact length, "
                                   f"{contact['q_max_kpa']:.3f} kPa compression-only peak. Engineering review required."))
    elif contact["status"] == "withheld":
        story.append(paragraph(contact["reason"]))
    story.append(paragraph("Settlement withheld. " + foundation["settlement"]["reason"]))
    story.append(paragraph("Outstanding design checks", "Heading2"))
    story.extend(paragraph(item) for item in answer["open_items"])
    story.append(paragraph("Governing load combinations, sliding, overturning, settlement, scour, reinforcement and detailing require verified project checks."))
    if answer["drawings"]:
        story.append(paragraph("Separate footing schematics: " + ", ".join(answer["drawings"])))
    if bridge_sections is not None:
        from template_report import SECTIONS

        story.extend([PageBreak(), paragraph("Original 18-section index and preliminary bridge evidence", "Heading1")])
        for index, (title, _) in enumerate(SECTIONS, 1):
            story.append(paragraph(f"{index:02d}. {title}", "Heading3"))
            story.extend(paragraph(line) for line in bridge_sections.get(
                str(index), ["Open. Verified project calculations or details are required."]))
    story.extend([PageBreak(), paragraph("2. Estimate and bill of quantities", "Heading1")])
    if bridge_sections is not None:
        story.extend(paragraph(line) for line in bridge_sections.get("estimate_scope", ()))
    estimate = answer["estimate"]
    if estimate:
        pending_total = ("Awaiting footing quantity" if estimate.get("Footing quantity") == "Withheld"
                         else "Awaiting complete rates")
        story.append(paragraph(f"{estimate['Currency']} | {estimate['Rate basis']} | Total: {estimate['Total'] or pending_total}"))
        story.append(table(["Item", "Description", "Reference", "Unit", "Quantity", "Rate", "Amount"],
                           [row[1:] for row in boq], [61, 148, 168, 46, 86, 92, 126]))
    elif request.get("estimate_requested", True):
        story.append(paragraph("Estimate withheld pending measurements and rate inputs."))
    else:
        story.append(paragraph("Estimate declined in the submitted request."))
    story.extend([PageBreak(), paragraph("Archive findings and project checks", "Heading1")])
    for item in answer["archive_design_evidence"]:
        story.extend([
            paragraph(item["topic"], "Heading3"),
            paragraph(f"Source: {item['reference']}"),
            paragraph(item["finding"]),
            paragraph("Project check: " + item["current_project_action"]),
        ])
    doc.build(story)
