"""Cost of a device paper by the layer-swap method on Chang 2017 Seq C. Agent code (Claude), 2026-12-11.

Usage (from the repo folder):  python3 -I pilot/tea/run_swap.py pilot/tea/swaps/chen2019a_v1.csv
Writes pilot/tea/results/<swap file stem>_cost.csv.

1. Gate: every source_quote must be on its stated page of the saved full text (same normalisation as gates.py);
   a swap table with a failing quote is not run.
2. For each case in the swap table (rows with case 'both' apply to every case): material lines of Chang Seq C
   with the swaps applied; non-material costs of the Chang Seq C steps that are left (chang_coo.py).
3. Nominal and Monte Carlo (5000, seeds 20261212 materials, 20261211 non-material), in 2025 USD: each material line
   by its own price year; non-material costs from 2016 USD (Chang 2017, cost_year_assumed) by CPI-U.
4. USD per W at Chang's factory module efficiency of 12 % (Table 5, PDF p11), never at the lab cell efficiency.
"""
import csv
import sys
from pathlib import Path

import numpy as np

TEA = Path(__file__).resolve().parent
PILOT = TEA.parent
sys.path.insert(0, str(TEA))
sys.path.insert(0, str(PILOT / "tools"))
import chang_coo  # noqa: E402
import cpi  # noqa: E402
import gates  # noqa: E402
import model  # noqa: E402
import pdftext  # noqa: E402
import run_chang_validation as ref  # noqa: E402

MODULE_EFF_PCT = 12   # Chang 2017 Table 5: "Factory Throughput (MW/year at 12% efficiency) 100"
CHANG_YEAR = 2016     # Chang 2017 publication year minus 1, flag cost_year_assumed (CLAUDE.md A5)


def quote_gate(rows):
    fails = []
    for r in rows:
        if not r["source_quote"]:
            continue
        pages = pdftext.load_pages_with_si(PILOT / r["source_pdf"])
        page = gates.normalise(pages[int(r["source_page"]) - 1])
        if gates.normalise(r["source_quote"]) not in page:
            fails.append(f"{r['source_study']} p{r['source_page']}: {r['source_quote'][:60]!r}")
    return fails


def cost_case(swaps, cpi_table, n=5000, extra_eq=None):
    """extra_eq: {tool: {param: (nominal, low, high)}} for new tool types of add_step rows (prompt_swap_v2). Their
    inputs are taken as 2016 USD like Chang's tool table [A: the agent's tool sources state their own year; v2 does
    not yet convert tool prices by year]."""
    added = [(s["new_step"], s["new_tool"]) for s in swaps if s["action"] == "add_step"]
    # a Chang step with equipment but no material line (a laser step, for example) is removed from the step list
    # only; apply_swaps would (rightly) call a remove_step that matches no line an error (fixed 2026-12-11)
    base = ref.material_lines()
    line_steps = {x["step"] for x in base}
    tool_only = {st for st, _ in chang_coo.SEQ_C_STEPS} - line_steps
    for s in swaps:
        if s["action"] == "remove_step" and s["step"] not in line_steps | tool_only:
            raise ValueError(f"remove_step: {s['step']!r} is not a Chang Seq C step")
    lines, log = model.apply_swaps(base, [s for s in swaps if s["action"] != "add_step" and not
                                         (s["action"] == "remove_step" and s["step"] in tool_only)])
    removed = {s["step"] for s in swaps if s["action"] == "remove_step"}
    log += [f"removed equipment-only step {st!r}" for st in sorted(removed & tool_only)]
    steps = [s for s in chang_coo.SEQ_C_STEPS if s[0] not in removed] + added
    log += [f"added step {a!r} with tool {t!r}" for a, t in added]
    eq = chang_coo.load_equipment()
    eq.update(extra_eq or {})
    k = cpi_table[cpi.BASE_YEAR] / cpi_table[CHANG_YEAR]
    mat_nom, per_line = model.nominal_cost(lines, cpi_table)
    other_nom = k * sum(sum(v.values()) for v in chang_coo.nominal(steps, eq=eq).values())
    mat_mc = model.monte_carlo(lines, n=n, seed=20261212, cpi_table=cpi_table)[0]
    other_mc = k * chang_coo.monte_carlo(steps, n=n, seed=20261211, eq=eq)[0]
    p10, p50, p90 = np.percentile(mat_mc + other_mc, [10, 50, 90])
    return {"materials_nominal": mat_nom, "non_material_nominal": other_nom, "nominal": mat_nom + other_nom,
            "p10": p10, "median": p50, "p90": p90}, log


def main(argv):
    path = Path(argv[1])
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fails = quote_gate(rows)
    if fails:
        sys.exit("quote gate failed, not run:\n  " + "\n  ".join(fails))
    print(f"quote gate: {sum(1 for r in rows if r['source_quote'])} quotes on their pages")
    swap_rows = [r for r in rows if r["action"] not in ("source_only", "context")]
    cases = sorted({r["case"] for r in swap_rows} - {"both"}) or ["both"]
    cpi_table = cpi.load()
    results = [("Chang 2017 Seq C (no swap)", *cost_case([], cpi_table))]
    for c in cases:
        results.append((f"{path.stem.split('_')[0]}, ETL {c}", *cost_case(
            [r for r in swap_rows if r["case"] in ("both", c)], cpi_table)))
    out = TEA / "results" / f"{path.stem}_cost.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case", "materials_nominal_USD2025_per_m2", "non_material_nominal_USD2025_per_m2",
                    "nominal_USD2025_per_m2", "p10_USD2025_per_m2", "median_USD2025_per_m2", "p90_USD2025_per_m2",
                    "median_USD2025_per_W_at_12pct", "swaps"])
        for name, res, log in results:
            w.writerow([name] + [round(res[k], 2) for k in ("materials_nominal", "non_material_nominal", "nominal",
                                                             "p10", "median", "p90")]
                       + [round(model.per_watt(res["median"], MODULE_EFF_PCT), 3), " | ".join(log)])
            print(f"{name:34s} nominal {res['nominal']:6.1f} (materials {res['materials_nominal']:.1f}) | "
                  f"P10 {res['p10']:6.1f}  median {res['median']:6.1f}  P90 {res['p90']:6.1f} USD2025/m2 | "
                  f"{model.per_watt(res['median'], MODULE_EFF_PCT):.3f} USD2025/W at 12 %")
    print(f"-> {out}")


if __name__ == "__main__":
    main(sys.argv)
