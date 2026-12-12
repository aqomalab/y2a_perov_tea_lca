"""Tests of the Chang 2017 non-material cost reconstruction (pilot/tea/chang_coo.py). Agent code (Claude)."""
import sys
import json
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



class RangesTest(unittest.TestCase):
    """ranges.csv (make_ranges.py): every input has a unit, source and label; ranges are ordered; the Chang case
    gives back the Table 8 materials total."""

    def test_ranges(self):
        import csv
        import make_ranges as mr
        swap_file = Path(__file__).resolve().parents[1] / "tea" / "swaps" / "chen2019a_v1.csv"
        rows = list(csv.DictReader(open(swap_file, encoding="utf-8")))
        if not all((Path(__file__).resolve().parents[1] / r["source_pdf"]).exists() for r in rows if r["source_pdf"]):
            self.skipTest("full texts not on this computer")
        swap_rows = [r for r in rows if r["action"] not in ("source_only", "context")]
        why = {r["new_line_id"]: r["why"] for r in swap_rows if r["new_line_id"]}
        chang = mr.rows_for_case("Chang", [], why)
        pcbm = mr.rows_for_case("PCBM", [r for r in swap_rows if r["case"] in ("both", "PCBM")], why)
        for r in chang + pcbm:
            self.assertTrue(r["unit"] and r["source"] and r["label"], r["name"])
            self.assertLessEqual(r["low"], r["nominal"], r["name"])
            self.assertLessEqual(r["nominal"], r["high"], r["name"])
            self.assertEqual(r["varied"] == "yes", r["low"] < r["high"], r["name"])
        mat = {}
        for r in chang:
            if r["kind"].startswith("material"):
                mat.setdefault(r["name"].rsplit(" | ", 1)[0], []).append(r["nominal"])
        self.assertAlmostEqual(sum(u * p for u, p in mat.values()), 62.19, delta=62.19 * 0.001)
        self.assertEqual(sum(r["kind"] == "equipment" for r in chang), 9 * len(c.SEQ_C_STEPS))
        self.assertEqual(sum(r["kind"] == "equipment" for r in pcbm), 9 * (len(c.SEQ_C_STEPS) - 1))
        self.assertEqual({r["label"] for r in pcbm if r["group"] == "PCBM"}, {"[V]"})



class SensitivityModelTest(unittest.TestCase):
    """sensitivity.py reads only ranges.csv. At u = 0.5 it must give the nominal cost of run_swap.py (within 0.1 %),
    and with random u the same P10/median/P90 as the Monte Carlo (within 2 %, different random draws)."""

    def test_same_as_monte_carlo(self):
        import csv
        import cpi
        import run_swap
        import sensitivity as sa
        if not sa.RANGES.exists():
            self.skipTest("ranges.csv not made yet (make_ranges.py)")
        swap_file = Path(__file__).resolve().parents[1] / "tea" / "swaps" / "chen2019a_v1.csv"
        sw = [r for r in csv.DictReader(open(swap_file, encoding="utf-8")) if r["action"] not in ("source_only", "context")]
        table = cpi.load()
        for case, sel in [("Chang 2017 Seq C (no swap)", []),
                          ("chen2019a, ETL PCBM", [r for r in sw if r["case"] in ("both", "PCBM")])]:
            rows = sa.load_case(case)
            d = len(sa.varied(rows))
            res, _ = run_swap.cost_case(sel, table, n=10000)
            self.assertAlmostEqual(sa.cost(rows, np.full((1, d), 0.5), table)[0], res["nominal"],
                                   delta=res["nominal"] * 0.001)
            y = sa.cost(rows, np.random.default_rng(20261213).random((10000, d)), table)
            for q, k in zip(np.percentile(y, [10, 50, 90]), ("p10", "median", "p90")):
                self.assertAlmostEqual(q, res[k], delta=res[k] * 0.02, msg=f"{case} {k}")
            low = sa.values_from_u(rows, np.zeros((1, d)))
            for r in rows:
                if r["name"].endswith("throughput_m2_per_h"):
                    self.assertGreater(low[r["name"]][0], 0, r["name"])



class MorrisTest(unittest.TestCase):
    """With the P10-P90 Morris range, mu_star of a line's price is close to the hand value
    (P90 - P10) x usage x CPI factor (within 10 %, the two half normal is not linear in u)."""

    def test_pcbm_price_mu_star(self):
        try:
            import run_morris as rm
        except ImportError:
            self.skipTest("SALib not installed")
        import cpi
        import sensitivity as sa
        if not sa.RANGES.exists():
            self.skipTest("ranges.csv not made yet")
        res, _ = rm.morris_case("chen2019a, ETL PCBM", 50)
        d = next(x for x in res if x["name"] == "Coat HTM | PCBM | price")
        t = cpi.load()
        hand = (d["high"] - d["low"]) * 0.104 * t[cpi.BASE_YEAR] / t[2016]
        self.assertAlmostEqual(d["mu_star_USD2025_per_m2"], hand, delta=0.10 * hand)



class SobolTest(unittest.TestCase):
    """The cost is close to additive, so the first-order indices of all groups add up to about 1 (within 0.15),
    and every ST is at least about its S1 (within the confidence intervals)."""

    def test_sobol_adds_up(self):
        try:
            import run_sobol as rs
        except ImportError:
            self.skipTest("SALib not installed")
        import sensitivity as sa
        if not (sa.RANGES.exists() and (rs.SENS / "morris_chen2019a_etl_pcbm.csv").exists()):
            self.skipTest("ranges.csv or the Morris result not made yet")
        res, _, _, _ = rs.sobol_case("chen2019a, ETL PCBM", 512)
        self.assertAlmostEqual(sum(d["S1"] for d in res), 1.0, delta=0.15)
        for d in res:
            self.assertGreaterEqual(d["ST"] + d["ST_conf"] + d["S1_conf"], d["S1"], d["input"])



class SwapAgentGateTest(unittest.TestCase):
    """Gates of run_swap_agent.py on toy agent rows (no model call)."""

    def row(self, **kw):
        r = {"case": "both", "action": "replace_item", "step": "Coat HTM", "item": "P3HT", "new_line_id": "x",
             "new_step": "Coat HTM", "new_item": "PCBM", "new_usage_nominal": 0.104, "new_usage_low": 0.099,
             "new_usage_high": 0.109, "new_usage_unit": "mg", "new_price_nominal": 0.15, "new_price_low": 0.058,
             "new_price_high": 0.36, "new_price_unit": "USD/mg", "new_price_year": 2016, "new_flags": "",
             "why": "", "label": "[V]", "needs_human_check": False, "check_reason": "",
             "sources": [{"study_id": "toy", "page": 1, "quote": "PCBM 0.104 (0.099-0.109) 0.15 (0.058-0.36)",
                          "supports": "all"}]}
        r.update(kw)
        return r

    def test_gates(self):
        import run_swap_agent as sa
        lib = {"toy": ["Table: PCBM 0.104 (0.099-0.109) 0.15 (0.058-0.36) per m2"]}
        good, = sa.gate_rows([self.row()], lib)
        self.assertEqual((good["gate_quote"], good["gate_numbers"], good["gate_range"], good["gate_names"]),
                         ("pass", "pass", "pass", "pass"))
        self.assertEqual(good["check_status"], "agent_only")
        bad_quote, = sa.gate_rows([self.row(sources=[{"study_id": "toy", "page": 1, "quote": "PCBM is cheap",
                                                       "supports": "all"}])], lib)
        self.assertTrue(bad_quote["gate_quote"].startswith("fail"))
        self.assertEqual(bad_quote["check_status"], "needs_human_check")
        bad_num, = sa.gate_rows([self.row(new_price_high=0.5)], lib)
        self.assertTrue(bad_num["gate_numbers"].startswith("fail"))
        bad_name, = sa.gate_rows([self.row(item="Unobtainium")], lib)
        self.assertTrue(bad_name["gate_names"].startswith("fail"))
        flagged, = sa.gate_rows([self.row(needs_human_check=True)], lib)
        self.assertEqual(flagged["check_status"], "needs_human_check")
        gbp, = sa.gate_rows([self.row(new_price_unit="GBP/mg")], lib)  # no exchange rate in fx_annual.csv
        self.assertTrue(gbp["gate_unit"].startswith("fail"))
        self.assertEqual(gbp["check_status"], "needs_human_check")
        mismatch, = sa.gate_rows([self.row(new_usage_unit="g")], lib)
        self.assertTrue(mismatch["gate_unit"].startswith("fail"))
        conv, = sa.gate_rows([self.row(new_price_unit="EUR/mg", new_price_year=2023)], lib)
        rate = sa.FX["EUR"][2023]
        self.assertEqual(conv["new_price_unit"], "USD/mg")
        self.assertAlmostEqual(conv["new_price_nominal"], 0.15 / rate, places=5)
        self.assertEqual((conv["gate_numbers"], conv["gate_unit"]), ("pass", "pass"))
        self.assertIn("fx_EUR_to_USD", conv["new_flags"])
        self.assertTrue(sa.in_quotes(150, ["costs 150 USD/g"]))
        self.assertFalse(sa.in_quotes(15, ["costs 150 USD/g"]))


    def test_lower_bound(self):
        """A new line with a missing price is not costed; the result says LOWER BOUND and names it."""
        import run_swap_agent as sa
        full = self.row()
        missing = self.row(new_price_nominal=None)
        res_full = sa.costs([full], sa.cpi.load())["both"]
        res_miss = sa.costs([missing], sa.cpi.load())["both"]
        self.assertEqual(res_full["not_costed"], [])
        self.assertEqual(len(res_miss["not_costed"]), 1)
        # P3HT is removed in both; the new line (0.104 mg x 0.15 USD/mg, 2016) is costed only in the full case
        diff = res_full["nominal"] - res_miss["nominal"]
        self.assertAlmostEqual(diff, 0.104 * 0.15 * sa.cpi.load()[2025] / sa.cpi.load()[2016], places=6)


    def test_add_step(self):
        """v2: a new step with a Chang tool adds that tool's cost; an unknown tool is not costed (lower bound);
        a material line into a step that does not exist fails the names gate."""
        import run_swap_agent as sa
        lib = {"toy": ["Table: PCBM 0.104 (0.099-0.109) 0.15 (0.058-0.36) per m2"]}
        step = self.row(action="add_step", step="", item="", new_step="Print carbon", new_tool="Screen print, Sinter",
                        new_item="", sources=[])
        for k in sa.NUM_FIELDS:
            step[k] = None
        rows = sa.gate_rows([dict(step)], lib)
        self.assertEqual((rows[0]["gate_tool"], rows[0]["gate_names"]), ("pass", "pass"))
        base = sa.costs([], sa.cpi.load())["both"]["nominal"]
        with_step = sa.costs(rows, sa.cpi.load())["both"]
        printer = sum(c.nominal([("x", "Screen print, Sinter")])["x"].values()) * sa.cpi.load()[2025] / sa.cpi.load()[2016]
        self.assertAlmostEqual(with_step["nominal"] - base, printer, places=6)
        unknown = sa.gate_rows([dict(step, new_tool="ALD reactor")], lib)
        self.assertTrue(unknown[0]["gate_tool"].startswith("fail"))
        res = sa.costs(unknown, sa.cpi.load())["both"]
        self.assertAlmostEqual(res["nominal"], base, places=6)
        self.assertEqual(len(res["not_costed"]), 1)
        orphan = sa.gate_rows([self.row(action="add_line", item="", new_step="Print carbon")], lib)
        self.assertTrue(orphan[0]["gate_names"].startswith("fail"))
        ok = sa.gate_rows([dict(step), self.row(action="add_line", item="", new_step="Print carbon")], lib)
        self.assertEqual(ok[1]["gate_names"], "pass")

    def test_new_tool_gate(self):
        import run_swap_agent as sa
        quote = "ALD 1.2 (1-2) 10 (5-20) 20 (15-25) 4 (2-8) 30 (20-40) 15 (10-20) 5 (2-10) 0.25 (0.2-0.5) 1 (0.5-2)"
        lib = {"toy": [quote]}
        vals = [(1.2, 1, 2), (10, 5, 20), (20, 15, 25), (4, 2, 8), (30, 20, 40), (15, 10, 20), (5, 2, 10),
                (0.25, 0.2, 0.5), (1, 0.5, 2)]
        t = {"tool": "ALD", **{q: dict(zip(("nominal", "low", "high"), v)) for q, v in zip(sa.EQ_PARAMS, vals)},
             "price_year": 2016, "why": "", "label": "[V]", "needs_human_check": False, "check_reason": "",
             "sources": [{"study_id": "toy", "page": 1, "quote": quote, "supports": "all"}]}
        good, = sa.gate_tools([json.loads(json.dumps(t))], lib)
        self.assertTrue(good["usable"])
        missing, = sa.gate_tools([dict(json.loads(json.dumps(t)), power_kW=None)], lib)
        self.assertFalse(missing["usable"])
        made_up, = sa.gate_tools([dict(json.loads(json.dumps(t)), floor_m2={"nominal": 99, "low": 15, "high": 125})], lib)
        self.assertFalse(made_up["usable"])


    def test_source_and_year_gates(self):
        """v3: the tier of the price and usage source, and the price year against the OpenAlex year."""
        import run_swap_agent as sa
        tiers = {"f1": {"tier": "1", "kind": "factory_cost_model", "pub_year_openalex": "2017"},
                 "c2": {"tier": "2", "kind": "compiled_or_unclassified", "pub_year_openalex": "2021"},
                 "lab": {"tier": "3", "kind": "not_a_factory_price", "pub_year_openalex": "2021"}}
        src = lambda sid: [{"study_id": sid, "page": 1, "quote": "q", "supports": ""}]
        v3 = lambda sid, **kw: self.row(**{"price_source_study": sid, "usage_source_study": sid, "sources": src(sid), **kw})
        self.assertEqual(sa.gate_source_year(self.row(), tiers), ("n/a", "n/a"))          # v1 / v2 rows
        self.assertEqual(sa.gate_source_year(v3("f1"), tiers), ("pass", "pass"))
        self.assertTrue(sa.gate_source_year(v3("c2", new_price_year=2020), tiers)[0].startswith("warn"))
        self.assertTrue(sa.gate_source_year(v3("lab", new_price_year=2020), tiers)[0].startswith("fail"))
        self.assertTrue(sa.gate_source_year(v3("lab", new_price_year=2020, new_flags="lab_scale"), tiers)[0]
                        .startswith("warn"))
        self.assertTrue(sa.gate_source_year(v3("nope"), tiers)[0].startswith("fail"))
        other = self.row(price_source_study="f1", usage_source_study="f1", sources=src("c2"))
        self.assertIn("not among the row's sources", sa.gate_source_year(other, tiers)[0])
        # chang2017b case: published 2017 (OpenAlex), so an assumed cost year must be 2016, not 2017
        self.assertIn("needs 2016", sa.gate_source_year(v3("f1", new_price_year=2017, new_flags="cost_year_assumed"),
                                                        tiers)[1])
        self.assertTrue(sa.gate_source_year(v3("f1", new_price_year=2018), tiers)[1].startswith("fail"))
        no_price = v3("f1", new_price_nominal=None, price_source_study=None)
        self.assertEqual(sa.gate_source_year(no_price, tiers)[0], "pass")   # usage still checked, price missing

    def test_remove_equipment_only_step(self):
        """A laser step has a tool but no material line: removing it lowers only the non-material cost."""
        import cpi as _cpi
        import run_swap
        t = _cpi.load()
        base = run_swap.cost_case([], t, n=50)[0]
        cut = run_swap.cost_case([{"action": "remove_step", "step": "Laser pattern HTM"}], t, n=50)[0]
        self.assertAlmostEqual(cut["materials_nominal"], base["materials_nominal"])
        self.assertLess(cut["non_material_nominal"], base["non_material_nominal"])
        with self.assertRaises(ValueError):
            run_swap.cost_case([{"action": "remove_step", "step": "Laser pattern XYZ"}], t, n=50)

    def test_place_and_lookup_gates(self):
        """Gates place and lookup (2026-12-12, from the student's check of the 15 fix-round rows): an A-site salt in
        the PbI2 coat fails 'place'; a salt with an empty price fails 'lookup' when a tier-1 page has it in a table
        row, only warns when 'why' names that page, and passes when no page has it; a salt in a layer of its own
        and a price-filled row with an empty usage are not failed."""
        import run_swap_agent as sa
        lib = {"t1": ["Perovskite layer CH3NH3Br 400 0.11 0.044 Electrode Cu 9.0"],
               "t2": ["CsI (Perovskite 1 um) 2080 0.18 0.37 (b)"], "t3": ["PbBr2 68 5 13.6"]}
        tiers = {"t1": {"tier": "1"}, "t2": {"tier": "2"}, "t3": {"tier": "3"}}
        def r(**kw):
            base = {"case": "both", "action": "add_line", "step": "", "item": "", "new_step": "Dip coat MAI",
                    "new_item": "", "why": "", "new_usage_nominal": None, "new_price_nominal": None,
                    "check_status": "agent_only"}
            return {**base, **kw}
        rows = sa.gate_place_lookup([
            r(new_item="FAI", new_step="Perovskite PbI2 coat", new_usage_nominal=0.14, new_price_nominal=1.14),
            r(new_item="MABr (methylammonium bromide)"),
            r(new_item="MABr", why="li2018a? no: t1 p1 gives a cost per m2, not a price"),
            r(new_item="CsI (Cs source)"),
            r(new_item="PbBr2", new_step="Perovskite PbI2 coat"),
            r(new_item="KI", new_step="Coat KI interlayer", new_price_nominal=0.5),
            r(new_item="NaI", new_price_nominal=0.183),
            r(new_item="Spiro-OMeTAD", new_step="Coat HTM")], lib, tiers)
        g = [(x["gate_place"][:4], x["gate_lookup"][:4]) for x in rows]
        self.assertEqual(g[0], ("fail", "pass"))           # FAI in the PbI2 coat
        self.assertEqual(g[1], ("pass", "fail"))           # MABr: tier-1 row exists
        self.assertEqual(g[2], ("pass", "warn"))           # 'why' names t1 p1
        self.assertEqual(g[3][1], "fail")                  # CsI: only tier 2 has it -> still must be used
        self.assertTrue("t2 p1" in rows[3]["gate_lookup"])
        self.assertEqual(g[4], ("pass", "pass"))           # PbBr2: only tier 3 -> empty is right
        self.assertEqual(g[5][0], "pass")                  # KI in its own layer
        self.assertEqual(g[6][1], "pass")                  # price filled, usage empty
        self.assertEqual(g[7], ("n/a", "n/a"))             # not a perovskite salt
        self.assertEqual(rows[1]["check_status"], "needs_human_check")
        self.assertTrue(sa.fixable(rows, []))              # failures go back to the fix round
        big = sa.gate_place_lookup([r(new_item="PbBr2", new_step="Perovskite PbI2 coat", new_usage_nominal=40,
                                      new_usage_unit="g", new_price_nominal=14.7),
                                    r(new_item="PbBr2", new_step="Perovskite PbI2 coat", new_usage_nominal=181,
                                      new_usage_unit="mg", new_price_nominal=14.7)], lib, tiers)
        self.assertEqual([x["gate_scale"][:4] for x in big], ["fail", "pass"])   # 40 g/m2 > PbI2 line 6 g/m2
        lib2 = {"chen2021a": ["CsI (Perovskite 1 um) 2080 0.18 0.37"], "principe2026a": ["CsI Sigma-Aldrich 96.90 EUR/25 g 0.94 mg"]}
        t2 = {"chen2021a": {"tier": "2"}, "principe2026a": {"tier": "2"}}
        pick = sa.gate_place_lookup([r(new_item="CsI", new_usage_nominal=0.18, new_usage_unit="g", new_price_nominal=4.2,
                                       price_source_study="principe2026a"),
                                     r(new_item="CsI", new_usage_nominal=0.18, new_usage_unit="g", new_price_nominal=2.08,
                                       price_source_study="chen2021a")], lib2, t2)
        self.assertEqual([x["gate_lookup"][:4] for x in pick], ["fail", "pass"])   # chen2021a first among tier 2
        mix = sa.gate_place_lookup([r(new_item="CsI", new_usage_nominal=9.4, new_usage_unit="g", new_price_nominal=2.08,
                                      price_source_study="chen2021a", usage_source_study="principe2026a")], lib2, t2)
        self.assertTrue(mix[0]["gate_lookup"].startswith("fail: usage"))           # no mixing of tier-2 sources

    def test_completeness_gate(self):
        """xiang2019a case: MAI removed, perovskite Cs0.95Na0.05PbI3, no Cs or Na line -> the case fails 'complete'
        and its cost is a lower bound; a null-number CsI row and a NaI row make it pass."""
        import run_swap_agent as sa
        stack = [{"field": "layer_material", "case": "5. perovskite", "value": "Cs0.95Na0.05PbI3"},
                 {"field": "layer_material", "case": "5. perovskite (alternative: CsPbI3)", "value": "CsPbI3"}]
        rm = self.row(case="Cs0.95Na0.05PbI3", action="remove_item", step="Dip coat MAI", item="MAI", new_item="")
        m = sa.completeness([rm], "x", stack)
        self.assertEqual(set(m), {"Cs0.95Na0.05PbI3"})
        self.assertEqual(len(m["Cs0.95Na0.05PbI3"]), 2)
        add = lambda name: self.row(case="Cs0.95Na0.05PbI3", action="add_line", step="", item="",
                                    new_step="Dip coat MAI", new_item=name, new_price_nominal=None)
        self.assertEqual(sa.completeness([rm, add("CsI"), add("NaI")], "x", stack), {})
        # the alternative device is checked against its own composition
        rm2 = self.row(case="CsPbI3", action="remove_item", step="Dip coat MAI", item="MAI", new_item="")
        self.assertIn("Cs source", sa.completeness([rm2], "x", stack)["CsPbI3"][0])
        # a kept step left with no material line fails too
        empty = [self.row(action="remove_item", step="Dip coat MAI", item=i, new_item="") for i in ("MAI", "IPA")]
        self.assertTrue(any("Dip coat MAI" in x for x in sa.completeness(empty, "x", [])["both"]))
        # a note that names the ions but says "not costed" does not count (zhang2024b, 2026-12-12) ...
        q = [{"study_id": "x", "page": 1, "quote": "q"}]
        note = lambda why: self.row(case="Cs0.95Na0.05PbI3", action="note", step="", item="", new_item="", why=why,
                                    sources=q)
        self.assertIn("Cs0.95Na0.05PbI3", sa.completeness([rm, note("Cs and Na not costed [A]")], "x", stack))
        # ... a note that says the ion source is not needed, with a quote, does
        self.assertEqual(sa.completeness([rm, note("No separate Cs or Na salt is needed: not needed (quote)")],
                                         "x", stack).get("Cs0.95Na0.05PbI3"), None)
        rows, tools = sa.run_gates({"rows": [rm], "new_tools": []}, {"toy": ["x"]})
        self.assertTrue(sa.fixable([], [], m))

    def test_audit_and_fixable(self):
        """The audit allows only the workspace and the agent's own tool-results of that workspace; the fix round
        never gets honest gaps (a missing number or an unusable new tool that the agent flagged)."""
        import re as _re
        from pathlib import Path as P
        import run_swap_agent as sa
        ws = P("/private/tmp/ws_x")
        own = P.home() / ".claude" / "projects" / _re.sub(r"[^A-Za-z0-9]", "-", str(ws.resolve())) / "s1" / "tool-results" / "t.txt"
        calls = [{"tool": "Read", "input": {"file_path": str(ws / "inputs" / "stack.csv")}},
                 {"tool": "Read", "input": {"file_path": str(own)}},
                 {"tool": "Read", "input": {"file_path": "/Users/x/y2a/pilot/tea/swaps/chen2019a_v1.csv"}}]
        bad = sa.audit(calls, ws)
        self.assertEqual(len(bad), 1)
        self.assertIn("swaps/chen2019a_v1.csv", bad[0])
        lib = {"toy": ["Table: PCBM 0.104 (0.099-0.109) 0.15 (0.058-0.36) per m2"]}
        gap = self.row(new_price_nominal=None, needs_human_check=True)
        tool = {"tool": "ALD", **{q: None for q in sa.EQ_PARAMS}, "price_year": 2024, "why": "", "label": "[V]",
                "needs_human_check": True, "check_reason": "", "sources": [{"study_id": "toy", "page": 1,
                                                                            "quote": "PCBM 0.104", "supports": ""}]}
        step = self.row(action="add_step", step="", item="", new_step="ALD layer", new_tool="ALD", new_item="", sources=[])
        rows, tools = sa.run_gates({"rows": [gap, step], "new_tools": [tool]}, lib)
        self.assertEqual(sa.fixable(rows, tools), [])
        wrong = self.row(sources=[{"study_id": "toy", "page": 1, "quote": "not on the page", "supports": ""}])
        rows, tools = sa.run_gates({"rows": [wrong], "new_tools": []}, lib)
        self.assertEqual(len(sa.fixable(rows, tools)), 1)
        eur_gap, = sa.gate_rows([self.row(new_price_unit="EUR/mg", new_usage_nominal=None, needs_human_check=True)], lib)
        self.assertEqual(eur_gap["gate_unit"], "pass")


if __name__ == "__main__":
    unittest.main()
