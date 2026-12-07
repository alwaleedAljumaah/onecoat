"""Regression tests: the ported models must reproduce the pitched numbers."""

import math
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model"))

import cost_model as cm      # noqa: E402
import thermal_model as tm   # noqa: E402
import zipper_model as zm    # noqa: E402


class ThermalModel(unittest.TestCase):
    def setUp(self):
        self.p = tm.Params()

    def test_body_heat_production(self):
        self.assertAlmostEqual(tm.metabolic_heat(self.p), 73.3, places=1)

    def test_draft_spec_bag_loses_more_than_body_makes(self):
        self.assertAlmostEqual(tm.heat_loss("Bag", self.p), 161, delta=1)
        self.assertGreater(tm.heat_loss("Bag", self.p), tm.metabolic_heat(self.p))

    def test_states_ordered_by_warmth(self):
        losses = [tm.heat_loss(s, self.p) for s in ("Jacket", "Coat", "Bag")]
        self.assertEqual(losses, sorted(losses, reverse=True))
        self.assertLess(losses[0], tm.street_clothes_loss(self.p))

    def test_bag_sizing_at_minus_14(self):
        u = tm.required_uniform_fill("Bag", self.p)
        self.assertAlmostEqual(u, 569, delta=2)
        mass = tm.fill_mass_kg("Bag", replace(self.p, torso=u, limb=u))
        self.assertAlmostEqual(mass, 1.17, delta=0.01)
        # at the sized fill, loss equals production
        self.assertAlmostEqual(tm.heat_loss("Bag", replace(self.p, torso=u, limb=u)),
                               tm.metabolic_heat(self.p), delta=0.5)

    def test_warmer_nights_need_less_fill(self):
        need = [tm.required_uniform_fill("Bag", tm.Params(Ta=t)) for t in (0, -5, -14)]
        self.assertAlmostEqual(need[0], 288, delta=2)
        self.assertAlmostEqual(need[1], 375, delta=2)
        self.assertEqual(need, sorted(need))

    def test_comfort_limit_is_balance_point(self):
        T = tm.comfort_limit("Coat", self.p)
        self.assertAlmostEqual(tm.heat_loss("Coat", self.p, Ta=T),
                               tm.metabolic_heat(self.p), places=6)

    def test_pad_matters(self):
        no_pad = replace(self.p, pad=0.0)
        self.assertGreater(tm.heat_loss("Bag", no_pad), tm.heat_loss("Bag", self.p))


class ZipperModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = zm.summary()

    def test_reachable_and_unreachable(self):
        self.assertEqual(self.r["reachable"], 24)
        self.assertEqual(len(self.r["unreachable"]), 8)
        self.assertTrue(all(s[2] == 0 and s[3] == 0 for s in self.r["unreachable"]))

    def test_graph_properties(self):
        self.assertEqual(self.r["transitions"], 92)
        self.assertTrue(self.r["strongly_connected"])
        self.assertEqual(self.r["diameter"], 7)
        self.assertEqual(self.r["blocked_pairs"], 28)

    def test_distance_table(self):
        t = self.r["distance_table"]
        self.assertEqual(t["Coat"], {"Coat": 0, "Jacket": 4, "Bag": 1})
        self.assertEqual(t["Jacket"], {"Coat": 4, "Jacket": 0, "Bag": 5})
        self.assertEqual(t["Bag"], {"Coat": 1, "Jacket": 5, "Bag": 0})

    def test_coat_to_bag_is_one_gloved_action(self):
        self.assertEqual(zm.shortest_path(zm.COAT, zm.TARGETS["Bag"]), ["z3"])

    def test_belt_guards_waist_zipper(self):
        self.assertTrue(zm.blocked_reason(zm.COAT, "z2"))


class CostModel(unittest.TestCase):
    def test_pitched_unit_cost(self):
        self.assertAlmostEqual(cm.unit_cost(), 151.94, places=2)
        self.assertAlmostEqual(cm.unit_cost(volunteer=True), 62.19, places=2)

    def test_price_floor(self):
        self.assertAlmostEqual(cm.public_price_floor(100, 1), 200)
        with self.assertRaises(ValueError):
            cm.public_price_floor(100, -1)
        self.assertTrue(math.isclose(cm.public_price_floor(151.94, 0), 151.94))


if __name__ == "__main__":
    unittest.main()
