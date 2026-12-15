"""All own-cost comparisons of 2026-12-14 in one table (frozen prompt_swap_v4), for slide 17.

Read-only. Usage: python3 -I own_cost_table_all.py <repo> > data/own_cost_check_v4_all.csv
Rows of the first four papers are copied from data/own_cost_check_v4.csv; the four papers run later
(song2017a, rolston2020a, rolston2021a, dauskardt2026a) are compared per m2 with the values fixed before
their run in pilot/eval/own_cost_check_2026-12-14.md. group: module (a module cost) or side (chen2021a:
materials only, drawn from an unchecked agent row; see the same file).
"""
import csv, sys
from pathlib import Path
REPO = Path(sys.argv[1]); sys.path.insert(0, str(REPO / "pilot" / "tea"))
import cpi  # noqa: E402
T = cpi.load(); k = lambda y: T[cpi.BASE_YEAR] / T[y]
HERE = Path(__file__).resolve().parent
def cost(sid, case):
    return next(r for r in csv.DictReader(open(REPO / "pilot/out" / f"{sid}_swap_v4_cost.csv", encoding="utf-8"))
                if r["case"] == case)
def own_rows(sid):
    t = [r for r in csv.DictReader(open(REPO / "pilot/out" / f"{sid}_swap_v4.csv", encoding="utf-8"))
         if r["action"] in ("replace_item", "add_line")]
    return sum(sid in (r.get("price_source_study"), r.get("usage_source_study")) for r in t), len(t)
COLS = ["study_id", "comparison", "group", "agent_case", "own_value", "own_unit", "own_source", "assumed_cost_year",
        "cpi_to_2025", "own_USD2025", "efficiency_pct", "agent_unit", "agent_nominal", "agent_p10", "agent_median",
        "agent_p90", "verdict", "ratio_agent_median_to_own", "self_sourced_rows", "costed_new_rows", "boundary"]
out = []
for r in csv.DictReader(open(HERE / "data/own_cost_check_v4.csv", encoding="utf-8")):
    r = {c: r.get(c, "") for c in COLS} | {"comparison": r["study_id"], "group": "side" if r["study_id"] == "chen2021a" else "module"}
    out.append(r)
NEW = [("song2017a", "both", "song2017a", 31.7, 2016, "p. 1 (direct manufacturing cost $31.7 per m2; reference p-i-n module, 200 MWp/yr US factory, base case)",
        "paper: 200 MWp/yr US factory, direct manufacturing cost"),
       ("rolston2020a", "both", "rolston2020a", 36.60, 2019, "p. 13 (9-step process, glass to junction box, $36.60/m2)",
        "paper: 100 MW facility, full module; same group and likely same model as rolston2021a"),
       ("rolston2021a", "both", "rolston2021a", 36.50, 2020, "p. 4 (100 MW factory, RSPP 9-step, $36.50/m2)",
        "paper: 100 MW factory; same model as rolston2020a (previously reported)"),
       ("dauskardt2026a", "conventional", "dauskardt2026a conventional", 76.12, 2025, "p. 83 (conventional model, 100 MW, $76.12/m2)",
        "paper: 100 MW, evaporated Ag; matched to the agent case conventional"),
       ("dauskardt2026a", "open_air", "dauskardt2026a open-air", 41.91, 2025, "p. 83 (open-air model, 100 MW, $41.91/m2)",
        "paper: 100 MW, open-air; matched to the agent case open_air")]
for sid, case, comp, val, yr, src, note in NEW:
    c = cost(sid, case); o = val * k(yr); p10, med, p90 = (float(c[x]) for x in ("p10", "median", "p90"))
    sr, cr = own_rows(sid)
    out.append({"study_id": sid, "comparison": comp, "group": "module", "agent_case": case, "own_value": val,
                "own_unit": "USD/m2", "own_source": src, "assumed_cost_year": yr, "cpi_to_2025": round(k(yr), 4),
                "own_USD2025": f"{o:.3f}", "efficiency_pct": "", "agent_unit": "USD2025/m2",
                "agent_nominal": f"{float(c['nominal_USD2025_per_m2']):.3f}", "agent_p10": f"{p10:.3f}",
                "agent_median": f"{med:.3f}", "agent_p90": f"{p90:.3f}",
                "verdict": "inside" if p10 <= o <= p90 else ("agent higher" if o < p10 else "agent lower"),
                "ratio_agent_median_to_own": f"{med / o:.2f}", "self_sourced_rows": sr, "costed_new_rows": cr,
                "boundary": note})
w = csv.DictWriter(sys.stdout, fieldnames=COLS); w.writeheader(); w.writerows(out)
