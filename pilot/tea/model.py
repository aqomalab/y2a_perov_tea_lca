"""Layer-swap cost model, step 4 of the pilot (agent code, Claude, 2026-12-11; the student reviews it).

The reference factory is a list of cost lines (Chang et al. 2017, 10.1002/pip.2871, typed by the student into
hand/chang2017_materials.xlsx). Each line has a usage per m2 and a price per unit, each with nominal, low and high.
    cost_USD2025_per_m2 = sum over lines of usage x price x CPI_2025 / CPI_price_year      (CLAUDE.md A5, formula 1)
    cost_USD2025_per_W  = cost_USD2025_per_m2 / (efficiency x 1000 W per m2)                (CLAUDE.md A5, formula 2)
A device paper is costed by swapping lines (swap table): remove the steps the device does not have, replace the
material of a step, or add a line. Every new usage and price needs a source in the swap table.

Uncertainty follows Chang 2017 (PDF p5): each input is a "two half normal" distribution with median = nominal,
10th percentile = low and 90th percentile = high; 5000 scenarios. A drawn value below 0 is set to 0 and counted.
"""
import csv
import sys
from pathlib import Path

import numpy as np

TEA = Path(__file__).resolve().parent
sys.path.insert(0, str(TEA))
import cpi  # noqa: E402

Z90 = 1.2815515655446004   # standard normal 90th percentile
SEED = 20261211
N_DEFAULT = 5000            # Chang 2017, PDF p5: "typically 5000 scenarios"
LINE_COLUMNS = ["line_id", "step", "category", "item", "usage_nominal", "usage_low", "usage_high", "usage_unit",
                "price_nominal", "price_low", "price_high", "price_unit", "price_year", "source_loc", "flags"]


def _num(x):
    return float(x) if x not in (None, "") else None


def make_line(**kw):
    """One cost line. A missing low or high means no uncertainty on that side."""
    line = {c: kw.get(c, "") for c in LINE_COLUMNS}
    for side in ("usage", "price"):
        nom = _num(line[f"{side}_nominal"])
        if nom is None:
            raise ValueError(f"line {line['line_id']!r}: {side}_nominal is empty")
        lo, hi = _num(line[f"{side}_low"]), _num(line[f"{side}_high"])
        line[f"{side}_nominal"], line[f"{side}_low"], line[f"{side}_high"] = (
            nom, nom if lo is None else lo, nom if hi is None else hi)
        if not line[f"{side}_low"] <= nom <= line[f"{side}_high"]:
            raise ValueError(f"line {line['line_id']!r}: {side} needs low <= nominal <= high")
    if line["price_year"] in ("", None):
        raise ValueError(f"line {line['line_id']!r}: price_year is empty (CLAUDE.md A5: assume publication year - 1 "
                         "and flag cost_year_assumed)")
    line["price_year"] = int(line["price_year"])
    return line


def load_hand_sheet(xlsx, sequence="C", price_year=2016, flags="cost_year_assumed"):
    """Material lines of one Chang sequence from the student's hand sheet (sheet 'materials').

    price_year 2016 = publication year 2017 minus 1 (CLAUDE.md A5), flagged cost_year_assumed, unless the student
    finds a stated price year in the paper.
    """
    from openpyxl import load_workbook
    ws = load_workbook(xlsx, data_only=True)["materials"]
    rows = list(ws.iter_rows(values_only=True))
    head = [str(h) for h in rows[0]]
    lines = []
    for i, r in enumerate(rows[1:], start=2):
        d = dict(zip(head, r))
        if not d.get("material") or str(d.get(f"in_seq_{sequence}") or "").strip().upper() != "X":
            continue
        lines.append(make_line(
            line_id=f"hand_r{i}", step=d.get("process_step") or "", category="material", item=d["material"],
            usage_nominal=d["usage_nominal"], usage_low=d.get("usage_low"), usage_high=d.get("usage_high"),
            usage_unit=d.get("usage_unit_per_m2") or "", price_nominal=d["price_nominal_USD_per_unit"],
            price_low=d.get("price_low"), price_high=d.get("price_high"), price_unit=d.get("price_unit") or "",
            price_year=price_year, source_loc=d.get("source_loc") or "", flags=flags))
    return lines


def load_lines_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [make_line(**r) for r in csv.DictReader(f)]


def apply_swaps(lines, swaps):
    """Apply a swap table. Each swap: action = remove_step | remove_item | replace_item | add_line, plus its columns.

    remove_step:  step                       all lines of that step are dropped
    remove_item:  step, item                 the one line with that step and item is dropped
    replace_item: step, item, + new line     the line with that step and item is replaced by the new line
    add_line:     + new line                 a new line is added
    The new line's columns are the LINE_COLUMNS with the prefix 'new_' (for example new_price_nominal).
    Returns (new lines, log of what was done). A swap that matches nothing is an error, never silently skipped.
    """
    out, log = [dict(x) for x in lines], []
    for k, s in enumerate(swaps, start=1):
        action = s["action"]
        new = None
        if action in ("replace_item", "add_line"):
            new = make_line(**{c: s.get(f"new_{c}", "") for c in LINE_COLUMNS})
        if action == "remove_step":
            keep = [x for x in out if x["step"] != s["step"]]
            if len(keep) == len(out):
                raise ValueError(f"swap {k}: no line has step {s['step']!r}")
            log.append(f"removed {len(out) - len(keep)} line(s) of step {s['step']!r}")
            out = keep
        elif action == "remove_item":
            hits = [i for i, x in enumerate(out) if x["step"] == s["step"] and x["item"] == s["item"]]
            if len(hits) != 1:
                raise ValueError(f"swap {k}: {len(hits)} lines match step {s['step']!r} item {s['item']!r}")
            log.append(f"removed {s['item']!r} from {s['step']!r}")
            del out[hits[0]]
        elif action == "replace_item":
            hits = [i for i, x in enumerate(out) if x["step"] == s["step"] and x["item"] == s["item"]]
            if len(hits) != 1:
                raise ValueError(f"swap {k}: {len(hits)} lines match step {s['step']!r} item {s['item']!r}")
            log.append(f"replaced {s['item']!r} in {s['step']!r} by {new['item']!r} ({new['source_loc']})")
            out[hits[0]] = new
        elif action == "add_line":
            log.append(f"added {new['item']!r} in {new['step']!r} ({new['source_loc']})")
            out.append(new)
        else:
            raise ValueError(f"swap {k}: unknown action {action!r}")
    return out, log


def nominal_cost(lines, cpi_table=None):
    """Cost per m2 in 2025 USD with every input at its nominal value, and the cost of each line."""
    cpi_table = cpi_table or cpi.load()
    per_line = {x["line_id"]: cpi.to_usd2025(x["usage_nominal"] * x["price_nominal"], x["price_year"], cpi_table)
                for x in lines}
    return sum(per_line.values()), per_line


def two_half_normal(nominal, low, high, z):
    """Chang 2017 (PDF p5): median = nominal, P10 = low, P90 = high. z are standard normal draws."""
    return np.where(z < 0, nominal + z * (nominal - low) / Z90, nominal + z * (high - nominal) / Z90)


def monte_carlo(lines, n=N_DEFAULT, seed=SEED, cpi_table=None):
    """Totals (USD2025 per m2) of n scenarios, the line costs, and the count of draws set to 0."""
    cpi_table = cpi_table or cpi.load()
    rng = np.random.default_rng(seed)
    costs, clipped = {}, 0
    for x in lines:
        u = two_half_normal(x["usage_nominal"], x["usage_low"], x["usage_high"], rng.standard_normal(n))
        p = two_half_normal(x["price_nominal"], x["price_low"], x["price_high"], rng.standard_normal(n))
        clipped += int((u < 0).sum() + (p < 0).sum())
        factor = cpi_table[cpi.BASE_YEAR] / cpi_table[x["price_year"]]
        costs[x["line_id"]] = np.clip(u, 0, None) * np.clip(p, 0, None) * factor
    total = np.sum(list(costs.values()), axis=0) if costs else np.zeros(n)
    return total, costs, clipped


def summary(total):
    p10, p50, p90 = np.percentile(total, [10, 50, 90])
    return {"n": len(total), "p10": p10, "median": p50, "p90": p90, "mean": float(np.mean(total))}


def per_watt(cost_per_m2, efficiency_pct):
    """CLAUDE.md A5, formula 2: USD per W = USD per m2 / (efficiency x 1000 W per m2). Module efficiency in %."""
    return cost_per_m2 / (efficiency_pct / 100 * 1000)
