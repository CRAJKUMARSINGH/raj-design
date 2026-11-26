"""Offline RAJ-DESIGN interface served on the local loopback address."""

from dataclasses import asdict
from contextlib import closing
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import re
import sqlite3
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

from drawings import export
from integration import ROOT, audit
from project import BINDINGS, CASE_LABELS, GeometryProject, LegacyProject
from takeoff import calculate as calculate_takeoff, export_takeoff


RUNS = ROOT / "output" / "projects"
SAMPLE_RUNS = ROOT / "output" / "verified"
SAMPLE_LABELS = {**CASE_LABELS, "som-hfl": "SOM modified HFL",
                 "som-hydraulic-inputs": "SOM modified roughness and silt factor",
                 "takeoff-demo": "BOQ and BBS example"}
ARTIFACTS = {
    "project.json": "Project JSON",
    "plan.svg": "Plan SVG",
    "plan.dxf": "Plan DXF",
    "elevation.svg": "Elevation SVG",
    "elevation.dxf": "Elevation DXF",
    "design-report.pdf": "Workbook-derived design PDF",
    "recalculated.xlsx": "Recalculated source XLSX",
    "legacy.pdf": "Calculation audit PDF",
    "legacy.csv": "Calculation audit CSV",
    "unresolved.csv": "Unresolved source references CSV",
    "dependency-priority.csv": "Dependency recovery priority CSV",
    "estimate.xlsx": "Archived estimate XLSX",
    "estimate.csv": "Estimate audit CSV",
    "measurements.csv": "Measurement audit CSV",
    "boq.csv": "Measured BOQ CSV",
    "bar-schedule.csv": "Bar bending schedule CSV",
    "takeoff-summary.json": "Takeoff summary JSON",
    "audit.json": "Provenance and results JSON",
}
GEOMETRY_LABELS = {
    "n": "Number of spans",
    "span": "Span c/c (m)",
    "width": "Deck width (m)",
    "pier": "Pier width normal to support (m)",
    "skew": "Skew from square crossing (°)",
    "hfl": "High flood level (m)",
    "deck": "Deck level (m)",
    "thickness": "Trial deck thickness (m)",
    "rate": "Deck concrete rate per m³ (optional, 0 for unpriced)",
}
LEGACY_LABELS = {
    "hfl": "High flood level (m)",
    "manning_n": "Manning roughness coefficient",
    "silt_factor": "Legacy scour silt factor",
    "sbc_t_m2": "Legacy SBC (t/m²)",
    "rock_embedment": "Rock embedment (m)",
}
RESULT_LABELS = {
    "length": "Nominal c/c length (m)",
    "piers": "Intermediate piers",
    "normal_clear_span": "Opening normal to support (m)",
    "skew_support_length": "Support length across deck (m)",
    "deck_area": "Nominal deck area (m²)",
    "deck_above_hfl": "Deck level above HFL (m)",
    "deck_concrete_m3": "Deck concrete (m³)",
    "deck_concrete_cost": "Deck concrete cost at supplied rate",
    "scope": "Estimate scope",
}


def database():
    db = sqlite3.connect(ROOT / "projects.sqlite")
    db.execute("""CREATE TABLE IF NOT EXISTS project_runs (
        id TEXT PRIMARY KEY,
        kind TEXT NOT NULL,
        inputs TEXT NOT NULL,
        results TEXT NOT NULL
    )""")
    return db


def save_run(kind, inputs, results, folder, run_id):
    with (folder / "project.json").open("w", encoding="utf-8") as stream:
        json.dump(inputs, stream, indent=2, allow_nan=False)
    with closing(database()) as db, db:
        db.execute("INSERT INTO project_runs (id, kind, inputs, results) VALUES (?, ?, ?, ?)",
                   (run_id, kind, json.dumps(inputs), json.dumps(results, allow_nan=False)))


def number_input(name, label, value="", required=False):
    return (f'<label>{escape(label)}<input type="number" step="any" name="{name}" '
            f'value="{escape(str(value), quote=True)}" {"required" if required else ""}></label>')


def links(folder, route):
    return "".join(f'<li><a href="{route}/{name}">{label}</a></li>'
                   for name, label in ARTIFACTS.items() if (folder / name).is_file())


def table(values, labels):
    cells = []
    for key, value in values.items():
        displayed = "Unpriced" if value is None else f"{value:.5g}" if isinstance(value, float) else str(value)
        cells.append(f"<tr><th>{escape(labels.get(key, key))}</th><td>{escape(displayed)}</td></tr>")
    return "<table>" + "".join(cells) + "</table>"


def som_bearing_results(results):
    cases = results.get("bearing_review")
    if not cases:
        return ""
    rows = {}
    for case in cases:
        peak = case.get("model_max_kpa")
        capacity = case["active_sbc_kpa"]
        detail = f" ({peak:.2f} / {capacity:.2f} kN/m²)" if peak is not None else ""
        rows[case["case"]] = case["screen"] + detail
    return (
        f'<section><h2>SOM foundation bearing</h2>{table(rows, {})}'
        '<p>Model peak pressure and active bearing capacity. Full details are in the PDF and audit JSON.</p>'
        '</section>'
    )


def bedach_results(results):
    estimate = results.get("estimate_review")
    if estimate is None:
        return ""
    amounts = {}
    for label, key in (
        ("Cost abstract, quantity × rate", "abstract_recomputed_inr"),
        ("General abstract with archived charges", "general_abstract_grand_total_inr"),
    ):
        value = estimate[key]
        amounts[label] = f"INR {value:,.2f}" if isinstance(value, (int, float)) else "Unavailable"
    screens = {entry["sheet"]: entry["status"] for entry in results["abutment_review"]}
    return (
        f'<section><h2>BEDACH abutment review</h2>{table(screens, {})}'
        '<p>The check uses the archived longitudinal length, load and moment.</p></section>'
        f'<section><h2>BEDACH estimate</h2>{table(amounts, {})}'
        f'<p>{escape(estimate["basis"].strip())} Archived rate basis.</p></section>'
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            self.page()
            return
        items = path.strip("/").split("/")
        if len(items) in (2, 3):
            collection, key, *artifact = items
            if collection == "runs" and re.fullmatch(r"[0-9a-f]{32}", key):
                with closing(database()) as db:
                    row = db.execute(
                        "SELECT kind, inputs, results FROM project_runs WHERE id=?", (key,)
                    ).fetchone()
                if row is not None:
                    folder = RUNS / key
                    if artifact:
                        return self.download(folder, artifact[0])
                    kind, inputs, results = row
                    return self.page(kind, json.loads(inputs), json.loads(results), folder, path)
            if collection == "samples" and key in SAMPLE_LABELS and artifact:
                return self.download(SAMPLE_RUNS / key, artifact[0])
        self.send_error(404)

    def do_POST(self):
        if self.path not in ("/geometry", "/legacy", "/takeoff", "/import"):
            return self.send_error(404)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            limit = 2 * 1024 * 1024 if self.path in ("/takeoff", "/import") else 16_384
            if not 0 < length <= limit:
                raise ValueError("Invalid project form size.")
            data = parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True)
            kind = self.path[1:]
            if kind == "import":
                kind = data["kind"][0]
                payload = json.loads(data["project_json"][0])
                if kind == "legacy":
                    return self.page(kind, LegacyProject.parse(payload).to_dict())
                if kind == "geometry":
                    return self.page(kind, asdict(GeometryProject(**payload)))
                if kind == "takeoff":
                    calculate_takeoff(payload)
                    return self.page(kind, payload)
                raise ValueError("Select a valid project type.")
            if kind == "takeoff":
                inputs = json.loads(data["project_json"][0])
                takeoff = calculate_takeoff(inputs)
            elif kind == "geometry":
                inputs = {name: float(data[name][0]) for name in GEOMETRY_LABELS}
                project = GeometryProject(**inputs)
                inputs = asdict(project)
                results = project.results()
            else:
                project = LegacyProject.parse({
                    "case": data["case"][0],
                    **{name: float(data[name][0]) for name in BINDINGS if data.get(name, [""])[0]},
                })
                inputs = project.to_dict()
        except (UnicodeError, ValueError, KeyError, TypeError, ArithmeticError) as error:
            return self.send_error(400, explain=str(error))
        run_id = uuid4().hex
        folder = RUNS / run_id
        try:
            if kind == "geometry":
                export(inputs, folder)
            elif kind == "takeoff":
                results = export_takeoff(folder, takeoff)
            else:
                results = audit(folder, project)
            save_run(kind, inputs, results, folder, run_id)
        except Exception as error:
            self.log_error("%r", error)
            return self.send_error(500, "This project run failed. See the console log for details.")
        self.send_response(303)
        self.send_header("Location", f"/runs/{run_id}")
        self.end_headers()

    def download(self, folder, name):
        if name not in ARTIFACTS or not (folder / name).is_file():
            return self.send_error(404)
        payload = (folder / name).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(name)[0] or "application/octet-stream")
        self.send_header("Content-Disposition", f'attachment; filename="{name}"')
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def page(self, kind=None, inputs=None, results=None, folder=None, route=None):
        geometry = inputs if kind == "geometry" else asdict(GeometryProject())
        geometry_fields = "".join(number_input(name, label, geometry[name], True)
                                  for name, label in GEOMETRY_LABELS.items())
        legacy = inputs if kind == "legacy" else {}
        case = legacy.get("case", "som")
        case_options = "".join(
            f'<option value="{key}" {"selected" if key == case else ""}>{label}</option>'
            for key, label in CASE_LABELS.items())
        legacy_fields = "".join(number_input(name, label, legacy.get(name, ""))
                                for name, label in LEGACY_LABELS.items())
        result_html = ""
        if results is not None:
            values = results["comparison"] if kind == "legacy" else results
            result_html = (f'<section><h2>Saved run</h2>{table(values, RESULT_LABELS)}'
                           f'<ul>{links(folder, route)}</ul></section>'
                           f'{som_bearing_results(results)}{bedach_results(results)}')
        sample_links = "".join(
            f"<h3>{label}</h3><ul>{links(SAMPLE_RUNS / key, '/samples/' + key)}</ul>"
            for key, label in SAMPLE_LABELS.items()
            if (SAMPLE_RUNS / key / ("takeoff-summary.json" if key == "takeoff-demo" else "audit.json")).is_file()
        )
        with closing(database()) as db:
            history = db.execute(
                "SELECT id, kind, inputs FROM project_runs ORDER BY rowid DESC LIMIT 12"
            ).fetchall()
        history_links = []
        for run_id, run_kind, data in history:
            project_inputs = json.loads(data)
            if run_kind == "geometry":
                label = f"Geometry | {project_inputs['n']:g} spans, {project_inputs['skew']:g}° skew"
            elif run_kind == "takeoff":
                label = f"Takeoff | {project_inputs['project']}"
            else:
                label = CASE_LABELS[project_inputs["case"]]
                if "hfl" in project_inputs:
                    label += f" | HFL {project_inputs['hfl']:g} m"
            history_links.append(f'<li><a href="/runs/{run_id}">{escape(label)}</a></li>')
        takeoff_text = escape(json.dumps(inputs, indent=2)) if kind == "takeoff" else ""
        body = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RAJ-DESIGN</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#eef3f5;color:#173449;font:16px system-ui,sans-serif}}
header{{background:#16374b;color:white;padding:20px max(24px,calc((100% - 1080px)/2))}}
h1{{font-size:28px;margin:0}} header p{{margin:.5em 0 0;color:#e1ecf2}}
main{{max-width:1128px;padding:24px;margin:auto}} section{{background:white;border:1px solid #cfdee5;
padding:22px;margin:0 0 18px;border-radius:8px}} h2{{margin:0 0 8px;font-size:21px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(225px,1fr));gap:12px;margin:16px 0}}
label,input,select,textarea{{display:block;width:100%}} input,select,textarea{{margin-top:6px;padding:8px;color:#173449;
border:1px solid #a6bdcb;border-radius:5px;font:inherit}} button{{background:#146579;color:white;
border:0;border-radius:5px;padding:10px 15px;font:inherit;cursor:pointer}}
th,td{{text-align:left;padding:5px 18px 5px 0;border-bottom:1px solid #e5edf1}} a{{color:#0b647c}}
li{{margin:4px 0}}
</style>
<header><h1>RAJ-DESIGN</h1><p>Offline bridge design review and workbook replay</p></header>
<main>{result_html}
<section><h2>Legacy workbook verification</h2>
<p>SOM accepts the mapped overrides below. Blank fields use source values. SIRVAL and BEDACH use source values.
All results require engineering review before construction.</p>
<form action="/legacy" method="post"><div class="grid">
<label>Bridge project<select name="case">{case_options}</select></label>
{legacy_fields}</div><button>Run workbook verification</button></form></section>
<section><h2>Preliminary geometry</h2><p>Geometry inputs drive schematic drawings and deck concrete quantity.
The default dimensions use the SIRVAL preamble. Deck thickness is a trial input.</p>
<form action="/geometry" method="post"><div class="grid">{geometry_fields}</div>
<button>Calculate and save geometry</button></form></section>
<section><h2>Measured BOQ and bar bending schedule</h2>
<p>Use measured dimensions, drawing references, supplied cut lengths, unit masses and optional rates.</p>
<form action="/takeoff" method="post"><label>Takeoff project JSON
<textarea name="project_json" rows="6" required>{takeoff_text}</textarea></label>
<p><button>Calculate and save takeoff</button></p></form></section>
<section><h2>Open a project</h2>
<form action="/import" method="post"><div class="grid">
<label>Project type<select name="kind"><option value="legacy">Legacy workbook</option>
<option value="geometry">Preliminary geometry</option><option value="takeoff">Measured takeoff</option></select></label>
<label>Paste project JSON<textarea name="project_json" rows="3" required></textarea></label>
</div><button>Load inputs</button></form>
{f'<h3>Recent runs</h3><ul>{"".join(history_links)}</ul>' if history_links else ''}</section>
{f'<section><h2>Example output</h2>{sample_links}</section>' if sample_links else ''}</main></html>"""
        content = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


if __name__ == "__main__":
    print("Open http://127.0.0.1:8765", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
