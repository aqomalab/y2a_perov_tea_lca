"""Average and most likely cost for the final-test papers (supervisor, meeting 2026-12-15: "make it into
statistic. What is the average? ... what is the most likely price").

Re-runs only the cost step of the frozen cost agent (swap_v4) on its saved, gated output, with the same seeds,
and keeps the 5,000 Monte Carlo totals that run_swap.cost_case summarises. Nothing in pilot/out is written.
Checks that P10, median and P90 equal the saved *_swap_v4_cost.csv before writing data/cost_stats_swap_v4.csv.
Most likely value = peak of a Gaussian kernel density estimate of the 5,000 totals (scipy, Scott's bandwidth).
agent code (Claude), 2026-12-15.
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.stats import gaussian_kde

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent.parent
sys.path.insert(0, str(PILOT / "tea"))
import run_swap_agent as A  # noqa: E402

STUDIES = ["cao2022a", "tong2019a", "fan2024a"]
captured = []
_pct = np.percentile


def _capture(a, q, *k, **kw):
    if isinstance(q, (list, tuple)) and list(q) == [10, 50, 90]:
        captured.append(np.asarray(a, dtype=float).copy())
    return _pct(a, q, *k, **kw)


def final_output(study_id):
    rounds = [A.OUT / f"{study_id}_{A.VERSION}_raw_fixv3r{n}.json" for n in range(2, 10)]
    done = [x for x in rounds if x.exists()]
    fix_r2 = done[-1] if done else rounds[0]
    fix_path = A.OUT / f"{study_id}_{A.VERSION}_raw_fixv3.json"
    prev_fix = A.OUT / f"{study_id}_{A.VERSION}_raw_fixv2.json"
    raw_path = A.OUT / f"{study_id}_{A.VERSION}_raw.json"
    return next(x for x in (fix_r2, fix_path, prev_fix, raw_path) if x.exists())


def main():
    import json
    np.percentile = _capture
    table = A.cpi.load()
    p = A.papers()
    pages = {sid: A.pdftext.load_pages_with_si(PILOT / r["fulltext_file"]) for sid, r in p.items()
             if A.pdftext.pages_file(PILOT / r["fulltext_file"]).exists()}
    out_rows = []
    for sid in STUDIES:
        out = json.loads(final_output(sid).read_text(encoding="utf-8"))
        rows, new_tools = A.run_gates(out, pages)
        missing = A.completeness(rows, sid)
        captured.clear()
        res = A.costs(rows, table, new_tools, missing)
        saved = {r["case"]: r for r in csv.DictReader(open(A.OUT / f"{sid}_{A.VERSION}_cost.csv", encoding="utf-8"))}
        for (case, r), tot in zip(res.items(), captured):
            s = saved[case]
            for k in ("p10", "median", "p90"):
                if abs(r[k] - float(s[k])) > 0.01:
                    sys.exit(f"{sid} {case}: {k} {r[k]:.2f} differs from saved {s[k]}")
            grid = np.linspace(tot.min(), np.percentile(tot, 99.5), 4000)
            mode = float(grid[np.argmax(gaussian_kde(tot)(grid))])
            out_rows.append({"study_id": sid, "case": case, "n": len(tot),
                             "nominal_USD2025_per_m2": round(r["nominal"], 2),
                             "mean_USD2025_per_m2": round(float(tot.mean()), 2),
                             "most_likely_USD2025_per_m2": round(mode, 2),
                             "p10": round(r["p10"], 2), "median": round(r["median"], 2), "p90": round(r["p90"], 2),
                             "lower_bound": "yes" if r["not_costed"] else "no"})
            print(sid, case, {k: v for k, v in out_rows[-1].items() if k not in ("study_id", "case")})
    path = HERE / "data" / "cost_stats_swap_v4.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)
    print("->", path)


if __name__ == "__main__":
    main()
