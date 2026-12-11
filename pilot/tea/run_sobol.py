"""Sobol indices of the layer-swap cost (CLAUDE.md 4.2, 4.3, 4.4). Agent code (Claude), 2026-12-11.

Usage (from the repo folder):  python3 -I pilot/tea/run_sobol.py
Reads ranges.csv and the Morris results; writes, per case, pilot/tea/results/sensitivity/sobol_<case>.csv and
pilot/tea/results/figures/sobol_<case>.png (ST with confidence bars, and S1, sorted: CLAUDE.md 4.4).

- Inputs: the top K = 15 inputs by Morris mu_star (P10-P90 run) each on their own, plus ONE group "all other
  inputs" that holds the rest (SALib groups). So nothing is fixed: the total variance is the same as in the Monte
  Carlo, and the group tells how much the 115 or more small inputs add together. [A, K = 15]
- Distribution: u in [0, 1] (sensitivity.py keeps it in [0.001, 0.999]), so each input is drawn from Chang's two
  half normal, the same as the Monte Carlo (student's choice). Unlike the Morris grid, the Sobol sample puts points
  in the tails only as often as their probability, so the tails do not dominate. As a check the same run is made
  on u 0.1-0.9 (P10 to P90, like the Morris main run): files sobol_<case>_p10p90.csv.
- Output: cost in USD2025 per m2. S1 = share of the cost variance from the input alone; ST = share including its
  interactions with all other inputs (CLAUDE.md 4.2). Confidence intervals 95 %, from SALib's bootstrap.
- N = 1024 and 2N = 2048 (CLAUDE.md 4.3 rule 2); calc_second_order = False, so N x (G + 2) runs for G groups.
  If the ST ranking changes between N and 2N, the 2N result is the one to use. Seed 20261215.
- Check: the variance of the Sobol sample's cost is compared with the Monte Carlo variance (run_swap.py).
"""
import csv
import sys
from pathlib import Path

import numpy as np
from SALib.analyze import sobol as sobol_analyze
from SALib.sample import sobol as sobol_sample

TEA = Path(__file__).resolve().parent
sys.path.insert(0, str(TEA))
import cpi  # noqa: E402
import run_morris  # noqa: E402
import sensitivity as sa  # noqa: E402

SEED = 20261215
K = 15
N_MAIN = 1024
REST = "all other inputs"
SENS = TEA / "results" / "sensitivity"
FIG = TEA / "results" / "figures"


def top_inputs(case, k=K):
    path = SENS / f"morris_{run_morris.slug(case)}.csv"
    with open(path, newline="", encoding="utf-8") as f:
        return [r["name"] for r in sorted(csv.DictReader(f), key=lambda r: int(r["rank"]))][:k]


def sobol_case(case, n, u_range=(0.0, 1.0), seed=SEED, cpi_table=None, k=K):
    rows = sa.load_case(case)
    var = sa.varied(rows)
    top = top_inputs(case, k)
    groups = [x["name"] if x["name"] in top else REST for x in var]
    problem = {"num_vars": len(var), "names": [x["name"] for x in var], "bounds": [[0.0, 1.0]] * len(var),
               "groups": groups}
    X = sobol_sample.sample(problem, n, calc_second_order=False, seed=seed)
    Y = sa.cost(rows, u_range[0] + (u_range[1] - u_range[0]) * X, cpi_table)
    si = sobol_analyze.analyze(problem, Y, calc_second_order=False, seed=seed)
    names = list(dict.fromkeys(groups))
    out = [{"input": g, "S1": float(si["S1"][i]), "S1_conf": float(si["S1_conf"][i]),
            "ST": float(si["ST"][i]), "ST_conf": float(si["ST_conf"][i])} for i, g in enumerate(names)]
    out.sort(key=lambda d: -d["ST"])
    return out, len(X), float(np.var(Y)), float(np.mean(Y))


def write(path, res, res2, n, n2, runs, runs2):
    st2 = {d["input"]: d for d in res2}
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["rank", "input", f"S1_N{n}", f"S1_conf_N{n}", f"ST_N{n}", f"ST_conf_N{n}",
                    f"S1_N{n2}", f"S1_conf_N{n2}", f"ST_N{n2}", f"ST_conf_N{n2}", "runs_N", "runs_2N"])
        for k, d in enumerate(res, start=1):
            e = st2[d["input"]]
            w.writerow([k, d["input"]] + [round(d[c], 4) for c in ("S1", "S1_conf", "ST", "ST_conf")]
                       + [round(e[c], 4) for c in ("S1", "S1_conf", "ST", "ST_conf")] + [runs, runs2])


def plot(path, res, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = res[::-1]
    y = np.arange(len(res))
    fig, ax = plt.subplots(figsize=(8, 0.35 * len(res) + 1.2))
    ax.barh(y + 0.2, [d["ST"] for d in res], height=0.4, xerr=[d["ST_conf"] for d in res], label="ST (total)",
            color="#3b6ea5", ecolor="#555555", capsize=2)
    ax.barh(y - 0.2, [d["S1"] for d in res], height=0.4, label="S1 (first order)", color="#a8c4e0")
    ax.set_yticks(y, [d["input"][:60] for d in res], fontsize=7)
    ax.set_xlabel("share of the variance of the cost (USD2025/m2)\nbars on ST: 95 % confidence")
    ax.set_title(title, fontsize=9)
    ax.legend(fontsize=7, loc="lower right")
    ax.axvline(0, color="black", linewidth=0.5)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    table = cpi.load()
    SENS.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    for case in sa.cases():
        for u_range, suffix in (((0.0, 1.0), ""), ((0.1, 0.9), "_p10p90")):
            res, runs, var1, mean1 = sobol_case(case, N_MAIN, u_range, cpi_table=table)
            res2, runs2, var2, mean2 = sobol_case(case, 2 * N_MAIN, u_range, cpi_table=table)
            same = [d["input"] for d in res] == [d["input"] for d in res2]
            use = res if same else res2
            other = res2 if same else res
            n_used = N_MAIN if same else 2 * N_MAIN
            out = SENS / f"sobol_{run_morris.slug(case)}{suffix}.csv"
            write(out, use, other, n_used, 2 * N_MAIN if same else N_MAIN, runs if same else runs2,
                  runs2 if same else runs)
            if suffix:
                print(f"  (check on u {u_range}: -> {out.name})")
                continue
            plot(FIG / f"sobol_{run_morris.slug(case)}.png", use,
                 f"{case}\nSobol indices of the cost, N = {n_used}; top {K} by Morris + all other inputs")
            print(f"\n{case}: N = {N_MAIN} ({runs} runs) and 2N ({runs2} runs); ST ranking "
                  f"{'the same' if same else 'changed'} -> using N = {n_used}; mean {mean2:.1f}, "
                  f"standard deviation {var2 ** 0.5:.1f} USD2025/m2")
            for k, d in enumerate(use, start=1):
                print(f"  {k:2d}. {d['input'][:62]:62s} ST {d['ST']:.3f} +/- {d['ST_conf']:.3f}  "
                      f"S1 {d['S1']:.3f} +/- {d['S1_conf']:.3f}")
            print(f"  -> {out}")


if __name__ == "__main__":
    main()
