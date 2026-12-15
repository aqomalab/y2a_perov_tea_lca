"""Data bundle for the Paper2Cost web version. Agent code (Claude), 2026-12-15; the student reviews it.

Usage (from the repo folder):  python3 -I pilot/web/build_data.py
Writes pilot/web/data.json with:
  chang_lines   Chang 2017 Seq C material lines (tea/chang2017_table8_agent.csv, rows with C in seqs), 2016 USD
  chang_steps   Seq C process steps and their tool (tea/chang_coo.SEQ_C_STEPS)
  equipment     tool inputs, nominal/low/high (tea/chang2017_equipment_agent.csv, Tables 6-7)
  factory       factory inputs (tea/chang2017_factory_agent.csv, Table 5)
  cpi           US CPI-U annual means (tea/cpi_u_annual.csv)
  layer_map     layer role -> Chang step (tea/layer_map_v2.csv)
  library       price/usage lines the frozen agent (prompt_swap_v4) wrote on 14 papers that passed the quote gate
                (every quote on its page of the saved full text) and have both numbers. Only the short quote of
                each line is kept, never the full texts (copyright). EUR prices are converted to USD of the price
                year with tea/fx_annual.csv (World Bank PA.NUS.FCRF).
No number is typed here: every value is read from those files.
"""
import csv
import glob
import json
import sys
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
TEA = PILOT / "tea"
sys.path.insert(0, str(TEA))
import chang_coo  # noqa: E402
import fx  # noqa: E402


def num(x):
    return float(x) if x not in ("", None) else None


def main():
    lines = []
    with open(TEA / "chang2017_table8_agent.csv", newline="", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f)):
            if "C" not in r["seqs"]:
                continue
            lines.append({"line_id": f"t8_{i}", "step": r["table4_step"], "item": r["material"],
                          "usage": [num(r["usage_nominal"]), num(r["usage_low"]), num(r["usage_high"])],
                          "usage_unit": r["usage_unit"],
                          "price": [num(r["price_nominal"]), num(r["price_low"]), num(r["price_high"])],
                          "price_unit": r["price_unit"], "price_year": 2016, "flags": "cost_year_assumed",
                          "source": f"Chang et al. 2017, {r['source_loc']}", "quote": r["quote"]})
    eq = {e: {p: list(v) for p, v in d.items()} for e, d in chang_coo.load_equipment().items()}
    with open(TEA / "cpi_u_annual.csv", newline="", encoding="utf-8") as f:
        cpi = {int(r["year"]): float(r["cpi_u_mean"]) for r in csv.DictReader(f)}
    with open(TEA / "layer_map_v2.csv", newline="", encoding="utf-8") as f:
        layer_map = list(csv.DictReader(f))
    with open(PILOT / "papers.csv", newline="", encoding="utf-8") as f:
        papers = {r["study_id"]: r for r in csv.DictReader(f)}
    fxt = fx.load()
    lib, seen = [], set()
    for path in sorted(glob.glob(str(PILOT / "out" / "*_swap_v4.csv"))):
        paper = Path(path).name.split("_")[0]
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["action"] not in ("replace_item", "add_line") or r["gate_quote"] != "pass":
                    continue
                if not (r["new_usage_nominal"] and r["new_price_nominal"] and r["new_price_year"]):
                    continue
                price = [num(r[f"new_price_{k}"]) for k in ("nominal", "low", "high")]
                unit = r["new_price_unit"]
                note = ""
                cur, amount = unit.split("/", 1)
                if cur != "USD":
                    rate = fxt[cur][int(r["new_price_year"])]
                    price = [p / rate for p in price]
                    note = f"converted from {unit} at {rate:.4f} {cur}/USD ({r['new_price_year']}, World Bank PA.NUS.FCRF)"
                    unit = f"USD/{amount}"
                usage = [num(r[f"new_usage_{k}"]) for k in ("nominal", "low", "high")]
                key = (r["new_item"].lower(), tuple(usage), tuple(round(p, 6) for p in price), r["new_price_year"])
                if key in seen:
                    continue
                seen.add(key)
                src = [s for s in {r["price_source_study"], r["usage_source_study"], r["source_study"]} if s]
                lib.append({
                    "lib_id": f"L{len(lib) + 1:03d}", "item": r["new_item"], "step_used_in": r["new_step"],
                    "usage": usage, "usage_unit": r["new_usage_unit"], "price": price, "price_unit": unit,
                    "price_year": int(r["new_price_year"]), "flags": r["new_flags"], "label": r["label"],
                    "price_source": r["price_source_study"], "usage_source": r["usage_source_study"],
                    "doi": {s: papers[s]["doi"] for s in src if s in papers},
                    "where": r["new_source_loc"][:400], "quote": r["source_quote"][:300],
                    "quote_page": r["source_page"], "quote_study": r["source_study"],
                    "why": r["why"][:500], "frozen_check": r["check_status"], "first_used_for": paper,
                    "note": note})
    data = {"version": "web_v1 data, built 2026-12-15 from frozen swap_v4 outputs",
            "chang_lines": lines, "chang_steps": [list(s) for s in chang_coo.SEQ_C_STEPS], "equipment": eq,
            "factory": chang_coo.load_factory(), "cpi": cpi, "layer_map": layer_map, "library": lib,
            "module_efficiency_pct": 12, "chang_year": 2016}
    out = Path(__file__).resolve().parent / "data.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(lines)} Chang lines, {len(eq)} tools, {len(lib)} library lines -> {out}")


if __name__ == "__main__":
    main()
