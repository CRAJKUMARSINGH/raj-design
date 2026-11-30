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
if __name__=='__main__':unittest.main()
