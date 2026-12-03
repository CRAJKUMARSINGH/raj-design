import unittest

from bsr_rates import resolve_bsr_rate
from intake import apply_intake_rates


class BsrRatesTests(unittest.TestCase):
    def test_source_values_and_year_boundaries(self):
        for date in ("2025-04-01", "2026-03-31"):
            rate = resolve_bsr_rate("RAJ-BSR:11.7", date, "INR")
            self.assertEqual((rate["unit"], rate["unit_rate"]), ("kg", 92))
            self.assertEqual((rate["printed_rate_inr"], rate["pdf_page"]), ("92000.00", 61))
        for date in (None, "2025-03-31", "2026-04-01"):
            self.assertIsNone(resolve_bsr_rate("raj-bsr:11.7", date, "INR"))
        self.assertIsNone(resolve_bsr_rate("raj-bsr:11.7", "2025-04-01", "USD"))
        self.assertIsNone(resolve_bsr_rate("S", "2025-04-01", "INR"))

    def test_open_foundation_deck_and_unit_mismatch(self):
        intake = {"project": {"name": "Trial", "currency": "INR", "estimate_date": "2026-01-31"},
                  "effective_rates": []}
        takeoff = {"project": "Trial", "currency": "INR", "volumes": [
            {"item": "Foundation", "rate_item": "raj-bsr:11.4-v"},
            {"item": "Deck", "rate_item": "raj-bsr:13.1-ii"},
            {"item": "Incorrect unit", "rate_item": "raj-bsr:11.7"}]}
        diagnostics, provenance = [], []
        bound = apply_intake_rates(takeoff, intake, diagnostics=diagnostics, resolved_rates=provenance)
        self.assertEqual([row.get("rate_per_m3") for row in bound["volumes"]], [3940, 4794, None])
        self.assertEqual([row["pdf_page"] for row in provenance], [61, 66])
        self.assertEqual(diagnostics[0]["line"], "Incorrect unit")
