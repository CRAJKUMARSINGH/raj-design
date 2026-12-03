import unittest
from design import geometry,abutment,footing,quantities,som_abutment_bearing
class Tests(unittest.TestCase):
 def test_sirval(self):
  g=geometry(8,10.8,8.4,1.2,0,87.75,89.78);self.assertAlmostEqual(g['length'],86.4);self.assertAlmostEqual(g['normal_clear_span'],9.6)
 def test_som_abutment(self):
  r=abutment(1004.041,8.05,4132.472,471.349,194.4,.6,200);self.assertAlmostEqual(r['overturning'],8.77,places=2);self.assertAlmostEqual(r['sliding'],3.1,places=1);self.assertAlmostEqual(r['q_max'],160.06,delta=.1);self.assertAlmostEqual(r['q_max_exact'],159.9225678)
  self.assertEqual(r['resultant'],3.65);self.assertEqual(r['eccentricity'],0.38)
  legacy = som_abutment_bearing(1004.041,8.05,4132.472,471.349)
  self.assertEqual(legacy, dict(resultant_m=3.65, eccentricity_m=.38,
                               positive_edge_kpa=160.06, negative_edge_kpa=89.4))
 def test_uplift(self):
  result = footing(100,2,2,0,100,200)
  self.assertFalse(result['full_contact'])
  self.assertIsNone(result['within_sbc'])
 def test_abutment_withholds_bearing_on_uplift_and_keeps_both_edges(self):
  result = abutment(100, 2, 260, 100, 25, .6, 400)
  self.assertLess(result['q_min'], 0)
  self.assertGreater(result['q_max'], 50)
  self.assertFalse(result['full_contact'])
  self.assertIsNone(result['within_sbc'])
 def test_invalid(self):
  with self.assertRaises(ValueError): geometry(8,1,8,2,0,0,0)
class PressureRegression(unittest.TestCase):
    def test_sign_reversals_and_axis_swap(self):
        from itertools import product
        from design import pier_stability_check

        for x_sign, y_sign in product((-1, 1), repeat=2):
            with self.subTest(x_sign=x_sign, y_sign=y_sign):
                mx, my = 48 * x_sign, 16 * y_sign
                cases = (footing(600, 2, 4, mx, my, 90),
                         footing(600, 4, 2, my, mx, 90))
                for result in cases:
                    self.assertEqual((result["q_min"], result["q_max"]), (60, 90))
                    self.assertIs(result["within_sbc"], True)
                pier = pier_stability_check(600, mx, my, 8, 32 / 6, 16 / 6, 90)
                self.assertEqual((pier["q_min_biaxial_kpa"], pier["q_max_biaxial_kpa"]), (60, 90))

    def test_kern_boundary_and_pressure_range(self):
        at_kern = footing(120, 2, 2, -20, 20, 60)
        self.assertEqual(at_kern["q_min"], 0)
        self.assertIs(at_kern["within_sbc"], True)
        lifted = footing(120, 2, 2, -20.01, 20, 200)
        self.assertIsNone(lifted["within_sbc"])
        self.assertIn("uplift", lifted["withholding_reason"])
        with self.assertRaisesRegex(ValueError, "numerical range"):
            footing(120, 1e-300, 1e-300, 0, 0, 200)


if __name__ == "__main__":
    unittest.main()
