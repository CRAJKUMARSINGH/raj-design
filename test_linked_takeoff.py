import unittest
from dataclasses import asdict
from decimal import Decimal

from intake import apply_intake_rates
from project import GeometryProject
from takeoff import calculate, expand_deck_volume


class LinkedTakeoffTests(unittest.TestCase):
    def test_saved_geometry_drives_quantity_and_reprices_when_dimensions_change(self):
        geometry = asdict(GeometryProject(skew=25))
        payload = {"project": "Test bridge", "currency": "INR", "rate_basis": "Synthetic rate",
                   "deck": {"item": "DECK", "rate_per_m3": 100}}
        expanded = expand_deck_volume(payload, source=(geometry, "Run 18"))
        summary, boq, _ = calculate(expanded)
        self.assertEqual(Decimal(summary["Volume (m³)"]), Decimal("544.32"))
        self.assertEqual(summary["Total"], "54432.00")
        self.assertIn("Run 18", boq[0][3])
        geometry["thickness"] = .5
        changed = expand_deck_volume(payload, source=(geometry, "Run 19"))
        self.assertEqual(calculate(changed)[0]["Total"], "36288.00")
        self.assertEqual(calculate(expanded)[0]["Total"], "54432.00")

    def test_linked_quantity_accepts_dated_intake_price(self):
        payload = {"project": "Test bridge", "currency": "INR", "deck": {"item": "DECK", "rate_item": "C01"}}
        geometry = asdict(GeometryProject())
        normalized = expand_deck_volume(payload, source=(geometry, "Run 18"))
        intake = {"project": {"name": "Test bridge", "currency": "INR", "estimate_date": "2026-11-27"},
                  "effective_rates": [{"item_code": "C01", "unit": "m3", "unit_rate": 90,
                                       "source": "Synthetic schedule", "effective_date": "2026-11-20"}]}
        priced = apply_intake_rates(normalized, intake)
        summary = calculate(priced)[0]
        self.assertEqual(summary["Total"], "48988.80")
        self.assertIn("2026-11-20", summary["Rate basis"])

    def test_inline_geometry_requires_explicit_slab_dimensions(self):
        payload = {"project": "Test bridge", "currency": "INR",
                   "deck": {"item": "DECK", "reference": "Drawing 1", "geometry": {"n": 8}}}
        with self.assertRaisesRegex(ValueError, "span count"):
            calculate(payload)
        payload["deck"]["geometry"] = {"n": 2, "span": 5, "width": 3, "thickness": .5}
        summary = calculate(payload)[0]
        self.assertEqual(Decimal(summary["Volume (m³)"]), Decimal("15"))
        self.assertEqual(summary["Unpriced lines"], 1)
