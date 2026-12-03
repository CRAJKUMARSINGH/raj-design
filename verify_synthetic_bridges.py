"""Run independent, synthetic preliminary bridge trials on the Windows review build."""

import argparse
import csv
import json
import math
import platform
import random
import subprocess
import sys
import traceback
from collections import Counter
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO
from pathlib import Path
from shutil import copyfile
from statistics import mean
from time import perf_counter
from xml.etree import ElementTree

import ezdxf
from openpyxl import load_workbook
from pypdf import PdfReader
from reportlab.lib.pagesizes import A4, landscape

from design import abutment, pier_stability_check
from design_query import IST, run_design_query, write_json
from drawings import export, trial_outline
from hydraulics import manning_flow, som_bed_slope, som_river_section
from intake import (PROJECT_FIELDS, apply_intake_rates, read_intake, review_questions,
                    template_bytes)
from project import BridgeProject, geometry_from_intake
from sheet_composition import compose_from_project
from takeoff import expand_deck_volume
from verification import verify_trial_design


LEVELS = ("beginner", "intermediate", "advanced")
COMMAND = subprocess.list2cmdline([sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]])


def stamp(slug):
    return datetime.now(IST).strftime("%Y-%m-%d_%H%M%S_IST_") + slug


def fixture(level, index):
    rng = random.Random(20261203 + level * 1000 + index)
    choice = index % 10
    n = rng.randint(1 + level, 4 + level * 4)
    span, width = round(rng.uniform(7 + level, 13 + level * 4), 2), round(rng.uniform(5.5, 10 + level), 2)
    bed = rng.randint(65, 145)
    depth = rng.randint(2 + level, 5 + level)
    hfl = bed + depth
    high = level == 0 or index % 3 != 0
    skew = rng.randint(5, 30 if level == 1 else 50) * rng.choice((-1, 1)) if level and index % 3 else 0
    rock = index % 3 == 1
    sbc = None if level and choice == 1 else rng.randint(100, 220) if not rock else rng.randint(225, 420)
    name = f"Synthetic {LEVELS[level]} eng-{index:03d}"
    abutment_type = "cantilever" if level and index % 2 else "wall"
    foundation_missing = level == 2 and choice == 2
    project = BridgeProject(
        site_name=name, hfl_m=hfl, bed_level_m=bed, bridge_type="high_level" if high else "submersible",
        discharge_m3s=None if level and choice == 3 else rng.randint(10, 17) * n * depth,
        roughness_n=round(rng.uniform(.026, .047), 3), silt_factor=round(rng.uniform(.8, 1.4), 2),
        alignment="skew" if skew else "square", skew_deg=skew, n_spans=n, span_cc_m=span,
        deck_width_m=width, pier_width_m=round(rng.uniform(.9, 1.6), 2),
        deck_level_m=hfl + (3 if high else -1) + rng.randint(0, 4) / 10,
        deck_thickness_m=round(rng.uniform(.55, .95), 2), sbc_kpa=sbc,
        foundation_type="rock" if rock else "soil",
        founding_level_m=None if foundation_missing else bed - rng.randint(2, 5),
        rock_embedment_m=round(rng.uniform(.25, 1.25), 2) if rock and not foundation_missing else None,
    )
    bw, bl = rng.randint(6, 11) / 2, rng.randint(7, 13) / 2
    pressure = sbc or 160
    load = bw * bl * pressure * (.45 if choice != 5 or not level else 1.1)
    ex = bw * (.26 if level == 2 and choice == 4 else .035)
    footing = dict(compression_kn=load, width_m=bw, length_m=bl,
                   moment_x_knm=load * bl * .025, moment_y_knm=load * ex, sbc_kpa=sbc)
    estimate = choice != 0
    measured = estimate and not (level == 2 and choice == 6)
    dated_rates = not (level and choice == 7)
    estimate_date = ("2026-01-31", "2026-02-01", "2025-12-31")[index % 3] if level else "2026-01-31"
    rates = []
    if estimate and dated_rates:
        for code, description, unit, rate in (("C", "Trial concrete", "m3", rng.randint(3600, 5400)),
                                              ("S", "Trial bar steel", "kg", rng.randint(48, 72))):
            rates.extend([(code, description, unit, rate, "2026-01-01", "Synthetic schedule A"),
                          (code, description, unit, rate + 10, "2026-02-01", "Synthetic schedule B")])
    steel_count, cut = rng.randint(12, 45), rng.randint(31, 55) * 100
    return {
        "engineer_id": f"{LEVELS[level]}-eng-{index:03d}", "level": LEVELS[level], "project": vars(project),
        "abutment_type": abutment_type, "footing": footing,
        "pier_trial": {"vertical_kn": load * .8, "long_moment_knm": load * .08,
                       "trans_moment_knm": load * (-.06 if level == 2 and choice == 8 else .06),
                       "csa_m2": bw * bl, "ixx_m3": bw * bl**2 / 6, "iyy_m3": bl * bw**2 / 6,
                       "sbc_kpa": sbc} if n > 1 else None,
        "abutment_strip": {"P": load / bl, "B": bw, "Mv": load * .55 * bw / bl,
                           "Mh": load * .08 * bw / bl, "H": load * .08 / bl,
                           "mu": .45, "sbc": sbc} if abutment_type == "wall" else None,
        "cross": [] if level and choice == 2 else [(0, hfl), (span, bed), (n * span + span, bed),
                                                  (n * span + 2 * span, hfl)],
        "longitudinal": [] if level == 2 and choice == 3 else [(0, bed), (240, bed - rng.choice((.5, .75, 1)))],
        "estimate_requested": estimate, "estimate_date": estimate_date, "rates": rates,
        "derive_nominal_deck_if_unmeasured": estimate and not measured,
        "takeoff": {"project": name, "currency": "INR",
                    "volumes": [{"item": "C-01", "description": "Synthetic footing concrete", "count": 2,
                                 "length_m": bl, "width_m": bw, "depth_m": .6,
                                 "reference": "Synthetic measurement C-01", "rate_item": "C"}],
                    "bars": [{"member": "Synthetic footing", "mark": "S-01", "count": steel_count,
                              "diameter_mm": 16, "cut_length_mm": cut, "unit_mass_kg_m": 1.58,
                              "reference": "Synthetic bar trial S-01", "rate_item": "S"}]} if measured else None,
        "basis": "Synthetic service loads, dimensions, measurements and rates. Engineering review required.",
    }


def submit_workbook(case, path, template):
    p = case["project"]
    book = load_workbook(BytesIO(template))
    cells = {"name": p["site_name"], "bridge_type": "High-level" if p["bridge_type"] == "high_level" else "Submersible",
             "datum": "Synthetic datum", "abutment_type": case["abutment_type"],
             "hfl_m": p["hfl_m"], "deck_width_m": p["deck_width_m"], "deck_m": p["deck_level_m"],
             "estimate_date": case["estimate_date"], "currency": "INR",
             "alignment": "Skew" if p["skew_deg"] else "Normal", "skew_deg": p["skew_deg"],
             "spans": f"{p['n_spans']} x {p['span_cc_m']} m c/c",
             "foundation_basis": case["basis"], "loading_basis": case["basis"]}
    for row, (_, key) in enumerate(PROJECT_FIELDS, 2):
        book["Project"].cell(row, 2).value = cells.get(key)
    for sheet, key in (("Cross-sections", "cross"), ("L-section", "longitudinal")):
        for distance, level in case[key]:
            book[sheet].append(("S1", distance, level, "Synthetic survey"))
    for rate in case["rates"]:
        book["Unit Rates"].append(rate)
    book.save(path)
    book.close()


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


def close(actual, expected, label, *, tolerance=1e-8):
    expect(math.isclose(actual, expected, abs_tol=tolerance, rel_tol=1e-10),
           f"{label}: observed {actual}, expected {expected}")


def run_case(case, folder, work, template, environment):
    start = perf_counter()
    incoming, output = folder / "input", folder / "output"
    incoming.mkdir(parents=True)
    output.mkdir()
    write_json(incoming / "submitted.json", case)
    p = BridgeProject(**case["project"])
    observed, withheld, failures = {}, {}, {}

    def exercise(stage, procedure):
        try:
            return procedure()
        except Exception:
            failures[stage] = traceback.format_exc()
            return None

    def intake_stage():
        submit_workbook(case, incoming / "intake.xlsx", template)
        parsed = read_intake((incoming / "intake.xlsx").read_bytes())
        expect(parsed["project"]["name"] == p.site_name, "Wrong intake project")
        observed["intake"] = parsed
        observed["intake_questions"] = review_questions(parsed)
        return parsed

    intake = exercise("Intake workbook", intake_stage)

    def geometry_stage():
        expect(intake is not None, "Intake dependency failed")
        trial = geometry_from_intake(intake, dict(n=p.n_spans, span=p.span_cc_m, pier=p.pier_width_m,
                                                  thickness=p.deck_thickness_m, deck=p.deck_level_m))
        result = export(vars(trial), output, basis=folder.name)
        observed["geometry"] = result
        close(result["length"], p.n_spans * p.span_cc_m, "Bridge length")
        close(result["deck_concrete_m3"], p.n_spans * p.span_cc_m * p.deck_width_m * p.deck_thickness_m,
              "Gross deck volume")
        close(result["normal_clear_span"], p.span_cc_m * math.cos(math.radians(p.skew_deg)) - p.pier_width_m,
              "Normal clear span")
        for view in ("plan", "elevation"):
            doc = ezdxf.readfile(output / f"{view}.dxf")
            expect(doc.units == ezdxf.units.M and not doc.audit().errors, f"{view} DXF units or audit")
            entities = doc.modelspace().query("LINE")
            expect(len(entities) == p.n_spans + (4 if view == "elevation" else 3), f"{view} line count")
            close(entities[0].dxf.end.x, result["length"], f"{view} DXF length")
            if view == "plan":
                close(entities[2].dxf.end.x, p.deck_width_m * math.tan(math.radians(p.skew_deg)), "DXF skew offset")
            else:
                close(entities[-1].dxf.start.y, p.hfl_m, "DXF HFL")
            svg = ElementTree.parse(output / f"{view}.svg")
            expect(len(svg.findall("{http://www.w3.org/2000/svg}line")) == len(entities), f"{view} SVG count")

    exercise("Geometry and drawings", geometry_stage)

    def hydraulics_stage():
        expect(intake is not None, "Intake dependency failed")
        cross = intake["cross_sections"].get("S1", [])
        long = intake["longitudinal_profiles"].get("S1", [])
        if not cross or not long:
            withheld["Manning discharge"] = "Incomplete cross-section or longitudinal survey."
            return
        stations = [(row["distance_m"], row["level_m"]) for row in cross]
        profile = [(row["distance_m"], row["level_m"]) for row in long]
        section = som_river_section(stations, p.hfl_m)
        slope = som_bed_slope(*profile)
        flow = manning_flow(section, p.roughness_n, slope)
        observed["hydraulics"] = {"area_m2": section.area_m2, "perimeter_m": section.perimeter_m,
                                  "slope_reciprocal": slope, **flow}
        depth = p.hfl_m - p.bed_level_m
        area = depth * (p.n_spans + 1) * p.span_cc_m
        perimeter = 2 * math.hypot(depth, p.span_cc_m) + p.n_spans * p.span_cc_m
        expected_slope = math.ceil(240 / (profile[0][1] - profile[1][1]))
        close(section.area_m2, area, "Trapezoidal channel area")
        close(slope, expected_slope, "Rounded reciprocal slope")
        close(flow["discharge_m3_s"], area * (area / perimeter)**(2/3) / p.roughness_n /
              math.sqrt(expected_slope), "Manning discharge")

    exercise("Survey hydraulics", hydraulics_stage)

    def verification_stage():
        expect(not p.validate(), p.validate())
        verification = verify_trial_design(p)
        observed["verification"] = verification
        for check in verification["checks"]:
            if check["status"] == "withheld":
                withheld[check["name"]] = check["notes"]
        checks = {check["name"]: check for check in verification["checks"]}
        expect("Mean scour depth (Lacey)" in checks if p.discharge_m3s is not None else
               checks["Hydraulic checks"]["status"] == "withheld", "Incorrect discharge gate")
        if p.discharge_m3s is not None:
            opening = p.n_spans * p.span_cc_m - (p.n_spans - 1) * p.pier_width_m
            close(checks["Mean scour depth (Lacey)"]["value"],
                  1.34 * ((p.discharge_m3s / opening)**2 / p.silt_factor)**(1/3), "Screening scour", tolerance=.0005)
        expect(not verification["all_pass"], "Unexpected full verification")
        observed["composition"] = compose_from_project(p, case["abutment_type"], case["estimate_requested"])

    exercise("Trial verification and composition", verification_stage)

    def pier_stage():
        trial = case["pier_trial"]
        if trial is None or p.sbc_kpa is None:
            withheld["Pier pressure screen"] = "No interior pier or no SBC."
            return
        result = pier_stability_check(**trial)
        observed["pier_pressure"] = result
        expected = trial["vertical_kn"] / trial["csa_m2"] + abs(trial["long_moment_knm"]) / trial["ixx_m3"] + (
            abs(trial["trans_moment_knm"]) / trial["iyy_m3"])
        close(result["q_max_biaxial_kpa"], expected, "Maximum across four pier stress corners")

    exercise("Pier pressure screen", pier_stage)

    def strip_stage():
        trial = case["abutment_strip"]
        if trial is None or p.sbc_kpa is None:
            withheld["Legacy abutment strip"] = "Requires wall-type trial and SBC."
            return
        result = abutment(**trial)
        observed["abutment_strip"] = result
        close(result["overturning"], trial["Mv"] / trial["Mh"], "Overturning ratio")
        close(result["sliding"], trial["mu"] * trial["P"] / trial["H"], "Sliding ratio")

    exercise("Abutment strip", strip_stage)

    def report_stage():
        sections = {"1": [case["basis"], f"Project revision: {folder.name}."],
                    "9": ["Synthetic survey datum. Stations below are distance in metres and level in metres RL.",
                          "Cross-section: " + ("; ".join(f"{x:g} m / {z:g} m RL" for x, z in case["cross"]) or "Withheld, no section supplied."),
                          "Longitudinal profile: " + ("; ".join(f"{x:g} m / {z:g} m RL" for x, z in case["longitudinal"]) or "Withheld, no longitudinal profile supplied.")],
                    "10": [f"Submitted foundation type: {p.foundation_type}; allowable pressure: {p.sbc_kpa} kPa.",
                           "A verified geotechnical investigation and resistance model are due."]}
        if "hydraulics" in observed:
            hydraulics = observed["hydraulics"]
            sections["2"] = [f"Legacy Manning screening flow: {hydraulics['discharge_m3_s']:.3f} m3/s.",
                             f"Area {hydraulics['area_m2']:.3f} m2, wetted perimeter {hydraulics['perimeter_m']:.3f} m, "
                             f"Manning n {p.roughness_n:g}, slope 1 in {hydraulics['slope_reciprocal']:g}.",
                             f"Submitted design discharge: {p.discharge_m3s} m3/s. Reconciliation is due."]
        else:
            sections["2"] = [withheld.get("Manning discharge", "Survey hydraulics unavailable.")]
        if "geometry" in observed:
            sections["11"] = [f"{p.n_spans} spans at {p.span_cc_m:g} m c/c; deck width {p.deck_width_m:g} m.",
                              f"Skew {p.skew_deg:g} degrees. Linked schematics: plan.dxf and elevation.dxf."]
            if p.n_spans > 1 and p.deck_level_m - p.deck_thickness_m > p.bed_level_m:
                files = trial_outline(output, "pier-exposed-outline", folder.name, p.pier_width_m,
                                      p.deck_level_m - p.deck_thickness_m - p.bed_level_m,
                                      "Pier elevation from bed to soffit")
                sections["12"] = ["Exposed pier outline only, from surveyed bed datum to trial soffit.",
                                  "Files: " + ", ".join(files)]
        if "pier_pressure" in observed:
            pier = observed["pier_pressure"]
            sections["3"] = [pier["screen"].replace("\u2264", "at or below").replace("kN/m\u00b2", "kPa"), f"Supplied service case. Peak linear stress diagnostic "
                             f"{pier['q_max_biaxial_kpa']:.3f} kPa. Governing combinations are due."]
        if "abutment_strip" in observed:
            strip = observed["abutment_strip"]
            sections["7"] = [f"Legacy wall strip at supplied actions: sliding ratio {strip['sliding']:.3f}; "
                             f"overturning ratio {strip['overturning']:.3f}. Acceptance criteria are due."]
        sections["8"] = ["See the service-load footing check and withholding status in the technical report."]
        sections["17"] = ["See the footing plan where submitted inputs passed validation. Full abutment section is due."]
        observed["bridge_sections"] = sections

        takeoff = case["takeoff"]
        derived = case.get("derive_nominal_deck_if_unmeasured", False)
        if derived:
            observed["quantity_readiness"] = {
                "footing": {"status": "withheld", "missing": ["measured thickness", "footing count", "quantity reference"]},
                "bars": {"status": "withheld", "missing": ["bar marks", "counts", "cut lengths", "unit masses", "drawing reference"]},
            }
            expect("geometry" in observed, "Cannot measure a deck from unavailable geometry")
            takeoff = expand_deck_volume({
                "project": p.site_name, "currency": "INR",
                "deck": {"item": "DECK", "rate_item": "C", "geometry": vars(geometry_from_intake(
                    intake, dict(n=p.n_spans, span=p.span_cc_m, pier=p.pier_width_m,
                                 thickness=p.deck_thickness_m, deck=p.deck_level_m))),
                         "reference": f"Active geometry revision {folder.name}"},
            })
            withheld["Remaining measurements"] = "Gross deck concrete only. Footing concrete and bar cuts are due."
            sections["estimate_scope"] = [withheld["Remaining measurements"]]
        bsr_mode = case.get("bsr_pricing", False)
        if bsr_mode and takeoff:
            code = "raj-bsr:13.1-ii" if derived else "raj-bsr:11.4-v"
            takeoff = {**takeoff, "volumes": [{**line, "rate_item": code} for line in takeoff["volumes"]],
                       "bars": [{**line, "rate_item": "raj-bsr:11.7"} for line in takeoff.get("bars", [])]}
            sections["estimate_scope"] = [*sections.get("estimate_scope", ()),
                "Synthetic pricing scope: Rajasthan PWD road/bridge works, excluding NH and PMGSY. "
                "Measured items model M25 open-foundation concrete and installed HYSD, or M25 superstructure concrete."]
        expected_rates = {}
        rate_diagnostics, resolved_rates = [], []
        if takeoff:
            expect(intake is not None, "Intake dependency failed")
            for code, _, _, rate, effective, _ in sorted(case["rates"], key=lambda row: row[4]):
                if effective <= case["estimate_date"]:
                    expected_rates[code] = rate
            if bsr_mode:
                expected_rates = ({"C": 4794} if derived else {"C": 3940, "S": 92}) if (
                    "2025-04-01" <= case["estimate_date"] <= "2026-03-31") else {}
            takeoff = apply_intake_rates(takeoff, intake, diagnostics=rate_diagnostics, resolved_rates=resolved_rates)
            if bsr_mode:
                actual_sources = {(rate["source_item"], rate["pdf_page"]) for rate in resolved_rates}
                expected_sources = ({("13.1 II", 66)} if derived else {("11.4 V", 61), ("11.7", 61)}) if expected_rates else set()
                expect(actual_sources == expected_sources and all(rate.get("source_pdf") for rate in resolved_rates),
                       "Incorrect BSR rate source")
            expect(takeoff["volumes"][0].get("rate_per_m3") == expected_rates.get("C"), "Incorrect concrete rate")
            if not derived:
                expect(takeoff["bars"][0].get("rate_per_kg") == expected_rates.get("S"), "Incorrect steel rate")
            if rate_diagnostics:
                withheld["Estimate pricing"] = " ".join(item["reason"] for item in rate_diagnostics)
        else:
            withheld["Estimate"] = ("No submitted measurements." if case["estimate_requested"] else
                                    "Estimate explicitly declined.")
        observed["resolved_rates"] = resolved_rates
        write_json(incoming / "rate-diagnostics.json", rate_diagnostics)
        write_json(output / "rate-provenance.json", resolved_rates)
        write_json(incoming / "report-sections.json", sections)
        request = {"project": p.site_name, "query": case["basis"],
                   "abutment_type": "gravity" if case["abutment_type"] == "wall" else "cantilever",
                   "footing": case["footing"], "takeoff": takeoff,
                   "estimate_requested": case["estimate_requested"]}
        write_json(incoming / "report-request.json", request)
        answer = run_design_query(work, request, bridge_sections=sections, rate_diagnostics=rate_diagnostics)
        for artifact in (work / answer["run_id"] / "output").iterdir():
            copyfile(artifact, output / artifact.name)
        observed["report_answer"] = answer
        f = case["footing"]
        if f["sbc_kpa"] is None:
            expect(answer["bearing"] is None, "Missing SBC produced bearing verdict")
            withheld["Abutment footing pressure"] = "Missing SBC."
        else:
            pressure = f["compression_kn"] / (f["width_m"] * f["length_m"])
            eccentric = 6 * (abs(f["moment_y_knm"]) / f["width_m"] +
                             abs(f["moment_x_knm"]) / f["length_m"]) / (f["width_m"] * f["length_m"])
            bearing = answer["bearing"]
            expect(bearing["full_contact"] == (pressure >= eccentric), "Incorrect contact gate")
            if pressure < eccentric:
                expect(answer["foundation_review"]["contact"]["status"] == "withheld", "Biaxial uplift contact leaked")
                expect(bearing["q_max"] is None and bearing["within_sbc"] is None, "Uplift verdict leaked")
                withheld["Abutment footing pressure"] = bearing["withholding_reason"]
            else:
                close(bearing["q_max"], pressure + eccentric, "Abutment peak pressure")
                expect(bearing["within_sbc"] == (pressure + eccentric <= f["sbc_kpa"]), "Incorrect SBC verdict")
        expect(answer["foundation_review"]["settlement"]["status"] == "withheld", "Unexpected settlement result")
        estimate = answer["estimate"]
        if takeoff:
            if derived:
                metres = p.n_spans * Decimal(str(p.span_cc_m)) * Decimal(str(p.deck_width_m)) * Decimal(str(p.deck_thickness_m))
                kg = Decimal(0)
            else:
                volume, bar = takeoff["volumes"][0], takeoff["bars"][0]
                metres = Decimal(str(volume["length_m"])) * Decimal(str(volume["width_m"])) * Decimal(".6") * 2
                kg = Decimal("1.58") * bar["count"] * bar["cut_length_mm"] / 1000
            expect(Decimal(estimate["Volume (m³)"]) == metres and Decimal(estimate["Bar mass (kg)"]) == kg,
                   "Measured quantities differ from independent calculation")
            quantities = {"C": metres} if derived else {"C": metres, "S": kg}
            costs = [(quantity * expected_rates[code]).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
                     for code, quantity in quantities.items() if code in expected_rates]
            expected_subtotal = str(sum(costs)) if costs else None
            expect(estimate["Priced subtotal"] == expected_subtotal, "Incorrect priced subtotal")
            expect(estimate["Total"] == (expected_subtotal if len(costs) == len(quantities) else None),
                   "Incorrect complete-estimate total or pricing gate")
            expect(all((output / name).is_file() for name in ("boq.csv", "bar-schedule.csv")), "Missing BOQ/BBS")
        else:
            expect(estimate is None, "Unexpected estimate")
        pages = PdfReader(output / "design-report.pdf").pages
        expect(len(pages) >= 3 and all(abs(float(page.mediabox.width) - landscape(A4)[0]) < .01 and
               abs(float(page.mediabox.height) - landscape(A4)[1]) < .01 for page in pages), "Invalid A4 report")
        content = "\n".join(page.extract_text() for page in pages)
        expect(p.site_name in content and "ENGINEERING REVIEW REQUIRED" in content, "Missing PDF identity or warning")
        expect("Original 18-section index" in content and "18. Details of Approach Slab" in content,
               "Missing indexed bridge evidence")
        if answer["bearing"] and not answer["bearing"]["full_contact"]:
            expect("Bearing verdict withheld" in content, "Missing uplift reason in PDF")
        expect(len(answer["drawings"]) == 2, "Submitted footing dimensions should produce two outline formats")
        for name in answer["drawings"]:
            expect((output / name).is_file(), f"Missing footing schematic {name}")
        if not case["estimate_requested"]:
            expect("Estimate declined" in content and
                   all("estimate items" not in gap for gap in answer["open_items"]),
                   "Declined estimate was presented as a missing requirement")

    exercise("Footing query, estimate and PDF", report_stage)
    audit = {"release_status": "engineering_review_required", "environment": environment,
             "status": "Fail" if failures else "Partial", "execution": "Fail" if failures else "Pass",
             "seconds": perf_counter() - start, "withheld": withheld, "failures": failures, "observed": observed}
    write_json(output / "audit.json", audit)
    return audit


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--replay", type=Path, help="Replay the exact submitted.json from one case")
    selection.add_argument("--quick", action="store_true", help="Run a representative 30-case regression")
    parser.add_argument("--bsr", action="store_true", help="Use the verified Rajasthan PWD 2025-26 pricing scope")
    args = parser.parse_args()
    root = Path("outputs") / stamp("synthetic-bridge-suite")
    (root / "input").mkdir(parents=True)
    output = root / "output"
    output.mkdir()
    environment = {"revision": git("rev-parse", "HEAD"), "working_tree": git("status", "--short"),
                   "platform": platform.platform(), "python": sys.version, "command": COMMAND,
                   "mocked_services": [], "entry_points": "Direct Python calls to production modules"}
    write_json(root / "input" / "environment.json", environment)
    (root / "input" / "dependencies.txt").write_text(subprocess.check_output(
        [sys.executable, "-m", "pip", "freeze"], text=True), encoding="utf-8")
    template = template_bytes()
    if args.replay:
        case = json.loads(args.replay.read_text(encoding="utf-8"))
        folder = Path("outputs") / stamp(case["engineer_id"].replace("-eng-", "_eng-") + "_replay")
        audit = run_case(case, folder, root / "query-runs", template, environment)
        (output / "replay.txt").write_text(str(folder.resolve()), encoding="utf-8")
        print(folder.resolve(), audit["execution"])
        return int(audit["execution"] == "Fail")
    rows = []
    failures = Counter()
    withholding = Counter()
    started = perf_counter()
    print(root.resolve(), flush=True)
    for tier, level in enumerate(LEVELS):
        for index in range(1, 11) if args.quick else range(1, 152):
            case = fixture(tier, index)
            if args.bsr:
                case["bsr_pricing"] = True
                case["rates"] = []
            folder = Path("outputs") / stamp(f"{level}_eng-{index:03d}")
            audit = run_case(case, folder, root / "query-runs", template, environment)
            p = case["project"]
            observed = audit["observed"]
            answer = observed.get("report_answer", {})
            estimate = answer.get("estimate")
            pricing = ("Declined" if not case["estimate_requested"] else "Missing measurements"
                       if not (case["takeoff"] or case["derive_nominal_deck_if_unmeasured"]) else "No result" if not estimate else "Missing rates"
                       if estimate["Total"] is None else "Priced")
            rows.append({"engineer_id": case["engineer_id"], "level": level, "folder": folder.name,
                         "request": f"{p['bridge_type']}, {p['n_spans']} x {p['span_cc_m']} m, "
                                    f"width {p['deck_width_m']} m, skew {p['skew_deg']} deg, HFL {p['hfl_m']} m, "
                                    f"Q {p['discharge_m3s']}, SBC {p['sbc_kpa']}, {case['abutment_type']}, "
                                    f"estimate {'requested' if case['estimate_requested'] else 'declined'} "
                                    f"as of {case['estimate_date']}",
                         "delivered": ", ".join(observed), "status": audit["status"],
                         "execution": audit["execution"], "pricing": pricing,
                         "estimate_scope": ("Nominal deck only" if case["derive_nominal_deck_if_unmeasured"] else
                                            "Submitted measurements" if case["takeoff"] else "None"),
                         "indexed_report": "bridge_sections" in observed and bool(answer),
                         "seconds": round(audit["seconds"], 4),
                         "flags": "; ".join([*audit["failures"], *audit["withheld"], *answer.get("open_items", [])])})
            failures.update(audit["failures"].keys())
            withholding.update(audit["withheld"].keys())
        print(level, dict(Counter(row["execution"] for row in rows if row["level"] == level)), flush=True)
    with (output / "per-engineer.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    summary = {"environment": environment, "cases": len(rows), "seconds": perf_counter() - started,
               "average_case_seconds": mean(row["seconds"] for row in rows),
               "by_level": {level: {key: dict(Counter(row[key] for row in rows if row["level"] == level))
                                    for key in ("execution", "status", "pricing")} for level in LEVELS},
               "pricing": dict(Counter(row["pricing"] for row in rows)),
               "failure_modes": dict(failures), "withholding": dict(withholding)}
    write_json(output / "summary.json", summary)
    print(json.dumps(summary, indent=2), flush=True)
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
