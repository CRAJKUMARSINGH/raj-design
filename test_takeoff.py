import csv
from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from anchorage import review_som_anchorage
from integration import SOM
from takeoff import calculate, expand_footing_volume, export_takeoff
from workbook import load_source_workbook


class TakeoffTests(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(Path("samples/takeoff-example.json").read_text(encoding="utf-8"))

    def test_footing_volume_uses_submitted_thickness_and_retains_bar_cuts(self):
        submitted = {key: value for key, value in self.sample.items() if key != "volumes"}
        geometry = {"width_m": 2, "length_m": 3}
        measurement = {"item": "F", "count": 2, "thickness_m": 0.5, "reference": "Synthetic trial F1"}
        resolved = expand_footing_volume(submitted, geometry, measurement)
        summary, _, bars = calculate(resolved)
        self.assertEqual(Decimal(summary["Volume (m³)"]), 6)
        self.assertEqual(len(bars), 1)
        self.assertIsNone(summary["Total"])
        self.assertNotIn("volumes", submitted)
        with self.assertRaisesRegex(ValueError, "depth_m"):
            expand_footing_volume(submitted, geometry, {**measurement, "thickness_m": None})

    def test_example_totals_and_csv_exports(self):
        calculation = calculate(self.sample)
        self.assertEqual(Decimal(calculation[0]["Total"]), Decimal("1044.00"))
        self.assertEqual(Decimal(calculation[0]["Bar mass (kg)"]), Decimal("8.880"))
        with TemporaryDirectory() as folder:
            export_takeoff(folder, calculation)
            with (Path(folder) / "bar-schedule.csv").open(encoding="utf-8-sig", newline="") as stream:
                row = next(csv.DictReader(stream))
            self.assertEqual(Decimal(row["total_length_m"]), Decimal(10))

    def test_partial_pricing_and_explicit_zero_rate(self):
        self.sample["bars"][0].pop("rate_per_kg")
        self.sample["volumes"][0]["rate_per_m3"] = 0
        summary, _, _ = calculate(self.sample)
        self.assertIsNone(summary["Total"])
        self.assertEqual(summary["Priced subtotal"], "0.00")
        self.assertEqual(summary["Unpriced lines"], 1)

    def test_reject_bad_counts_and_duplicate_marks(self):
        self.sample["bars"][0]["count"] = True
        with self.assertRaisesRegex(ValueError, "positive integer"):
            calculate(self.sample)
        self.sample["bars"][0]["count"] = 4
        self.sample["bars"].append({**self.sample["bars"][0], "mark": "b1"})
        with self.assertRaisesRegex(ValueError, "unique"):
            calculate(self.sample)

    def test_anchorage_legacy_arithmetic_and_gross_area(self):
        result = review_som_anchorage(load_source_workbook(SOM, data_only=True))
        for item in result["comparisons"].values():
            self.assertAlmostEqual(item["named"], item["workbook"])
        self.assertAlmostEqual(result["gross_circular_area_mm2"], 804.247719, places=5)
        self.assertEqual(result["uplift_area_factor"]["source_meaning"], "Number of spans")


class TestWithheldFootingEstimate(unittest.TestCase):
    def test_missing_footing_thickness_keeps_only_the_priced_subtotal(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from design_query import run_design_query

        project = "Synthetic trial"
        request = {
            "project": project, "query": "Review measured bar cuts and footing quantity.",
            "abutment_type": "cantilever", "footing": {"width_m": 2, "length_m": 2},
            "footing_measurement": {"item": "F1", "count": 2, "reference": "Trial F1; thickness due"},
            "takeoff": {"project": project, "currency": "INR", "rate_basis": "Test input only",
                        "bars": [{"member": "Footing", "mark": "B1", "reference": "Trial B1",
                                  "count": 2, "diameter_mm": 16, "cut_length_mm": 1000,
                                  "unit_mass_kg_m": 1.58, "rate_per_kg": 92}]},
        }
        with TemporaryDirectory() as folder:
            answer = run_design_query(Path(folder), request)
        self.assertEqual(answer["estimate"]["Priced subtotal"], "290.72")
        self.assertEqual(answer["estimate"]["Bar mass (kg)"], "3.16")
        self.assertIsNone(answer["estimate"]["Total"])
        self.assertEqual(answer["estimate"]["Footing quantity"], "Withheld")
        self.assertIsNone(answer["footing_measurement_used"])
        self.assertIn("Footing quantity withheld", " ".join(answer["open_items"]))
