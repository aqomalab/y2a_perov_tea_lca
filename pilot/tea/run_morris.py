"""Morris screening of the layer-swap cost (CLAUDE.md 4.2, 4.3). Agent code (Claude), 2026-12-11.

Usage (from the repo folder):  python3 -I pilot/tea/run_morris.py
Reads pilot/tea/results/sensitivity/ranges.csv (make_ranges.py); writes, per case,
pilot/tea/results/sensitivity/morris_<case>.csv, sorted by mu_star.

- Inputs: the varied rows of ranges.csv; each moves u in [0, 1], turned into a value by sensitivity.py (same
  distribution as the Monte Carlo, student's choice 2026-12-11).
- Morris range: u from 0.1 to 0.9, that is from each input's P10 to its P90 (U_RANGE). [A] The sources give only
  P10 and P90; beyond them the two half normal is our extrapolation. A first run on u 0.001-0.999 (2026-12-11) put
  the Morris end levels at P0.1 and P99.9, where for example the evaporator throughput falls to 5.9 m2/h (nominal
  30) and the cost to 200 USD/m2: the extreme tails then dominate mu_star. That run is kept as a check
  (TAILS_RANGE, files morris_<case>_tails.csv). Student agreed in chat, 2026-12-11 ("好").
- Output: cost in USD2025 per m2. SALib's elementary effect is the change of the cost divided by the step in the
  sampler's [0, 1] scale, so with U_RANGE mu_star is about the change of the cost when the input goes from its P10
  to its P90 (linearised), in USD2025 per m2.
- num_levels = 4 (CLAUDE.md 4.3). Trajectories r = 50 and, as a convergence check, r = 100: if the top-10 by
  mu_star differ between the two, the r = 100 result is the one to use. Seed 20261214 (written here, CLAUDE.md 3.6).
"""
import csv
import re
import sys
from pathlib import Path

import numpy as np
from SALib.analyze import morris as morris_analyze
from SALib.sample import morris as morris_sample

TEA = Path(__file__).resolve().parent
sys.path.insert(0, str(TEA))
import cpi  # noqa: E402
import sensitivity as sa  # noqa: E402

SEED = 20261214
LEVELS = 4
R_MAIN, R_CHECK = 50, 100
TOP = 10
U_RANGE = (0.1, 0.9)          # P10 to P90 (main)
TAILS_RANGE = (0.0, 1.0)      # sensitivity.py keeps u in [0.001, 0.999] (check)


def morris_case(case, r, seed=SEED, cpi_table=None, u_range=U_RANGE):
    rows = sa.load_case(case)
    var = sa.varied(rows)
    problem = {"num_vars": len(var), "names": [x["name"] for x in var], "bounds": [[0.0, 1.0]] * len(var)}
    X = morris_sample.sample(problem, N=r, num_levels=LEVELS, seed=seed)
    Y = sa.cost(rows, u_range[0] + (u_range[1] - u_range[0]) * X, cpi_table)
    si = morris_analyze.analyze(problem, X, Y, num_levels=LEVELS, seed=seed)
    out = []
    for i, x in enumerate(var):
        out.append({"name": x["name"], "kind": x["kind"], "group": x["group"], "unit": x["unit"],
                    "nominal": x["nominal"], "low": x["low"], "high": x["high"], "label": x["label"],
                    "mu_star_USD2025_per_m2": float(si["mu_star"][i]),
                    "mu_star_conf_USD2025_per_m2": float(si["mu_star_conf"][i]),
                    "mu_USD2025_per_m2": float(si["mu"][i]), "sigma_USD2025_per_m2": float(si["sigma"][i])})
    out.sort(key=lambda d: -d["mu_star_USD2025_per_m2"])
    return out, len(X)


def slug(case):
    return re.sub(r"[^a-z0-9]+", "_", case.lower()).strip("_")


def write(path, use, rank_check):
    with open(path, "w", newline="", encoding="utf-8") as f:
        cols = ["rank"] + list(use[0]) + ["rank_with_r_check"]
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for k, d in enumerate(use, start=1):
            w.writerow({"rank": k, **{c: (round(v, 4) if isinstance(v, float) else v) for c, v in d.items()},
                        "rank_with_r_check": rank_check[d["name"]]})


def main():
    table = cpi.load()
    for case in sa.cases():
        for u_range, suffix in ((U_RANGE, ""), (TAILS_RANGE, "_tails")):
            main_res, runs = morris_case(case, R_MAIN, cpi_table=table, u_range=u_range)
            check_res, runs2 = morris_case(case, R_CHECK, cpi_table=table, u_range=u_range)
            top_main = [d["name"] for d in main_res[:TOP]]
            top_check = [d["name"] for d in check_res[:TOP]]
            rank_check = {d["name"]: k + 1 for k, d in enumerate(check_res)}
            use = main_res if top_main == top_check else check_res
            out = TEA / "results" / "sensitivity" / f"morris_{slug(case)}{suffix}.csv"
            write(out, use, rank_check)
            if suffix:
                print(f"  (check on u {u_range}: -> {out.name})")
                continue
            r_used = R_MAIN if use is main_res else R_CHECK
            print(f"\n{case}: {len(use)} inputs, P10-P90; r = {R_MAIN} ({runs} runs) and r = {R_CHECK} ({runs2} runs); "
                  f"top {TOP} {'the same' if top_main == top_check else 'in a different order'} -> using r = {r_used}")
            for k, d in enumerate(use[:TOP], start=1):
                print(f"  {k:2d}. {d['name'][:70]:70s} mu* {d['mu_star_USD2025_per_m2']:6.2f} "
                      f"+/- {d['mu_star_conf_USD2025_per_m2']:.2f}")
            print(f"  -> {out}")


if __name__ == "__main__":
    main()
