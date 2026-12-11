"""Tests of the Chang 2017 non-material cost reconstruction (pilot/tea/chang_coo.py). Agent code (Claude)."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tea"))
import chang_coo as c  # noqa: E402

# toy factory: 8760 m2 per year, so one tool of 1 m2/h with no down time is exactly one tool
FAC = {"factory_throughput": 8760, "depreciation_equipment_facilities": 7, "depreciation_building": 14,
       "factory_yield": 100, "operator_cost": 10, "maintenance_technician_cost": 20, "indirect_labour_ratio": 0,
       "floor_space_ratio": 2, "building_cost": 1000, "building_facility_maintenance_rate": 0,
       "electricity_price": 0.1, "electricity_for_services": 1}
ZERO = {p: 0.0 for p in c.EQ_PARAMS}


def tool(**kw):
    e = dict(ZERO, throughput_m2_per_h=1.0)
    e.update(kw)
    return e


class ToyCooTest(unittest.TestCase):
    def test_depreciation(self):
        # 0.7 M USD over 7 years = 100,000 USD per year, over 8760 m2
        r = c.step_cost(tool(tool_cost_MUSD=0.7, facility_pct_of_tool=0), FAC)
        self.assertAlmostEqual(r["depreciation"], 100_000 / 8760)

    def test_two_tools_when_half_throughput(self):
        one = c.step_cost(tool(tool_cost_MUSD=0.7), FAC)["depreciation"]
        two = c.step_cost(tool(tool_cost_MUSD=0.7, throughput_m2_per_h=0.5), FAC)["depreciation"]
        self.assertAlmostEqual(two, 2 * one)

    def test_building(self):
        # 10 m2 footprint x 2 x 1000 USD/m2 = 20,000 USD over 14 years
        r = c.step_cost(tool(floor_m2=10), FAC)
        self.assertAlmostEqual(r["building"], 20_000 / 14 / 8760)

    def test_labour_and_electricity(self):
        # 1 operator x 8760 h x 10 USD/h per 8760 m2 = 10 USD/m2; 5 kW x 2 (services) x 0.1 USD/kWh = 1 USD/m2
        r = c.step_cost(tool(staff_operation=1, power_kW=5), FAC)
        self.assertAlmostEqual(r["labour"], 10.0)
        self.assertAlmostEqual(r["electricity"], 1.0)

    def test_downtime_needs_more_tools_and_maintenance_staff(self):
        # 50 % down: two tools; maintenance staff paid 4380 h per tool at 20 USD/h
        r = c.step_cost(tool(downtime_pct=50, staff_maintenance=1), FAC)
        self.assertAlmostEqual(r["labour"], 2 * 4380 * 20 / 8760)

    def test_whole_tools_round_up(self):
        r = c.step_cost(tool(tool_cost_MUSD=0.7, throughput_m2_per_h=0.8), FAC, whole_tools=True)
        self.assertAlmostEqual(r["depreciation"], 2 * 100_000 / 8760)

    def test_monte_carlo_never_nan(self):
        total, _ = c.monte_carlo(n=20000, seed=204)   # seed 204 drew a zero throughput before the redraw rule
        self.assertFalse(np.isnan(total).any())


class ChangSeqCRebuildTest(unittest.TestCase):
    """Regression: the rebuild stays within 5 % of the paper (CLAUDE.md A10, G1 rule)."""

    def test_within_5_percent(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tea"))
        import run_chang_validation as v
        res, _ = v.run()
        for k, target in v.TARGET.items():
            self.assertLess(abs(res[k] - target) / target, 0.05, k)



class ChenSwapTest(unittest.TestCase):
    def test_no_swap_is_chang_times_cpi_and_quotes_pass(self):
        import csv
        import run_swap as rs
        import cpi
        c = cpi.load()
        res, _ = rs.cost_case([], c, n=200)
        self.assertAlmostEqual(res["nominal"], 90.70 * c[2025] / c[2016], delta=0.05)
        path = Path(__file__).resolve().parents[1] / "tea" / "swaps" / "chen2019a_v1.csv"
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        if all((Path(__file__).resolve().parents[1] / r["source_pdf"]).exists() for r in rows if r["source_pdf"]):
            self.assertEqual(rs.quote_gate(rows), [])


if __name__ == "__main__":
    unittest.main()
