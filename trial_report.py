"""Write a preliminary bridge verification PDF from a completed trial run."""

from datetime import datetime
from html import escape
from uuid import uuid4

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import LongTable, PageBreak, Paragraph, TableStyle

from design_query import IST, write_json
from pdf_layout import CONTENT_WIDTH, RULE, review_document


def publish_trial_report(root, payload, project, result):
    run = root / f"{datetime.now(IST):%Y-%m-%d_%H%M%S}_IST_bridge-verification-{uuid4().hex[:12]}"
    submitted = run / "input"
    submitted.mkdir(parents=True)
    output = run / "output"
    output.mkdir()
    write_json(submitted / "project.json", payload)

    styles = getSampleStyleSheet()
    styles["Heading3"].spaceBefore = 5
    styles["Heading3"].spaceAfter = 2
    evidence_style = styles["BodyText"].clone("Evidence")
    evidence_style.fontSize = 9
    evidence_style.leading = 11
    evidence_style.spaceBefore = 2
    evidence_style.spaceAfter = 1
    styles.add(evidence_style)

    def paragraph(text, style="BodyText"):
        return Paragraph(escape(str(text)), styles[style])

    rows = [("Design check", "Status", "Result", "Basis and follow-up")]
    for check in result["checks"]:
        value = check["value"]
        display = "Unavailable" if value is None else f"{value} {check['units'] or ''}".strip()
        if check["limit"] is not None:
            display += f" (limit {check['limit']})"
        rows.append((check["name"], check["status"].title(), display, check["notes"]))
    checks = LongTable([[paragraph(value) for value in row] for row in rows],
                       colWidths=[CONTENT_WIDTH * span for span in (.22, .11, .14, .53)], repeatRows=1)
    checks.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), (colors.white, colors.HexColor("#F4F7F8"))),
    ]))
    configuration = "High-level" if project.bridge_type == "high_level" else "Submersible"
    story = [
        paragraph(result["project_name"], "Heading1"),
        paragraph(f"{configuration} bridge | {project.alignment.title()} alignment | "
                  f"{project.foundation_type.title()} founding basis"),
        paragraph(f"{project.n_spans} spans at {project.span_cc_m:g} m c/c. Deck width {project.deck_width_m:g} m."),
        paragraph(f"Governing outcome: {result['governing_case']}."),
        checks,
        PageBreak(),
        paragraph("Archive findings and project checks", "Heading1"),
    ]
    for item in result["archive_design_evidence"]:
        story.extend([
            paragraph(item["topic"], "Heading3"),
            paragraph(f"Source: {item['reference']}", "Evidence"),
            paragraph(item["finding"], "Evidence"),
            paragraph("Project check: " + item["current_project_action"], "Evidence"),
        ])
    review_document(output / "verification.pdf", "RAJ-DESIGN | Bridge trial verification").build(story)
    result["downloads"] = {
        name: f"/bridge-verification/{run.name}/{name}" for name in ("verification.pdf", "verification.json")
    }
    write_json(output / "verification.json", result)
    return run
