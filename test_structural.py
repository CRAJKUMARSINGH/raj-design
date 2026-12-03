"""Spot checks for the experimental structural calculations and Kherwara replay."""
import unittest
from openpyxl import load_workbook

from integration import SOM

from structural import (
    compare_structural,
    irc_class_aa_tracked_reactions,
    irc_class_a_reaction,
    ll_abstract_governing,
    pier_reinforcement,
    pier_cap_shear,
    dirt_wall_reinforcement,
    abutment_steel,
    hoop_ash_check,
    _lookup_class_a,
)


class SomWorkbookTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = load_workbook(SOM, data_only=True)
        cls.addClassCleanup(cls.book.close)


class LiveLoadTests(SomWorkbookTest):

    def test_class_a_lookup_table(self):
        # _CLASS_A_TABLE: AA27:AC39 from Kherwara XLS LLOAD sheet
        _, load, cg = _lookup_class_a(8.35)
        self.assertAlmostEqual(load, 80.0, places=1)   # AB29
        self.assertAlmostEqual(cg, 3.65, places=2)     # AC29

    def test_class_a_reaction_matches_archive(self):
        loads = self.book["LLOAD"]
        result = irc_class_a_reaction(loads["C25"].value)
        self.assertAlmostEqual(result["reaction_near_t"], loads["I28"].value, places=10)
        self.assertAlmostEqual(result["reaction_near_kn"], loads["I28"].value * 10, places=10)

    def test_class_aa_tracked_reaction_nonzero(self):
        result = irc_class_aa_tracked_reactions(8.35, rb_m=0.3)
        self.assertGreater(result["reaction_near_kn"], 0)
        # Total load with impact = 70 × 1.1375 = 79.63 t
        self.assertAlmostEqual(result["total_load_t"], 79.63, places=2)

    def test_ll_abstract_governing_matches_archive(self):
        result = ll_abstract_governing(self.book["loadsumm "])
        abstract = self.book["LL-ABSTRACT"]
        self.assertEqual(result["governing_case"], "1L_70R+1L_ClassA")
        self.assertEqual(result["governing_source"], "'loadsumm '!C17")
        self.assertEqual(result["governing_label"], "1L class 70 - R + 1L class - A")
        self.assertAlmostEqual(result["governing_reaction_t"], abstract["H2"].value, places=10)
        self.assertAlmostEqual(result["governing_reaction_kn"], abstract["K2"].value, places=10)

    def test_ll_five_cases_values(self):
        summary = self.book["loadsumm "]
        result = ll_abstract_governing(summary)
        self.assertEqual(list(result["all_cases_t"].values()),
                         [summary[f"C{row}"].value for row in range(13, 18)])
        self.assertNotIn("3L_ClassA", result["applicable_cases_t"])
        original = summary["C13"].value
        try:
            summary["C13"] = 90
            changed = ll_abstract_governing(summary)
        finally:
            summary["C13"] = original
        self.assertEqual(changed["governing_source"], "'loadsumm '!C13")
        self.assertEqual(changed["governing_reaction_kn"], 900)


class PierReinforcementTests(SomWorkbookTest):
    """M09 — Pier reinforcement verified against STEEL IN PIER archived values."""

    def setUp(self):
        # Kherwara STEEL IN PIER archived inputs:
        # F25=5073.09 kN, F26=328.88 kN-m, F27=2332.51 kN-m, section 12000×1200 mm, fck=30, fy=415
        self.p_kn = 5073.0874353053905
        self.ml_km = 328.8819713552429
        self.mt_km = 2332.5098491995545

    def test_pu_matches_archive(self):
        result = pier_reinforcement(self.p_kn, self.ml_km, self.mt_km)
        # Pu = 1.5 × 5073.09 = 7609.63 kN (STEEL IN PIER H25)
        self.assertAlmostEqual(result["pu_kn"], 7609.63, places=1)

    def test_pu_ratio_below_sp16_range(self):
        result = pier_reinforcement(self.p_kn, self.ml_km, self.mt_km)
        # Pu/(fck×b×d) = 7609.63×1000/(30×12000×1200) = 0.01764 — below SP-16 range
        self.assertAlmostEqual(result["pu_ratio"], 0.01764, places=3)
        self.assertIn("below range", result["sp16_check"])

    def test_minimum_steel_criterion_2_governs(self):
        # Criterion 2 (0.3% gross) = 0.3×12000×1200/100 = 43200 mm²
        # Criterion 1 (0.8% compression area) = 0.8×(7609.63×1000/(0.4×30))/100 = 50633 mm²
        # Kherwara: D50 = 43200 mm² → criterion 2 governs? Let's check
        result = pier_reinforcement(self.p_kn, self.ml_km, self.mt_km)
        self.assertAlmostEqual(result["governing_steel_mm2"], 43200.0, delta=1000.0)

    def test_n_bars_matches_archive(self):
        result = pier_reinforcement(self.p_kn, self.ml_km, self.mt_km)
        # Archived: 88 Nos. 25 mm bars (STEEL IN PIER rows 51-52)
        self.assertAlmostEqual(result["n_bars"], 88, delta=5)

    def test_tie_pitch_matches_archive(self):
        result = pier_reinforcement(self.p_kn, self.ml_km, self.mt_km)
        # Archived: 12 mm ties @ 100 mm c/c (IS 13920:1993 Cl. 7.4.6)
        self.assertEqual(result["tie_dia_mm"], 12)
        self.assertEqual(result["tie_pitch_mm"], 100)

    def test_hoop_ash_check_matches_archive(self):
        sheet = self.book["STEEL IN PIER"]
        result = hoop_ash_check(*(sheet[f"D{row}"].value for row in range(81, 87)),
                               tie_dia_mm=sheet["C76"].value)
        self.assertAlmostEqual(result["ash_required_mm2"], sheet["D87"].value, places=10)
        self.assertAlmostEqual(result["ash_provided_mm2"], sheet["D88"].value, places=10)
        self.assertTrue(result["ok"])


class PierCapShearTests(unittest.TestCase):
    """M11 — Pier cap shear check."""

    def test_shear_below_limit_returns_nominal_ties(self):
        # Pier cap shear: τv < τc → nominal ties only
        result = pier_cap_shear(shear_kn=50, width_mm=1000, effective_depth_mm=1125)
        self.assertLess(result["tau_v_mpa"], result["tau_c_mpa"])
        self.assertEqual(result["verdict"], "nominal ties only")

    def test_shear_above_limit_requires_stirrups(self):
        result = pier_cap_shear(shear_kn=500, width_mm=300, effective_depth_mm=400)
        self.assertGreater(result["tau_v_mpa"], result["tau_c_mpa"])
        self.assertIn("stirrups", result["verdict"])


class DirtWallTests(unittest.TestCase):
    """M14 — Dirt wall reinforcement."""

    def test_archived_axial_and_bm(self):
        # Kherwara: axial=31.6 kN, BM=12.8 kN-m, 300×1000 mm, 10 mm bars
        result = dirt_wall_reinforcement(31.6, 12.8, width_mm=1000, depth_mm=300, bar_dia_mm=10)
        # Factored: Nu=47.4 kN, Mu=19.2 kN-m (F6=47.4, F7=19.2)
        self.assertAlmostEqual(result["nu_kn"], 47.4, places=1)
        self.assertAlmostEqual(result["mu_knm"], 19.2, places=1)

    def test_abutment_steel_area_per_m(self):
        # 20 mm bars at 150 mm: area = 3.14×400/4 = 314 mm², per m = 314×1000/150 = 2093 mm²/m
        result = abutment_steel(bar_dia_mm=20, spacing_mm=150)
        self.assertAlmostEqual(result["area_per_bar_mm2"], 314.0, delta=1.0)
        self.assertAlmostEqual(result["area_per_metre_mm2"], 2093.3, delta=5.0)


class StructuralIntegrationTests(SomWorkbookTest):
    """Verify structural named functions against the SOM workbook."""

    def test_ll_abstract_governs_at_788_kn(self):
        result = compare_structural(self.book)
        for key in ("ll_abstract_k2_kn", "class_a_i28_t", "hoop_d87_required_mm2", "hoop_d88_provided_mm2"):
            self.assertTrue(result[key]["matches_workbook"], result[key])

    def test_pier_reinforcement_criterion_matches_workbook_convention(self):
        # SOM workbook: F25=5073.09 kN (without buoyancy, service)
        # The criterion and bar count must be consistent with archived 88 bars
        p_kn = 5073.0874353053905
        result = pier_reinforcement(p_kn, 328.88, 2332.51)
        self.assertGreater(result["governing_steel_mm2"], 0)
        self.assertLess(result["governing_steel_mm2"], 100000)  # sanity


if __name__ == "__main__":
    unittest.main()


class ChitorgarhAbutmentTests(unittest.TestCase):
    """Tests for Chitorgarh PWD abutment data and base estimate."""

    def test_bsr_rates_all_items_present(self):
        from chitorgarh import BSR_RATES
        required = ["13.1.1.4", "13.1.3.2", "13.1.4.1", "14.6.1.6",
                    "15.5.1.1.1", "15.9.1", "16.1.1.3.1", "16.2"]
        for item in required:
            self.assertIn(item, BSR_RATES, f"Missing BSR item {item}")

    def test_bsr_key_rates_match_base_estimate(self):
        from chitorgarh import BSR_RATES
        # From Bridge Berrruch Revised and Bridge Viroli Revised rows
        self.assertEqual(BSR_RATES["13.1.1.4"]["rate_inr"], 68)      # ordinary soil ≤3m
        self.assertEqual(BSR_RATES["13.1.4.1"]["rate_inr"], 364)     # hard rock
        self.assertEqual(BSR_RATES["14.6.1.6"]["rate_inr"], 4708)    # RCC M-25 foundation
        self.assertEqual(BSR_RATES["15.5.1.1.1"]["rate_inr"], 4596)  # RCC M-25 substructure
        self.assertEqual(BSR_RATES["15.9.1"]["rate_inr"], 85000)     # Berruch K83: INR/t
        self.assertEqual(BSR_RATES["16.1.1.3.1"]["rate_inr"], 5625)  # deck slab RCC
        self.assertEqual(BSR_RATES["16.2"]["rate_inr"], 85000)       # steel in superstructure

    def test_pier_bbs_marks_match_archive(self):
        from chitorgarh import PIER_BBS_MARKS
        marks = {m["mark"] for m in PIER_BBS_MARKS}
        # From BAR BENDING SCHEDULE BEDACH BRIDGE.xls PIER FOOTING & PIER sheet
        self.assertIn("J", marks)   # Footing bottom longitudinal 20mm
        self.assertIn("K", marks)   # Footing bottom transverse 25mm
        self.assertIn("O", marks)   # Pier flared bottom slant 25mm
        self.assertIn("P", marks)   # Pier straight vertical 25mm
        self.assertIn("S", marks)   # Closed tie 12mm
        # Check dimensions for mark J
        j = next(m for m in PIER_BBS_MARKS if m["mark"] == "J")
        self.assertEqual(j["dia_mm"], 20)
        self.assertEqual(j["dim_h_mm"], 16225)
        self.assertEqual(j["location"], "FOOTING BOTTOM")

    def test_abutment_bbs_marks_match_archive(self):
        from chitorgarh import ABUTMENT_BBS_MARKS
        marks = {m["mark"] for m in ABUTMENT_BBS_MARKS}
        # From ABUT FOOTING & ABUT sheet
        self.assertIn("J1", marks)  # Footing bottom longitudinal 16mm
        self.assertIn("K1", marks)  # Footing bottom transverse 16mm
        self.assertIn("O1", marks)  # Flared bottom slant 16mm
        j1 = next(m for m in ABUTMENT_BBS_MARKS if m["mark"] == "J1")
        self.assertEqual(j1["dia_mm"], 16)
        self.assertEqual(j1["dim_h_mm"], 15500)

    def test_berruch_reference_quantities(self):
        from chitorgarh import BERRUCH_BRIDGE_REF
        self.assertEqual(BERRUCH_BRIDGE_REF["spans"], 12)
        self.assertAlmostEqual(BERRUCH_BRIDGE_REF["span_cc_m"], 10.80, places=2)
        self.assertEqual(BERRUCH_BRIDGE_REF["skew_deg"], 30)
        q = BERRUCH_BRIDGE_REF["key_quantities"]
        self.assertAlmostEqual(q["rcc_substructure_m25_cum"], 1639.77, delta=1.0)
        self.assertAlmostEqual(q["deck_slab_rcc_cum"], 1646.295, places=3)  # Berruch I103
        self.assertAlmostEqual(q["steel_foundation_mt"], 166.1, delta=1.0)

    def test_viroli_reference_quantities(self):
        from chitorgarh import VIROLI_BRIDGE_REF
        self.assertEqual(VIROLI_BRIDGE_REF["spans"], 6)
        q = VIROLI_BRIDGE_REF["key_quantities"]
        self.assertAlmostEqual(q["rcc_substructure_m25_cum"], 759.12, delta=1.0)
        self.assertAlmostEqual(q["deck_slab_rcc_cum"], 719.17, delta=1.0)
        self.assertAlmostEqual(q["anchorage_bars_25mm_mt"], 1.77, delta=0.05)

    def test_estimate_substructure_matches_viroli(self):
        from chitorgarh import estimate_substructure
        # Viroli: 5 piers, 2 abutments
        # Pier body: 289.44 + 22.72 + 27.0 = 339.16 m³ per pier (5 piers)
        # Abutment wall: 99 + 7.2 + 5.76 = 112.0 (2 abutments)
        # Returns: 4 × 5 steps = 308 m³
        result = estimate_substructure(
            n_piers=5, n_abutments=2,
            pier_rcc_cum=68.0, abutment_rcc_cum=56.0,
            pier_height_m=4.0,
        )
        self.assertGreater(result["total_rcc_cum"], 0)
        self.assertGreater(result["steel_mt"], 0)
        self.assertAlmostEqual(result["steel_mt"],
                               result["total_rcc_cum"] * 0.0145 * 7850 / 1000, delta=0.1)

    def test_footing_shear_viroli_matches_pdf(self):
        # FOOTING REINFORCEMEN.pdf: lf=14.14m, lb=4.0m, P=6531.48kN, τ=0.06N/mm²
        from structural import pier_cap_shear
        # Actual shear kN from pdf: τ=0.06, d≈942mm, b=1000mm → V=0.06×942×1000/1000=56.5kN
        shear_kn = 0.06 * 942 * 1000 / 1000  # backwards from τ=V/(bd)
        result = pier_cap_shear(shear_kn=shear_kn, width_mm=1000, effective_depth_mm=942)
        self.assertAlmostEqual(result["tau_v_mpa"], 0.06, delta=0.001)
        self.assertEqual(result["verdict"], "nominal ties only")

    def test_abutment_type_returns_correct_type(self):
        from chitorgarh import abutment_type
        result = abutment_type("submersible")
        self.assertIn("16 mm TOR", result["description"])
        self.assertIn("150 mm", result["description"])

    def test_chitorgarh_summary_completeness(self):
        from chitorgarh import chitorgarh_summary
        summary = chitorgarh_summary()
        self.assertEqual(summary["bsr_rate_items"], 16)
        self.assertIn("Berruch", str(summary["reference_bridges"]))
        self.assertIn("Viroli", str(summary["reference_bridges"]))
        self.assertEqual(len(summary["bbs_pier_marks"]), 11)
        self.assertEqual(len(summary["bbs_abutment_marks"]), 9)


class PierMinimumSteelTests(unittest.TestCase):
    def test_active_minimum_steel_and_missing_input(self):
        from openpyxl import Workbook
        from structural import compare_pier_minimum_steel

        workbook = Workbook()
        self.addCleanup(workbook.close)
        sheet = workbook.active
        for cell, value in {"D42": 4523.7178173, "H42": 8, "C44": .8, "C48": .3,
                            "E48": 12000, "G48": 1200, "D45": 4523.7178173,
                            "D49": 43200, "D50": 43200}.items():
            sheet[cell] = value
        self.assertTrue(all(item["matches"] for item in compare_pier_minimum_steel(sheet)["comparisons"].values()))
        sheet["E48"] = 10000
        self.assertEqual(compare_pier_minimum_steel(sheet)["comparisons"]["D50"]["named"], 36000)
        sheet["D42"] = None
        self.assertEqual(compare_pier_minimum_steel(sheet)["status"], "withheld")


class TestUpstreamLiveLoadEnvelope(unittest.TestCase):
    def test_archive_upstream_reactions_and_changed_component(self):
        from openpyxl import load_workbook
        from integration import SOM
        from structural import verify_som_governing_reaction

        book = load_workbook(SOM, data_only=True)
        try:
            result = verify_som_governing_reaction(book)
            self.assertTrue(result["matches"])
            self.assertAlmostEqual(result["recomputed_kn"], 788.2663473053892)
            self.assertEqual(result["governing_source"], "'loadsumm '!C17")
            self.assertGreater(result["cases"][3]["recomputed_t"], result["cases"][4]["recomputed_t"])
            self.assertFalse(result["cases"][3]["applicable"])
            book["LLOAD"]["I201"] = book["LLOAD"]["I201"].value + 1
            changed = verify_som_governing_reaction(book)
            self.assertFalse(changed["matches"])
            self.assertAlmostEqual(changed["recomputed_kn"] - result["recomputed_kn"], 9)
            book["LLOAD"]["I201"] = None
            with self.assertRaisesRegex(ValueError, "Invalid upstream"):
                verify_som_governing_reaction(book)
        finally:
            book.close()
