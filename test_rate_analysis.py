import csv
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from takeoff import calculate, export_takeoff


class RateAnalysisTests(unittest.TestCase):
    def setUp(self):
        sample = Path(__file__).parent / "samples" / "takeoff-rate-analysis.json"
        self.project = json.loads(sample.read_text(encoding="utf-8"))

    def test_component_build_up_flows_to_boq_and_export(self):
        with TemporaryDirectory() as directory:
            output = Path(directory)
            summary = export_takeoff(output, calculate(self.project))
            self.assertEqual(summary["Total"], "1044.00")
            with (output / "rate-analysis.csv").open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([Decimal(row["cost_per_output_unit"]) for row in rows], [60, 40])
            self.assertEqual([row["component_reference"] for row in rows],
                             ["Example material price", "Example labour price"])
            with (output / "boq.csv").open(encoding="utf-8-sig", newline="") as stream:
                line = next(csv.DictReader(stream))
            self.assertEqual(Decimal(line["unit_rate"]), 100)
            self.assertEqual(line["amount"], "600.00")

    def test_bar_component_sensitivity(self):
        bar = self.project["bars"][0]
        bar.pop("rate_per_kg")
        bar["rate_components"] = [
            {"description": "Steel", "unit": "kg", "quantity_per_unit": 1,
             "unit_cost": 60, "reference": "Test quote"}
        ]
        self.assertEqual(calculate(self.project)[0]["Total"], "1132.80")
        bar["rate_components"][0]["unit_cost"] = 65
        self.assertEqual(calculate(self.project)[0]["Total"], "1177.20")

    def test_ambiguous_and_incomplete_rates_fail(self):
        direct = deepcopy(self.project)
        direct["volumes"][0]["rate_per_m3"] = 100
        with self.assertRaisesRegex(ValueError, "direct rate or a component"):
            calculate(direct)
        self.project["volumes"][0]["rate_components"][0]["reference"] = ""
        with self.assertRaisesRegex(ValueError, "Component reference"):
            calculate(self.project)
