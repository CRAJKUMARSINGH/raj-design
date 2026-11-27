"""End-to-end validated design cases. Item 34."""
import tempfile
import time
import unittest
from pathlib import Path


class TestSOMFullVerificationCase(unittest.TestCase):
    """Item 34 — SOM full e2e case. Must complete in under 30 seconds."""

    def _som_project(self):
        from project import BridgeProject
        return BridgeProject(
            site_name="SOM Bridge",
            hfl_m=87.75,
            bed_level_m=85.0,
            deck_level_m=89.78,
            discharge_m3s=900.0,
            silt_factor=1.0,
            n_spans=12,
            span_cc_m=10.8,
            deck_width_m=8.4,
            pier_width_m=1.2,
            deck_thickness_m=0.75,
            founding_level_m=79.97,
            sbc_kpa=200.0,
            bridge_type="submersible",
        )

    def test_som_full_verification_case(self):
        t0 = time.perf_counter()

        from verification import verify_trial_design
        from proposals import propose_dimensions
        from takeoff import design_linked_quantities
        from reinforcement import generate_bar_schedule
        from drawings import pier_section

        p = self._som_project()

        # 1. Verify trial design
        vr = verify_trial_design(p)
        self.assertIn("checks", vr)
        # Geometry and deck-above-HFL pass
        statuses = {c["name"]: c["status"] for c in vr["checks"]}
        self.assertEqual(statuses.get("Geometry — clear span"), "pass")
        self.assertEqual(statuses.get("Deck above HFL"), "pass")

        # 2. Propose dimensions from SOM site
        pr = propose_dimensions({
            "hfl_m": 87.75, "bed_level_m": 85.0,
            "discharge_m3s": 900.0, "road_width_m": 8.4,
            "bridge_type": "submersible",
        })
        # Lacey width ≈ 144 m → should propose ~12 spans
        self.assertIn(pr["proposals"]["n_spans"], range(10, 20))

        # 3. Design-linked quantities → deck concrete
        dq = design_linked_quantities(p)
        deck_line = next(ln for ln in dq["lines"] if "Deck slab" in ln["description"])
        # 12 × 10.8 × 8.4 × 0.75 = 816.48 m³
        self.assertAlmostEqual(deck_line["quantity_m3"], 816.48, delta=1.0)

        # 4. Bar schedule non-empty
        bs = generate_bar_schedule(p)
        self.assertGreater(len(bs), 0)
        total_mass = sum(ln["total_mass_kg"] for ln in bs)
        self.assertGreater(total_mass, 0)

        # 5. Pier section DXF valid
        with tempfile.TemporaryDirectory() as td:
            ps = pier_section(p, td)
            dxf_path = Path(ps["dxf"])
            self.assertTrue(dxf_path.is_file())
            self.assertGreater(dxf_path.stat().st_size, 100)

        elapsed = time.perf_counter() - t0
        self.assertLess(elapsed, 30.0, f"E2E test took {elapsed:.1f}s, limit 30s")


class TestSIRVALFullVerificationCase(unittest.TestCase):
    """Item 34 — SIRVAL geometry e2e case."""

    def _sirval_project(self):
        from project import BridgeProject
        return BridgeProject(
            site_name="SIRVAL Bridge",
            hfl_m=87.75,
            bed_level_m=85.0,
            deck_level_m=89.78,
            discharge_m3s=700.0,
            silt_factor=1.0,
            n_spans=8,
            span_cc_m=11.2,
            deck_width_m=8.4,
            pier_width_m=1.2,
            deck_thickness_m=0.75,
            founding_level_m=79.97,
            sbc_kpa=200.0,
            bridge_type="high_level",
        )

    def test_sirval_full_verification_case(self):
        t0 = time.perf_counter()

        from verification import verify_trial_design
        from takeoff import design_linked_quantities
        from reinforcement import generate_bar_schedule

        p = self._sirval_project()

        vr = verify_trial_design(p)
        statuses = {c["name"]: c["status"] for c in vr["checks"]}
        self.assertEqual(statuses.get("Geometry — clear span"), "pass")
        self.assertEqual(statuses.get("Deck above HFL"), "pass")

        dq = design_linked_quantities(p)
        deck_line = next(ln for ln in dq["lines"] if "Deck slab" in ln["description"])
        # 8 × 11.2 × 8.4 × 0.75 = 564.48 m³
        self.assertAlmostEqual(deck_line["quantity_m3"], 8 * 11.2 * 8.4 * 0.75, delta=1.0)

        bs = generate_bar_schedule(p)
        self.assertGreater(len(bs), 0)

        elapsed = time.perf_counter() - t0
        self.assertLess(elapsed, 30.0, f"SIRVAL e2e test took {elapsed:.1f}s, limit 30s")


if __name__ == "__main__":
    unittest.main()
