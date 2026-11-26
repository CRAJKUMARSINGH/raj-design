"""Generate review exports from the original legacy workbooks."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from openpyxl import load_workbook

from anchorage import review_som_anchorage
from bedach import review_estimate, review_footings, review_measurements
from engine import calculate, sheet_values
from hydraulics import compare_som_afflux, compare_som_hydraulics
from project import LegacyProject
from reinforcement import compare_som_caps
from repair import bedach_load_summary_repairs, bedach_title_array, plan_repairs
from report import build
from template_report import render
from unresolved import write_unresolved
from workbook import load_source_workbook, write_workbook

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "sources"
SOM = next(SOURCES.glob("Stability Analysis SUBMERSIBLE*.xlsx"))
SIRVAL = next(SOURCES.glob("plus Stability*.xlsx"))
ESTIMATE = next(SOURCES.glob("plus Detailed*.xlsx"))
BEDACH_SOURCES = {
    "bedach-high": ROOT / "CODE-JUNCTION" / "plus Stability Analysis HIGH LEVEL BRIDGE - BEDACH.xlsx",
    "bedach-submersible": ROOT / "CODE-JUNCTION" / "plus Stability Analysis SUBMERSIBLE BRIDGE - BEDACH.xlsx",
}


def run_workbook(source, output, overrides, *, som=False, stem="legacy", reconstructed=(), array_values=None):
    start = perf_counter()
    changes = [*plan_repairs(source, som=som), *reconstructed]
    with TemporaryDirectory() as temp:
        candidate = Path(temp) / source.name
        write_workbook(source, candidate, overrides, repairs=changes)
        raw = calculate(candidate, {}, typed=True)
        fresh = sheet_values(candidate, raw)
    if array_values:
        raw.update({f"'[{source.name}]{sheet.upper()}'!{cell}": value
                    for (sheet, cell), value in array_values.items()})
    replayed = {("loadsumm ", cell): "=" + expression for _, cell, _, expression in reconstructed}
    statuses = build(source, output / f"{stem}.pdf", overrides, baseline=raw, replayed=replayed)
    filename = "recalculated.xlsx" if stem == "legacy" else f"{stem}.xlsx"
    print_metadata = write_workbook(source, output / filename, overrides, computed=fresh, repairs=changes,
                                    array_values=array_values)
    ledger_name = "unresolved.csv" if stem == "legacy" else f"{stem}-unresolved.csv"
    unresolved = write_unresolved(source, output / f"{stem}.csv", output / ledger_name)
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
            metadata["report_pages"] = render(workbook, stage / "design-report.pdf")
            calculated = load_workbook(workbook, data_only=True)
            for key, review in (("hydraulic_comparison", compare_som_hydraulics),
                                ("afflux_comparison", compare_som_afflux),
                                ("cap_flexure_comparison", compare_som_caps),
                                ("anchorage_review", review_som_anchorage)):
                try:
                    metadata[key] = review(calculated)
                except (ValueError, TypeError) as error:
                    metadata[f"{key}_unavailable"] = str(error)
        elif project.case == "sirval":
            metadata = run_workbook(SIRVAL, stage, {})
            metadata["estimate"] = run_workbook(ESTIMATE, stage, {}, stem="estimate")
            metadata["report_pages"] = render(stage / "recalculated.xlsx", stage / "design-report.pdf",
                                               case="sirval", estimate=stage / "estimate.xlsx")
        else:
            source = BEDACH_SOURCES[project.case]
            high_level = project.case == "bedach-high"
            reconstructed = () if high_level else bedach_load_summary_repairs(
                source, BEDACH_SOURCES["bedach-high"], SIRVAL)
            title_array = bedach_title_array(source) if high_level else None
            metadata = run_workbook(source, stage, {}, reconstructed=reconstructed, array_values=title_array)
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
