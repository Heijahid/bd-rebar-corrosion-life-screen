import math, unittest
from corrosion import *

class T(unittest.TestCase):
    def test_carbonation(self): self.assertAlmostEqual(carbonation_years(40,4),100)
    def test_carbonation_cover_squared(self): self.assertAlmostEqual(carbonation_years(20,4)*4,carbonation_years(40,4))
    def test_chloride_zero_time(self): self.assertEqual(chloride_at(40,0,0.8,5e-12),0)
    def test_chloride_surface_below_crit(self): self.assertTrue(math.isinf(chloride_years(40,0.3,0.4,5e-12)))
    def test_chloride_solve_back(self):
        t=chloride_years(40,0.8,0.4,5e-12); self.assertAlmostEqual(chloride_at(40,t,0.8,5e-12),0.4,places=5)
    def test_more_cover_longer(self): self.assertGreater(chloride_years(60,0.8,0.4,5e-12),chloride_years(40,0.8,0.4,5e-12))
    def test_lower_d_longer(self): self.assertGreater(chloride_years(40,0.8,0.4,1e-12),chloride_years(40,0.8,0.4,5e-12))
    def test_governing_min(self):
        r=assess(); self.assertAlmostEqual(r["initiation_years"],min(r["carbonation_years"],r["chloride_years"]))
    def test_remaining(self):
        r=assess(age=15,propagation=6); self.assertAlmostEqual(r["remaining_years"],r["initiation_years"]-9)
    def test_risk_critical_old(self): self.assertEqual(assess(age=200)["risk"],"Critical")
    def test_mc_seeded(self): self.assertEqual(monte_carlo(n=500),monte_carlo(n=500))
    def test_mc_prob_range(self):
        m=monte_carlo(n=500); self.assertTrue(0<=m["p_expired"]<=1)
    def test_interventions_positive(self): self.assertTrue(all(g>=-1e-9 for _,g in interventions()))
    def test_invalid(self):
        with self.assertRaises(ValueError): carbonation_years(0,4)
if __name__=="__main__": unittest.main()
