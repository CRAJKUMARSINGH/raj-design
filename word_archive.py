"""Approved historical Word evidence. Replays are isolated from live design inputs."""

import argparse
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from io import BytesIO
import json
from math import hypot, isclose
from pathlib import Path
import shutil
from xml.sax.saxutils import escape

from pypdf import PdfWriter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, Table, TableStyle
from reportlab.lib import colors

from design import pressure_extrema
from hydraulics import RiverSection, manning_flow, som_afflux
from pdf_layout import CONTENT_WIDTH, INK, RULE, review_document
from takeoff import write_csv

ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "sources" / "word-archive"
ARCHIVE_DOWNLOADS = {
    "archive-benchmarks.pdf": "Bridge archive benchmark report",
    "larathi-review.pdf": "Larathi historical report and BOQ",
    "archive-audit.json": "Source and calculation audit",
    "larathi-boq.csv": "Larathi BOQ reconciliation",
    "parwan-pressure.csv": "Parwan pressure reconciliation",
}

BEDACH_NOTES = (
    "DRAWING NOTES.docx, pp. 1-2: archived skew solid slabs span 4-10 m, with 12 m overall right width. "
    "The notes list a 400 mm minimum bearing width normal to the support and a 20 mm joint.",
    "DRAWING NOTES.docx, pp. 3-5: M30 superstructure, S-415 bars, 50 mm default clear cover, "
    "83 bar diameters for laps and maximum 50% spliced at one section are archived drawing notes.",
    "Reference schedule: SD/152-155 arrangements, SD/156-158 miscellaneous details, SD/159-160 railings "
    "and SD/161-184 slab series as listed on the source page.",
    "DRAWING NOTES BEDACH.docx, p. 1 calls the foundation and substructure concrete both 25 MPa and M30. "
    "Grade selection is withheld pending the signed drawings or specification.",
    "The drawing series and dimensions need confirmation for the specific BEDACH variant. "
    "These notes do not establish structural skew distribution or current code applicability.",
)

# Code, description, archived unit, printed quantity, 2019 unit rate, printed INR amount, Word page.
LARATHI_ITEMS = (
    ("12.1 (I)", "Ordinary soil excavation", "m3", "1309.50", 126, 164997, 4),
    ("12.1 (II)", "Ordinary rock excavation", "m3", "1309.50", 353, 462254, 4),
    ("12.1 (IV)", "Hard rock excavation", "m3", "1746.00", 467, 815382, 4),
    ("12.40", "PCC 1:3:6 in foundation", "m3", "456.30", 3599, 1642224, 4),
    ("12.11 (v)", "M25 foundation concrete", "m3", "2167.66", 5178, 11224143, 4),
    ("13.6", "Substructure HYSD", "t", "22.48", 65447, 1471249, 5),
    ("14.1 (B)", "M25 superstructure item", "m3", "1689.87", 4797, 8106306, 5),
    ("14.2", "Superstructure HYSD", "t", "64.50", 66698, 4302021, 5),
    ("4.28.1", "12 mm joint filler", "m2", "5.04", 567, 2858, 5),
)


def source_manifest():
    records = json.loads((SOURCE_DIR / "manifest.json").read_text(encoding="utf-8-sig"))
    for record in records:
        path = SOURCE_DIR / record["file"]
        if sha256(path.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError(f"Archived source hash mismatch for {path.name}")
    return records


def chap_hydraulics():
    flow = manning_flow(RiverSection(3311, 600.66), .033, 382)
    q = 16019 / (96 + 2 * 75)
    afflux = som_afflux(1028.60, 1028.60, (93.96, 6.21), 1.657, 1704.87, 229.56)
    return {
        "source": "chap-hydraulics.doc, pp. 1-5",
        "manning_inputs": {"area_m2": 3311, "perimeter_m": 600.66, "n": .033, "slope_denominator": 382},
        "afflux_inputs": {"area_m2": 1028.60, "pier_obstruction_m2": 93.96, "abutment_obstruction_m2": 6.21,
                          "velocity_m_s": 1.657, "discharge_m3_s": 1704.87, "hfl_m": 229.56},
        **flow, **afflux, "legacy_unit_discharge_m2_s": q,
        "mean_scour_m": 1.34 * (q ** 2 / 1.5) ** (1 / 3),
        "raw_afflux_m": ((1.657 ** 2 / 17.85) + .0152) * ((1028.60 / afflux["net_bridge_area_m2"]) ** 2 - 1),
        "printed_discharge_m3_s": 16018.98, "printed_afflux_m": .383,
        "printed_flood_level_increment_m": .04, "status": "printed_afflux_conflict",
    }


def parwan_pressures():
    # Circular section modulus uses the source convention pi = 3.14.
    area = 3.14 * 6.90 ** 2 / 4
    modulus = 3.14 * 6.90 ** 3 / 32
    rows = []
    for name, page, force, transverse, peak, minimum in (
        ("Pier service, buoyant", "10-11", 11781.50, 4726.21, 483.17, 147.30),
        ("Pier idle, buoyant", "11-12", 5421.50, 5175.19, 326.92, -36.80),
        ("Pier wind service, no buoyancy", "12-14", 12115.98, 6991.76, 562.40, None),
        ("Pier wind idle, buoyant", "14-15", 5421.50, 6991.76, 383.28, -93.15),
        ("Pier span dislodged, buoyant", "15-16", 4263.50, 6991.76, 352.29, -124.14),
    ):
        mean = force / area
        delta = hypot(687.09, transverse) / modulus
        rows.append((name, f"parwan-pier.doc pp. {page}", force, 687.09, transverse,
                     peak, minimum, mean + delta, mean - delta, "circular"))
    for name, page, force, peak, minimum in (
        ("Abutment service", 7, 20130.58, 310.24, 260.68),
        ("Abutment idle", 8, 18108.58, 281.57, 232.00),
        ("Abutment span dislodged", 8, 16950.58, 265.15, 215.58),
    ):
        low, high = pressure_extrema(force / (8.2 * 8.6), 2388.44 / (8.6 * 8.2 ** 2 / 6), 0)
        rows.append((name, f"parwan-abutment.doc p. {page}", force, 2388.44, 0,
                     peak, minimum, high, low, "rectangular"))
    return [
        dict(case=name, source=source, force_kn=force, longitudinal_knm=mx, transverse_knm=my,
             archived_peak_kpa=peak, archived_minimum_kpa=minimum, model_peak_kpa=high,
             model_minimum_kpa=low, shape=shape,
             status=("uplift_withheld" if low < 0 else
                     "peak_matches" if isclose(peak, high, abs_tol=.02) else "peak_basis_differs"))
        for name, source, force, mx, my, peak, minimum, high, low, shape in rows
    ]


def parwan_footing():
    # Review the archived strip demand without adopting the contested pressure.
    length = 2.20 - 1.286
    shear_kn = (562.40 + 474.68) / 2 * length
    return {
        "source": "parwan-footing.doc pp. 1-3",
        "source_pressure_kpa": 562.40, "printed_redistribution_factor": 2.10,
        "printed_redistributed_pressure_kpa": 562.40,
        "mean_pressure_times_factor_kpa": 12115.98 / (6.90 * 6.90) * 2.10,
        "strip_width_m": 1, "effective_depth_mm": 1286, "shear_kn": shear_kn,
        "shear_mpa": shear_kn / 1286, "source_shear_kn": 473.94, "source_limit_mpa": .23,
        "archived_limit_exceeded": shear_kn / 1286 > .23,
        "status": "pressure_redistribution_unverified",
    }


def parwan_abutment_cap():
    fraction = .01
    width_mm = 1200
    described_depth_mm = 225
    used_depth_mm = 750
    return {
        "source": "parwan-abutment.doc p. 9",
        "steel_fraction": fraction, "width_mm": width_mm,
        "described_depth_mm": described_depth_mm, "used_depth_mm": used_depth_mm,
        "steel_at_described_depth_mm2": fraction * width_mm * described_depth_mm,
        "steel_at_used_depth_mm2": fraction * width_mm * used_depth_mm,
        "status": "cap_thickness_basis_conflict",
    }


def larathi_estimate():
    rows = []
    for code, name, unit, quantity, rate, archived, page in LARATHI_ITEMS:
        calculated = int((Decimal(quantity) * rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        rows.append(dict(item=code, description=name, unit=unit, quantity=quantity, rate_inr=rate,
                         archived_inr=archived, calculated_inr=calculated,
                         difference_inr=calculated - archived, word_page=page))
    subtotal = sum(row["archived_inr"] for row in rows)
    stated_subtotal = 28191434
    running = stated_subtotal
    charges = []
    for name, rate in (("Contingencies", ".015"), ("Quality control", ".01"), ("Prorata", ".13")):
        amount = int((running * Decimal(rate)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        charges.append(dict(name=name, base_inr=running, rate=rate, amount_inr=amount))
        running += amount
    return {
        "project": "Larathi to Larathi B, SOM River",
        "source": "larathi-2022-estimate.docx, pp. 2-8",
        "rate_basis": "PWD BSR 2019 Roads, PWD Circle Udaipur, as stated in the 2022 estimate",
        "hfl_m": 99.50, "deck_level_m": 99.95, "span_cc_m": 8.80, "clear_span_m": 7.60,
        "boq": rows, "source_line_sum_inr": subtotal, "stated_subtotal_inr": stated_subtotal,
        "recomputed_line_sum_inr": sum(row["calculated_inr"] for row in rows),
        "charges": charges, "grand_from_stated_subtotal_inr": running, "stated_grand_total_inr": 32657507,
        "measurements": {
            "excavation_m3": 2 * 12 * 6 * 3 + 10 * 12 * 4.6 * 3 + 4 * 50 * 3.3 * 3 + 2 * 110 * .9 * 1.5,
            "slab_m3": 11 * 8.4 * 8 * .58,
            "wearing_coat_m3": 110 * 8.4 * .15,
            "joint_filler_product_m2": 13 * 8.4 * .60,
            "joint_filler_printed_m2": 5.04,
        },
        "status": "estimate_discrepancies_require_review",
    }


def ayad_review():
    return [
        ("2 | Hydraulic Design", "Flood frequency", "30 vs 50 years", "Require flood-data reference."),
        ("3 and 11 | Loading and arrangement", "Carriageway", "11 vs 12 m",
         "Compare the loading width to the arrangement."),
        ("3 | Loading", "Wearing coat", "2 kg/m2 vs 2 kN/m2", "Require compatible units before comparing values."),
        ("5, 8 and 10 | Foundation", "SBC", "250, 450 and 500 kN/m2", "Reconcile adopted SBC across checks."),
        ("5 and 8 | Foundation", "Peak bearing", "491.27 vs 450; source pressure units require confirmation",
         "Require consistent units and flag any confirmed exceedance."),
        ("16 | Deck slab anchorage", "Anchorage calculation", "Missing", "Withhold anchorage acceptance."),
        ("17 | Abutment details", "Reinforcement and grading", "Unclear", "Require referenced details."),
    ]

def check_ayad_review():
    """Replay the peer review discrepancies as explicit acceptance checks."""
    comparisons = (
        ("Flood frequency", 30, 50, "years", "years"),
        ("Carriageway", 11, 12, "m", "m"),
        ("Wearing coat", 2, 2, "kg/m2", "kN/m2"),
        ("SBC, first discrepancy", 250, 450, "kN/m2", "kN/m2"),
        ("SBC, second discrepancy", 500, 450, "kN/m2", "kN/m2"),
        ("Peak bearing", 491.27, 450, "unconfirmed", "unconfirmed"),
        ("Anchorage calculation", None, True, "", ""),
        ("Reinforcement detail", None, True, "", ""),
    )
    results = []
    for field, observed, expected, observed_unit, expected_unit in comparisons:
        if observed is None:
            status = "missing_evidence"
        elif observed_unit == "unconfirmed" or observed_unit != expected_unit:
            status = "unit_review_required"
        else:
            status = "matches" if observed == expected else "value_conflict"
        results.append(dict(field=field, observed=observed, expected=expected, observed_unit=observed_unit,
                            expected_unit=expected_unit, status=status, source="ayad-peer-review.doc p. 1"))
    return results


def review_bundle():
    return {
        "status": "engineering_review_required",
        "sources": source_manifest(),
        "chap": chap_hydraulics(),
        "parwan_pressure": parwan_pressures(),
        "parwan_footing": parwan_footing(),
        "parwan_abutment_cap": parwan_abutment_cap(),
        "ayad": ayad_review(),
        "ayad_checks": check_ayad_review(),
        "bedach": BEDACH_NOTES,
        "larathi": larathi_estimate(),
    }


def write_report(destination, result, *, larathi_only=False):
    styles = getSampleStyleSheet()
    story = []

    def section(title, *notes, new_page=False):
        if new_page and story:
            story.append(PageBreak())
        story.append(Paragraph(escape(title), styles["Heading1"]))
        story.extend(Paragraph(escape(note), styles["BodyText"]) for note in notes)

    def table(header, rows, widths):
        cells = [[Paragraph(escape(str(value)), styles["BodyText"]) for value in row]
                 for row in (header, *rows)]
        exhibit = Table(cells, colWidths=[CONTENT_WIDTH * width for width in widths], repeatRows=1)
        exhibit.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), RULE), ("TEXTCOLOR", (0, 0), (-1, 0), INK),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), (colors.white, colors.HexColor("#f4f7f8"))),
            ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, 0), .5, INK),
        ]))
        story.append(exhibit)

    if not larathi_only:
        chap = result["chap"]
        section("Section 2. CHAP hydraulic benchmark",
                chap["source"],
                f"Manning discharge {chap['discharge_m3_s']:,.3f} m3/s vs printed 16,018.98 m3/s. "
                f"The separate archived scour branch gives {chap['mean_scour_m']:.3f} m.",
                f"Gross area 1,028.60 m2, net area {chap['net_bridge_area_m2']:.2f} m2. "
                f"Raw afflux {chap['raw_afflux_m']:.5f} m, printed intermediate 0.383 m, "
                f"published flood-level addition 0.04 m. Replayed flood level {chap['flood_level_with_afflux_m']:.3f} m.",
                "The 1,704.87 m3/s afflux case uses a separate stated discharge. Preserve both branches.")
        section("Sections 3, 5, 7 and 8. Parwan structural benchmarks",
                "Circular stresses use the resultant moment divided by circular section modulus. "
                "Rectangular stresses use the separate directional increments. Negative minimum stress withholds contact acceptance.")
        table(("Case", "Word source", "Printed peak", "Model peak", "Model minimum", "Status"),
              [(row["case"], row["source"], row["archived_peak_kpa"],
                f"{row['model_peak_kpa']:.2f}", f"{row['model_minimum_kpa']:.2f}",
                row["status"].replace("_", " ")) for row in result["parwan_pressure"]],
              (.22, .21, .13, .13, .14, .17))
        footing = result["parwan_footing"]
        story.extend(Paragraph(escape(note), styles["BodyText"]) for note in (
            "All pressures in kPa. The pier stability print sums directional stress increments for a circular base. "
            "The resulting differences are preserved as a model-basis conflict.",
            f"Footing strip replay using the archived pressure diagram gives {footing['shear_kn']:.2f} kN "
            f"and {footing['shear_mpa']:.3f} MPa vs the archived 0.23 MPa limit.",
            "The footing print gives 6.90 m length and width, while the stability print uses a circular section. "
            "Confirm the section, pressure rule and limit before adopting a reinforcement result.",
            "The abutment-cap note on p. 9 says 225 mm, but multiplies by 750 mm. At the printed 1% and "
            "1,200 mm width, these give 2,700 and 9,000 mm2 respectively. Cap reinforcement acceptance is withheld.",
            "Parwan pier Case 9 is labelled idle but repeats Case 8 service live load. The applicable idle actions "
            "and remaining load cases require reconciliation.",
        ))
        section("Sections 2, 3, 5, 8, 10, 11, 16 and 17. Ayad peer review",
                "Ayad Police Chowki, peer review p. 1. Archived disagreements are review criteria for report acceptance.",
                new_page=True)
        table(("Report placement", "Check", "Source example", "Review action"),
              result["ayad"], (.23, .18, .27, .32))
        section("Section 11. BEDACH drawing applicability", *result["bedach"])

    larathi = result["larathi"]
    section("Section 1. Larathi to Larathi B, SOM River",
            "larathi-design-notes.doc, pp. 1-4. Separate historical submersible bridge project.",
            f"HFL {larathi['hfl_m']:.2f} m, deck RL {larathi['deck_level_m']:.2f} m, "
            f"span {larathi['span_cc_m']:.2f} m c/c and clear span {larathi['clear_span_m']:.2f} m.",
            "The notes report founding on gravel at 4.5 m and also refer to bedrock anchorage. "
            "Geotechnical evidence and a complete Larathi workbook replay are required for a design verdict.",
            new_page=True)
    section("BOQ appendix. Larathi historical estimate", larathi["rate_basis"],
            "Printed quantities and rates are replayed to the nearest rupee. "
            "Differences preserve the original line figures for reconciliation.")
    table(("Item", "Description", "Quantity", "Rate INR", "Printed INR", "Replay INR", "Delta INR", "Word p."),
          [(row["item"], row["description"], f"{row['quantity']} {row['unit']}", f"{row['rate_inr']:,}",
            f"{row['archived_inr']:,}", f"{row['calculated_inr']:,}", row["difference_inr"], row["word_page"])
           for row in larathi["boq"]], (.11, .21, .12, .10, .12, .12, .11, .11))
    measurements = larathi["measurements"]
    story.extend(Paragraph(escape(note), styles["BodyText"]) for note in (
        f"Printed lines sum to INR {larathi['source_line_sum_inr']:,}. Recomputed lines sum to INR "
        f"{larathi['recomputed_line_sum_inr']:,}. The stated subtotal is INR {larathi['stated_subtotal_inr']:,}.",
        f"Applying the three sequential charges to the stated subtotal gives INR "
        f"{larathi['grand_from_stated_subtotal_inr']:,} against the stated INR {larathi['stated_grand_total_inr']:,}.",
        f"Selected measurement checks from pp. 6 and 8 give {measurements['excavation_m3']:.2f} m3 "
        f"excavation, {measurements['slab_m3']:.2f} m3 slab and {measurements['wearing_coat_m3']:.2f} m3 wearing coat.",
        f"Page 8 joint-filler factors give {measurements['joint_filler_product_m2']:.2f} m2 "
        f"against {measurements['joint_filler_printed_m2']:.2f} m2 printed. Confirm the measurement basis.",
    ))
    pdf = BytesIO()
    review_document(pdf, "Larathi historical review" if larathi_only else "Bridge archive benchmarks").build(story)
    pdf.seek(0)
    writer = PdfWriter(clone_from=pdf)
    for record in result["sources"]:
        name = record["file"]
        if not larathi_only or name.startswith("larathi-"):
            writer.add_attachment(name, (SOURCE_DIR / name).read_bytes())
    writer.write(destination)


def generate_run(outputs):
    ist = timezone(timedelta(hours=5, minutes=30))
    now = datetime.now(ist)
    while True:
        run = outputs / f"{now:%Y-%m-%d_%H%M%S}_IST_word-archive-benchmarks"
        try:
            run.mkdir(parents=True)
            break
        except FileExistsError:
            now += timedelta(seconds=1)
    submitted = run / "input"
    submitted.mkdir()
    shutil.copytree(SOURCE_DIR, submitted / "word-archive")
    shutil.copy2(__file__, submitted / "benchmark-definition.py")
    out = run / "output"
    out.mkdir()
    result = review_bundle()
    (out / "archive-audit.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    rows = result["larathi"]["boq"]
    write_csv(out / "larathi-boq.csv", tuple(rows[0]), (row.values() for row in rows))
    pressures = result["parwan_pressure"]
    write_csv(out / "parwan-pressure.csv", tuple(pressures[0]), (row.values() for row in pressures))
    write_report(out / "archive-benchmarks.pdf", result)
    write_report(out / "larathi-review.pdf", result, larathi_only=True)
    return run


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outputs", type=Path, default=ROOT / "outputs")
    print(generate_run(parser.parse_args().outputs))
