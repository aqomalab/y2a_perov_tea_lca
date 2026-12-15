"""chen2021a on the paper's own cost boundary (Havid's point 2, follow-up of own_cost_compare.py). 2026-12-14.

Read-only: rebuilds the frozen agent's material lines for chen2021a (same rules as own_cost_compare.py), keeps only
the items Chen 2021 Table 1 (PDF p. 8) counts: ITO glass, PTAA, PbI2, FAI, CsI, C60, BCP, Cr+Cu, encapsulant and
back glass. Left out, as the paper leaves them out: solvents, cleaning, J-box, ribbon, solder, packaging, masks.
Chang's line "Glass/Eva/Edge Seal" stands for encapsulant + back glass (mapping [A]).
Usage: python3 -I own_cost_same_boundary.py <repo> > data/own_cost_check_chen2021a_same_boundary.csv
"""
import csv, sys
from pathlib import Path
REPO = Path(sys.argv[1]); sys.path.insert(0, str(REPO / "pilot" / "tea"))
import cpi, model, run_swap_agent as rsa  # noqa: E402
table = cpi.load()
rows = list(csv.DictReader(open(REPO / "pilot" / "out" / "chen2021a_swap_v4.csv", encoding="utf-8")))
NUM = ["new_usage_nominal", "new_usage_low", "new_usage_high", "new_price_nominal", "new_price_low", "new_price_high",
       "new_price_year"]
cur = [dict(x) for x in rsa.ref.material_lines()]
for r in [x for x in rows if x["case"] == "both" and x["action"] not in ("note", "source_only", "context", "add_step")]:
    if r["action"] == "remove_step" and r["step"] in rsa.TOOL_ONLY_STEPS:
        continue
    sw = dict(r)
    if r["action"] in ("replace_item", "add_line") and any(not (r.get(k) or "").strip() for k in NUM):
        if r["action"] == "add_line":
            continue
        sw = {**sw, "action": "remove_item"}
    try:
        cur, _ = model.apply_swaps(cur, [sw])
    except Exception:  # noqa: BLE001
        pass
KEEP = {"Glass/Eva/Edge Seal", "ITO glass (substrate+TCO, layer cost)", "PTAA", "C60", "PbI2", "BCP (bathocuproine)",
        "CsI", "FAI", "Cu+Cr electrode (layer cost)"}
SELF = {"PTAA", "BCP (bathocuproine)", "CsI"}          # price or usage from chen2021a itself
F = 1.2439                                             # CPI 2020 -> 2025 (tea/cpi.py), cost year 2020 assumed [A]
# Table 1, p. 8, USD/m2: nominal (high end of the paper's own ranges for ITO glass, encapsulant, back glass)
OWN_ALL, OWN_ALL_HI = 24.8, 33.37   # printed total; high = sum of the high ends
OWN_NOSELF, OWN_NOSELF_HI = 24.8 - 5.29 - 0.51 - 0.37, 33.37 - 5.29 - 0.51 - 0.37
w = csv.writer(sys.stdout)
w.writerow(["study_id", "variant", "agent_lines", "own_USD2025_nominal", "own_USD2025_high", "agent_nominal", "agent_p10",
            "agent_median", "agent_p90", "ratio_agent_median_to_own", "paper_nominal_in_P10_P90",
            "paper_high_in_P10_P90", "self_sourced_lines"])
for label, keep, own, own_hi in (("same items as Table 1", KEEP, OWN_ALL, OWN_ALL_HI),
                                  ("same items, without the 3 self-sourced lines", KEEP - SELF, OWN_NOSELF, OWN_NOSELF_HI)):
    sub = [l for l in cur if l["item"] in keep]
    assert len(sub) == len(keep)
    nom = model.nominal_cost(sub, table)[0]
    s = model.summary(model.monte_carlo(sub, n=5000, seed=20261212, cpi_table=table)[0])
    o, oh = own * F, own_hi * F
    w.writerow(["chen2021a", label, len(sub), f"{o:.2f}", f"{oh:.2f}", f"{nom:.2f}", f"{s['p10']:.2f}",
                f"{s['median']:.2f}", f"{s['p90']:.2f}", f"{s['median'] / o:.2f}", s["p10"] <= o <= s["p90"],
                s["p10"] <= oh <= s["p90"], len(keep & SELF)])
