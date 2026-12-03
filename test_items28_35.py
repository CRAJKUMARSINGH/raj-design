"""Tests for items 28–35: verification, proposals, optimisation, quantities, drawings, e2e."""
import os
import tempfile
import unittest
from pathlib import Path


class TestVerification(unittest.TestCase):
    """Item 28 — trial verification."""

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
        )

    def test_trial_geometry_passes_with_governing_review_open(self):
        from verification import verify_trial_design
        p = self._som_project()
        result = verify_trial_design(p)
        self.assertIn("checks", result)
        self.assertIn("all_pass", result)
        pass_checks = {c["name"]: c["status"] for c in result["checks"]}
        self.assertIn("Geometry — clear span", pass_checks)
        self.assertEqual(pass_checks.get("Geometry — clear span"), "pass")
        self.assertEqual(pass_checks.get("Deck above HFL"), "review")
        self.assertEqual(pass_checks.get("Footing bearing"), "withheld")
        self.assertEqual(pass_checks.get("Governing structural checks"), "withheld")
        self.assertFalse(result["all_pass"])

    def test_structural_demands_are_reviewed_not_invented(self):
        from verification import verify_trial_design
        p = self._som_project()
        result = verify_trial_design(p, structural_demands={
            "cap_shear": {"shear_kN": 120.0, "width": 1600.0, "depth": 1200.0, "ast": 1500.0},
        })
        check = next(c for c in result["checks"] if c["name"] == "Governing structural checks")
        self.assertEqual(check["status"], "review")
        self.assertEqual(check["detail"]["governing"]["verdict"], "OK")

    def test_deck_below_hfl_requires_review(self):
        from project import BridgeProject
        from verification import verify_trial_design
        p = BridgeProject(hfl_m=90.0, deck_level_m=89.0)
        result = verify_trial_design(p)
        deck_check = next(c for c in result["checks"] if c["name"] == "Deck above HFL")
        self.assertEqual(deck_check["status"], "review")
        self.assertEqual(deck_check["value"], -1)

    def test_result_has_timestamp(self):
        from project import BridgeProject
        from verification import verify_trial_design
        result = verify_trial_design(BridgeProject())
        self.assertIn("timestamp", result)
        self.assertFalse(result["all_pass"])


class TestProposals(unittest.TestCase):
    """Item 29 — semi-automatic proposals."""

    def test_q900_gives_reasonable_spans(self):
        from proposals import propose_dimensions
        result = propose_dimensions({
            "hfl_m": 87.75,
            "bed_level_m": 85.0,
            "discharge_m3s": 900.0,
            "road_width_m": 8.4,
            "bridge_type": "submersible",
        })
        self.assertIn("proposals", result)
        n = result["proposals"]["n_spans"]
        s = result["proposals"]["span_cc_m"]
        self.assertGreaterEqual(n, 6)
        self.assertLessEqual(n, 20)
        self.assertGreaterEqual(s, 8.0)
        self.assertLessEqual(s, 12.4)

    def test_q900_n_spans_approx_12(self):
        """Lacey width = 4.8 × √900 = 144 m → 12 spans × 12 m or similar."""
        from proposals import propose_dimensions
        result = propose_dimensions({
            "hfl_m": 87.75,
            "bed_level_m": 85.0,
            "discharge_m3s": 900.0,
            "road_width_m": 8.4,
            "bridge_type": "high_level",
        })
        # Regime width = 4.8 × 30 = 144 m; 12 spans × 12 m
        self.assertIn(result["proposals"]["n_spans"], range(10, 20))

    def test_missing_required_key(self):
        from proposals import propose_dimensions
        with self.assertRaises(ValueError):
            propose_dimensions({"hfl_m": 87.75})

    def test_review_required_non_empty(self):
        from proposals import propose_dimensions
        result = propose_dimensions({
            "hfl_m": 87.75, "bed_level_m": 85.0,
            "discharge_m3s": 900.0, "road_width_m": 8.4,
            "bridge_type": "high_level",
        })
        self.assertGreater(len(result["review_required"]), 0)


class TestOptimisation(unittest.TestCase):
    """Item 30 — constrained optimisation."""

    def _site(self):
        return {
            "hfl_m": 87.75, "bed_level_m": 85.0, "discharge_m3s": 900.0,
            "road_width_m": 8.4, "bridge_type": "submersible",
            "silt_factor": 1.0, "afflux_m": 0.0,
        }

    def _constraints(self):
        return {
            "min_freeboard_m": 0.2, "sbc_kpa": 200.0,
            "min_span_m": 8.0, "max_span_m": 14.0,
            "rate_deck_m3": 5000.0, "rate_pier_each": 500000.0,
        }

    def test_candidates_non_empty(self):
        from optimisation import optimise_span_arrangement
        result = optimise_span_arrangement(self._site(), self._constraints())
        self.assertGreater(len(result["candidates"]), 0)

    def test_som_case_included(self):
        """Preliminary candidates include the 12-span option."""
        from optimisation import optimise_span_arrangement
        result = optimise_span_arrangement(self._site(), self._constraints())
        n_spans_found = {candidate["n_spans"] for candidate in result["candidates"]}
        self.assertIn(12, n_spans_found)

    def test_missing_constraints(self):
        from optimisation import optimise_span_arrangement
        with self.assertRaises(ValueError):
            optimise_span_arrangement(self._site(), {"min_freeboard_m": 0.2})

    def test_span_screens_reject_the_same_invalid_site_inputs(self):
        from optimisation import optimise_span_arrangement
        from proposals import propose_dimensions
        for overrides in ({"silt_factor": 0}, {"bed_level_m": 88}, {"bridge_type": "other"},
                          {"discharge_m3s": float("nan")}):
            with self.subTest(overrides=overrides):
                site = {**self._site(), **overrides}
                with self.assertRaises(ValueError):
                    propose_dimensions(site)
                with self.assertRaises(ValueError):
                    optimise_span_arrangement(site, self._constraints())

    def test_invalid_optimisation_cost_is_rejected(self):
        from optimisation import optimise_span_arrangement
        for max_cost in (-1, float("inf")):
            with self.subTest(max_cost=max_cost), self.assertRaisesRegex(ValueError, "Cost rates"):
                optimise_span_arrangement(self._site(), {**self._constraints(), "max_total_cost": max_cost})

    def test_optimisation_blocked_even_when_preliminary_screens_pass(self):
        from optimisation import optimise_span_arrangement
        result = optimise_span_arrangement(self._site(), self._constraints())
        self.assertTrue(any(candidate["freeboard_ok"] for candidate in result["candidates"]))
        self.assertEqual(result["status"], "blocked")
        self.assertTrue(result["blocking_checks"])
        self.assertEqual(result["feasible"], [])
        self.assertEqual(result["passing"], [])
        self.assertIsNone(result["optimal"])


class TestDesignLinkedQuantities(unittest.TestCase):
    """Item 31 — design-linked quantities."""

    def test_deck_concrete_som_geometry(self):
        """12 spans × 10.8 m × 8.4 m × 0.75 m = 816.48 m³ gross."""
        from project import BridgeProject
        from takeoff import design_linked_quantities
        p = BridgeProject(n_spans=12, span_cc_m=10.8, deck_width_m=8.4, deck_thickness_m=0.75)
        result = design_linked_quantities(p)
        deck_line = next(ln for ln in result["lines"] if "Deck slab" in ln["description"])
        # 12 × 10.8 × 8.4 × 0.75 = 816.48
        self.assertAlmostEqual(deck_line["quantity_m3"], 12 * 10.8 * 8.4 * 0.75, places=2)

    def test_lines_non_empty(self):
        from project import BridgeProject
        from takeoff import design_linked_quantities
        p = BridgeProject()
        result = design_linked_quantities(p)
        self.assertGreater(len(result["lines"]), 1)

    def test_total_m3_sum(self):
        from project import BridgeProject
        from takeoff import design_linked_quantities
        p = BridgeProject()
        result = design_linked_quantities(p)
        total = sum(ln["quantity_m3"] for ln in result["lines"])
        self.assertAlmostEqual(result["total_m3_concrete"], round(total, 3), places=2)


class TestDrawingExtensions(unittest.TestCase):
    """Item 33 — pier section, abutment section, pier cap DXF/SVG."""

    def _project(self):
        from project import BridgeProject
        return BridgeProject(
            site_name="Test Bridge",
            n_spans=12, span_cc_m=10.8, deck_width_m=8.4,
            pier_width_m=1.2, deck_thickness_m=0.75,
            deck_level_m=89.78, founding_level_m=79.97,
        )

    def test_pier_section_generates_valid_dxf(self):
        from drawings import pier_section
        with tempfile.TemporaryDirectory() as td:
            result = pier_section(self._project(), td)
            dxf_path = Path(result["dxf"])
            self.assertTrue(dxf_path.is_file())
            # Check DXF has entities (non-zero file)
            self.assertGreater(dxf_path.stat().st_size, 100)
            # Verify it's a valid DXF by checking header
            content = dxf_path.read_bytes()
            self.assertIn(b"SECTION", content)

    def test_pier_section_generates_svg(self):
        from drawings import pier_section
        with tempfile.TemporaryDirectory() as td:
            result = pier_section(self._project(), td)
            svg_path = Path(result["svg"])
            self.assertTrue(svg_path.is_file())
            content = svg_path.read_text(encoding="utf-8")
            self.assertIn("<svg", content)
            self.assertIn("NOT FOR CONSTRUCTION", content)

    def test_abutment_section_generates_dxf(self):
        from drawings import abutment_section
        with tempfile.TemporaryDirectory() as td:
            result = abutment_section(self._project(), td)
            self.assertTrue(Path(result["dxf"]).is_file())
            self.assertTrue(Path(result["svg"]).is_file())

    def test_pier_cap_detail(self):
        from drawings import pier_cap_detail
        with tempfile.TemporaryDirectory() as td:
            result = pier_cap_detail(self._project(), td)
            self.assertTrue(Path(result["dxf"]).is_file())
            self.assertTrue(Path(result["svg"]).is_file())

    def test_pier_section_dxf_in_metres(self):
        """Verify DXF entities are in metres (pier height ≈ 9.81 m)."""
        import ezdxf
        from drawings import pier_section
        with tempfile.TemporaryDirectory() as td:
            result = pier_section(self._project(), td)
            doc = ezdxf.readfile(result["dxf"])
            msp = doc.modelspace()
            entities = list(msp)
            self.assertGreater(len(entities), 0)
            # Units should be metres (ezdxf.units.M = 6)
            self.assertEqual(doc.units, 6)  # metres


class TestReviewGate(unittest.TestCase):
    """Item 35 — REVIEW-GATE.md exists and is well-formed."""

    def test_review_gate_exists(self):
        gate = Path(__file__).parent / "REVIEW-GATE.md"
        self.assertTrue(gate.is_file(), "REVIEW-GATE.md not found.")

    def test_review_gate_covers_8_conflicts(self):
        gate = Path(__file__).parent / "REVIEW-GATE.md"
        content = gate.read_text(encoding="utf-8")
        for i in range(1, 9):
            self.assertIn(f"CONF-0{i}", content)

    def test_review_gate_has_disclaimer(self):
        gate = Path(__file__).parent / "REVIEW-GATE.md"
        content = gate.read_text(encoding="utf-8")
        self.assertIn("NOT FOR CONSTRUCTION", content)
        self.assertIn("qualified", content.lower())

    def test_review_gate_has_checklist(self):
        gate = Path(__file__).parent / "REVIEW-GATE.md"
        content = gate.read_text(encoding="utf-8")
        self.assertIn("- [ ]", content)


if __name__ == "__main__":
    unittest.main()
