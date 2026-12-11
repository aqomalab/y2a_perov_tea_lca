"""Rebuild Chang 2017 Seq C (no swap) and compare with the paper. Agent code (Claude), 2026-12-11.

Usage (from the repo folder):  python3 -I pilot/tea/run_chang_validation.py
Writes pilot/tea/results/chang2017_seqC_validation.csv and _by_step.csv.
Targets [V]: nominal manufacturing cost of Seq C US$90/m2 (PDF p14, text of section 4.1); Monte Carlo P10 87,
median 107, P90 140 US$/m2 (Table 10, PDF p14). Prices are kept in the paper's own dollars here (no CPI step), so
the numbers compare with the paper. Seeds: 20261211 (non-material inputs), 20261212 (material inputs).
"""
import csv
import sys
from pathlib import Path

import numpy as np

TEA = Path(__file__).resolve().parent
sys.path.insert(0, str(TEA))
import chang_coo  # noqa: E402
import model  # noqa: E402

FLAT = {2016: 1.0, 2025: 1.0}   # no CPI step: compare in the paper's dollars
TARGET = {"nominal": 90, "p10": 87, "median": 107, "p90": 140}
OUT = TEA / "results"


def material_lines(sequence="C"):
    with open(TEA / "chang2017_table8_agent.csv", newline="", encoding="utf-8") as f:
        return [model.make_line(line_id=f"t8_{i}", step=r["table4_step"], category="material", item=r["material"],
                                usage_nominal=r["usage_nominal"], usage_low=r["usage_low"], usage_high=r["usage_high"],
                                usage_unit=r["usage_unit"], price_nominal=r["price_nominal"], price_low=r["price_low"],
                                price_high=r["price_high"], price_unit=r["price_unit"], price_year=2016,
                                source_loc=r["source_loc"], flags="cost_year_assumed")
                for i, r in enumerate(csv.DictReader(f)) if sequence in r["seqs"]]


def run(n=5000, whole_tools=False):
    lines = material_lines()
    mat_nom, _ = model.nominal_cost(lines, FLAT)
    by_step = chang_coo.nominal(whole_tools=whole_tools)
    other_nom = sum(sum(v.values()) for v in by_step.values())
    mat_mc, _, clipped = model.monte_carlo(lines, n=n, seed=20261212, cpi_table=FLAT)
    other_mc, redrawn = chang_coo.monte_carlo(n=n, seed=20261211, whole_tools=whole_tools)
    total = mat_mc + other_mc
    p10, p50, p90 = np.percentile(total, [10, 50, 90])
    return {"materials_nominal": mat_nom, "non_material_nominal": other_nom, "nominal": mat_nom + other_nom,
            "p10": p10, "median": p50, "p90": p90, "clipped_draws": clipped, "redrawn": redrawn,
            "mat_median": float(np.median(mat_mc)), "other_median": float(np.median(other_mc))}, by_step


def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    for whole in (False, True):
        res, by_step = run(whole_tools=whole)
        case = "whole tools (rounded up)" if whole else "fractional tools (base)"
        for k in ("nominal", "p10", "median", "p90"):
            rows.append({"case": case, "quantity": k, "model_USD_per_m2": round(res[k], 2),
                         "chang2017_USD_per_m2": TARGET[k],
                         "difference_pct": round((res[k] - TARGET[k]) / TARGET[k] * 100, 1)})
        print(f"{case}: materials {res['materials_nominal']:.2f} + other {res['non_material_nominal']:.2f} "
              f"= nominal {res['nominal']:.2f} (paper 90); MC P10 {res['p10']:.1f} (87), median {res['median']:.1f} "
              f"(107), P90 {res['p90']:.1f} (140); medians: materials {res['mat_median']:.1f}, other "
              f"{res['other_median']:.1f}; material draws set to 0: {res['clipped_draws']} of {5000 * 2 * 25}; "
              f"throughput draws redrawn: {res['redrawn']}")
        if not whole:
            with open(OUT / "chang2017_seqC_validation_by_step.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(["step"] + [f"{p}_USD_per_m2" for p in chang_coo.PARTS] + ["total_USD_per_m2"])
                for s, v in by_step.items():
                    w.writerow([s] + [round(v[p], 3) for p in chang_coo.PARTS] + [round(sum(v.values()), 3)])
    with open(OUT / "chang2017_seqC_validation.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("assumptions:\n  " + "\n  ".join(chang_coo.ASSUMPTIONS))
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
