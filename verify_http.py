"""Exercise browser form endpoints and downloads over the loopback interface."""

import http.client
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
from urllib.parse import urlencode

from pypdf import PdfReader
from io import BytesIO

import app
from test_intake import filled_template, packed


def verify():
    with TemporaryDirectory() as directory:
        root = Path(directory)
        with patch.object(app, "ROOT", root), patch.object(app, "RUNS", root / "projects"):
            with app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler) as server:
                thread = Thread(target=server.serve_forever)
                thread.start()
                try:
                    client = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=120)
                    check_routes(client)
                finally:
                    client.close()
                    server.shutdown()
                    thread.join()


def check_intake(client, request):
    status, _, content = request("GET", "/intake-template.xlsx")
    assert status == 200 and content.startswith(b"PK")
    workbook = packed(filled_template())
    boundary = b"raj-intake-test-boundary"
    body = (b"--" + boundary + b'\r\nContent-Disposition: form-data; name="workbook"; '
            b'filename="intake.xlsx"\r\nContent-Type: application/octet-stream\r\n\r\n'
            + workbook + b"\r\n--" + boundary + b"--\r\n")
    client.request("POST", "/intake", body, {
        "Content-Type": "multipart/form-data; boundary=" + boundary.decode("ascii"),
    })
    response = client.getresponse()
    route = response.getheader("Location")
    assert response.status == 303, response.read().decode("utf-8", errors="replace")
    response.read()
    status, _, page = request("GET", route)
    assert status == 200 and b"Design readiness" in page and b"skew angle" in page
    status, _, saved = request("GET", route + "/project-intake.xlsx")
    assert status == 200 and saved == workbook
    status, _, saved = request("GET", route + "/project.json")
    assert status == 200 and json.loads(saved)["effective_rates"][0]["unit_rate"] == 90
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


def check_routes(client):
    def request(method, path, fields=None):
        client.request(method, path, urlencode(fields) if fields else None,
                       {"Content-Type": "application/x-www-form-urlencoded"} if fields else {})
        response = client.getresponse()
        return response.status, response.getheader("Location"), response.read()

    status, _, content = request("GET", "/")
    assert status == 200 and b"SIRVAL high-level" in content and b"BEDACH high-level skew" in content
    assert b'href="/casebook"' in content
    check_intake(client, request)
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

    geometry = json.loads(Path("samples/skew25/project.json").read_text())
    status, route, _ = request("POST", "/geometry", geometry)
    assert status == 303
    status, _, content = request("GET", route)
    assert status == 200 and b"elevation.dxf" in content and b"8.5881" in content
    status, _, content = request("GET", f"{route}/project.json")
    assert status == 200 and json.loads(content)["skew"] == 25
    status, _, content = request("POST", "/import", {"kind": "geometry", "project_json": content})
    assert status == 200 and b'name="skew" value="25.0"' in content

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
    status, _, content = request("POST", "/import", {"kind": "takeoff", "project_json": takeoff})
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
    assert len(payload["reconstruction_evidence"]) == 6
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
        assert len(payload["reconstruction_evidence"]) == (9 if case == "bedach-high" else 6)
        status, _, content = request("GET", f"{route}/design-report.pdf")
        report = PdfReader(BytesIO(content))
        assert status == 200 and "Formula reconstruction evidence" in report.pages[1].extract_text()

    status, _, _ = request("POST", "/legacy", {"case": "sirval", "hfl": "95"})
    assert status == 400
    status, _, _ = request("GET", "/runs/invalid/design-report.pdf")
    assert status == 404
    print("Verified offline form submission, SQLite reload, PDF/JSON download and validation.")


if __name__ == "__main__":
    verify()
