"""Generate a self-contained legacy SOM flood-level comparison."""

import argparse
import csv
from dataclasses import replace
from hashlib import file_digest, sha256
from html import escape
import json
from math import isfinite
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from openpyxl import load_workbook

from integration import ROOT, SOM, SOM_FOOTING, SOM_TROUGH, audit
from project import LegacyProject


SAMPLE = ROOT / "samples" / "som-hfl-options"
REPLAY_FILES = ("design_options.py", "integration.py", "engine.py", "repair.py", "repairs.json", "workbook.py",
                "project.py", "hydraulics.py", "foundation.py", "drawings.py", "template_report.py")
NOTES = (
    ("lower", "kherwara-10-span.txt", "KHERWARA BRIDGE II/INPUT/1KHERWARA NOTES.txt", 10, 99.5,
     "4bfc0d07a7eb21cab204b7520dc9003470286b8c02645303c17278801c00c99f"),
    ("higher", "kherwara-12-span.txt", "KHERWARA BRIDGE/KHERWARA NOTES.txt", 12, 101.5,
     "77c0d83574c04888b79cb3be9dd6e02bf196cfd60d6621dace3115c15cdfb8b3"),
)
METRICS = (
    ("High flood level", "m", "HYDRAULICS!F4"),
    ("Flow area", "m²", "HYDRAULICS!C29"),
    ("Manning discharge", "m³/s", "HYDRAULICS!C35"),
    ("Legacy scour discharge", "m³/s", "afflux calculation!C14"),
    ("Mean scour depth", "m", "afflux calculation!B33"),
    ("Afflux", "m", "afflux calculation!B78"),
    ("Flood level with afflux", "m", "afflux calculation!F79"),
    ("Deck level", "m", "STABILITY CHECK FOR PIER!E21"),
)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def archive_options():
    """Pin exact note bytes and verify the route and concept before reuse."""
    options = []
    for key, filename, original, spans, hfl, expected in NOTES:
        data = (SAMPLE / filename).read_bytes()
        if sha256(data).hexdigest() != expected:
            raise ValueError(f"Archive note hash mismatch for {filename}.")
        note = data.decode("ascii").upper()
        levels = {float(value) for value in re.findall(r"(?m)^HFL\s+(\d+(?:\.\d+)?)\s*$", note)}
        if ("KHERWARA - JAWAS - SUVERI ROAD IN KM 9/000" not in note
                or f"{spans} SPAN 8 M" not in note or levels != {hfl}):
            raise ValueError(f"Archive note project, concept or flood level mismatch for {filename}.")
        options.append((key, hfl, {"archive_path": original, "file": f"evidence/{filename}",
                                   "sha256": expected, "concept_span_count": spans}))
    return options


def run_variant(folder, project):
    result = audit(folder, project)
    inputs = result["drawing_geometry"]["inputs"]
    workbook = load_workbook(folder / "recalculated.xlsx", read_only=True, data_only=True)
    try:
        values = []
        for _, _, reference in METRICS:
            name, addr = reference.split("!")
            value = workbook[name][addr].value
            if type(value) not in (int, float) or not isfinite(value):
                value = None
            values.append(value)
    finally:
        workbook.close()
    active_hfl = values[0]
    if active_hfl is None or active_hfl != inputs["hfl"] or (
        project.hfl is not None and active_hfl != project.hfl
    ):
        raise ValueError("Flood level differs across the project, calculation and elevation inputs.")
    (folder / "project.json").write_text(json.dumps(project.to_dict(), indent=2), encoding="utf-8")
    return values, {
        "inputs": project.to_dict(),
        "geometry": inputs,
        "status": result["status"],
        "artifacts": {path.name: digest(path) for path in sorted(folder.iterdir()) if path.is_file()},
    }


def review_findings(metrics):
    values = {item["reference"]: item["values"] for item in metrics}
    findings = []
    for key, afflux in values["afflux calculation!B78"].items():
        flood_level = values["afflux calculation!F79"][key]
        deck_level = values["STABILITY CHECK FOR PIER!E21"][key]
        if afflux is not None and afflux < 0:
            findings.append({"run": key, "reference": "afflux calculation!B78",
                             "message": f"Legacy afflux is {afflux:.3f} m. Review the calculation basis."})
        if flood_level is not None and deck_level is not None and flood_level > deck_level:
            findings.append({"run": key, "reference": "afflux calculation!F79",
                             "message": "Calculated flood level with afflux exceeds the modelled deck level "
                                        f"by {flood_level - deck_level:.3f} m."})
    return findings


def render_comparison(report):
    rows = []
    for metric in report["metrics"]:
        cells = []
        for key in ("baseline", "lower", "higher"):
            value = metric["values"][key]
            delta = metric["deltas"][key]
            shown = "Unavailable" if value is None else f"{value:,.3f}"
            if key != "baseline" and delta is not None:
                shown += f" ({delta:+,.3f})"
            cells.append(f"<td>{shown}</td>")
        rows.append(f'<tr><th scope="row">{escape(metric["quantity"])} ({metric["unit"]})</th>'
                    f'<td>{escape(metric["reference"])}</td>{"".join(cells)}</tr>')
    groups = []
    for key, run in report["runs"].items():
        links = " · ".join(f'<a href="{key}/{filename}">{label}</a>' for filename, label in (
            ("design-report.pdf", "Report"), ("recalculated.xlsx", "Workbook"),
            ("elevation.svg", "Elevation SVG"), ("elevation.dxf", "Elevation DXF"), ("audit.json", "Audit"),
        ))
        evidence = run.get("evidence")
        note = "" if evidence is None else (
            f' · <a href="{evidence["file"]}">Archived {evidence["concept_span_count"]}-span note</a>'
        )
        groups.append(f'<li><strong>{key.title()}</strong> · {links}{note}</li>')
    findings = "".join(f'<li><strong>{escape(item["run"].title())}</strong> · {escape(item["message"])}</li>'
                       for item in report["findings"])
    review = f"<h2>Review findings</h2><ul>{findings}</ul>" if findings else ""
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SOM flood-level options | RAJ-DESIGN</title>
<style>
body{{margin:28px auto;padding:0 20px;max-width:1000px;color:#173449;font:16px system-ui,sans-serif}}
table{{width:100%;border-collapse:collapse}} caption{{text-align:left;margin-bottom:10px}}
th,td{{text-align:left;padding:10px;border-bottom:1px solid #cfdde4}}
thead{{background:#e7f1f4}} td:nth-child(n+3){{font-variant-numeric:tabular-nums;text-align:right}}
div{{overflow:auto}} a{{color:#0b647c}} li{{margin:8px 0}}
</style>
<main><h1>SOM flood-level options</h1>
<p>Engineering review required. The three runs use the same bridge geometry and vary the flood level.
The archived notes document different span concepts.</p>
<div><table><caption>Options show change from baseline in parentheses.</caption>
<thead><tr><th>Quantity</th><th>Worksheet cell</th><th>Baseline</th><th>Lower</th><th>Higher</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></div>{review}
<h2>Run files</h2><ul>{"".join(groups)}</ul>
<p><a href="comparison.csv">CSV</a> · <a href="comparison.json">JSON with inputs and file hashes</a></p>
</main></html>"""


def build_comparison(destination, baseline=None):
    project = LegacyProject.parse({} if baseline is None else baseline)
    if project.case != "som":
        raise ValueError("The archived options apply to the SOM submersible workbook.")
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError(f"Choose a new output folder. Already exists: {destination}")
    options = archive_options()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".options-", dir=destination.parent) as temp:
        bundle = Path(temp) / "bundle"
        evidence_dir = bundle / "evidence"
        evidence_dir.mkdir(parents=True)
        report = {
            "schema_version": 1,
            "status": "engineering_review_required",
            "method": "SOM legacy workbook replay with HFL-only options",
            "sources": {p.relative_to(ROOT).as_posix(): digest(p) for p in (SOM, SOM_TROUGH, SOM_FOOTING)},
            "replay_file_hashes": {name: digest(ROOT / name) for name in REPLAY_FILES},
            "runs": {},
        }
        values = {}
        values["baseline"], report["runs"]["baseline"] = run_variant(bundle / "baseline", project)
        baseline_geometry = {key: val for key, val in report["runs"]["baseline"]["geometry"].items() if key != "hfl"}
        for key, hfl, evidence in options:
            filename = Path(evidence["file"]).name
            snapshot = bundle / evidence["file"]
            snapshot.write_bytes((SAMPLE / filename).read_bytes())
            if digest(snapshot) != evidence["sha256"]:
                raise ValueError(f"Archive note changed during generation: {filename}")
            values[key], record = run_variant(bundle / key, replace(project, hfl=hfl))
            if {field: val for field, val in record["geometry"].items() if field != "hfl"} != baseline_geometry:
                raise ValueError("The flood-level option changed bridge geometry.")
            report["runs"][key] = {
                **record, "parent": "baseline", "evidence": evidence,
                "override": {"field": "hfl", "value": hfl, "unit": "m", "reference": "HYDRAULICS!F4"},
            }
        report["metrics"] = []
        for i, (quantity, unit, reference) in enumerate(METRICS):
            numbers = {key: data[i] for key, data in values.items()}
            baseline_value = numbers["baseline"]
            deltas = {key: val - baseline_value if val is not None and baseline_value is not None else None
                      for key, val in numbers.items()}
            report["metrics"].append({
                "quantity": quantity, "unit": unit, "reference": reference, "values": numbers,
                "deltas": deltas, "status": "recalculated" if None not in numbers.values() else "unavailable",
            })
        report["findings"] = review_findings(report["metrics"])
        with (bundle / "comparison.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("Quantity", "Unit", "Reference", "Baseline", "Lower", "Lower delta",
                             "Higher", "Higher delta", "Status"))
            for metric in report["metrics"]:
                val, delta = metric["values"], metric["deltas"]
                writer.writerow((metric["quantity"], metric["unit"], metric["reference"], val["baseline"],
                                 val["lower"], delta["lower"], val["higher"], delta["higher"], metric["status"]))
        (bundle / "comparison.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
        (bundle / "index.html").write_text(render_comparison(report), encoding="utf-8")
        if destination.exists():
            raise FileExistsError(f"Choose a new output folder. Already exists: {destination}")
        bundle.rename(destination)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--baseline", type=Path, help="Saved SOM project JSON")
    args = parser.parse_args()
    inputs = json.loads(args.baseline.read_text(encoding="utf-8-sig")) if args.baseline else None
    try:
        build_comparison(args.output, inputs)
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))
    print(args.output / "index.html")
