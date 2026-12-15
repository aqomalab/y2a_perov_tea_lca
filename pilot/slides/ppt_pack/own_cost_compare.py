"""Own-cost check (Havid's point 2): frozen cost agent output vs the paper's own cost.

Read-only analysis of saved outputs; the frozen agent code is not changed. Usage:
    python3 -I own_cost_compare.py <repo> <study_id>[:<case>] ...
Prints, per case: nominal / P10 / median / P90 (USD2025/m2, from <id>_swap_v4_cost.csv), the materials-only nominal
(rebuilt here from the swap table with the same rules as run_swap_agent.costs()), and how many costed rows take their
price or usage from the paper itself (circularity).
"""
import csv
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TEA = REPO / "pilot" / "tea"
OUT = REPO / "pilot" / "out"
sys.path.insert(0, str(TEA))
import cpi  # noqa: E402
import model  # noqa: E402



def rows(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


NUM = ["new_usage_nominal", "new_usage_low", "new_usage_high", "new_price_nominal", "new_price_low",
       "new_price_high", "new_price_year"]


def materials_nominal(table_rows, case, table):
    import run_swap_agent as rsa
    cur = [dict(x) for x in rsa.ref.material_lines()]
    for r in [x for x in table_rows if x["case"] in ("both", case)
              and x["action"] not in ("note", "source_only", "context", "add_step")]:
        if r["action"] == "remove_step" and r["step"] in rsa.TOOL_ONLY_STEPS:
            continue
        sw = dict(r)
        if r["action"] in ("replace_item", "add_line") and any(not (r.get(k) or "").strip() for k in NUM):
            if r["action"] == "add_line":
                continue
            sw = {**sw, "action": "remove_item"}
        try:
            cur, _ = model.apply_swaps(cur, [sw])
        except Exception:  # noqa: BLE001  (left out, as costs() does)
            pass
    nom = model.nominal_cost(cur, table)[0]
    tot = model.monte_carlo(cur, n=5000, seed=20261212, cpi_table=table)[0]
    s = model.summary(tot)
    return nom, s["p10"], s["median"], s["p90"]


def main():
    table = cpi.load()
    print("CPI to 2025:", {y: round(table[cpi.BASE_YEAR] / table[y], 4) for y in (2016, 2019, 2020, 2021, 2022, 2023, 2024)})
    for arg in sys.argv[2:]:
        sid = arg.split(":")[0]
        t = [r for r in rows(OUT / f"{sid}_swap_v4.csv")]
        swap_rows = [r for r in t if r["action"] not in ("source_only", "context")]
        costed = [r for r in swap_rows if r["action"] in ("replace_item", "add_line")]
        own_p = [r for r in costed if r.get("price_source_study") == sid]
        own_u = [r for r in costed if r.get("usage_source_study") == sid]
        own_any = [r for r in costed if sid in (r.get("price_source_study"), r.get("usage_source_study"))]
        flagged = sum(1 for r in swap_rows if r.get("needs_human_check") == "True")
        print(f"== {sid}: {len(swap_rows)} rows, {flagged} flagged; costed new lines {len(costed)}; "
              f"price from the paper itself {len(own_p)}, usage from it {len(own_u)}, any source = itself {len(own_any)}")
        for r in own_any:
            print(f"   self-sourced: [{r['case']}] {r['action']} {r['new_item']}: usage {r['new_usage_nominal']} "
                  f"{r['new_usage_unit']} (from {r.get('usage_source_study')}), price {r['new_price_nominal']} "
                  f"{r['new_price_unit']} (from {r.get('price_source_study')})")
        for c in rows(OUT / f"{sid}_swap_v4_cost.csv"):
            mat = materials_nominal(swap_rows, c["case"], table)
            print(f"   case {c['case']}: nominal {c['nominal_USD2025_per_m2']}, P10 {c['p10']}, median {c['median']}, "
                  f"P90 {c['p90']} USD2025/m2; materials only nominal {mat[0]:.2f} P10 {mat[1]:.2f} median "
                  f"{mat[2]:.2f} P90 {mat[3]:.2f}; lower bound {c['lower_bound']}; "
                  f"not costed: {c['not_costed'][:160]}")


if __name__ == "__main__":
    main()
