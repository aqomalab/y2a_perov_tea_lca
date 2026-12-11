"""Input ranges for the sensitivity analysis (CLAUDE.md 4.3 rule 5). Agent code (Claude), 2026-12-11.

Usage (from the repo folder):  python3 -I pilot/tea/make_ranges.py pilot/tea/swaps/chen2019a_v1.csv
Writes pilot/tea/results/sensitivity/ranges.csv: one row per input per case, with nominal, low, high, unit,
source and label. Nothing here is typed by hand: every value is read from the checked extraction files
(chang2017_table8_agent.csv, chang2017_equipment_agent.csv, chang2017_factory_agent.csv) and the swap table, so
the ranges are exactly the ones the Monte Carlo in run_swap.py uses.

Choices (each to be confirmed by the student, and by Havid where marked):
- Output of the sensitivity analysis: cost in USD2025 per m2. Module efficiency is NOT an input: Chang 2017 gives
  one value (12 %, Table 5) and no range, and says (PDF p4) it focuses on $/m2 because efficiency is uncertain.
  USD per W is shown separately as a curve against efficiency. [A]
- Distribution: Chang's two half normal (median = nominal, P10 = low, P90 = high), the same as the Monte Carlo.
  The sampler should draw u in (0, 1) and turn it into a value with the inverse of that distribution, so the
  sensitivity analysis and the Monte Carlo use the same inputs. [A, student to choose: this or uniform low-high]
- Tool inputs are one input per step (a tool type used in 3 steps gives 3 inputs), as in the Monte Carlo
  (chang_coo.py ASSUMPTIONS); the column 'group' holds the tool type, for a grouped analysis. [A]
- Factory parameters (Table 5) and the CPI factors have no range in their source: listed with varied = no.
"""
import csv
import sys
from pathlib import Path

TEA = Path(__file__).resolve().parent
sys.path.insert(0, str(TEA))
import chang_coo  # noqa: E402
import model  # noqa: E402
import run_chang_validation as ref  # noqa: E402
import run_swap  # noqa: E402

OUT = TEA / "results" / "sensitivity" / "ranges.csv"
COLUMNS = ["case", "name", "kind", "group", "step", "nominal", "low", "high", "unit", "price_year", "varied",
           "distribution", "source", "label", "note"]
DIST = "two_half_normal(median=nominal, P10=low, P90=high)"
EQ_UNITS = {"tool_cost_MUSD": "MUSD per tool", "facility_pct_of_tool": "% of tool cost", "floor_m2": "m2 per tool",
            "spares_pct_capex_per_yr": "% of capex per yr", "power_kW": "kW per tool",
            "throughput_m2_per_h": "m2/h per tool", "downtime_pct": "%", "staff_operation": "persons per tool",
            "staff_maintenance": "persons per tool"}


def label_of_swap(why):
    """[V], [A] or both, from the 'why' text of the swap row that made the line."""
    v, a = "[V]" in why, "[A]" in why
    return "[V]/[A] (see swap table)" if v and a else "[V]" if v else "[A]" if a else "see swap table"


def rows_for_case(case, swaps, why_by_line):
    lines, _ = model.apply_swaps(ref.material_lines(), swaps)
    removed = {s["step"] for s in swaps if s["action"] == "remove_step"}
    steps = [s for s in chang_coo.SEQ_C_STEPS if s[0] not in removed]
    out = []
    for x in lines:
        new = x["line_id"] in why_by_line
        for side in ("usage", "price"):
            lo, nom, hi = x[f"{side}_low"], x[f"{side}_nominal"], x[f"{side}_high"]
            unit = f"{x['usage_unit']} per m2" if side == "usage" else f"{x['price_unit']} (USD{x['price_year']})"
            out.append({
                "case": case, "name": f"{x['step']} | {x['item']} | {side}", "kind": f"material_{side}",
                "group": x["item"], "step": x["step"], "nominal": nom, "low": lo, "high": hi, "unit": unit,
                "price_year": x["price_year"] if side == "price" else "",
                "varied": "yes" if lo < hi else "no", "distribution": DIST if lo < hi else "fixed",
                "source": (f"swap table, {x['source_loc']}" if new else f"Chang 2017 (10.1002/pip.2871), {x['source_loc']}"),
                "label": label_of_swap(why_by_line[x["line_id"]]) if new else "[V]",
                "note": x["flags"]})
    eq = chang_coo.load_equipment()
    for step, tool in steps:
        for p in chang_coo.EQ_PARAMS:
            nom, lo, hi = eq[tool][p]
            out.append({
                "case": case, "name": f"{step} | {tool} | {p}", "kind": "equipment", "group": tool, "step": step,
                "nominal": nom, "low": lo, "high": hi, "unit": EQ_UNITS[p],
                "price_year": run_swap.CHANG_YEAR if p == "tool_cost_MUSD" else "",
                "varied": "yes" if lo < hi else "no", "distribution": DIST if lo < hi else "fixed",
                "source": "Chang 2017 (10.1002/pip.2871), Table 6 (PDF p11) and Table 7 (PDF p12)", "label": "[V]",
                "note": "cost_year_assumed (USD2016)" if p == "tool_cost_MUSD" else ""})
    with open(TEA / "chang2017_factory_agent.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            eff = r["parameter"] == "module_efficiency"
            out.append({
                "case": case, "name": f"factory | {r['parameter']}", "kind": "factory", "group": "factory", "step": "",
                "nominal": float(r["value"]), "low": float(r["value"]), "high": float(r["value"]), "unit": r["unit"],
                "price_year": run_swap.CHANG_YEAR if r["unit"].startswith("USD") else "",
                "varied": "no", "distribution": "fixed", "source": f"Chang 2017 (10.1002/pip.2871), {r['source_loc']}",
                "label": "[V]",
                "note": ("not an input of the USD/m2 analysis; USD/W is shown as a curve against efficiency [A]" if eff
                         else "no range given in the source")})
    return out


def main(argv):
    path = Path(argv[1])
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fails = run_swap.quote_gate(rows)
    if fails:
        sys.exit("quote gate failed, not run:\n  " + "\n  ".join(fails))
    swap_rows = [r for r in rows if r["action"] not in ("source_only", "context")]
    why_by_line = {r["new_line_id"]: r["why"] for r in swap_rows if r["new_line_id"]}
    cases = sorted({r["case"] for r in swap_rows} - {"both"}) or ["both"]
    out = rows_for_case("Chang 2017 Seq C (no swap)", [], why_by_line)
    for c in cases:
        out += rows_for_case(f"{path.stem.split('_')[0]}, ETL {c}",
                             [r for r in swap_rows if r["case"] in ("both", c)], why_by_line)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for c in sorted({r["case"] for r in out}):
        rs = [r for r in out if r["case"] == c]
        print(f"{c:28s} inputs {len(rs):3d}, varied {sum(r['varied'] == 'yes' for r in rs):3d} "
              f"(materials {sum(r['varied'] == 'yes' and r['kind'].startswith('material') for r in rs)}, "
              f"equipment {sum(r['varied'] == 'yes' and r['kind'] == 'equipment' for r in rs)})")
    print(f"-> {OUT}")


if __name__ == "__main__":
    main(sys.argv)
