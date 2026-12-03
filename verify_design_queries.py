"""Exercise the offline design-query endpoint with 453 synthetic requests."""

from collections import Counter
from contextlib import closing
from datetime import datetime
import http.client
from io import BytesIO
import json
from pathlib import Path
import platform
import subprocess
import sys
from threading import Thread
from unittest.mock import patch

from pypdf import PdfReader
from reportlab.lib.pagesizes import A4, landscape

import app
from design_query import IST, write_json


def example(profile, index):
    kind = ("no-data", "partial", "complete", "unpriced", "uplift", "over-sbc")[index % 6]
    project = f"Synthetic {profile} {index:03d} {kind}"
    prompts = {
        "beginner": "Can I get a sketch-level abutment review and a cost estimate?",
        "intermediate": "Review the submitted footing dimensions and prepare the measured BOQ.",
        "advanced": "Check both footing axes at service load, report contact and bearing, and reconcile the rate basis.",
    }
    query = {"project": project, "query": f"{prompts[profile]} Synthetic scenario {index:03d}."}
    if kind == "no-data":
        return kind, query
    query["abutment_type"] = "cantilever" if index % 2 else "gravity"
    query["reference_case"] = "bedach" if index % 2 else "som"
    query["footing"] = {"compression_kn": 1200 + index, "width_m": 4, "length_m": 5}
    if kind == "partial":
        return kind, query
    query["footing"].update(moment_x_knm=30, moment_y_knm=9000 if kind == "uplift" else 45,
                            sbc_kpa=50 if kind == "over-sbc" else 200)
    line = {"item": "C-1", "description": "Synthetic footing concrete", "reference": "Test drawing F-1",
            "count": 1, "length_m": 5, "width_m": 4, "depth_m": .5}
    if kind != "unpriced":
        line["rate_per_m3"] = 3000 + index
    query["takeoff"] = {"project": project, "currency": "INR", "rate_basis": "Synthetic rates",
                        "volumes": [line]}
    return kind, query


def check_case(answer, pdf, query, kind):
    assert answer["release_status"] == "engineering_review_required"
    assert (answer["status"] == "trial_and_estimate_ready_for_review") == (kind == "complete")
    if kind in ("no-data", "partial"):
        assert answer["bearing"] is None and answer["estimate"] is None
    else:
        bearing = answer["bearing"]
        assert float(answer["estimate"]["Volume (m³)"]) == 10
        if kind == "uplift":
            assert not bearing["full_contact"] and bearing["within_sbc"] is None and bearing["q_max"] is None
        else:
            load = query["footing"]["compression_kn"]
            edge_increment = 6 * 30 / (4 * 5**2) + 6 * 45 / (5 * 4**2)
            assert abs(bearing["q_max"] - (load / 20 + edge_increment)) < 1e-9
            assert bearing["within_sbc"] == (kind != "over-sbc")
        total = answer["estimate"]["Total"]
        if kind == "unpriced":
            assert total is None
        else:
            assert float(total) == 10 * query["takeoff"]["volumes"][0]["rate_per_m3"]
    pages = PdfReader(BytesIO(pdf)).pages
    assert len(pages) >= 3
    for page in pages:
        assert abs(float(page.mediabox.width) - landscape(A4)[0]) < .01
        assert abs(float(page.mediabox.height) - landscape(A4)[1]) < .01
    content = "\n".join(page.extract_text() for page in pages)
    for label in ("Index", "Technical report", "bill of quantities", "ENGINEERING REVIEW REQUIRED"):
        assert label in content, label


def verify():
    started = datetime.now(IST)
    root = Path("outputs") / started.strftime("%Y-%m-%d_%H%M%S_IST_design-query-matrix")
    (root / "input").mkdir(parents=True)
    (root / "output").mkdir()
    profiles = ("beginner", "intermediate", "advanced")
    write_json(root / "input" / "suite.json", {"profiles": profiles, "queries_per_profile": 151,
        "scenarios": ["no-data", "partial", "complete", "unpriced", "uplift", "over-sbc"],
        "fixtures": "Synthetic", "route": "POST /design-queries", "mocked_services": []})
    records = []
    class QuietHandler(app.Handler):
        def log_message(self, *args):
            pass

    with patch.object(app, "DESIGN_RUNS", root), app.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler) as server:
        worker = Thread(target=server.serve_forever)
        worker.start()
        try:
            for profile in profiles:
                for index in range(1, 152):
                    kind, query = example(profile, index)
                    record = {"profile": profile, "number": index, "scenario": kind}
                    folder = None
                    try:
                        with closing(http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=30)) as client:
                            client.request("POST", "/design-queries", json.dumps(query),
                                           {"Content-Type": "application/json"})
                            response = client.getresponse()
                            raw = response.read()
                            record["http_status"] = response.status
                            if response.status != 200:
                                record["response"] = raw.decode("utf-8", "replace")
                                raise AssertionError(f"Query returned HTTP {response.status}")
                            answer = json.loads(raw)
                            folder = root / answer["run_id"]
                            record.update(run_id=answer["run_id"], answer_status=answer["status"])
                            assert json.loads((folder / "input/query.json").read_text(encoding="utf-8")) == query
                            client.request("GET", answer["downloads"]["design-report.pdf"])
                            response = client.getresponse()
                            pdf = response.read()
                            assert response.status == 200 and pdf == (folder / "output/design-report.pdf").read_bytes()
                            check_case(answer, pdf, query, kind)
                            record["result"] = "pass"
                    except Exception as error:
                        record.update(result="fail", error=f"{type(error).__name__}: {error}")
                    if folder is None:
                        folder = root / (datetime.now(IST).strftime("%Y-%m-%d_%H%M%S_IST_") + f"{profile}-{index:03d}-failed")
                        (folder / "input").mkdir(parents=True)
                        (folder / "output").mkdir()
                        write_json(folder / "input" / "query.json", query)
                        record["run_id"] = folder.name
                    write_json(folder / "output" / "test-result.json", record)
                    records.append(record)
        finally:
            server.shutdown()
            worker.join()
    summary = {"started": started.isoformat(), "ended": datetime.now(IST).isoformat(),
               "suite": "Offline design-query matrix", "revision": subprocess.check_output(
                   ["git", "rev-parse", "HEAD"], text=True).strip(),
               "working_tree": subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines(),
               "environment": f"{platform.platform()} | Python {platform.python_version()}",
               "mocked_services": [], "test_configuration": "Isolated output root, actual localhost HTTP server.",
               "results": dict(Counter(row["result"] for row in records)),
               "answer_statuses": dict(Counter(row.get("answer_status", "missing") for row in records)),
               "records": records}
    write_json(root / "output" / "summary.json", summary)
    print(root.resolve(), summary["results"], summary["answer_statuses"])
    return int(summary["results"].get("fail", 0) > 0)


if __name__ == "__main__":
    sys.exit(verify())
