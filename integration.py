"""Generate review exports from the original legacy workbooks."""

import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZipFile

from openpyxl import load_workbook

from anchorage import review_som_anchorage
from annexures import annexure_register
from archive_drawings import available_drawings
from bedach import review_estimate, review_footings, review_measurements, review_skew_load_benchmark
from calculation_coverage import sheet_calculation_coverage
from design_evidence import workbook_design_evidence
from drawings import export_legacy_geometry
from engine import calculate, external_link_notices, sheet_values
from foundation import review_som_bearing, review_som_shear_width
from hydraulics import compare_som_afflux, compare_som_hydraulics
from output_review import report_checks
from pier_water_current import recover_pier_water_current, review_pier_water_current
from print_parity import som_reference_crosswalk, worksheet_page_coverage
from project import LegacyProject
from reinforcement import compare_som_caps, workbook_shear_review
from repair import (bedach_estimate_amount_repairs, bedach_general_abstract_repairs, bedach_load_summary_repairs,
                    bedach_stress_diagram_repairs,
                    bedach_tracked_reaction_repairs,
                    bedach_title_array, compare_named_ayad_footing, deck_anchorage_repairs, plan_repairs,
                    som_external_source_repairs)
from report import build
from sheet_composition import compose_for_case
from structural import compare_structural
from template_report import SECTIONS, render
from unresolved import write_unresolved
from workbook import load_source_workbook, sheet_parts, write_workbook

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "sources"
SOM = next(SOURCES.glob("Stability Analysis SUBMERSIBLE*.xlsx"))
SIRVAL = next(SOURCES.glob("plus Stability*.xlsx"))
ESTIMATE = next(SOURCES.glob("plus Detailed*.xlsx"))
BEDACH_SOURCES = {
    "bedach-high": ROOT / "sources" / "legacy" / "plus Stability Analysis HIGH LEVEL BRIDGE - BEDACH.xlsx",
    "bedach-submersible": ROOT / "sources" / "legacy" / "plus Stability Analysis SUBMERSIBLE BRIDGE - BEDACH.xlsx",
}
SOM_TROUGH = ROOT / "sources" / "legacy" / "AQUEDUCT ACROSS SOM RIVER 181205.xlsx"
SOM_FOOTING = ROOT / "sources" / "legacy" / "design of Pier Footing SOM 060905.xlsx"
AYAD_FOOTING_COMPARISON = ROOT / "sources" / "legacy" / "Ayad footing Excel comparison.xlsx"


def has_changed_inputs(source, overrides):
    if not overrides:
        return False
    original = load_workbook(source, read_only=True)
    try:
        for address, submitted in overrides.items():
            sheet, separator, cell = address.rpartition("!")
            try:
                archived = original[sheet][cell].value if separator else None
            except (KeyError, ValueError):
                return True
            same = archived == submitted or (
                isinstance(archived, (int, float)) and isinstance(submitted, (int, float))
                and not isinstance(archived, bool) and not isinstance(submitted, bool)
                and math.isclose(archived, submitted, rel_tol=1e-9, abs_tol=1e-9))
            if not same:
                return True
        return False
    finally:
        original.close()


def run_workbook(source, output, overrides, *, som=False, stem="legacy", reconstructed=(),
                 reconstruction_evidence=(), array_values=None, restore_deck_heading=False):
    start = perf_counter()
    changes = [*plan_repairs(source, som=som, restore_deck_heading=restore_deck_heading), *reconstructed]
    with TemporaryDirectory(prefix=".calc-", dir=output) as temp:
        candidate = Path(temp) / source.name
        write_workbook(source, candidate, overrides, repairs=changes)
        notice_mark = len(external_link_notices())
        raw = calculate(candidate, {}, typed=True)
        link_notices = external_link_notices()[notice_mark:]
        fresh = sheet_values(candidate, raw)
    if array_values:
        raw.update({f"'[{source.name}]{sheet.upper()}'!{cell}": value
                    for (sheet, cell), value in array_values.items()})
    with ZipFile(source) as package:
        titles = {part: sheet for sheet, part in sheet_parts(package)}
    replayed = {(titles[part], cell): "=" + expression for part, cell, _, expression in changes}
    statuses = build(source, output / f"{stem}.pdf", overrides, baseline=raw, replayed=replayed)
    filename = "recalculated.xlsx" if stem == "legacy" else f"{stem}.xlsx"
    print_metadata = write_workbook(source, output / filename, overrides, computed=fresh, repairs=changes,
                                    array_values=array_values)
    ledger_name = "unresolved.csv" if stem == "legacy" else f"{stem}-unresolved.csv"
    priority = output / "dependency-priority.csv" if stem == "legacy" else None
    unresolved = write_unresolved(source, output / f"{stem}.csv", output / ledger_name,
                                  priority_csv=priority)
    title_binding = replayed.get(("Deck Anchorage", "A2"))
    return {
        "source": source.name,
        "sheet_calculation_coverage": sheet_calculation_coverage(output / filename, fresh, array_values or {}),
        "overrides": overrides,
        "repairs": changes,
        "reconstructed_formula_cells": [cell for _, cell, _, _ in reconstructed],
        "reconstruction_evidence": list(reconstruction_evidence),
        **({"anchorage_heading_binding": {
            "target": "Deck Anchorage!A2",
            "donor_workbook": SOM.name,
            "donor_cell": "Deck Anchorage!A2",
            "local_formula": title_binding,
        }} if restore_deck_heading and title_binding else {}),
        "invalid_print_names_removed": print_metadata,
        "comparison": statuses,
        "unresolved_categories": unresolved,
        "external_link_load_notices": {
            "count": len(link_notices),
            "references": sorted({ref for notice in link_notices
                                  for ref in re.findall(r"`([^`]+)`", notice)}),
            "classification": "expected_archived_xls_external_links",
        },
        "elapsed_seconds": round(perf_counter() - start, 3),
    }


def audit(out, project):
    project = LegacyProject.parse(project)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".run-", dir=out) as temp:
        stage = Path(temp)
        if project.case == "som":
            reconstructed, evidence = som_external_source_repairs(SOM, SOM_TROUGH, SOM_FOOTING)
            footing = next((item for item in evidence if item["source_workbook"] == SOM_FOOTING.name), None)
            ayad = None
            if footing and AYAD_FOOTING_COMPARISON.is_file():
                ayad = compare_named_ayad_footing(AYAD_FOOTING_COMPARISON, footing["source_values"])
                if ayad["status"] == "source_conflict_requires_engineering_review":
                    width = ayad["named_source_values"]["D18"]
                    for item in evidence:
                        if item["source_workbook"] == SOM_FOOTING.name:
                            item["basis"] = (
                                "SOM footing values used for archived replay (3.60 m). "
                                f"Named Ayad source D18 = {width:.2f} m conflicts with the archived SOM replay. "
                                "The 3.80 m pier-plan width is a separate review scenario."
                            )
            metadata = run_workbook(SOM, stage, project.overrides, som=True,
                                    reconstructed=reconstructed, reconstruction_evidence=evidence)
            if ayad:
                metadata["ayad_footing_comparison"] = ayad
            # Record the confirmed engineering decisions (owner confirmed 2026-11-27)
            from conflicts import all_decisions_recorded, decisions_pending_review
            metadata["engineering_decisions"] = {
                "decision_record": "DESIGN-DECISIONS.md",
                "decisions_recorded": 8,
                "all_decisions_recorded": all_decisions_recorded(),
                "review_status": "engineering_review_required",
                "confirmed_footing_width_m": 3.80,
                "confirmed_footing_width_source": "STABILITY CHECK FOR PIER!G52 and archived pier section drawing",
                "note": (
                    "Owner confirmed all 27 Option A decisions on 2026-11-27. "
                    "8 engineering conflicts have recorded selections. "
                    "Independent qualified review is required before construction use."
                ),
            }
            workbook = stage / "recalculated.xlsx"
            calculated = load_workbook(workbook, data_only=True)
            metadata["shear_review"] = workbook_shear_review(calculated)
            metadata["bearing_review"] = review_som_bearing(calculated)
            if footing:
                try:
                    metadata["shear_width_review"] = review_som_shear_width(
                        calculated, footing["source_values"], ayad["named_source_values"] if ayad else None)
                except ValueError as error:
                    metadata["shear_width_review"] = {"status": "comparison_unavailable", "reason": str(error)}
            metadata["drawing_geometry"] = export_legacy_geometry(calculated, project.case, stage)
            metadata["archive_drawings_withheld"] = has_changed_inputs(SOM, project.overrides)
            metadata["archive_drawings"] = [
                {"section": drawing.section, "filename": drawing.filename, "notes": drawing.notes,
                 "compiled_reference_page": drawing.reference_page}
                for drawing in (() if metadata["archive_drawings_withheld"] else available_drawings())
            ]
            try:
                metadata["structural_comparison"] = compare_structural(calculated)
            except (ValueError, TypeError, KeyError) as error:
                metadata["structural_comparison_unavailable"] = str(error)
            metadata["sheet_composition"] = compose_for_case("som", include_estimate=False)
            try:
                metadata["anchorage_review"] = review_som_anchorage(calculated)
            except (KeyError, TypeError, ValueError) as error:
                metadata["anchorage_review_unavailable"] = str(error)
            metadata["pier_water_current"] = review_pier_water_current(calculated)
            metadata["output_review"] = report_checks(calculated, project.case, metadata)
            metadata["report_pages"] = render(workbook, stage / "design-report.pdf",
                                               review=metadata,
                                               composition=metadata["sheet_composition"])
            metadata["worksheet_page_coverage"] = worksheet_page_coverage(
                stage / "design-report.pdf", SECTIONS
            )
            metadata["reference_crosswalk"] = som_reference_crosswalk(
                SOURCES / "Untitled.pdf", metadata["worksheet_page_coverage"]
            )
            metadata["annexures"] = annexure_register()
            for key, review in (("hydraulic_comparison", compare_som_hydraulics),
                                ("afflux_comparison", compare_som_afflux),
                                ("cap_flexure_comparison", compare_som_caps)):
                try:
                    metadata[key] = review(calculated)
                except (ValueError, TypeError) as error:
                    metadata[f"{key}_unavailable"] = str(error)
        elif project.case == "sirval":
            anchorage, evidence = deck_anchorage_repairs(SIRVAL, "sirval", SOM)
            drag, drag_evidence = recover_pier_water_current(SIRVAL, SOM, skew=False)
            metadata = run_workbook(SIRVAL, stage, {}, reconstructed=(*anchorage, *drag),
                                    reconstruction_evidence=[*evidence, *drag_evidence], restore_deck_heading=True)
            metadata["withheld_checks"] = ["Deck Anchorage!H16", "Deck Anchorage!H37"]
            metadata["estimate"] = run_workbook(ESTIMATE, stage, {}, stem="estimate")
            calculated = load_workbook(stage / "recalculated.xlsx", data_only=True)
            metadata["shear_review"] = workbook_shear_review(calculated)
            metadata["drawing_geometry"] = export_legacy_geometry(calculated, project.case, stage)
            metadata["drawing_geometry"]["design_notes_span_cc_m"] = 10.8
            metadata["sheet_composition"] = compose_for_case("sirval", include_estimate=True)
            metadata["pier_water_current"] = review_pier_water_current(calculated)
            metadata["output_review"] = report_checks(calculated, project.case, metadata)
            metadata["report_pages"] = render(stage / "recalculated.xlsx", stage / "design-report.pdf",
                                               case="sirval", estimate=stage / "estimate.xlsx", review=metadata,
                                               withheld_checks=metadata["withheld_checks"],
                                               composition=metadata["sheet_composition"])
        else:
            source = BEDACH_SOURCES[project.case]
            high_level = project.case == "bedach-high"
            anchorage, evidence = deck_anchorage_repairs(source, project.case, SOM)
            stress = bedach_stress_diagram_repairs(source, SIRVAL) if high_level else ([], [])
            tracked = bedach_tracked_reaction_repairs(source, SIRVAL) if high_level else ([], [])
            amounts = bedach_estimate_amount_repairs(source)
            charges = (bedach_general_abstract_repairs(source, BEDACH_SOURCES["bedach-high"])
                       if not high_level and amounts[0] else ([], []))
            drag, drag_evidence = recover_pier_water_current(
                source, SOM, skew=True, design_velocity_cell="B91" if high_level else "B92",
            )
            load_summary = () if high_level else bedach_load_summary_repairs(
                source, BEDACH_SOURCES["bedach-high"], SIRVAL)
            reconstructed = (*anchorage, *stress[0], *tracked[0], *load_summary, *amounts[0], *charges[0], *drag)
            title_array = bedach_title_array(source) if high_level else None
            metadata = run_workbook(source, stage, {}, reconstructed=reconstructed,
                                    reconstruction_evidence=[*evidence, *stress[1], *tracked[1], *amounts[1],
                                                             *charges[1], *drag_evidence],
                                    array_values=title_array, restore_deck_heading=True)
            metadata["withheld_checks"] = ["Deck Anchorage!H16", "Deck Anchorage!H37"]
            if title_array:
                metadata["replayed_array"] = {
                    "destination": "Tech Report!D3:K3", "source": "afflux calculation!A4:H4"
                }
            archived = load_source_workbook(source, data_only=True)
            calculated = load_workbook(stage / "recalculated.xlsx", data_only=True)
            metadata["shear_review"] = workbook_shear_review(calculated)
            metadata["abutment_review"] = review_footings(archived)
            with_forms = load_source_workbook(source)
            try:
                metadata["skew_load_benchmark"] = review_skew_load_benchmark(archived, with_forms)
            finally:
                with_forms.close()
            metadata["estimate_review"] = review_estimate(archived, stage / "estimate.csv")
            metadata["measurement_review"] = review_measurements(archived, stage / "measurements.csv")
            metadata["sheet_composition"] = compose_for_case(project.case, include_estimate=True)
            metadata["pier_water_current"] = review_pier_water_current(calculated)
            metadata["output_review"] = report_checks(calculated, project.case, metadata)
            metadata["report_pages"] = render(stage / "recalculated.xlsx", stage / "design-report.pdf",
                                               case=project.case, review=metadata,
                                               withheld_checks=metadata["withheld_checks"],
                                               composition=metadata["sheet_composition"])
        metadata["archive_design_evidence"] = workbook_design_evidence(project.case, metadata["sheet_composition"])
        metadata["project"] = project.to_dict()
        metadata["status"] = "engineering_review_required"
        metadata["limitations"] = (
            "Workbook comparison uses original caches. Some worksheet statements are fixed "
            "historical text. Reconstructed links are listed with source evidence and are not "
            "independently validated; related acceptance statements are withheld for engineering review."
        )
        (stage / "audit.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        for artifact in stage.iterdir():
            artifact.replace(out / artifact.name)
    return metadata


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("project", type=Path, nargs="?")
    args = parser.parse_args()
    audit(args.output, json.loads(args.project.read_text(encoding="utf-8-sig")) if args.project else {})
