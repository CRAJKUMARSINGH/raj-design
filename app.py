"""Offline RAJ-DESIGN interface served on the local loopback address."""

from dataclasses import asdict
from contextlib import closing
from email import policy
from email.parser import BytesParser
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import re
import sqlite3
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

from bedach_issue import DOWNLOADS as BEDACH_ISSUE_DOWNLOADS
from casebook import load_casebook
from chitorgarh import estimate_foundation, estimate_substructure, reference_payload
from conflicts import conflict_register
from drawings import export
from design_query import FOOTING_INPUTS, RUN_PATTERN, run_design_query
from integration import ROOT, audit
from intake import apply_intake_rates, read_intake, review_questions, template_bytes
from survey_review import review_intake_survey
from bedach_seed import SEED_CASES, bedach_seed_bytes
from project import (BINDINGS, CASE_LABELS, INTAKE_TRIAL_FIELDS, BridgeProject,
                     GeometryProject, LegacyProject, geometry_from_intake)
from takeoff import calculate as calculate_takeoff, expand_deck_volume, export_takeoff
from review_signoff import release_state
from word_archive import ARCHIVE_DOWNLOADS, generate_run as generate_word_archive_run


PUBLIC_ASSETS = ROOT / "deploy" / "public" / "assets"
RUNS = ROOT / "output" / "projects"
DESIGN_RUNS = ROOT / "outputs"
PROJECT_DB = ROOT / "projects.sqlite"
SAMPLE_RUNS = ROOT / "output" / "verified"
SOM_OPTIONS = ROOT / "output" / "som-hfl-options-reviewed"
BEDACH_ISSUE = ROOT / "output" / "bedach-issue"
# "Open a project" validates pasted JSON and redirects to a stable GET URL so a
# browser refresh re-issues a GET instead of re-submitting the form.
IMPORT_STAGED = {}
IMPORT_STAGE_LIMIT = 64
SAMPLE_LABELS = {**CASE_LABELS, "som-hfl": "SOM modified HFL",
                 "som-hydraulic-inputs": "SOM modified roughness and silt factor",
                 "takeoff-demo": "BOQ and BBS example"}
ARTIFACTS = {
    "project.json": "Project JSON",
    "project-intake.xlsx": "Submitted User Input file",
    "survey-review.json": "Survey geometry and longitudinal grades JSON",
    "intake-geometry.json": "Schematic input provenance JSON",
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
    "takeoff-provenance.json": "Takeoff input and rate provenance",
    "rate-analysis.csv": "Unit-rate build-up CSV",
    "audit.json": "Provenance and results JSON",
    "pier-section.dxf": "Pier section DXF",
    "pier-section.svg": "Pier section SVG",
    "abutment-section.dxf": "Abutment section DXF",
    "abutment-section.svg": "Abutment section SVG",
    "pier-cap-detail.dxf": "Pier cap detail DXF",
    "pier-cap-detail.svg": "Pier cap detail SVG",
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
    db = sqlite3.connect(PROJECT_DB)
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


def deck_from_run(kind, inputs, drawing, run_id):
    if kind == "geometry":
        return inputs, f"Saved geometry run {run_id}"
    if kind == "legacy" and drawing:
        sources = drawing["sources"]
        refs = "; ".join(f"{key} {sources[key]}" for key in ("n", "span", "width", "thickness"))
        geometry = dict(drawing["inputs"])
        for key in ("span", "width", "thickness"):
            geometry[key] = float(f"{geometry[key]:.15g}")
        return geometry, f"{CASE_LABELS[inputs['case']]} workbook run {run_id}. {refs}"
    return None


def table(values, labels):
    cells = []
    for key, value in values.items():
        displayed = "Unpriced" if value is None else f"{value:.5g}" if isinstance(value, float) else str(value)
        cells.append(f"<tr><th>{escape(labels.get(key, key))}</th><td>{escape(displayed)}</td></tr>")
    return "<table>" + "".join(cells) + "</table>"


def render_markdown(text):
    """Minimal Markdown to HTML for the served review-gate document."""
    def inline(value):
        value = escape(value)
        value = re.sub(r"`([^`]+)`", r"<code>\1</code>", value)
        value = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", value)
        value = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", value)

        def link(match):
            label, href = match.group(1), match.group(2)
            if href.startswith(("http://", "https://")):
                return f'<a href="{escape(href, quote=True)}">{label}</a>'
            # Local repository files are not served, so show the path as text.
            return f'{label} <code>{href}</code>'

        return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, value)

    blocks, paragraph, items, list_tag, rows = [], [], [], None, []

    def close_paragraph():
        if paragraph:
            blocks.append("<p>" + " ".join(paragraph) + "</p>")
            paragraph.clear()

    def close_list():
        nonlocal list_tag
        if list_tag:
            entries = "".join(f"<li>{item}</li>" for item in items)
            blocks.append(f"<{list_tag}>{entries}</{list_tag}>")
            items.clear()
            list_tag = None

    def close_table():
        if not rows:
            return
        header, *rest = rows
        if rest and set("".join(rest[0]).strip()) <= set("-: "):
            rest = rest[1:]
        head = "".join(f"<th>{cell}</th>" for cell in header)
        body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rest)
        blocks.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
        rows.clear()

    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("|"):
            close_paragraph()
            close_list()
            rows.append([inline(cell.strip()) for cell in line.strip("|").split("|")])
            continue
        close_table()
        stripped = line.strip()
        if not stripped:
            close_paragraph()
            close_list()
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            close_paragraph()
            close_list()
            level = len(heading.group(1))
            blocks.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
            continue
        if len(stripped) >= 3 and set(stripped) <= set("-*_"):
            close_paragraph()
            close_list()
            blocks.append("<hr>")
            continue
        if stripped.startswith(">"):
            close_paragraph()
            close_list()
            blocks.append(f"<blockquote>{inline(stripped.lstrip('> ').strip())}</blockquote>")
            continue
        ordered = re.match(r"^\d+\.\s+(.*)$", stripped)
        bullet = re.match(r"^[-*]\s+(.*)$", stripped)
        if ordered or bullet:
            close_paragraph()
            tag = "ol" if ordered else "ul"
            if list_tag and list_tag != tag:
                close_list()
            list_tag = tag
            items.append(inline((ordered or bullet).group(1)))
            continue
        close_list()
        paragraph.append(inline(stripped))
    close_paragraph()
    close_list()
    close_table()
    return "".join(blocks)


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
        if path == "/favicon.ico":
            return self.serve_favicon()
        if path == "/intake-template.xlsx":
            return self.send_download("project-intake.xlsx", template_bytes())
        case = path.removeprefix("/intake-seed/").removesuffix(".xlsx")
        if path == f"/intake-seed/{case}.xlsx" and case in SEED_CASES:
            try:
                return self.send_download(f"{case}-intake.xlsx", bedach_seed_bytes(case))
            except (OSError, KeyError, ValueError) as error:
                return self.send_error(409, explain=str(error))
        if path == "/":
            self.page()
            return
        if path == "/composition":
            return self.serve_composition()
        if path == "/signoff.json":
            return self.respond(json.dumps(release_state(), indent=2), "application/json")
        if path.startswith("/assets/"):
            return self.serve_public_asset(path.removeprefix("/assets/"))
        if path in ("/casebook", "/casebook.json"):
            return self.casebook(as_json=path.endswith(".json"))
        if path == "/word-archive":
            return self.word_archive_page()
        archive_run = re.fullmatch(r"/word-archive/(\d{4}-\d{2}-\d{2}_\d{6}_IST_word-archive-benchmarks)(?:/([^/]+))?", path)
        if archive_run:
            run, filename = archive_run.groups()
            folder = DESIGN_RUNS / run / "output"
            if not filename and all((folder / name).is_file() for name in ARCHIVE_DOWNLOADS):
                return self.word_archive_page(run)
            return self.review_bundle_file(folder, filename, filename in ARCHIVE_DOWNLOADS)
        if path.startswith("/som-options/"):
            return self.som_options(path.removeprefix("/som-options/"))
        if path.startswith("/bedach-issue/"):
            relative = path.removeprefix("/bedach-issue/")
            return self.review_bundle_file(BEDACH_ISSUE, relative, relative in BEDACH_ISSUE_DOWNLOADS)
        if path in ("/conflicts", "/conflicts.json"):
            return self.serve_conflicts(as_json=path.endswith(".json"))
        if path in ("/review-gate", "/review-gate.md"):
            return self.serve_review_gate(as_md=path.endswith(".md"))
        if path in ("/chitorgarh", "/chitorgarh.json"):
            return self.serve_chitorgarh(as_json=path.endswith(".json"))
        opened = re.fullmatch(r"/import/([0-9a-f]{32})", path)
        if opened:
            staged = IMPORT_STAGED.get(opened.group(1))
            if staged is None:
                return self.send_error(404)
            return self.page(*staged)
        items = path.strip("/").split("/")
        if len(items) == 3 and items[0] == "bridge-verification" and re.fullmatch(RUN_PATTERN, items[1]):
            if items[1].split("_IST_", 1)[1].startswith("bridge-verification-") and items[2] in (
                "verification.pdf", "verification.json"
            ):
                file = DESIGN_RUNS / items[1] / "output" / items[2]
                if file.is_file():
                    return self.send_download(file.name, file.read_bytes())
            return self.send_error(404)
        if len(items) == 3 and items[0] == "design-queries" and re.fullmatch(RUN_PATTERN, items[1]):
            if items[2] in {"answer.json", "design-report.pdf", "boq.csv", "bar-schedule.csv", "rate-analysis.csv",
                            "abutment-footing-plan.dxf", "abutment-footing-plan.svg",
                            "abutment-footing-section.dxf", "abutment-footing-section.svg"}:
                file = DESIGN_RUNS / items[1] / "output" / items[2]
                if file.is_file():
                    return self.send_download(file.name, file.read_bytes())
            return self.send_error(404)
        if len(items) in (2, 3):
            collection, key, *artifact = items
            if collection == "bridge-project" and re.fullmatch(r"[0-9a-f]{32}", key) and not artifact:
                with closing(database()) as db:
                    row = db.execute(
                        "SELECT inputs FROM project_runs WHERE id=? AND kind='bridge-project'", (key,)
                    ).fetchone()
                if row is not None:
                    return self.respond(row[0], "application/json")
                return self.send_error(404)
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

    def som_options(self, relative):
        parts = relative.split("/")
        comparison = relative in {"comparison.csv", "comparison.json"}
        run_file = (len(parts) == 2 and parts[0] in {"baseline", "lower", "higher"}
                    and parts[1] in ARTIFACTS)
        archived_note = relative in {"evidence/kherwara-10-span.txt", "evidence/kherwara-12-span.txt"}
        return self.review_bundle_file(SOM_OPTIONS, relative, comparison or run_file or archived_note)

    def review_bundle_file(self, folder, relative, downloadable):
        if relative == "index.html" and (folder / relative).is_file():
            return self.respond((folder / relative).read_text(encoding="utf-8"), "text/html")
        if downloadable and (file := folder / relative).is_file():
            return self.send_download(file.name, file.read_bytes())
        return self.send_error(404)

    def casebook(self, *, as_json):
        try:
            records = load_casebook()
        except (OSError, KeyError, ValueError) as error:
            self.log_error("%r", error)
            return self.send_error(503, "Casebook evidence could not be verified.")
        if as_json:
            return self.respond(json.dumps(records, indent=2, ensure_ascii=False), "application/json")
        sections = []
        for record in records:
            rows = []
            for item in record["readings"]:
                value = f'{item["value"]:.8g} {item["unit"]}'
                fields = (item["quantity"], value, item["reference"], item["unit_reference"])
                rows.append("<tr>" + "".join(f"<td>{escape(field)}</td>" for field in fields) + "</tr>")
            sections.append(f"""
<section><h2>{escape(record["case"])}</h2>
<p>{escape(record["file"])}</p>
<details><summary>Source identity</summary><p>{escape(record["readings"][0]["worksheet_title"])}</p>
<p>SHA-256 <code>{record["sha256"]}</code></p></details>
<table><thead><tr><th>Quantity</th><th>Archived value</th><th>Worksheet cell</th>
<th>Unit cell</th></tr></thead><tbody>{"".join(rows)}</tbody></table></section>""")
        return self.respond(f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Design casebook | RAJ-DESIGN</title>
<style>
body{{max-width:1050px;margin:auto;padding:24px;background:#eef3f5;color:#173449;font:16px system-ui,sans-serif}}
section{{background:white;border:1px solid #cfdee5;padding:20px;margin:16px 0;border-radius:8px;overflow:auto}}
h2{{margin:0}} th,td{{text-align:left;padding:6px 16px 6px 0;border-bottom:1px solid #e5edf1}}
a{{color:#0b647c}} code{{overflow-wrap:anywhere}}
</style>
<nav aria-label="RAJ-DESIGN"><a href="/">Project workspace</a></nav>
<main><h1>Design casebook</h1>
<p>Values are read from the archived workbook copies. Confirm survey datums before comparing elevations and
confirm load cases and footing geometry before comparing stresses.</p>
<p><a href="/casebook.json" download>Download casebook JSON</a></p>{"".join(sections)}</main></html>""",
                            "text/html")

    def word_archive_page(self, run=None):
        downloads = ""
        if run:
            links = "".join(f'<li><a href="/word-archive/{run}/{name}">{label}</a></li>'
                            for name, label in ARCHIVE_DOWNLOADS.items())
            downloads = f"<h2>Run downloads</h2><ul>{links}</ul>"
        return self.respond(f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bridge archive benchmarks | RAJ-DESIGN</title>
<style>body{{max-width:48rem;margin:2rem auto;padding:0 1rem;color:#173449;font:1rem/1.55 system-ui}}
a{{color:#0b647c}} button{{font:inherit;padding:.4rem .75rem}}</style>
<nav><a href="/">Project workspace</a></nav>
<main><h1>Bridge archive benchmarks</h1>
<p>Review CHAP hydraulics, Parwan structural checks, Ayad peer review, BEDACH drawing notes
and the separate Larathi historical estimate. The reports retain the original Word evidence.</p>
<form method="post" action="/word-archive"><button>Generate archive review</button></form>{downloads}
</main></html>""", "text/html")

    def do_POST(self):
        if self.path == "/word-archive":
            try:
                run = generate_word_archive_run(DESIGN_RUNS)
            except (OSError, ValueError) as error:
                self.log_error("%r", error)
                return self.send_error(503, "Archive review could not be generated.")
            self.send_response(303)
            self.send_header("Location", f"/word-archive/{run.name}")
            self.end_headers()
            return
        if self.path == "/design-queries":
            try:
                answer = run_design_query(DESIGN_RUNS, self._read_json_body(limit=262144))
            except (ValueError, TypeError, ArithmeticError) as error:
                return self.send_error(400, explain=str(error))
            link = f"/design-queries/{answer['run_id']}"
            answer["downloads"] = {name: f"{link}/{name}" for name in ("design-report.pdf", "answer.json", *answer["drawings"])}
            if answer["estimate"]:
                answer["downloads"].update({name: f"{link}/{name}" for name in ("boq.csv", "bar-schedule.csv", "rate-analysis.csv")})
            return self.respond(json.dumps(answer, ensure_ascii=False, allow_nan=False), "application/json")
        if self.path == "/intake":
            return self.import_intake()
        if self.path == "/verify":
            return self.handle_verify()
        if self.path == "/governing":
            return self.handle_governing()
        if self.path == "/composition":
            return self.handle_composition()
        if self.path == "/propose":
            return self.handle_propose()
        if self.path == "/optimise":
            return self.handle_optimise()
        if self.path == "/sensitivity":
            return self.handle_sensitivity()
        if self.path == "/bridge-project":
            return self.handle_bridge_project()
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
                    staged = (kind, LegacyProject.parse(payload).to_dict())
                elif kind == "geometry":
                    staged = (kind, asdict(GeometryProject(**payload)))
                elif kind == "takeoff":
                    calculate_takeoff(payload)
                    staged = (kind, payload)
                else:
                    raise ValueError("Select a valid project type.")
                token = uuid4().hex
                IMPORT_STAGED[token] = staged
                while len(IMPORT_STAGED) > IMPORT_STAGE_LIMIT:
                    IMPORT_STAGED.pop(next(iter(IMPORT_STAGED)))
                self.send_response(303)
                self.send_header("Location", f"/import/{token}")
                self.end_headers()
                return
            if kind == "takeoff":
                submitted_takeoff = json.loads(data["project_json"][0])
                inputs = submitted_takeoff
                geometry_run = data.get("geometry_run", [""])[0]
                source = None
                if geometry_run:
                    with closing(database()) as db:
                        record = db.execute(
                            "SELECT kind, inputs, results FROM project_runs WHERE id=? AND kind IN ('geometry','legacy')",
                            (geometry_run,),
                        ).fetchone()
                    source = deck_from_run(record[0], json.loads(record[1]),
                                           json.loads(record[2]).get("drawing_geometry"),
                                           geometry_run) if record else None
                    if source is None:
                        raise ValueError("Choose a saved run that contains deck geometry.")
                inputs = expand_deck_volume(inputs, source=source)
                rate_diagnostics, resolved_rates = [], []
                rate_intake = data.get("rate_intake", [""])[0]
                if rate_intake:
                    with closing(database()) as db:
                        record = db.execute("SELECT inputs FROM project_runs WHERE id=? AND kind='intake'",
                                            (rate_intake,)).fetchone()
                    if not record:
                        raise ValueError("Select a saved intake for the rate schedule.")
                    inputs = apply_intake_rates(inputs, json.loads(record[0]), diagnostics=rate_diagnostics,
                                                resolved_rates=resolved_rates)
                takeoff = calculate_takeoff(inputs)
                if rate_diagnostics:
                    takeoff[0]["Unavailable scheduled rates"] = rate_diagnostics
            elif kind == "geometry":
                intake_id = data.get("intake_run", [""])[0]
                provenance = None
                if intake_id:
                    with closing(database()) as db:
                        record = db.execute("SELECT inputs FROM project_runs WHERE id=? AND kind='intake'",
                                            (intake_id,)).fetchone()
                    if not record:
                        raise ValueError("Choose a saved intake for schematic geometry.")
                    intake = json.loads(record[0])
                    trial = {name: float(data[name][0]) for name in INTAKE_TRIAL_FIELDS}
                    project = geometry_from_intake(intake, trial)
                    provenance = {
                        "intake_run": intake_id,
                        "project_name": intake["project"]["name"],
                        "bridge_type": intake["project"]["bridge_type"],
                        "intake_fields": {"width": "deck_width_m", "hfl": "hfl_m", "skew": "alignment/skew_deg"},
                        "trial_inputs": trial,
                    }
                else:
                    project = GeometryProject(**{name: float(data[name][0]) for name in GEOMETRY_LABELS})
                inputs = asdict(project)
                results = project.results()
            else:
                case = data["case"][0]
                # SIRVAL and BEDACH replay locked source inputs, so overrides only
                # apply to SOM. A pre-filled field carried over from a SOM run is
                # ignored here instead of failing the whole request.
                overrides = ({name: float(data[name][0]) for name in BINDINGS if data.get(name, [""])[0]}
                             if case == "som" else {})
                project = LegacyProject.parse({"case": case, **overrides})
                inputs = project.to_dict()
        except (UnicodeError, ValueError, KeyError, TypeError, ArithmeticError) as error:
            return self.send_error(400, explain=str(error))
        run_id = uuid4().hex
        folder = RUNS / run_id
        try:
            if kind == "geometry":
                export(inputs, folder, basis=f"{provenance['project_name']} {run_id[:8]}" if provenance else "")
                if provenance:
                    results["Intake project"] = provenance["project_name"]
                    (folder / "intake-geometry.json").write_text(
                        json.dumps(provenance, indent=2, allow_nan=False), encoding="utf-8")
            elif kind == "takeoff":
                results = export_takeoff(folder, takeoff)
                (folder / "takeoff-provenance.json").write_text(json.dumps({
                    "submitted": submitted_takeoff, "geometry_run": geometry_run or None,
                    "rate_intake": rate_intake or None, "rate_diagnostics": rate_diagnostics,
                    "resolved_rates": resolved_rates,
                }, indent=2, allow_nan=False), encoding="utf-8")
            else:
                results = audit(folder, project)
            save_run(kind, inputs, results, folder, run_id)
        except Exception as error:
            self.log_error("%s", error)
            return self.send_error(500, "This project run failed. See the console log for details.")
        self.send_response(303)
        self.send_header("Location", f"/runs/{run_id}")
        self.end_headers()

    def serve_public_asset(self, relative):
        root = PUBLIC_ASSETS.resolve()
        target = (root / relative).resolve()
        if not target.is_file() or not target.is_relative_to(root):
            return self.send_error(404)
        payload = target.read_bytes()
        media = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", media)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def serve_conflicts(self, *, as_json: bool):
        conflicts = conflict_register()
        signoff = release_state()
        if as_json:
            return self.respond(json.dumps(conflicts, indent=2, ensure_ascii=False), "application/json")
        rows = "".join(
            f"<tr><td>{escape(c['id'])}</td><td>{escape(c['location'])}</td>"
            f"<td>{escape(c['description'])}</td>"
            f"<td>{escape(c.get('owner_binding', {}).get('governs', c.get('decision', '')))}</td>"
            f"<td>{escape(c['status'])} · PE stamp still required</td></tr>"
            for c in conflicts
        )
        body = (
            '<!doctype html><html lang="en"><meta charset="utf-8"><title>Engineering Conflicts</title>'
            '<body style="font-family:sans-serif;max-width:1050px;margin:auto;padding:24px">'
            '<h1>Engineering Conflicts</h1>'
            '<p>Owner binding of 1 December 2026 is the computational basis for this software. '
            'It is not a construction certificate. reviews.json is still empty.</p>'
            '<table border="1" cellpadding="6" cellspacing="0">'
            '<thead><tr><th>ID</th><th>Location</th><th>Description</th>'
            '<th>Owner binding</th><th>Independent review</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>'
            f'<p>Reviewer dispositions: {signoff["closed"]}/{signoff["total"]} recorded. '
            f'Construction-ready: {"yes" if signoff["construction_ready"] else "no"}. '
            'The software never records a PE disposition.</p>'
            '<p><a href="/conflicts.json">Download JSON</a> · '
            '<a href="/signoff.json">Sign-off state</a> · '
            '<a href="/">Home</a></p></body></html>'
        )
        self.respond(body, "text/html")

    def serve_review_gate(self, *, as_md: bool):
        gate_path = ROOT / "REVIEW-GATE.md"
        if not gate_path.is_file():
            return self.send_error(404)
        content = gate_path.read_text(encoding="utf-8")
        if as_md:
            return self.respond(content, "text/markdown")
        body = (
            '<!doctype html><html lang="en"><meta charset="utf-8"><title>Review Gate</title>'
            '<style>'
            'body{font:15px/1.6 system-ui;max-width:56rem;margin:0 auto;padding:28px 24px 56px;color:#173449}'
            'h1{font-size:26px;border-bottom:2px solid #cfe0e7;padding-bottom:8px}'
            'h2{font-size:20px;margin-top:1.8em;color:#0c3a4e}'
            'h3{font-size:16px}'
            'table{border-collapse:collapse;width:100%;margin:14px 0;font-size:14px}'
            'th,td{border:1px solid #cfe0e7;padding:7px 9px;text-align:left;vertical-align:top}'
            'th{background:#eef5f8}'
            'blockquote{margin:14px 0;padding:8px 16px;border-left:4px solid #146579;background:#f2f8fa;color:#2b4a5a}'
            'code{background:#eef3f5;padding:1px 5px;border-radius:4px;font-size:13px}'
            'a{color:#0b647c}'
            'hr{border:0;border-top:1px solid #d8e6ec;margin:24px 0}'
            '.gate-actions{margin-top:32px;padding-top:14px;border-top:1px solid #d8e6ec;font-size:14px}'
            '</style></head><body>'
            f'{render_markdown(content)}'
            '<p class="gate-actions"><a href="/review-gate.md">Download Markdown</a> | '
            '<a href="/">Back to the project workspace</a></p></body></html>'
        )
        self.respond(body, "text/html")

    def serve_chitorgarh(self, *, as_json: bool):
        data = reference_payload()
        worked = estimate_substructure(
            n_piers=data["viroli"]["piers"], n_abutments=data["viroli"]["abutments"],
            pier_rcc_cum=68.0, abutment_rcc_cum=56.0, pier_height_m=4.0)
        if as_json:
            return self.respond(json.dumps({**data, "worked_estimate": worked},
                                           indent=2, ensure_ascii=False), "application/json")
        pretty = lambda text: escape(str(text).replace("_", " "))
        type_rows = "".join(
            f"<tr><td>{pretty(item['name'])}</td><td>{pretty(item.get('description', ''))}</td>"
            f"<td>{pretty(item.get('status', 'recorded'))}</td></tr>"
            for item in data["abutment_types"].values())
        rate_rows = "".join(
            f"<tr><td>{escape(code)}</td><td>{escape(item['description'])}</td>"
            f"<td>{escape(item['unit'])}</td>"
            f"<td style='text-align:right'>{item['rate_inr']:,}</td></tr>"
            for code, item in data["bsr_rates"].items())
        bbs_rows = "".join(
            f"<tr><td>{escape(mark['mark'])}</td><td>{escape(mark['location'])}</td>"
            f"<td style='text-align:right'>{mark['dia_mm']} mm</td>"
            f"<td>{escape(mark.get('note', ''))}</td></tr>"
            for mark in (*data["pier_bbs_marks"], *data["abutment_bbs_marks"]))
        bridge_html = ""
        for ref in (data["berruch"], data["viroli"]):
            span = f"{ref['spans']} spans &times; {ref['span_cc_m']:g} m c/c"
            skew = f"{ref['skew_deg']:g}&deg; skew" if ref["skew_deg"] else "square"
            bridge_html += (
                f"<h3>{escape(ref['name'])}</h3>"
                f"<p>{span} &middot; {ref['piers']} piers &middot; "
                f"{ref['abutments']} abutments &middot; {skew}</p>"
                "<table><tr><th>Quantity</th><th style='text-align:right'>Value</th></tr>"
                + "".join(f"<tr><td>{pretty(key)}</td>"
                          f"<td style='text-align:right'>{value:,.3f}</td></tr>"
                          for key, value in ref["key_quantities"].items())
                + "</table>")
        worked_rows = "".join(
            f"<tr><td>{pretty(key)}</td><td style='text-align:right'>{value:,}</td></tr>"
            for key, value in worked.items() if type(value) in (int, float))
        body = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chitorgarh PWD reference | RAJ-DESIGN</title>
<style>
body{{max-width:1050px;margin:auto;padding:24px;background:#eef3f5;color:#173449;font:16px system-ui,sans-serif}}
section{{background:white;border:1px solid #cfdee5;padding:20px;margin:16px 0;border-radius:8px;overflow:auto}}
h2{{margin:0}} h3{{margin:16px 0 4px;color:#156d73}}
th,td{{text-align:left;padding:6px 16px 6px 0;border-bottom:1px solid #e5edf1;vertical-align:top}}
a{{color:#0b647c}} code{{overflow-wrap:anywhere}}
.disclaimer{{background:#fff8e1;border-left:4px solid #f5a623;padding:10px 14px;font-size:13px;color:#6b4c00}}
</style>
<nav aria-label="RAJ-DESIGN"><a href="/">Project workspace</a></nav>
<main><h1>Chitorgarh PWD reference</h1>
<p>Source: <code>{escape(data['summary']['source'])}</code> &middot;
base estimate <code>{escape(data['summary']['initial_base_estimate'])}</code></p>
<p><a href="/chitorgarh.json" download>Download JSON</a></p>
<div class="disclaimer">Reference catalogue and BSR base rates only. Not a design output and not
certified for construction use.</div>
<section><h2>Abutment catalogue</h2>
<table><thead><tr><th>Type</th><th>Description</th><th>Status</th></tr></thead>
<tbody>{type_rows}</tbody></table></section>
<section><h2>Reference bridges</h2>{bridge_html}</section>
<section><h2>BSR rate schedule (16 items)</h2>
<table><thead><tr><th>Item</th><th>Description</th><th>Unit</th>
<th style="text-align:right">Rate (₹)</th></tr></thead><tbody>{rate_rows}</tbody></table></section>
<section><h2>Bar bending schedule marks</h2>
<table><thead><tr><th>Mark</th><th>Location</th><th style="text-align:right">Diameter</th>
<th>Note</th></tr></thead><tbody>{bbs_rows}</tbody></table></section>
<section><h2>Worked substructure estimate</h2>
<p>Illustrative Viroli basis (5 piers, 2 abutments) priced from the BSR schedule.</p>
<table><tbody>{worked_rows}</tbody></table></section>
</main></html>"""
        self.respond(body, "text/html")

    def _read_json_body(self, limit: int = 65536) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if not 0 < length <= limit:
            raise ValueError("Invalid request body size.")
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("Send a JSON object.")
        json.dumps(payload, allow_nan=False)
        return payload

    def handle_verify(self):
        from verification import verify_trial_design
        from trial_report import publish_trial_report
        try:
            payload = self._read_json_body()
            demands = payload.get("structural_demands")
            project = BridgeProject.parse(payload)
            errors = project.validate()
            if errors:
                raise ValueError(" ".join(errors))
            result = verify_trial_design(project, structural_demands=demands)
            report_requested = payload.get("report_requested", False)
            if type(report_requested) is not bool:
                raise ValueError("Report requested must be true or false.")
            if report_requested:
                publish_trial_report(DESIGN_RUNS, payload, project, result)
            response = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
        except (ValueError, TypeError, KeyError, ArithmeticError) as err:
            return self.send_error(400, explain=str(err))
        self.respond(response, "application/json")

    def handle_governing(self):
        from structural_governing import from_demands
        try:
            payload = self._read_json_body()
            result = from_demands(payload)
            response = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
        except (ValueError, TypeError, KeyError, ArithmeticError) as err:
            return self.send_error(400, explain=str(err))
        self.respond(response, "application/json")

    def serve_composition(self):
        from sheet_composition import compose
        query = parse_qs(urlsplit(self.path).query)
        estimate = (query.get("include_estimate") or ["false"])[0].lower() in ("1", "true", "yes")
        try:
            result = compose(
                bridge_type=(query.get("bridge_type") or ["submersible"])[0],
                alignment=(query.get("alignment") or ["square"])[0],
                abutment_type=(query.get("abutment_type") or ["wall"])[0],
                include_estimate=estimate,
            )
        except (ValueError, TypeError, KeyError) as err:
            return self.send_error(400, explain=str(err))
        return self.respond(json.dumps(result, indent=2, ensure_ascii=False), "application/json")

    def handle_composition(self):
        from sheet_composition import compose
        try:
            payload = self._read_json_body()
            estimate = payload.get("include_estimate", False)
            result = compose(
                bridge_type=payload.get("bridge_type", "submersible"),
                alignment=payload.get("alignment", "square"),
                abutment_type=payload.get("abutment_type", "wall"),
                include_estimate=bool(estimate),
            )
            response = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
        except (ValueError, TypeError, KeyError, ArithmeticError) as err:
            return self.send_error(400, explain=str(err))
        self.respond(response, "application/json")

    def handle_propose(self):
        from proposals import propose_dimensions
        try:
            payload = self._read_json_body()
            result = propose_dimensions(payload)
            response = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
        except (ValueError, TypeError, KeyError, ArithmeticError) as err:
            return self.send_error(400, explain=str(err))
        self.respond(response, "application/json")

    def handle_optimise(self):
        from optimisation import optimise_span_arrangement
        try:
            payload = self._read_json_body(limit=131072)
            site = payload.get("site", {})
            constraints = payload.get("constraints", {})
            result = optimise_span_arrangement(site, constraints)
            response = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
        except (ValueError, TypeError, KeyError, ArithmeticError) as err:
            return self.send_error(400, explain=str(err))
        self.respond(response, "application/json")

    def handle_sensitivity(self):
        from sensitivity import sensitivity_matrix
        try:
            payload = self._read_json_body(limit=131072)
            project_data = payload.get("project", {})
            parameter = payload.get("parameter", "")
            values = payload.get("values", [])
            project = BridgeProject.parse(project_data)
            result = sensitivity_matrix(project, parameter, values)
        except (ValueError, TypeError, KeyError) as err:
            return self.send_error(400, explain=str(err))
        self.respond(json.dumps(result, indent=2, ensure_ascii=False), "application/json")

    def handle_bridge_project(self):
        try:
            payload = self._read_json_body()
            project = BridgeProject.parse(payload)
            errors = project.validate()
            if errors:
                raise ValueError("Validation errors: " + "; ".join(errors))
            inputs = project.to_dict()
        except (ValueError, TypeError, KeyError) as err:
            return self.send_error(400, explain=str(err))
        run_id = uuid4().hex
        folder = RUNS / run_id
        try:
            folder.mkdir(parents=True)
            results = {"bridge_project": "saved", "site_name": inputs.get("site_name", "")}
            save_run("bridge-project", inputs, results, folder, run_id)
        except Exception as err:
            self.log_error("%r", err)
            return self.send_error(500)
        self.send_response(303)
        self.send_header("Location", f"/runs/{run_id}")
        self.end_headers()

    def import_intake(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            content_type = self.headers.get("Content-Type", "")
            if not 0 < length <= 2 * 1024 * 1024 or not content_type.startswith("multipart/form-data;"):
                raise ValueError("Upload a single intake workbook under 2 MB.")
            message = BytesParser(policy=policy.default).parsebytes(
                b"Content-Type: " + content_type.encode("ascii") + b"\r\n\r\n" + self.rfile.read(length))
            parts = [part for part in message.iter_parts()
                     if part.get_param("name", header="content-disposition") == "workbook"]
            if len(parts) != 1:
                raise ValueError("Select one intake workbook.")
            payload = parts[0].get_payload(decode=True)
            inputs = read_intake(payload)
            project = inputs["project"]
            survey = review_intake_survey(inputs)
            survey_json = json.dumps(survey, indent=2, allow_nan=False)
            results = {
                "Project": project["name"], "Bridge type": project["bridge_type"],
                "Alignment": project["alignment"] or "Awaiting confirmation",
                "Cross-sections": len(inputs["cross_sections"]),
                "Longitudinal profiles": len(inputs["longitudinal_profiles"]),
                "Effective rate items": len(inputs["effective_rates"]),
                "Cross-sections ending below HFL": sum(
                    row["status"] == "survey_truncated" for row in survey["cross_sections"].values()
                ),
            }
            if project["estimate_date"]:
                results["Rates as of"] = project["estimate_date"]
        except (ValueError, TypeError, UnicodeError, ArithmeticError) as error:
            return self.send_error(400, explain=str(error))
        run_id = uuid4().hex
        folder = RUNS / run_id
        try:
            folder.mkdir(parents=True)
            (folder / "project-intake.xlsx").write_bytes(payload)
            (folder / "survey-review.json").write_text(survey_json, encoding="utf-8")
            save_run("intake", inputs, results, folder, run_id)
        except (OSError, sqlite3.Error) as error:
            self.log_error("%r", error)
            return self.send_error(500, "The intake could not be saved. See the console log.")
        self.send_response(303)
        self.send_header("Location", f"/runs/{run_id}")
        self.end_headers()

    def download(self, folder, name):
        if name not in ARTIFACTS or not (folder / name).is_file():
            return self.send_error(404)
        return self.send_download(name, (folder / name).read_bytes())

    def send_download(self, name, payload):
        inline = name.endswith((".svg", ".html"))
        disposition = "inline" if inline else "attachment"
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(name)[0] or "application/octet-stream")
        self.send_header("Content-Disposition", f'{disposition}; filename="{name}"')
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def serve_favicon(self):
        self.send_response(204)
        self.send_header("Cache-Control", "public, max-age=86400")
        self.end_headers()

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
        if kind == "intake":
            questions = review_questions(inputs)
            if results.get("Cross-sections ending below HFL"):
                questions.append("Can the cross-section survey be extended beyond both edges of the flood level?")
            prompts = "".join(f"<li>{escape(question)}</li>" for question in questions)
            result_html += (
                '<section><h2>Design readiness</h2><p>Intake saved. The workbook replay uses archived project '
                'cases. Survey, alignment and abutment inputs still need verified design bindings for new projects.</p>'
                f'{f"<ul>{prompts}</ul>" if prompts else ""}</section>'
            )
            source = inputs["project"]
            if source["alignment"] and (source["alignment"] != "Skew" or source["skew_deg"] is not None):
                trial_fields = "".join(
                    number_input(name, GEOMETRY_LABELS[name],
                                 source["deck_m"] if name == "deck" and source["deck_m"] is not None else "",
                                 True)
                    for name in INTAKE_TRIAL_FIELDS
                )
                result_html += (
                    '<section><h2>Schematic geometry from intake</h2>'
                    '<p>Deck width, HFL and alignment come from this saved intake. Enter the trial dimensions '
                    'for a scheme drawing and nominal slab quantity.</p>'
                    f'<form action="/geometry" method="post"><input type="hidden" name="intake_run" '
                    f'value="{route.rsplit("/", 1)[1]}"><div class="grid">{trial_fields}</div>'
                    '<button>Save schematic geometry</button></form></section>'
                )
        sample_links = "".join(
            f"<h3>{label}</h3><ul>{links(SAMPLE_RUNS / key, '/samples/' + key)}</ul>"
            for key, label in SAMPLE_LABELS.items()
            if (SAMPLE_RUNS / key / ("takeoff-summary.json" if key == "takeoff-demo" else "audit.json")).is_file()
        )
        with closing(database()) as db:
            history = db.execute(
                "SELECT id, kind, inputs FROM project_runs ORDER BY rowid DESC LIMIT 12"
            ).fetchall()
            intakes = db.execute(
                "SELECT id, inputs FROM project_runs WHERE kind='intake' ORDER BY rowid DESC"
            ).fetchall()
            geometry_runs = db.execute(
                "SELECT id, kind, inputs, json_extract(results, '$.drawing_geometry') FROM project_runs "
                "WHERE kind='geometry' OR (kind='legacy' AND json_type(results, '$.drawing_geometry')='object') "
                "ORDER BY rowid DESC"
            ).fetchall()
        rate_options = "".join(
            f'<option value="{run_id}">{escape(record["project"]["name"])} | '
            f'{escape(record["project"]["estimate_date"])}</option>'
            for run_id, data in intakes if (record := json.loads(data))["effective_rates"]
        )
        deck_options = []
        for run_id, run_kind, saved_inputs, saved_drawing in geometry_runs:
            project_inputs = json.loads(saved_inputs)
            deck, _ = deck_from_run(run_kind, project_inputs, json.loads(saved_drawing) if saved_drawing else None,
                                    run_id)
            name = "Preliminary geometry" if run_kind == "geometry" else CASE_LABELS[project_inputs["case"]]
            label = f"{name} | {deck['n']:g} spans × {deck['span']:g} m | {deck['width']:g} m wide"
            deck_options.append(f'<option value="{run_id}">{escape(label)}</option>')
        history_links = []
        for run_id, run_kind, data in history:
            project_inputs = json.loads(data)
            if run_kind == "geometry":
                label = f"Geometry | {project_inputs['n']:g} spans, {project_inputs['skew']:g}° skew"
            elif run_kind == "takeoff":
                label = f"Takeoff | {project_inputs['project']}"
            elif run_kind == "intake":
                label = f"Intake | {project_inputs['project']['name']}"
            elif run_kind == "bridge-project":
                label = project_inputs.get("site_name") or "Bridge project"
            elif run_kind == "legacy":
                label = CASE_LABELS[project_inputs["case"]]
                if "hfl" in project_inputs:
                    label += f" | HFL {project_inputs['hfl']:g} m"
            else:
                continue
            history_links.append(f'<li><a href="/runs/{run_id}">{escape(label)}</a></li>')
        takeoff_text = escape(json.dumps(inputs, indent=2)) if kind == "takeoff" else ""
        options_link = (' · <a href="/som-options/index.html">SOM flood-level options</a>'
                        if (SOM_OPTIONS / "index.html").is_file() else "")
        issue_link = (' · <a href="/bedach-issue/index.html">BEDACH drawing issue check</a>'
                      if (BEDACH_ISSUE / "index.html").is_file() else "")
        signoff = release_state()
        elevation = PUBLIC_ASSETS / "hero" / "som-kherwara-elevation.svg"
        pressure = PUBLIC_ASSETS / "drawings" / "bearing-pressure.svg"
        cap_plate = PUBLIC_ASSETS / "drawings" / "pier-cap.svg"
        footing_plate = PUBLIC_ASSETS / "drawings" / "abutment-footing-reinf.svg"
        bbs_plate = PUBLIC_ASSETS / "drawings" / "bar-bending-schedule.html"
        plates = []
        if elevation.is_file():
            plates.append(
                '<figure><img class="plate linework" src="/assets/hero/som-kherwara-elevation.svg" '
                'alt="Elevation of the SOM Kherwara submersible bridge: twelve spans at 8.80 metre centres, '
                '105.6 metres overall, HFL 100.600.">'
                '<figcaption>SOM River, Kherwara — 12 spans at 8.800 m c/c. Schematic from workbook '
                'dimensions. PRELIMINARY — REVIEW BUILD. Not for construction.</figcaption></figure>'
            )
        if pressure.is_file():
            plates.append(
                '<figure><img class="plate linework" src="/assets/drawings/bearing-pressure.svg" '
                'alt="Abutment footing bearing-pressure diagram, q max 160.06 kN/m², eccentricity 0.380 m.">'
                '<figcaption>Abutment edge pressure 160.06 kN/m² from STABILITY CHECK ABUTMENT F101, '
                'with the 3.60 / 3.80 / 4.20 m width conflict marked. PRELIMINARY — REVIEW BUILD.</figcaption></figure>'
            )
        extra_drawings = []
        if cap_plate.is_file():
            extra_drawings.append('<li><a href="/assets/drawings/pier-cap.svg">Pier cap sheet (SVG)</a></li>')
        if footing_plate.is_file():
            extra_drawings.append(
                '<li><a href="/assets/drawings/abutment-footing-reinf.svg">Abutment footing reinforcement (SVG)</a></li>'
            )
        if bbs_plate.is_file():
            extra_drawings.append(
                '<li><a href="/assets/drawings/bar-bending-schedule.html">Bar bending schedule table</a></li>'
            )
        drawing_list = f'<ul>{"".join(extra_drawings)}</ul>' if extra_drawings else ""
        plate_html = "".join(plates)

        def sample_button(key, artifact, label, css="btn btn-outline"):
            if artifact in ARTIFACTS and (SAMPLE_RUNS / key / artifact).is_file():
                return f'<a class="{css}" href="/samples/{key}/{artifact}">{label}</a>'
            return ""

        sample_outputs = "".join((
            sample_button("som", "design-report.pdf", "SOM report (PDF)"),
            sample_button("sirval", "design-report.pdf", "SIRVAL report (PDF)"),
            sample_button("bedach-high", "design-report.pdf", "BEDACH HL (PDF)"),
            sample_button("som", "plan.svg", "SOM plan (SVG)"),
        ))
        hero_sample = sample_button("som", "design-report.pdf", "SOM sample report")

        body = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RAJ-DESIGN</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#eef3f5;color:#173449;font:16px system-ui,sans-serif}}
header{{background:linear-gradient(135deg,#0d2d3f 0%,#1a5068 60%,#156d73 100%);color:white;padding:28px max(24px,calc((100% - 1080px)/2))}}
header .sub{{display:flex;gap:32px;flex-wrap:wrap;margin-top:16px}}
header .kpi{{text-align:center;background:rgba(255,255,255,.12);border-radius:8px;padding:12px 20px;min-width:110px}}
header .kpi .n{{font-size:32px;font-weight:700;line-height:1}} header .kpi .l{{font-size:11px;text-transform:uppercase;letter-spacing:.06em;opacity:.85;margin-top:3px}}
h1{{font-size:30px;margin:0 0 4px;letter-spacing:-.01em}} header p{{margin:.3em 0 0;color:#cce6ef;font-size:15px}}
main{{max-width:1128px;padding:24px;margin:auto}}
.panels{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;margin:0 0 20px}}
section{{background:white;border:1px solid #cfdee5;padding:22px;border-radius:8px}}
h2{{margin:0 0 10px;font-size:20px;color:#0d2d3f}} h3{{margin:14px 0 6px;font-size:16px;color:#156d73}}
.bar-wrap{{background:#e3edf2;border-radius:4px;height:12px;margin:4px 0 10px;overflow:hidden}}
.bar{{height:100%;border-radius:4px;background:linear-gradient(90deg,#156d73,#1f9ea8)}}
.chip{{display:inline-block;border-radius:12px;padding:2px 10px;font-size:12px;font-weight:600;margin:2px}}
.green{{background:#d4f4e8;color:#0a6e3f}} .amber{{background:#fff3cd;color:#7a5a00}} .red{{background:#fde8e8;color:#8b1a1a}}
table{{width:100%;border-collapse:collapse;font-size:14px}} th,td{{text-align:left;padding:5px 12px 5px 0;border-bottom:1px solid #e5edf1}}
th{{color:#156d73;font-weight:600}} code{{background:#eef3f5;padding:1px 5px;border-radius:3px;font-size:13px}}
a{{color:#0b647c;text-decoration:none}} a:hover{{text-decoration:underline}}
form label{{display:block;margin:10px 0;font-size:14px;color:#0c3a4e}}
input,select,textarea{{font:inherit;width:100%;margin-top:4px;padding:7px 9px;border:1px solid #b9d2dc;border-radius:6px;background:#fff;box-sizing:border-box}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px 18px;align-items:end;margin:10px 0}}
.grid label{{margin:0}}
button{{font:600 14px system-ui;padding:9px 18px;border:0;border-radius:6px;background:#146579;color:#fff;cursor:pointer}}
button[type=button]{{background:#e3edf2;color:#0d2d3f}}
button:disabled{{opacity:.6;cursor:default}}
.action-row{{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}}
.btn{{display:inline-block;border-radius:6px;padding:9px 18px;font:600 14px system-ui;cursor:pointer;border:0;text-decoration:none}}
.btn-primary{{background:#146579;color:white}} .btn-outline{{background:white;border:1.5px solid #146579;color:#146579}}
.disclaimer{{background:#fff8e1;border-left:4px solid #f5a623;padding:10px 14px;border-radius:0 6px 6px 0;font-size:13px;color:#6b4c00}}
.hint{{font-size:13px;color:#3c5a54;background:#f2f8fa;border-radius:6px;padding:8px 12px}}
.plate{{display:block;width:100%;height:auto}}
.linework{{mix-blend-mode:multiply}}
figure{{margin:0 0 16px}} figcaption{{font-size:13px;color:#3c5a54;margin-top:6px}}
</style>
<header>
  <h1>RAJ-DESIGN</h1>
  <p>Offline bridge design review and workbook replay &nbsp;·&nbsp; Rajasthan PWD methodology &nbsp;·&nbsp; v1.0 (review build)</p>
  <div class="sub">
    <div class="kpi"><div class="n">0/7</div><div class="l">Release gates accepted</div></div>
    <div class="kpi"><div class="n">{signoff["closed"]}/{signoff["total"]}</div><div class="l">Reviewer dispositions recorded</div></div>
    <div class="kpi"><div class="n">{"yes" if signoff["construction_ready"] else "no"}</div><div class="l">Construction-ready</div></div>
  </div>
</header>
<main>
{result_html}
<div class="disclaimer">⚠ Engineering review required before construction use. All outputs are for review only. See <a href="/review-gate">Release acceptance</a>. A conflict closes only when a qualified reviewer records a disposition; the software never records one itself.</div>
<div style="margin:16px 0 0" class="action-row">
  <a class="btn btn-primary" href="#workspace">Open project workspace →</a>
  <a class="btn btn-outline" href="/casebook">Design casebook</a>
  <a class="btn btn-outline" href="/word-archive">Bridge archive benchmarks</a>
  <a class="btn btn-outline" href="/conflicts">Engineering decisions</a>
  <a class="btn btn-outline" href="/review-gate">Release checklist</a>
  <a class="btn btn-outline" href="/composition">Applicable worksheets</a>
  {hero_sample}
</div>

<section>
  <h2>Workbook geometry plates</h2>
  <p>Exact SVG from archived span arithmetic. Image generation is not used for counts. PRELIMINARY — REVIEW BUILD.</p>
  {plate_html if plate_html else "<p>Elevation and pressure plates are not in deploy/public/assets yet.</p>"}
  {drawing_list}
</section>

<div class="panels" style="margin-top:20px">

<section>
  <h2>Release gates</h2>
  <p>All seven gates remain open. See the <a href="/review-gate">criteria for acceptance</a>.</p>
</section>

<section>
  <h2>Source workbooks</h2>
  <table>
    <tr><th>Bridge</th><th>Type</th><th>Spans</th><th>Formulas</th></tr>
    <tr><td>SOM River Kherwara</td><td>Submersible</td><td>12 × 8.80 m</td><td>2,295 ✅</td></tr>
    <tr><td>SIRVAL River</td><td>High-level</td><td>8 × 11.20 m</td><td>576 ✅</td></tr>
    <tr><td>BEDACH high-level</td><td>Skew</td><td>See workbook and audit</td><td>825</td></tr>
    <tr><td>BEDACH submersible</td><td>Skew</td><td>See workbook and audit</td><td>253</td></tr>
    <tr><td>Larathi SOM River</td><td>Submersible</td><td>11 × 8.80 m</td><td>Validation ✅</td></tr>
  </table>
  <p style="margin-top:10px;font-size:13px">See each calculation audit for reconstructed links and unresolved evidence.</p>
</section>

<section>
  <h2>Engineering decisions</h2>
  <p>Eight recorded choices await independent engineering review. <a href="/conflicts">View full record →</a></p>
  <table>
    <tr><th>Conflict</th><th>Recorded selection or basis</th></tr>
    <tr><td>SIRVAL span</td><td>11.20 m c/c (stability worksheet)</td></tr>
    <tr><td>SOM discharge</td><td>899.93 m³/s (Manning, cell C35)</td></tr>
    <tr><td>Anchorage coefficient</td><td>0.785 (legacy worksheet basis)</td></tr>
    <tr><td>Pier pressure deduction</td><td>−12 kN/m² = net subgrade stress</td></tr>
    <tr><td>Shear conclusion</td><td>Compare active shear stress with the worksheet limit</td></tr>
    <tr><td>Footing width</td><td>3.80 m (pier plan + archived drawing)</td></tr>
    <tr><td>Estimate total</td><td>General abstract governs</td></tr>
    <tr><td>Design code</td><td>IRC:21-1987 / IRC:6-1966 / IRC:78-1983</td></tr>
  </table>
</section>

<section>
  <h2>Key calculated values (SOM baseline)</h2>
  <table>
    <tr><th>Quantity</th><th>Value</th><th>Source cell</th></tr>
    <tr><td>HFL</td><td>100.60 m RL</td><td>HYDRAULICS!F4</td></tr>
    <tr><td>Discharge</td><td>899.93 m³/s</td><td>HYDRAULICS!C35</td></tr>
    <tr><td>Mean scour</td><td>5.82 m</td><td>afflux calculation!B33</td></tr>
    <tr><td>Pier peak pressure</td><td>137.30 kN/m² (net)</td><td>STABILITY CHECK!D279</td></tr>
    <tr><td>Abutment peak pressure</td><td>160.06 kN/m²</td><td>STABILITY CHECK ABUT!F100</td></tr>
    <tr><td>SBC</td><td>200 kN/m²</td><td>STABILITY CHECK!E17</td></tr>
    <tr><td>Live load reaction</td><td>788.27 kN</td><td>LL-ABSTRACT!K2</td></tr>
    <tr><td>Deck concrete</td><td>665.28 m³</td><td>12 × 8.8 × 8.4 × 0.75</td></tr>
  </table>
</section>

<section>
  <h2>Chitorgarh PWD reference</h2>
  <h3>Berruch Bridge (12-span, 30° skew)</h3>
  <table>
    <tr><th>Item</th><th>Qty</th><th>Rate (₹)</th></tr>
    <tr><td>PCC foundation M-15</td><td>1,213.74 m³</td><td>3,863/m³</td></tr>
    <tr><td>RCC substructure M-25</td><td>1,639.77 m³</td><td>4,596/m³</td></tr>
    <tr><td>Deck slab</td><td>1,646.295 m³</td><td>5,625/m³</td></tr>
    <tr><td>Steel in substructure</td><td>186.65 t</td><td>85,000/t</td></tr>
  </table>
  <h3>Viroli Bridge (6-span, square)</h3>
  <table>
    <tr><td>RCC substructure</td><td>759.12 m³</td><td>4,596/m³</td></tr>
    <tr><td>Deck slab</td><td>719.17 m³</td><td>5,625/m³</td></tr>
    <tr><td>Footing shear τ</td><td colspan="2">0.06 N/mm² &lt; 0.23 (FOOTING REINFORCEMEN.pdf)</td></tr>
  </table>
  <p style="font-size:13px;margin-top:8px">Source: Intali BHadsoda New.xlsx (latest base estimate).
  <a href="/chitorgarh">Open the Chitorgarh reference</a> · <a href="/chitorgarh.json">JSON</a></p>
</section>

<section>
  <h2>Sample outputs</h2>
  {sample_links if sample_links else '<p>Generate a run first to see downloads here.</p>'}
  {f'<div class="action-row" style="margin-top:12px">{sample_outputs}</div>' if sample_outputs else ''}
</section>

</div>

<section style="background:#f7fbfc;border:1.5px solid #b0d4de">
  <h2>What closes the release gate?</h2>
  <p>Review the full gate criteria before releasing V1.0.</p>
  <ol>
    <li><span class="chip amber">Open</span> <strong>Verified annexures</strong> — Geotechnical investigation report and original signed drawings must be attached.</li>
    <li><span class="chip amber">Open</span> <strong>Contemporary IRC profile</strong> — Applicability of IRC:112-2020 / IRC:6-2017 for this project requires owner decision.</li>
    <li><span class="chip amber">Open</span> <strong>Signed detail drawings</strong> — CAD-verified pier, abutment and reinforcement drawings with engineer's stamp.</li>
    <li><span class="chip amber">Open</span> <strong>Mode C governing checks</strong> — Span optimisation is blocked until all structural checks can be fully evaluated.</li>
    <li><span class="chip red">Required</span> <strong>Independent qualified review</strong> — Record the reviewing bridge engineer's decision in the <a href="/review-gate">release checklist</a>.</li>
  </ol>
</section>

<div id="workspace">
<section><h2>Abutment design query</h2>
<form id="abutment-query-form">
<p>Submit your question with the data you have, or load a synthetic example to see the required entries.</p>
<label>Project name<input name="project" maxlength="100"></label>
<label>Design query<textarea name="query" rows="3" maxlength="2000" required></textarea></label>
<label>Abutment type<select name="abutment_type"><option value="">Undecided</option>
<option value="cantilever">Cantilever</option><option value="gravity">Gravity</option></select></label>
<label>Archive reference<select name="reference_case"><option value="">None selected</option>
<option value="som">SOM</option><option value="bedach">BEDACH dispatch</option></select></label>
<div class="grid">{''.join(number_input(key, label) for key, label in FOOTING_INPUTS.items())}</div>
<label>Measured estimate JSON (optional)<textarea name="takeoff" rows="4"></textarea></label>
<p><button type="submit">Generate review PDF</button>
<button id="abutment-query-example" type="button">Load synthetic example</button></p>
<p id="abutment-query-status" role="status"></p><ul id="abutment-query-results"></ul>
</form></section>
<script>
const abutmentQuery = document.querySelector("#abutment-query-form");
document.querySelector("#abutment-query-example").addEventListener("click", () => {{
  const fields = {{
    project: "Synthetic cantilever trial",
    query: "Check this illustrative footing and price the measured concrete.",
    abutment_type: "cantilever", compression_kn: 1200, width_m: 4, length_m: 5,
    moment_x_knm: 30, moment_y_knm: 45, sbc_kpa: 200
  }};
  for (const [name, value] of Object.entries(fields)) abutmentQuery.elements.namedItem(name).value = value;
  abutmentQuery.elements.namedItem("takeoff").value = JSON.stringify({{
    project: fields.project, currency: "INR", rate_basis: "Synthetic example",
    volumes: [{{item: "C-1", description: "Footing concrete", reference: "Synthetic drawing F-1",
      count: 1, length_m: 5, width_m: 4, depth_m: 0.5, rate_per_m3: 3000}}]
  }}, null, 2);
}});
abutmentQuery.addEventListener("submit", async event => {{
  event.preventDefault();
  const status = document.querySelector("#abutment-query-status");
  const results = document.querySelector("#abutment-query-results");
  results.replaceChildren();
  status.textContent = "Generating report…";
  const button = abutmentQuery.querySelector("button");
  button.disabled = true;
  try {{
    const data = Object.fromEntries(new FormData(abutmentQuery));
    const footing = {{}};
    for (const input of abutmentQuery.querySelectorAll('input[type="number"]')) {{
      if (data[input.name] !== "") footing[input.name] = Number(data[input.name]);
      delete data[input.name];
    }}
    data.footing = footing;
    data.takeoff = data.takeoff.trim() ? JSON.parse(data.takeoff) : null;
    const response = await fetch("/design-queries", {{method: "POST",
      headers: {{"Content-Type": "application/json"}}, body: JSON.stringify(data)}});
    if (!response.ok) throw Error("Check the submitted inputs and try again.");
    const answer = await response.json();
    status.textContent = answer.open_items.length ? "Draft saved. Inputs or checks are due." : "Trial and estimate saved for review.";
    for (const item of answer.open_items) {{
      const li = document.createElement("li");
      li.textContent = item;
      results.append(li);
    }}
    for (const [name, url] of Object.entries(answer.downloads)) {{
      const li = document.createElement("li");
      const link = document.createElement("a");
      link.textContent = name;
      link.href = url;
      li.append(link);
      results.append(li);
    }}
  }} catch (error) {{ status.textContent = error.message; }}
  finally {{ button.disabled = false; }}
}});
</script>
<nav aria-label="Project references"><p><a href="/casebook">Design casebook</a>{options_link}{issue_link}
 &middot; <a href="/review-gate">Release acceptance</a></p></nav>
<div style="margin-top:20px">
<section><h2>User Input sheet</h2>
<p><a href="/intake-template.xlsx">Download the User Input template</a></p>
<p>Fill the Project sheet and submit the file here. The app loads the design workbooks internally.
Add survey and rate entries in the supporting sheets when available.</p>
<p>Chittorgarh BEDACH seeds with archived rates:
<a href="/intake-seed/bedach-high.xlsx">High-level</a> ·
<a href="/intake-seed/bedach-submersible.xlsx">Submersible</a></p>
<form action="/intake" method="post" enctype="multipart/form-data">
<label>Completed User Input file<input type="file" name="workbook" accept=".xlsx" required></label>
<p><button>Validate and save project inputs</button></p></form></section>
<section><h2>Legacy workbook verification</h2>
<p>SOM accepts the mapped overrides below. Blank fields use source values. SIRVAL and BEDACH use source values.
All results require engineering review before construction.</p>
<form id="legacy-form" action="/legacy" method="post"><div class="grid">
<label>Bridge project<select name="case" id="legacy-case">{case_options}</select></label>
{legacy_fields}</div><p class="legacy-override-note" id="legacy-note" hidden></p>
<button>Run workbook verification</button></form></section>
<section><h2>Preliminary geometry</h2><p>Geometry inputs drive schematic drawings and deck concrete quantity.
The default dimensions use the SIRVAL preamble. Deck thickness is a trial input.</p>
<form action="/geometry" method="post"><div class="grid">{geometry_fields}</div>
<button>Calculate and save geometry</button></form></section>
<section><h2>Preliminary design checks</h2>
<form id="design-check-form">
<div class="grid"><label>Design mode<select name="mode">
<option value="verify">Trial verification</option>
<option value="governing">Governing structural checks</option>
<option value="composition">Applicable worksheet set</option>
<option value="propose">Dimension proposals</option>
<option value="sensitivity">Input sensitivity</option>
<option value="optimise">Span and cost screening</option>
</select></label></div>
<label>Design input JSON<textarea name="payload" rows="8" required></textarea></label>
<p><button type="button" id="design-example">Load example inputs</button>
<button type="submit">Run design check</button></p>
</form>
<p id="design-check-status" role="status"></p>
<p id="design-check-downloads" hidden></p>
<pre id="design-check-output" style="white-space:pre-wrap;overflow-wrap:anywhere" hidden></pre></section>
<section><h2>Measured BOQ and bar bending schedule</h2>
<p>Use measured dimensions, drawing references, supplied cut lengths, unit masses and optional rates.</p>
<form action="/takeoff" method="post"><label>Deck geometry
<select name="geometry_run"><option value="">Use measured quantities or inline geometry</option>{"".join(deck_options)}</select></label>
<p>To add concrete from a saved geometry run, select it and add a <code>deck</code> object with an <code>item</code>
and optional pricing to the takeoff JSON. The volume uses gross centre-to-centre dimensions.</p>
<label>Dated rate schedule
<select name="rate_intake"><option value="">Use rates entered in takeoff</option>{rate_options}</select></label>
<p>To apply a scheduled rate, enter its item code as <code>rate_item</code> on a measured line. Use m3 for volume items and kg for bars.</p>
<label>Takeoff project JSON
<textarea name="project_json" id="takeoff-json" rows="6" required>{takeoff_text}</textarea></label>
<p class="hint">Volume lines use <code>item, description, reference, count, length_m, width_m, depth_m</code>.
Bar lines use <code>member, mark, reference, count, diameter_mm, cut_length_mm, unit_mass_kg_m</code>.
Add optional <code>rate_per_m3</code> / <code>rate_per_kg</code>, a <code>rate_components</code> build-up, or a
<code>rate_item</code> code from a dated schedule.</p>
<p><button type="button" id="takeoff-example">Load example JSON</button>
<button>Calculate and save takeoff</button></p></form></section>
<section><h2>Open a project</h2>
<form action="/import" method="post"><div class="grid">
<label>Project type<select name="kind"><option value="legacy">Legacy workbook</option>
<option value="geometry">Preliminary geometry</option><option value="takeoff">Measured takeoff</option></select></label>
<label>Paste project JSON<textarea name="project_json" rows="3" required></textarea></label>
</div><button>Load inputs</button></form>
{f'<h3>Recent runs</h3><ul>{"".join(history_links)}</ul>' if history_links else ''}</section>
</div></div></main>
<script>
const checkForm = document.querySelector("#design-check-form");
const checkStatus = document.querySelector("#design-check-status");
const checkOutput = document.querySelector("#design-check-output");
const checkDownloads = document.querySelector("#design-check-downloads");
const exampleSite = {{hfl_m: 100.6, bed_level_m: 94, discharge_m3s: 900,
    road_width_m: 8.4, bridge_type: "submersible"}};
const examples = {{
    verify: {{hfl_m: 100.6, deck_level_m: 101.6, n_spans: 12, span_cc_m: 8.8}},
    governing: {{cap_shear: {{shear_kN: 120, width: 1600, depth: 1200, ast: 1500}},
        cap_flexure: {{moment_kNm: 150, width: 1600, depth: 1200, ast: 1500}}}},
    composition: {{bridge_type: "submersible", alignment: "skew",
        abutment_type: "cantilever_rc", include_estimate: true}},
    propose: exampleSite,
    sensitivity: {{project: {{deck_level_m: 101.6}}, parameter: "hfl_m", values: [100.6, 101]}},
    optimise: {{site: exampleSite, constraints: {{min_freeboard_m: .2, sbc_kpa: 200,
        min_span_m: 8, max_span_m: 14, rate_deck_m3: 5000, rate_pier_each: 500000}}}}
}};
document.querySelector("#design-example").addEventListener("click", () => {{
    checkForm.elements.payload.value = JSON.stringify(examples[checkForm.elements.mode.value], null, 2);
}});
checkForm.addEventListener("submit", async (event) => {{
    event.preventDefault();
    checkOutput.hidden = true;
    checkDownloads.hidden = true;
    checkDownloads.replaceChildren();
    const submit = event.submitter;
    submit.disabled = true;
    checkStatus.textContent = "Running preliminary check…";
    try {{
        const payload = JSON.parse(checkForm.elements.payload.value);
        if (checkForm.elements.mode.value === "verify" && payload && typeof payload === "object") {{
            payload.report_requested = true;
        }}
        const response = await fetch("/" + checkForm.elements.mode.value, {{
            method: "POST", headers: {{"Content-Type": "application/json"}}, body: JSON.stringify(payload)
        }});
        if (!response.ok) {{
            const page = new DOMParser().parseFromString(await response.text(), "text/html");
            throw new Error(page.body.textContent.trim());
        }}
        const result = await response.json();
        checkOutput.textContent = JSON.stringify(result, null, 2);
        if (result.downloads?.["verification.pdf"]) {{
            const pdfLink = document.createElement("a");
            pdfLink.href = result.downloads["verification.pdf"];
            pdfLink.textContent = "Download bridge verification PDF";
            checkDownloads.append(pdfLink);
            checkDownloads.hidden = false;
        }}
        checkOutput.hidden = false;
        checkStatus.textContent = "Preliminary result · Engineering review required";
    }} catch (error) {{
        checkStatus.textContent = error.message;
    }} finally {{
        submit.disabled = false;
    }}
}});
const legacyForm = document.querySelector("#legacy-form");
if (legacyForm) {{
    const legacyCase = document.querySelector("#legacy-case");
    const legacyNote = document.querySelector("#legacy-note");
    const legacyOverrides = ["hfl", "manning_n", "silt_factor", "sbc_t_m2", "rock_embedment"];
    const syncLegacyOverrides = () => {{
        const som = legacyCase.value === "som";
        legacyNote.hidden = som;
        legacyNote.textContent = som ? "" :
            "The selected case replays locked source inputs, so the override fields are cleared and ignored.";
        legacyOverrides.forEach((name) => {{
            const input = legacyForm.elements[name];
            if (!input) return;
            input.disabled = !som;
            if (!som) input.value = "";
        }});
    }};
    legacyCase.addEventListener("change", syncLegacyOverrides);
    syncLegacyOverrides();
    legacyForm.addEventListener("submit", () => {{
        const button = legacyForm.querySelector("button");
        if (button) {{
            button.disabled = true;
            button.textContent = "Running workbook verification…";
        }}
        legacyNote.hidden = false;
        legacyNote.textContent = "Replaying the source workbook. This can take up to a minute for SOM.";
    }});
}}
const takeoffButton = document.querySelector("#takeoff-example");
if (takeoffButton) {{
    const takeoffExample = {{
        project: "Example takeoff", currency: "INR", rate_basis: "Illustrative rates",
        volumes: [{{item: "V1", description: "Rectangular concrete block",
            reference: "Example dimensions", count: 2, length_m: 3, width_m: 2,
            depth_m: 0.5, rate_per_m3: 100}}],
        bars: [{{member: "Example member", mark: "B1", reference: "Example drawing ref",
            count: 4, diameter_mm: 12, cut_length_mm: 2500, unit_mass_kg_m: 0.888,
            rate_per_kg: 50}}]
    }};
    takeoffButton.addEventListener("click", () => {{
        document.querySelector("#takeoff-json").value = JSON.stringify(takeoffExample, null, 2);
    }});
}}
</script></html>"""
        self.respond(body, "text/html")

    def respond(self, body, media_type):
        content = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", f"{media_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def send_error(self, code, message=None, explain=None):
        short, long = self.responses.get(code, ("Error", "Error"))
        message = message or short
        detail = (explain or long).strip()
        if detail and not detail.endswith((".", "!", "?")):
            detail += "."
        body = (
            '<!doctype html><html lang="en"><meta charset="utf-8">'
            f"<title>{code} {escape(message)}</title>"
            "<style>body{font:16px system-ui;max-width:42rem;margin:3rem auto;padding:0 1.2rem;color:#173449}"
            "h1{font-size:20px;margin:0 0 8px}a{color:#0b647c}</style>"
            f"<main><h1>{code} — {escape(message)}</h1><p>{escape(detail)}</p>"
            '<p><a href="/">Back to the project workspace</a></p></main></html>'
        )
        encoded = body.encode("utf-8")
        self.send_response(code, message)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(encoded)


if __name__ == "__main__":
    print("Open http://127.0.0.1:8765", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
