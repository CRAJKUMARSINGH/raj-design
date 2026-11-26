"""Generate review exports from the original legacy workbooks."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZipFile

from openpyxl import load_workbook

from anchorage import review_som_anchorage
from bedach import review_estimate, review_footings, review_measurements
from drawings import export_legacy_geometry
from engine import calculate, sheet_values
from foundation import review_som_bearing
from hydraulics import compare_som_afflux, compare_som_hydraulics
from project import LegacyProject
from reinforcement import compare_som_caps
from repair import bedach_load_summary_repairs, bedach_title_array, plan_repairs
from report import build
from template_report import render
from unresolved import write_unresolved
from workbook import load_source_workbook, sheet_parts, write_workbook

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "sources"
SOM = next(SOURCES.glob("Stability Analysis SUBMERSIBLE*.xlsx"))
SIRVAL = next(SOURCES.glob("plus Stability*.xlsx"))
ESTIMATE = next(SOURCES.glob("plus Detailed*.xlsx"))
BEDACH_SOURCES = {
    "bedach-high": ROOT / "CODE-JUNCTION" / "plus Stability Analysis HIGH LEVEL BRIDGE - BEDACH.xlsx",
    "bedach-submersible": ROOT / "CODE-JUNCTION" / "plus Stability Analysis SUBMERSIBLE BRIDGE - BEDACH.xlsx",
}


def run_workbook(source, output, overrides, *, som=False, stem="legacy", reconstructed=(),
                 array_values=None, restore_deck_heading=False):
    start = perf_counter()
    changes = [*plan_repairs(source, som=som, restore_deck_heading=restore_deck_heading), *reconstructed]
    with TemporaryDirectory() as temp:
        candidate = Path(temp) / source.name
        write_workbook(source, candidate, overrides, repairs=changes)
        raw = calculate(candidate, {}, typed=True)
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
    return {
        "source": source.name,
        "overrides": overrides,
        "repairs": changes,
        "reconstructed_formula_cells": [cell for _, cell, _, _ in reconstructed],
        "invalid_print_names_removed": print_metadata,
        "comparison": statuses,
        "unresolved_categories": unresolved,
        "elapsed_seconds": round(perf_counter() - start, 3),
    }


def audit(out, project):
    project = LegacyProject.parse(project)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".run-", dir=out) as temp:
        stage = Path(temp)
        if project.case == "som":
            metadata = run_workbook(SOM, stage, project.overrides, som=True)
            workbook = stage / "recalculated.xlsx"
            calculated = load_workbook(workbook, data_only=True)
            metadata["bearing_review"] = review_som_bearing(calculated)
            metadata["drawing_geometry"] = export_legacy_geometry(calculated, project.case, stage)
            metadata["report_pages"] = render(workbook, stage / "design-report.pdf",
                                               review=metadata)
            for key, review in (("hydraulic_comparison", compare_som_hydraulics),
                                ("afflux_comparison", compare_som_afflux),
                                ("cap_flexure_comparison", compare_som_caps),
                                ("anchorage_review", review_som_anchorage)):
                try:
                    metadata[key] = review(calculated)
                except (ValueError, TypeError) as error:
                    metadata[f"{key}_unavailable"] = str(error)
        elif project.case == "sirval":
            metadata = run_workbook(SIRVAL, stage, {}, restore_deck_heading=True)
            metadata["estimate"] = run_workbook(ESTIMATE, stage, {}, stem="estimate")
            calculated = load_workbook(stage / "recalculated.xlsx", data_only=True)
            metadata["drawing_geometry"] = export_legacy_geometry(calculated, project.case, stage)
            metadata["drawing_geometry"]["design_notes_span_cc_m"] = 10.8
            metadata["report_pages"] = render(stage / "recalculated.xlsx", stage / "design-report.pdf",
                                               case="sirval", estimate=stage / "estimate.xlsx", review=metadata)
        else:
            source = BEDACH_SOURCES[project.case]
            high_level = project.case == "bedach-high"
            reconstructed = () if high_level else bedach_load_summary_repairs(
                source, BEDACH_SOURCES["bedach-high"], SIRVAL)
            title_array = bedach_title_array(source) if high_level else None
            metadata = run_workbook(source, stage, {}, reconstructed=reconstructed, array_values=title_array,
                                    restore_deck_heading=high_level)
            if title_array:
                metadata["replayed_array"] = {
                    "destination": "Tech Report!D3:K3", "source": "afflux calculation!A4:H4"
                }
            archived = load_source_workbook(source, data_only=True)
            metadata["abutment_review"] = review_footings(archived)
            metadata["estimate_review"] = review_estimate(archived, stage / "estimate.csv")
            metadata["measurement_review"] = review_measurements(archived, stage / "measurements.csv")
            metadata["report_pages"] = render(stage / "recalculated.xlsx", stage / "design-report.pdf",
                                               case=project.case, review=metadata)
        metadata["project"] = project.to_dict()
        metadata["status"] = "engineering_review_required"
        metadata["limitations"] = (
            "Workbook comparison uses original caches. Some worksheet statements are fixed "
            "historical text. Formula repairs and design assumptions require engineering review."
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
