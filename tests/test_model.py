import unittest

from phallopy import Params, simulate, summary
from phallopy.model import params_dict


class ModelTests(unittest.TestCase):
    def test_default_scales(self):
        p = Params()
        self.assertAlmostEqual(p.volume_erect_ml, 57.5)
        self.assertAlmostEqual(p.volume_erect_ml - p.volume_flaccid_ml, 32.5)
        self.assertGreater(p.pressure_mmhg(p.volume_erect_ml * 0.9), p.pressure_flaccid_mmhg)
        self.assertGreater(p.outflow_resistance(p.volume_flaccid_ml * 1.6),
                           p.outflow_resistance(p.volume_flaccid_ml))

    def test_default_curve(self):
        rows = simulate(Params(), duration_s=160.0, dt_s=0.05)
        sm = summary(rows)
        self.assertAlmostEqual(sm["volume_start_ml"], 25.0)
        self.assertGreater(sm["volume_end_ml"], 56.0)
        self.assertGreater(sm["pressure_end_mmhg"], 40.0)
        self.assertLess(sm["angle_start_deg"], -50.0)
        self.assertGreater(sm["angle_end_deg"], 15.0)
        self.assertTrue(50.0 < sm["t_volume_90_s"] < 140.0)
        self.assertIsNotNone(sm["t_angle_0_s"])

    def test_monotonic_and_deterministic(self):
        a = simulate(Params(), 120.0, 0.1)
        b = simulate(Params(), 120.0, 0.1)
        self.assertEqual(a, b)
        vols = [r["volume_ml"] for r in a]
        angs = [r["angle_deg"] for r in a]
        self.assertTrue(all(vols[i] <= vols[i + 1] + 1e-9 for i in range(len(vols) - 1)))
        self.assertTrue(all(angs[i] <= angs[i + 1] + 1e-9 for i in range(len(angs) - 1)))

    def test_validation(self):
        with self.assertRaises(ValueError):
            Params(distensibility=1.0)
        with self.assertRaises(ValueError):
            Params(expandability_per_mmhg=0)
        with self.assertRaises(ValueError):
            simulate(Params(), duration_s=0)
        self.assertIn("occlusion_gain", params_dict(Params()))


if __name__ == "__main__":
    unittest.main()
