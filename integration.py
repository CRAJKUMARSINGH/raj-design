"""Generate review exports from the original legacy workbooks."""

from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from openpyxl import load_workbook

from engine import calculate, sheet_values
from hydraulics import compare_som_hydraulics
from project import LegacyProject
from repair import plan_repairs
from report import build
from template_report import render
from workbook import write_workbook

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "sources"
SOM = next(SOURCES.glob("Stability Analysis SUBMERSIBLE*.xlsx"))
SIRVAL = next(SOURCES.glob("plus Stability*.xlsx"))
ESTIMATE = next(SOURCES.glob("plus Detailed*.xlsx"))


def run_workbook(source, output, overrides, *, som=False, stem="legacy"):
    start = perf_counter()
    changes = plan_repairs(source, som=som)
    with TemporaryDirectory() as temp:
        candidate = Path(temp) / source.name
        write_workbook(source, candidate, overrides, repairs=changes)
        raw = calculate(candidate, {}, typed=True)
        fresh = sheet_values(candidate, raw)
    statuses = build(source, output / f"{stem}.pdf", overrides, baseline=raw)
    filename = "recalculated.xlsx" if stem == "legacy" else f"{stem}.xlsx"
    write_workbook(source, output / filename, overrides, computed=fresh, repairs=changes)
    return {
        "source": source.name,
        "overrides": overrides,
        "repairs": changes,
        "comparison": statuses,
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
            try:
                metadata["hydraulic_comparison"] = compare_som_hydraulics(load_workbook(workbook, data_only=True))
            except (ValueError, TypeError) as error:
                metadata["hydraulic_comparison_unavailable"] = str(error)
        else:
            metadata = run_workbook(SIRVAL, stage, {})
            metadata["estimate"] = run_workbook(ESTIMATE, stage, {}, stem="estimate")
            metadata["report_pages"] = render(stage / "recalculated.xlsx", stage / "design-report.pdf",
                                               case="sirval", estimate=stage / "estimate.xlsx")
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
