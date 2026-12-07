"""Exercise browser form endpoints and downloads over the loopback interface."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import http.client
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from time import perf_counter
from unittest.mock import patch
from urllib.parse import urlencode

from pypdf import PdfReader
from io import BytesIO

import app
from design_query import IST
from test_intake import filled_template, packed


class TestHTTPServer(app.ThreadingHTTPServer):
    # Let in-flight requests finish before removing the temporary run directory.
    daemon_threads = False


def smoke(port, record):
    probes = (("/", 200, b"RAJ-DESIGN"), ("/intake-template.xlsx", 200, b"PK"),
              ("/runs/invalid/design-report.pdf", 404, b"404"))

    def probe(spec):
        path, expected_status, marker = spec
        start = perf_counter()
        client = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
        result = {"path": path, "expected_status": expected_status}
        try:
            client.request("GET", path)
            response = client.getresponse()
            result["status"] = response.status
            result["passed"] = response.status == expected_status and marker in response.read()
        except (OSError, http.client.HTTPException) as error:
            result.update(passed=False, error=str(error))
        finally:
            client.close()
        result["elapsed_ms"] = round((perf_counter() - start) * 1000, 2)
        return result

    with ThreadPoolExecutor(max_workers=3) as workers:
        results = list(workers.map(probe, probes * 3))
    (record / "output" / "smoke.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    failures = [result for result in results if not result["passed"]]
    if failures:
        raise AssertionError(f"Loopback smoke failed. See {record}: {failures}")
    print(f"Loopback smoke passed: {len(results)} requests. Evidence: {record}")


def verify(*, smoke_only=False):
    record = None
    if smoke_only:
        stamp = datetime.now(IST).strftime("%Y-%m-%d_%H%M%S_IST_windows-load-smoke")
        record = app.ROOT / "outputs" / stamp
        (record / "input").mkdir(parents=True)
        (record / "output").mkdir()
        (record / "input" / "command.txt").write_text("python -B verify_http.py --smoke\n", encoding="utf-8")
    scratch = app.ROOT / "output"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="http-test-", dir=scratch) as directory:
        root = Path(directory)
        with patch.object(app, "PROJECT_DB", root / "projects.sqlite"), patch.object(app, "RUNS", root / "projects"):
            with TestHTTPServer(("127.0.0.1", 0), app.Handler) as server:
                thread = Thread(target=server.serve_forever)
                thread.start()
                client = None
                try:
                    if smoke_only:
                        return smoke(server.server_port, record)
                    client = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=300)
                    check_routes(client)
                finally:
                    if client is not None:
                        client.close()
                    server.shutdown()
                    thread.join()


def check_intake(client, request):
    status, _, content = request("GET", "/intake-template.xlsx")
    assert status == 200 and content.startswith(b"PK")
    for case in ("bedach-high", "bedach-submersible"):
        status, _, content = request("GET", f"/intake-seed/{case}.xlsx")
        assert status == 200 and content.startswith(b"PK")
    def upload(workbook):
        boundary = b"raj-intake-test-boundary"
        body = (b"--" + boundary + b'\r\nContent-Disposition: form-data; name="workbook"; '
                b'filename="intake.xlsx"\r\nContent-Type: application/octet-stream\r\n\r\n'
                + workbook + b"\r\n--" + boundary + b"--\r\n")
        client.request("POST", "/intake", body, {
            "Content-Type": "multipart/form-data; boundary=" + boundary.decode("ascii"),
        })
        response = client.getresponse()
        route = response.getheader("Location")
        message = response.read()
        assert response.status == 303, message.decode("utf-8", errors="replace")
        return route

    workbook = packed(filled_template())
    route = upload(workbook)
    status, _, page = request("GET", route)
    assert status == 200 and b"Design readiness" in page and b"skew angle" in page
    status, _, saved = request("GET", route + "/project-intake.xlsx")
    assert status == 200 and saved == workbook
    status, _, saved = request("GET", route + "/project.json")
    assert status == 200 and json.loads(saved)["effective_rates"][0]["unit_rate"] == 90
    status, _, saved = request("GET", route + "/survey-review.json")
    assert status == 200
    survey = json.loads(saved)
    assert survey["cross_sections"]["River"]["surveyed_flow_area_m2"] == 22.0
    assert survey["cross_sections"]["River"]["status"] == "survey_truncated"
    assert survey["cross_sections"]["River"]["hydraulic_radius_m"] is None
    assert survey["longitudinal_profiles"]["River"]["end_to_end_grade_percent"] == -6.25
    takeoff = {"project": "Test bridge", "currency": "INR", "volumes": [
        {"item": "X", "description": "Concrete", "reference": "D1", "count": 1,
         "length_m": 2, "width_m": 2, "depth_m": 1, "rate_item": "C01"}
    ]}
    status, destination, _ = request("POST", "/takeoff", {
        "project_json": json.dumps(takeoff), "rate_intake": route.rsplit("/", 1)[1],
    })
    assert status == 303
    status, _, summary = request("GET", destination + "/takeoff-summary.json")
    assert status == 200 and json.loads(summary)["Total"] == "360.00"

    takeoff["volumes"].append({**takeoff["volumes"][0], "item": "Y", "rate_item": "MISSING"})
    status, destination, _ = request("POST", "/takeoff", {
        "project_json": json.dumps(takeoff), "rate_intake": route.rsplit("/", 1)[1],
    })
    assert status == 303
    status, _, summary = request("GET", destination + "/takeoff-summary.json")
    partial = json.loads(summary)
    assert status == 200 and partial["Total"] is None and partial["Priced subtotal"] == "360.00"
    assert partial["Unavailable scheduled rates"][0]["line"] == "Y"
    status, _, provenance = request("GET", destination + "/takeoff-provenance.json")
    assert status == 200 and json.loads(provenance)["submitted"] == takeoff

    trial = {"n": 3, "span": 11, "pier": 1.2, "thickness": 0.75, "deck": 102}
    status, _, _ = request("POST", "/geometry", {**trial, "intake_run": route.rsplit("/", 1)[1]})
    assert status == 400
    workbook = filled_template()
    workbook["Project"]["B11"] = 20
    route = upload(packed(workbook))
    intake_id = route.rsplit("/", 1)[1]
    status, _, page = request("GET", route)
    assert status == 200 and b"Schematic geometry from intake" in page
    status, destination, _ = request("POST", "/geometry", {
        **trial, "intake_run": intake_id, "width": 999, "hfl": 999, "skew": 0,
    })
    assert status == 303
    status, _, saved = request("GET", destination + "/project.json")
    assert status == 200
    schematic = json.loads(saved)
    assert (schematic["width"], schematic["hfl"], schematic["skew"]) == (8.4, 100.5, 20)
    status, _, saved = request("GET", destination + "/intake-geometry.json")
    assert status == 200 and json.loads(saved)["intake_run"] == intake_id
    status, _, drawing = request("GET", destination + "/elevation.dxf")
    assert status == 200 and b"AC1027" in drawing

    workbook = filled_template()
    for name in ("Cross-sections", "L-section", "Unit Rates"):
        del workbook[name]
    route = upload(packed(workbook))
    status, _, page = request("GET", route)
    assert status == 200 and b"provide the river cross-section survey" in page
    status, _, saved = request("GET", route + "/project.json")
    assert status == 200 and json.loads(saved)["cross_sections"] == {}


def check_routes(client):
    def request(method, path, fields=None):
        client.request(method, path, urlencode(fields) if fields else None,
                       {"Content-Type": "application/x-www-form-urlencoded"} if fields else {})
        response = client.getresponse()
        return response.status, response.getheader("Location"), response.read()

    status, _, content = request("GET", "/")
    assert status == 200 and b"SIRVAL high-level" in content and b"BEDACH high-level skew" in content
    assert b'href="/casebook"' in content
    assert b'href="/review-gate"' in content
    assert b'href="#workspace"' in content and b'id="workspace"' in content
    assert b"Conflicts closed" not in content and b"89%" not in content
    assert b"Reviewer dispositions recorded" in content
    assert b'id="design-check-form"' in content
    assert b"/assets/hero/som-kherwara-elevation.svg" in content
    assert "PRELIMINARY" in content.decode("utf-8") and "REVIEW BUILD" in content.decode("utf-8")
    status, _, content = request("GET", "/assets/hero/som-kherwara-elevation.svg")
    assert status == 200 and b"<svg" in content and b"8.800" in content
    status, _, _ = request("GET", "/assets/../index.html")
    assert status == 404
    status, _, content = request("GET", "/signoff.json")
    signoff = json.loads(content)
    assert status == 200 and signoff["closed"] == 0 and signoff["total"] == 8
    assert signoff["construction_ready"] is False
    status, _, content = request("GET", "/review-gate")
    assert status == 200 and b"How to process V1.0 acceptance" in content
    status, _, content = request("GET", "/chitorgarh.json")
    assert status == 200 and b"Berruch" in content and b"Viroli" in content
    status, _, content = request("GET", "/chitorgarh")
    assert status == 200 and b"1,646.295" in content and b"85,000" in content
    status, _, content = request("GET", "/conflicts")
    assert status == 200 and b"Owner binding" in content and b"Independent review" in content
    status, _, content = request("GET", "/conflicts.json")
    assert status == 200
    conflicts = json.loads(content)
    assert len(conflicts) == 8 and all(
        item["status"] == "open" and item["decision_status"] == "owner_bound" for item in conflicts
    )
    assert all(item["owner_binding"]["construction"] == "not certified" for item in conflicts)
    check_intake(client, request)
    client.request("POST", "/verify", json.dumps({"alignment": "skew", "skew_deg": 20}),
                   {"Content-Type": "application/json"})
    response = client.getresponse()
    assert response.status == 200
    verification = json.loads(response.read())
    assert not verification["all_pass"]
    assert any(item["name"] == "Structural effects of skew" and item["status"] == "withheld"
               for item in verification["checks"])
    status, _, content = request("GET", "/casebook")
    assert status == 200 and b"Design casebook" in content and b"FOOTING DESIGN!E56" in content
    status, _, content = request("GET", "/casebook.json")
    assert status == 200
    cases = {item["case"]: item for item in json.loads(content)}
    assert len(cases) == 4 and all(len(item["sha256"]) == 64 for item in cases.values())
    som = {item["reference"]: item for item in cases["SOM submersible"]["readings"]}
    assert som["STABILITY CHECK FOR PIER!E8"]["value"] == 100.6
    stress = som["FOOTING DESIGN!E56"]
    assert stress["unit"] == "kN/m²" and stress["unit_reference"] == "FOOTING DESIGN!F56"

    def post_json(path, value):
        client.request("POST", path, json.dumps(value), {"Content-Type": "application/json"})
        response = client.getresponse()
        return response.status, response.getheader("Location"), response.read()

    site = {"hfl_m": 100.6, "bed_level_m": 94, "discharge_m3s": 900,
            "road_width_m": 8.4, "bridge_type": "submersible"}
    status, _, content = post_json("/propose", site)
    proposal = json.loads(content)
    assert status == 200 and proposal["proposals"] and proposal["review_required"]
    status, _, content = post_json("/optimise", {
        "site": site, "constraints": {"min_freeboard_m": .2, "sbc_kpa": 200,
                                      "min_span_m": 8, "max_span_m": 14,
                                      "rate_deck_m3": 5000, "rate_pier_each": 500000},
    })
    sweep = json.loads(content)
    assert status == 200 and sweep["candidates"] and sweep["status"] == "blocked" and sweep["optimal"] is None
    status, _, content = post_json("/sensitivity", {
        "project": {"deck_level_m": 101.6}, "parameter": "hfl_m", "values": [100.6, 101.0],
    })
    assert status == 200
    assert [row["deck_above_hfl_m"] for row in json.loads(content)["results"]] == [1, .6]

    status, _, content = post_json("/governing", {
        "cap_shear": {"shear_kN": 120.0, "width": 1600.0, "depth": 1200.0, "ast": 1500.0},
    })
    governing = json.loads(content)
    assert status == 200 and governing["governing"]["verdict"] == "OK"
    assert "Not certified" in governing["basis"]
    status, _, content = request("GET", "/composition?bridge_type=submersible&alignment=square&abutment_type=wall")
    composition = json.loads(content)
    assert status == 200 and "HYDRAULICS" in {row["name"] for row in composition["selected"]}
    assert "CAN-ABUTMENT FOOTING DESIGN" not in {row["name"] for row in composition["selected"]}
    status, _, content = post_json("/composition", {
        "bridge_type": "submersible", "alignment": "skew",
        "abutment_type": "cantilever_rc", "include_estimate": True,
    })
    composition = json.loads(content)
    assert status == 200 and "Tech Report" in {row["name"] for row in composition["selected"]}
    for path in ("/verify", "/propose", "/optimise", "/sensitivity", "/bridge-project", "/governing", "/composition"):
        status, _, _ = post_json(path, [])
        assert status == 400, path
    status, _, _ = post_json("/verify", {"hfl_m": float("nan")})
    assert status == 400
    status, route, _ = post_json("/bridge-project", {"site_name": "Saved structural project"})
    assert status == 303
    status, _, content = request("GET", route)
    assert status == 200 and b"Saved structural project" in content
    status, _, content = request("GET", "/")
    assert status == 200 and b"Saved structural project" in content

    if (app.BEDACH_ISSUE / "index.html").is_file():
        status, _, content = request("GET", "/bedach-issue/index.html")
        assert status == 200 and b"Support spacing differs by 0.400 m" in content
        status, _, content = request("GET", "/bedach-issue/issue.json")
        issue = json.loads(content)
        assert status == 200 and issue["status"] == "engineering_review_required"
        assert len(issue["documents"]) == 8 and len(issue["details"]) == 4
        status, _, content = request("GET", "/bedach-issue/evidence/arrangement.pdf")
        assert status == 200 and content.startswith(b"%PDF")
        status, _, _ = request("GET", "/bedach-issue/../../README.md")
        assert status == 404

    geometry = json.loads(Path("samples/skew25/project.json").read_text())
    status, route, _ = request("POST", "/geometry", geometry)
    assert status == 303
    status, _, content = request("GET", route)
    assert status == 200 and b"<h2>Saved run</h2>" in content and b"8.5881" in content
    assert f'href="{route}/elevation.dxf"'.encode() in content
    status, _, content = request("GET", f"{route}/project.json")
    assert status == 200 and json.loads(content)["skew"] == 25
    status, opened, _ = request("POST", "/import", {"kind": "geometry", "project_json": content})
    assert status == 303 and opened.startswith("/import/")
    status, _, content = request("GET", opened)
    assert status == 200 and b'name="skew" value="25.0"' in content
    status, _, _ = request("GET", "/import/" + "0" * 32)
    assert status == 404

    linked = {"project": "Geometry test", "currency": "INR", "rate_basis": "Synthetic test",
              "deck": {"item": "DECK", "rate_per_m3": 100}}
    status, deck_run, _ = request("POST", "/takeoff", {
        "geometry_run": route.rsplit("/", 1)[1], "project_json": json.dumps(linked),
    })
    assert status == 303
    status, _, deck_summary = request("GET", deck_run + "/takeoff-summary.json")
    assert status == 200 and json.loads(deck_summary)["Total"] == "54432.00"
    status, _, deck_boq = request("GET", deck_run + "/boq.csv")
    assert status == 200 and route.rsplit("/", 1)[1].encode() in deck_boq

    takeoff = Path("samples/takeoff-example.json").read_text(encoding="utf-8")
    status, route, _ = request("POST", "/takeoff", {"project_json": takeoff})
    assert status == 303
    status, _, content = request("GET", route)
    assert status == 200 and b"1044.00" in content and b"bar-schedule.csv" in content
    status, _, content = request("GET", f"{route}/boq.csv")
    assert status == 200 and b"444.00" in content and b"INR" in content
    status, _, content = request("GET", f"{route}/project.json")
    assert status == 200 and json.loads(content) == json.loads(takeoff)
    status, opened, _ = request("POST", "/import", {"kind": "takeoff", "project_json": takeoff})
    assert status == 303 and opened.startswith("/import/")
    status, _, content = request("GET", opened)
    assert status == 200 and b"Synthetic takeoff example" in content

    status, route, _ = request("POST", "/legacy",
                               {"case": "som", "hfl": "101", "manning_n": "0.036"})
    assert status == 303
    status, _, content = request("GET", route)
    assert status == 200 and b"SOM foundation bearing" in content and b"Within active SBC" in content
    assert b"elevation.dxf" in content
    status, _, content = request("GET", f"{route}/audit.json")
    assert status == 200
    payload = json.loads(content)
    assert payload["project"]["hfl"] == payload["drawing_geometry"]["inputs"]["hfl"] == 101
    assert payload["project"]["manning_n"] == .036
    structural = payload["structural_comparison"]
    assert all(structural[key]["matches_workbook"]
               for key in ("ll_abstract_k2_kn", "class_a_i28_t", "hoop_d87_required_mm2", "hoop_d88_provided_mm2"))
    assert all(item["matches"] for item in structural["pier_steel_check"]["comparisons"].values())
    assert payload["comparison"].get("UNRESOLVED", 0) == 0
    assert len(payload["reconstruction_evidence"]) == 42
    assert all(item["status"] == "reconstructed_requires_engineering_review"
               for item in payload["reconstruction_evidence"])
    status, _, content = request("GET", f"{route}/unresolved.csv")
    assert status == 200 and len(content.splitlines()) == 1
    assert b"AQUEDUCT ACROSS SOM RIVER 181205" not in content
    status, _, content = request("GET", f"{route}/dependency-priority.csv")
    assert status == 200 and len(content.splitlines()) == 1
    status, _, content = request("GET", f"{route}/design-report.pdf")
    report = PdfReader(BytesIO(content))
    report_text = "\n".join(page.extract_text() for page in report.pages)
    assert status == 200 and "101.000 m" in report_text
    assert "Formula reconstruction evidence" in report.pages[1].extract_text()

    som_takeoff = {"project": "SOM takeoff", "currency": "INR", "deck": {"item": "DECK"}}
    status, deck_run, _ = request("POST", "/takeoff", {
        "geometry_run": route.rsplit("/", 1)[1], "project_json": json.dumps(som_takeoff),
    })
    assert status == 303
    status, _, deck_boq = request("GET", deck_run + "/boq.csv")
    assert status == 200 and b"665.2800" in deck_boq and b"STABILITY CHECK FOR PIER!H27" in deck_boq

    status, route, _ = request("POST", "/legacy", {"case": "sirval"})
    assert status == 303
    status, _, content = request("GET", f"{route}/audit.json")
    payload = json.loads(content)
    assert status == 200 and payload["comparison"].get("UNRESOLVED", 0) == 0
    assert sum(item["sheet"] == "Deck Anchorage" for item in payload["reconstruction_evidence"]) == 6
    assert len(payload["pier_water_current"]) == 6
    assert payload["anchorage_heading_binding"]["local_formula"] == "='STABILITY CHECK FOR PIER'!A2"
    assert all(item["dependency_map"] for item in payload["reconstruction_evidence"])
    assert payload["withheld_checks"] == ["Deck Anchorage!H16", "Deck Anchorage!H37"]
    status, _, content = request("GET", f"{route}/design-report.pdf")
    report = PdfReader(BytesIO(content))
    assert status == 200 and "Formula reconstruction evidence" in report.pages[1].extract_text()

    for case in ("bedach-high", "bedach-submersible"):
        status, route, _ = request("POST", "/legacy", {"case": case})
        assert status == 303
        status, _, content = request("GET", route)
        assert status == 200 and b"BEDACH estimate" in content and b"BEDACH abutment review" in content
        status, _, content = request("GET", f"{route}/estimate.csv")
        assert status == 200 and b"Abstract!G9" in content and b"recomputed_amount_inr" in content
        status, _, content = request("GET", f"{route}/measurements.csv")
        assert status == 200 and b"rectangular_product_m3" in content
        status, _, content = request("GET", f"{route}/audit.json")
        payload = json.loads(content)
        assert status == 200 and payload["estimate_review"]["abstract_matches"]
        assert payload["comparison"].get("UNRESOLVED", 0) == 0
        assert sum(item["sheet"] == "Deck Anchorage" for item in payload["reconstruction_evidence"]) == 6
        assert len(payload["pier_water_current"]) == 6
        assert payload["anchorage_heading_binding"]["local_formula"] == "='STABILITY CHECK FOR PIER'!A2"
        status, _, content = request("GET", f"{route}/design-report.pdf")
        report = PdfReader(BytesIO(content))
        assert status == 200 and "Formula reconstruction evidence" in report.pages[1].extract_text()

    # A stray override carried over from a SOM run must not crash a locked case.
    status, sirval_run, _ = request("POST", "/legacy", {"case": "sirval", "hfl": "95"})
    assert status == 303
    status, _, content = request("GET", f"{sirval_run}/project.json")
    assert status == 200 and json.loads(content) == {"schema_version": 1, "case": "sirval"}
    status, _, _ = request("GET", "/runs/invalid/design-report.pdf")
    assert status == 404
    print("Verified offline form submission, SQLite reload, PDF/JSON download and validation.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Run concurrent read-only loopback probes")
    verify(smoke_only=parser.parse_args().smoke)
