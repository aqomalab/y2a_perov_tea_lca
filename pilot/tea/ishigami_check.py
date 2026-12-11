"""SALib set-up check on the Ishigami function (CLAUDE.md 4.3). Agent code (Claude), 2026-12-11.

Usage (from the repo folder):  python3 -I pilot/tea/ishigami_check.py
Writes pilot/tea/results/sensitivity/ishigami_check.csv.

Exact values for a = 7, b = 0.1 (CLAUDE.md 4.3, from the analytic variance formulas):
S1 = 0.314, 0.442, 0 and ST = 0.558, 0.442, 0.244. Pass rule (CLAUDE.md 4.3): each estimate agrees with the exact
value within its confidence interval. To allow for rounding of the exact values, the test uses conf + 0.005.
"""
import csv
from pathlib import Path

import numpy as np
from importlib.metadata import version
from SALib.analyze import sobol
from SALib.sample import sobol as sobol_sample
from SALib.test_functions import Ishigami

OUT = Path(__file__).resolve().parent / "results" / "sensitivity" / "ishigami_check.csv"
SEED = 2026
EXACT_S1 = [0.314, 0.442, 0.0]
EXACT_ST = [0.558, 0.442, 0.244]


def run(n=1024, seed=SEED):
    problem = {"num_vars": 3, "names": ["x1", "x2", "x3"], "bounds": [[-np.pi, np.pi]] * 3}
    X = sobol_sample.sample(problem, n, seed=seed)
    Y = Ishigami.evaluate(X)
    return problem, len(X), sobol.analyze(problem, Y, seed=seed)


def main():
    problem, runs, si = run()
    rows = []
    for i, name in enumerate(problem["names"]):
        for idx, exact in (("S1", EXACT_S1[i]), ("ST", EXACT_ST[i])):
            est, conf = float(si[idx][i]), float(si[f"{idx}_conf"][i])
            rows.append({"input": name, "index": idx, "estimate": round(est, 4), "conf": round(conf, 4),
                         "exact": exact, "difference": round(est - exact, 4),
                         "within_conf": "yes" if abs(est - exact) <= conf + 0.005 else "no"})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"SALib {version("SALib")}, N = 1024, {runs} model runs, seed {SEED}")
    for r in rows:
        print(f"{r['input']} {r['index']}: {r['estimate']:7.4f} +/- {r['conf']:.4f}  exact {r['exact']:.3f}  "
              f"{r['within_conf']}")
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
