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


def check_routes(client):
    def request(method, path, fields=None):
        client.request(method, path, urlencode(fields) if fields else None,
                       {"Content-Type": "application/x-www-form-urlencoded"} if fields else {})
        response = client.getresponse()
        return response.status, response.getheader("Location"), response.read()

    status, _, content = request("GET", "/")
    assert status == 200 and b"SIRVAL high-level" in content and b"BEDACH high-level skew" in content

    geometry = json.loads(Path("samples/skew25/project.json").read_text())
    status, route, _ = request("POST", "/geometry", geometry)
    assert status == 303
    status, _, content = request("GET", route)
    assert status == 200 and b"elevation.dxf" in content and b"8.5881" in content
    status, _, content = request("GET", f"{route}/project.json")
    assert status == 200 and json.loads(content)["skew"] == 25
    status, _, content = request("POST", "/import", {"kind": "geometry", "project_json": content})
    assert status == 200 and b'name="skew" value="25.0"' in content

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
    status, _, content = request("GET", f"{route}/unresolved.csv")
    assert status == 200 and b"AQUEDUCT ACROSS SOM RIVER 181205.xls" in content
    status, _, content = request("GET", f"{route}/dependency-priority.csv")
    assert status == 200 and b"affected_formula_count" in content
    status, _, content = request("GET", f"{route}/design-report.pdf")
    report = PdfReader(BytesIO(content))
    assert status == 200 and "101.000 m" in report.pages[1].extract_text()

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
        assert status == 200 and json.loads(content)["estimate_review"]["abstract_matches"]

    status, _, _ = request("POST", "/legacy", {"case": "sirval", "hfl": "95"})
    assert status == 400
    status, _, _ = request("GET", "/runs/invalid/design-report.pdf")
    assert status == 404
    print("Verified offline form submission, SQLite reload, PDF/JSON download and validation.")


if __name__ == "__main__":
    verify()
