import json
from pathlib import Path
import unittest

from design import footing
from foundation import uniaxial_contact
from hydraulics import manning_flow, som_afflux, som_bed_slope, som_river_section
from takeoff import calculate


FIXTURES = Path(__file__).parent / "samples" / "archive-validation" / "calculation-fixtures.json"


class RedactedCalculationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures = json.loads(FIXTURES.read_text(encoding="utf-8-sig"))

    def compare_fields(self, actual, expected):
        for field, value in expected.items():
            with self.subTest(field=field):
                if type(value) in (int, float):
                    self.assertAlmostEqual(actual[field], value, places=9)
                else:
                    self.assertEqual(actual[field], value)

    def test_hydraulic_stages_and_blocked_opening(self):
        case = self.fixtures["hydraulics"]
        section = som_river_section(case["stations_m"], case["hfl_m"])
        reciprocal = som_bed_slope(*case["slope_endpoints_m"])
        self.assertEqual(reciprocal, 625)
        self.compare_fields({**vars(section), **manning_flow(section, case["roughness"], reciprocal)},
                            case["expected"])
        afflux = case["afflux"]
        self.compare_fields(som_afflux(*afflux["inputs"]), afflux["expected"])
        with self.assertRaisesRegex(ValueError, "no positive flow area"):
            som_afflux(100, 100, [100], 2, 200, 12)

    def test_contact_cases_and_withholding(self):
        for case in self.fixtures["footing"]:
            model = footing if case["id"].startswith("biaxial") else uniaxial_contact
            with self.subTest(case=case["id"]):
                self.compare_fields(model(*case["inputs"]), case["expected"])

    def test_takeoff_with_unpriced_reinforcement(self):
        case = self.fixtures["takeoff"]
        summary, boq, bars = calculate(case["inputs"])
        self.compare_fields(summary, case["expected"])
        self.assertEqual(len(boq), 2)
        self.assertEqual(len(bars), 1)
