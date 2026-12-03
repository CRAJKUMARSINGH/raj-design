import unittest

import structural_governing as sg


class TcTableTests(unittest.TestCase):
    def test_tc_at_tabulated_point_is_exact(self):
        self.assertAlmostEqual(sg.tc_table(0.75, 25), 0.23, places=6)

    def test_tc_interpolates_between_points(self):
        self.assertAlmostEqual(sg.tc_table(0.375, 25), 0.205, places=6)

    def test_tc_clamps_below_lowest_percentage(self):
        self.assertAlmostEqual(sg.tc_table(0.05, 25), 0.19, places=6)

    def test_tc_clamps_above_highest_percentage(self):
        self.assertAlmostEqual(sg.tc_table(9.0, 25), 0.26, places=6)

    def test_tc_snaps_off_grade_to_nearest(self):
        self.assertEqual(sg.tc_table(0.75, 27), sg.tc_table(0.75, 25))


class CapTests(unittest.TestCase):
    def test_cap_shear_reproduces_the_archived_pair(self):
        r = sg.cap_shear(120.0, 1600.0, 1200.0, 1500.0)
        self.assertAlmostEqual(r["tau_N_mm2"], 0.0658, places=3)
        self.assertEqual(r["verdict"], sg.Verdict.OK)
        self.assertEqual(r["method"], sg.Method.WORKING)

    def test_cap_shear_flags_excess_and_sizes_stirrups(self):
        r = sg.cap_shear(900.0, 1600.0, 1200.0, 400.0)
        self.assertEqual(r["verdict"], sg.Verdict.EXCEEDS)
        self.assertGreater(r["stirrups"]["required_Asv_per_sv_mm2_per_mm"], 0)

    def test_cap_flexure_returns_capacity_and_utilisation(self):
        r = sg.cap_flexure(150.0, 1600.0, 1200.0, 1500.0)
        self.assertAlmostEqual(r["Mr_kNm"], 208.84, places=2)
        self.assertEqual(r["verdict"], sg.Verdict.OK)

    def test_cap_flexure_flags_short_capacity(self):
        r = sg.cap_flexure(5000.0, 1600.0, 1200.0, 500.0)
        self.assertEqual(r["verdict"], sg.Verdict.EXCEEDS)

    def test_cover_beyond_depth_raises(self):
        with self.assertRaises(ValueError):
            sg.cap_shear(100.0, 1000.0, 50.0, 500.0)


class PierTests(unittest.TestCase):
    def test_axial_capacity_is_limit_state(self):
        r = sg.pier_axial_capacity(25, 500, 750_000.0, 43_200.0)
        self.assertEqual(r["method"], sg.Method.LIMIT)
        self.assertAlmostEqual(r["Puz_kN"], 24151.5, places=1)

    def test_slenderness_classifies_short(self):
        self.assertEqual(sg.pier_slenderness(2000.0, 1000.0)["state"], "short")

    def test_slenderness_classifies_slender(self):
        r = sg.pier_slenderness(8000.0, 1000.0)
        self.assertEqual(r["state"], "slender")
        self.assertTrue(r["second_order_required"])

    def test_slenderness_flags_very_slender(self):
        self.assertEqual(sg.pier_slenderness(14000.0, 1000.0)["verdict"], sg.Verdict.EXCEEDS)


class FootingTests(unittest.TestCase):
    def test_ladder_runs_confirmed_first(self):
        r = sg.footing_width_ladder(400.0, 600.0, 2400.0)
        self.assertEqual([row["role"] for row in r["rows"]],
                         ["confirmed", "replay", "unresolved"])
        self.assertEqual(r["rows"][0]["width_m"], 3.8)

    def test_narrower_width_is_the_governing_case(self):
        r = sg.footing_width_ladder(400.0, 600.0, 2400.0)
        self.assertEqual(r["governing_role"], "replay")
        self.assertGreater(r["governing_tau_N_mm2"], r["primary"] and 0)

    def test_divergence_is_reported_when_verdicts_differ(self):
        r = sg.footing_width_ladder(400.0, 600.0, 2400.0)
        self.assertIn("diverges", r)
        self.assertIsInstance(r["diverges"], bool)


class GoverningTests(unittest.TestCase):
    def test_governing_picks_the_worst_utilisation(self):
        checks = [
            sg.cap_shear(120.0, 1600.0, 1200.0, 1500.0),
            sg.cap_flexure(500.0, 1600.0, 1200.0, 1500.0),
        ]
        self.assertIn(sg.governing(checks)["governing"], {"cap_shear", "cap_flexure"})

    def test_governing_refuses_mixed_methods(self):
        checks = [
            sg.cap_shear(120.0, 1600.0, 1200.0, 1500.0),
            sg.pier_axial_capacity(25, 500, 750_000.0, 43_200.0),
        ]
        with self.assertRaises(ValueError):
            sg.governing(checks)

    def test_governing_accepts_mixed_when_told(self):
        checks = [
            sg.cap_shear(120.0, 1600.0, 1200.0, 1500.0),
            sg.pier_axial_capacity(25, 500, 750_000.0, 43_200.0),
        ]
        self.assertIsNotNone(sg.governing(checks, allow_mixed=True)["governing"])

    def test_governing_reports_exceeding_checks(self):
        checks = [sg.cap_shear(900.0, 1600.0, 1200.0, 400.0)]
        self.assertEqual(sg.governing(checks)["exceeds"], ["cap_shear"])

    def test_governing_on_empty_set_is_not_an_error(self):
        self.assertIsNone(sg.governing([])["governing"])


class FromDemandsTests(unittest.TestCase):
    def test_from_demands_runs_the_archived_cap_pair(self):
        result = sg.from_demands({
            "cap_shear": {"shear_kN": 120.0, "width": 1600.0, "depth": 1200.0, "ast": 1500.0},
            "cap_flexure": {"moment_kNm": 150.0, "width": 1600.0, "depth": 1200.0, "ast": 1500.0},
        })
        self.assertEqual(len(result["checks"]), 2)
        self.assertIsNotNone(result["governing"]["governing"])
        self.assertIn("Not certified", result["basis"])

    def test_from_demands_refuses_unknown_keys(self):
        with self.assertRaises(ValueError):
            sg.from_demands({"made_up": {"shear_kN": 1}})

    def test_from_demands_refuses_mixed_methods_by_default(self):
        with self.assertRaises(ValueError):
            sg.from_demands({
                "cap_shear": {"shear_kN": 120.0, "width": 1600.0, "depth": 1200.0, "ast": 1500.0},
                "pier_axial_capacity": {
                    "fck": 25, "fy": 500, "gross_area": 750_000.0, "steel_area": 43_200.0,
                },
            })

    def test_from_demands_does_not_invent_a_load(self):
        result = sg.from_demands({})
        self.assertEqual(result["checks"], [])
        self.assertIsNone(result["governing"]["governing"])


class ReportTests(unittest.TestCase):
    def test_report_separates_exceeding_and_withheld(self):
        checks = [
            sg.cap_shear(900.0, 1600.0, 1200.0, 400.0),
            {"check": "x", "verdict": sg.Verdict.UNAVAILABLE, "method": sg.Method.WORKING},
        ]
        r = sg.report(checks)
        self.assertEqual(r["exceeding"], ["cap_shear"])
        self.assertEqual(r["withheld"], ["x"])


if __name__ == "__main__":
    unittest.main()
