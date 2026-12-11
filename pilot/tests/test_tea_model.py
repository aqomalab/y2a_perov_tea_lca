"""Tests of the layer-swap cost model (pilot/tea/model.py) on toy data with known answers. Agent code (Claude)."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tea"))
import cpi  # noqa: E402
import model  # noqa: E402

FLAT = {2016: 100.0, 2025: 100.0}     # toy CPI: no inflation
DOUBLE = {2016: 100.0, 2025: 200.0}   # toy CPI: prices double


def line(i, step, item, u, p, lo=None, hi=None, year=2016):
    return model.make_line(line_id=i, step=step, category="material", item=item, usage_nominal=u,
                           price_nominal=p, price_low=lo, price_high=hi, price_year=year)


class ToyModelTest(unittest.TestCase):
    def setUp(self):
        self.lines = [line("a", "glass", "FTO glass", 1, 12),        # 12 per m2
                      line("b", "htm", "P3HT", 0.25, 80),           # 20 per m2
                      line("c", "metal", "Ag", 2, 1.5)]             # 3 per m2

    def test_nominal_sum_and_cpi(self):
        self.assertAlmostEqual(model.nominal_cost(self.lines, FLAT)[0], 35.0)
        self.assertAlmostEqual(model.nominal_cost(self.lines, DOUBLE)[0], 70.0)

    def test_real_cpi_factor(self):
        c = cpi.load()   # pilot/tea/cpi_u_annual.csv
        self.assertAlmostEqual(cpi.to_usd2025(100, 2016, c), 100 * c[2025] / c[2016])
        self.assertGreater(c[2025], c[2016])

    def test_per_watt(self):
        # 100 USD per m2 at 10 % gives 100 W per m2, so 1 USD per W
        self.assertAlmostEqual(model.per_watt(100, 10), 1.0)

    def test_swaps(self):
        swaps = [{"action": "remove_step", "step": "metal"},
                 {"action": "replace_item", "step": "htm", "item": "P3HT", "new_line_id": "s1", "new_step": "htm",
                  "new_category": "material", "new_item": "PCBM", "new_usage_nominal": "0.25",
                  "new_price_nominal": "40", "new_price_year": "2016", "new_source_loc": "toy"},
                 {"action": "add_line", "new_line_id": "s2", "new_step": "spray", "new_category": "material",
                  "new_item": "NiOx precursor", "new_usage_nominal": "1", "new_price_nominal": "2",
                  "new_price_year": "2016", "new_source_loc": "toy"}]
        out, log = model.apply_swaps(self.lines, swaps)
        self.assertEqual(sorted(x["item"] for x in out), ["FTO glass", "NiOx precursor", "PCBM"])
        self.assertAlmostEqual(model.nominal_cost(out, FLAT)[0], 12 + 10 + 2)
        self.assertEqual(len(log), 3)
        self.assertEqual(len(self.lines), 3)   # the reference lines are not changed

    def test_swap_that_matches_nothing_fails(self):
        with self.assertRaises(ValueError):
            model.apply_swaps(self.lines, [{"action": "remove_step", "step": "no such step"}])

    def test_missing_price_year_fails(self):
        with self.assertRaises(ValueError):
            model.make_line(line_id="x", item="x", usage_nominal=1, price_nominal=1, price_year="")

    def test_two_half_normal_percentiles(self):
        # median = nominal, P10 = low, P90 = high (Chang 2017, PDF p5)
        z = np.random.default_rng(1).standard_normal(400_000)
        v = model.two_half_normal(10.0, 8.0, 16.0, z)
        p10, p50, p90 = np.percentile(v, [10, 50, 90])
        self.assertAlmostEqual(p10, 8.0, delta=0.03)
        self.assertAlmostEqual(p50, 10.0, delta=0.03)
        self.assertAlmostEqual(p90, 16.0, delta=0.05)

    def test_monte_carlo_without_ranges_is_the_nominal(self):
        total, _, clipped = model.monte_carlo(self.lines, n=100, cpi_table=FLAT)
        self.assertTrue(np.allclose(total, 35.0))
        self.assertEqual(clipped, 0)

    def test_monte_carlo_is_repeatable(self):
        lines = [line("a", "s", "x", 1, 10, 5, 20)]
        a = model.monte_carlo(lines, n=1000, cpi_table=FLAT)[0]
        b = model.monte_carlo(lines, n=1000, cpi_table=FLAT)[0]
        self.assertTrue(np.array_equal(a, b))


class HandSheetTest(unittest.TestCase):
    def test_reads_only_the_chosen_sequence(self):
        import tempfile
        from openpyxl import load_workbook
        hand = Path(__file__).resolve().parents[2] / "hand" / "chang2017_materials.xlsx"
        if not hand.exists():
            self.skipTest("no hand sheet")
        wb = load_workbook(hand)            # the template's own headers; toy values, saved to a temp file
        ws = wb["materials"]
        ws.append([])                       # keep row 2 untouched
        ws["A2"], ws["D2"], ws["E2"], ws["F2"], ws["I2"], ws["J2"] = "glass", "X", "FTO glass", 1, "m2", 12
        ws["A3"], ws["B3"], ws["E3"], ws["F3"], ws["J3"] = "gold", "X", "Au", 5, 46
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "toy.xlsx"
            wb.save(path)
            lines = model.load_hand_sheet(path, sequence="C")
        self.assertEqual([x["item"] for x in lines], ["FTO glass"])
        self.assertEqual(lines[0]["price_year"], 2016)
        self.assertIn("cost_year_assumed", lines[0]["flags"])


if __name__ == "__main__":
    unittest.main()
