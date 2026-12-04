"""Regression tests for the approved archived evidence and offline entry point."""

from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch

from pypdf import PdfReader

import app
from template_report import ReviewCanvas, print_bedach_drawing_notes
from word_archive import ARCHIVE_DOWNLOADS, SOURCE_DIR, review_bundle


class WordArchiveTests(unittest.TestCase):
    def test_bedach_section_11_preserves_grade_conflict(self):
        destination = BytesIO()
        canvas = ReviewCanvas(destination, "bedach-high")
        print_bedach_drawing_notes(canvas)
        canvas.save()
        destination.seek(0)
        pdf = PdfReader(destination)
        self.assertEqual(pdf.outline[0].title, "11. General Arrangement Drawing")
        text = " ".join(pdf.pages[0].extract_text().split())
        self.assertIn("25 MPa and M30", text)
        self.assertIn("Grade selection is withheld", text)

    def test_archive_calculations_preserve_conflicts(self):
        result = review_bundle()
        self.assertEqual(len(result["sources"]), 9)
        chap = result["chap"]
        self.assertAlmostEqual(chap["raw_afflux_m"], .03843876748)
        self.assertEqual(chap["afflux_m"], .04)
        self.assertAlmostEqual(chap["discharge_m3_s"], 16018.94359, places=4)
        pressures = result["parwan_pressure"]
        self.assertEqual(sum(row["status"] == "uplift_withheld" for row in pressures), 3)
        self.assertEqual(sum(row["status"] == "peak_matches" for row in pressures), 3)
        self.assertTrue(result["parwan_footing"]["archived_limit_exceeded"])
        self.assertAlmostEqual(result["parwan_footing"]["shear_kn"], 473.94556, places=4)
        cap = result["parwan_abutment_cap"]
        self.assertEqual(cap["steel_at_described_depth_mm2"], 2700)
        self.assertEqual(cap["steel_at_used_depth_mm2"], 9000)
        self.assertEqual({row["status"] for row in result["ayad_checks"]},
                         {"value_conflict", "unit_review_required", "missing_evidence"})
        larathi = result["larathi"]
        self.assertEqual(larathi["recomputed_line_sum_inr"], 28191434)
        self.assertEqual(larathi["grand_from_stated_subtotal_inr"], 32657507)
        self.assertTrue(all(row["difference_inr"] == 0 for row in larathi["boq"]))
        self.assertAlmostEqual(larathi["measurements"]["joint_filler_product_m2"], 65.52)

    def test_offline_archive_run_downloads_exact_originals(self):
        with TemporaryDirectory() as tmp, patch.object(app, "DESIGN_RUNS", Path(tmp)):
            with ThreadingHTTPServer(("127.0.0.1", 0), app.Handler) as server:
                worker = Thread(target=server.serve_forever, daemon=True)
                worker.start()
                conn = HTTPConnection("127.0.0.1", server.server_port, timeout=30)

                def request(method, route):
                    conn.request(method, route)
                    response = conn.getresponse()
                    return response.status, response.getheader("Location"), response.read()

                try:
                    status, _, home = request("GET", "/word-archive")
                    self.assertEqual(status, 200)
                    self.assertIn(b"Generate archive review", home)
                    status, run, _ = request("POST", "/word-archive")
                    self.assertEqual(status, 303)
                    self.assertEqual(request("GET", run)[0], 200)
                    for name in ARCHIVE_DOWNLOADS:
                        status, _, data = request("GET", f"{run}/{name}")
                        self.assertEqual(status, 200, name)
                        if name.endswith(".pdf"):
                            pdf = PdfReader(BytesIO(data))
                            count = 2 if name == "larathi-review.pdf" else 9
                            self.assertEqual(len(pdf.attachments), count)
                            for source in pdf.attachments:
                                self.assertEqual(pdf.attachments[source], [(SOURCE_DIR / source).read_bytes()])
                    self.assertEqual(request("GET", f"{run}/manifest.json")[0], 404)
                finally:
                    conn.close()
                    server.shutdown()
                    worker.join()


if __name__ == "__main__":
    unittest.main()
