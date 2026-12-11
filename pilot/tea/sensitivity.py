"""Cost model for the sensitivity analysis, driven only by results/sensitivity/ranges.csv. Agent code (Claude), 2026-12-11.

The student chose (chat, 2026-12-11, "与蒙特卡洛一致") that the sensitivity analysis uses the same input
distributions as the Monte Carlo. So the sampler (SALib, Morris then Sobol) works on u in [0, 1], one u per varied
input, and each u is turned into a value with the inverse of Chang's two half normal:
    z = Phi^-1(u)              (standard normal quantile)
    value = nominal + z x (nominal - low) / 1.2816    if z < 0     (low = P10)
    value = nominal + z x (high - nominal) / 1.2816   if z >= 0    (high = P90)
Then, as in the Monte Carlo (model.py, chang_coo.py): values below 0 are set to 0, downtime is kept between 0 and
99 %, and the cost is
    materials  = sum over lines of usage x price x CPI_2025 / CPI_price_year
    other      = sum over steps of chang_coo.step_cost(tool inputs, factory) x CPI_2025 / CPI_2016
    output     = materials + other, in USD2025 per m2 (efficiency is not an input: see make_ranges.py)

[A] u is kept in [0.001, 0.999] (z within +/- 3.09), because u = 0 or 1 gives an infinite z and the Morris grid and
the Sobol sequence contain the end points. This cuts 0.2 % of each tail; the Monte Carlo has no such cut.
[A] A throughput draw of 0 or less is impossible here: with u in [0.001, 0.999] the lowest throughput in
ranges.csv stays above 0 (checked in the tests). The Monte Carlo draws such values again instead.
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm

TEA = Path(__file__).resolve().parent
sys.path.insert(0, str(TEA))
import chang_coo  # noqa: E402
import cpi  # noqa: E402
from model import Z90  # noqa: E402

RANGES = TEA / "results" / "sensitivity" / "ranges.csv"
U_MIN, U_MAX = 0.001, 0.999


def load_case(case, path=RANGES):
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["case"] == case]
    if not rows:
        raise ValueError(f"no rows for case {case!r} in {path}")
    for r in rows:
        for k in ("nominal", "low", "high"):
            r[k] = float(r[k])
    return rows


def cases(path=RANGES):
    with open(path, newline="", encoding="utf-8") as f:
        return list(dict.fromkeys(r["case"] for r in csv.DictReader(f)))


def varied(rows):
    """The inputs the sampler moves, in file order (this order is the column order of U)."""
    return [r for r in rows if r["varied"] == "yes"]


def values_from_u(rows, U):
    """{input name: array of n values}. U: (n, number of varied inputs) in [0, 1]; fixed inputs at nominal."""
    U = np.atleast_2d(np.asarray(U, dtype=float))
    var = varied(rows)
    if U.shape[1] != len(var):
        raise ValueError(f"U has {U.shape[1]} columns, the case has {len(var)} varied inputs")
    z = norm.ppf(np.clip(U, U_MIN, U_MAX))
    out = {}
    for r in rows:
        out[r["name"]] = np.full(U.shape[0], r["nominal"])
    for j, r in enumerate(var):
        zj = z[:, j]
        out[r["name"]] = np.where(zj < 0, r["nominal"] + zj * (r["nominal"] - r["low"]) / Z90,
                                  r["nominal"] + zj * (r["high"] - r["nominal"]) / Z90)
    return out


def cost(rows, U, cpi_table=None):
    """Cost in USD2025 per m2 for each row of U."""
    cpi_table = cpi_table or cpi.load()
    v = values_from_u(rows, U)
    n = np.atleast_2d(U).shape[0]
    total = np.zeros(n)
    by_name = {r["name"]: r for r in rows}
    # materials: one usage row and one price row per line, named "<step> | <item> | usage/price"
    for r in rows:
        if r["kind"] != "material_price":
            continue
        line = r["name"].rsplit(" | ", 1)[0]
        usage = np.clip(v[f"{line} | usage"], 0, None)
        price = np.clip(v[r["name"]], 0, None)
        total += usage * price * cpi_table[cpi.BASE_YEAR] / cpi_table[int(r["price_year"])]
    # factory parameters (fixed) and tool inputs per step
    fac = {r["name"].split(" | ", 1)[1]: r["nominal"] for r in rows if r["kind"] == "factory"}
    steps = list(dict.fromkeys(r["step"] for r in rows if r["kind"] == "equipment"))
    for step in steps:
        e, year = {}, None
        for name, r in by_name.items():
            if r["kind"] == "equipment" and r["step"] == step:
                p = name.rsplit(" | ", 1)[1]
                e[p] = np.clip(v[name], 0, None)
                if p == "tool_cost_MUSD":
                    year = int(r["price_year"])
        e["downtime_pct"] = np.clip(e["downtime_pct"], 0, 99)
        if (e["throughput_m2_per_h"] <= 0).any():
            raise ValueError(f"{step}: throughput 0 or less; widen U_MIN or check ranges.csv")
        total += sum(chang_coo.step_cost(e, fac).values()) * cpi_table[cpi.BASE_YEAR] / cpi_table[year]
    return total
