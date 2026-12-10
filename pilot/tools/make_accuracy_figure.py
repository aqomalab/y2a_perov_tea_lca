"""Accuracy of the extraction agent per checked test set, as an SVG bar chart (standard library only).

Reads pilot/eval/accuracy_<label>.csv for the test sets below (made by evaluate.py from the student's hand
checks) and writes pilot/demo/accuracy_figure.svg. A test set whose accuracy file does not exist yet is
skipped and named in the caveat line: the chart never shows a number nobody has checked.

Usage (from the repo folder):
    python3 -I pilot/tools/make_accuracy_figure.py
"""
import csv
from pathlib import Path

PILOT = Path(__file__).resolve().parents[1]
EVAL = PILOT / "eval"
OUT = PILOT / "demo" / "accuracy_figure.svg"

# (label of evaluate.py, x-axis name, second line). Test set 1 is v2 on 9 papers, set 2 is v2 on 19 new papers.
# Sets 1 and 2: every module_cost row plus 40 other rows drawn at random (deviation from CLAUDE.md 1.8, see README);
# set 3: every row of its 5 papers (sample plus rest, evaluate.py v3_set3_all).
SETS = [("v2", "Test set 1", "prompt v2, 9 papers, sample"),
        ("v2_set2", "Test set 2", "prompt v2, 19 papers, sample"),
        ("v3_set3_all", "Test set 3", "prompt v3, 5 papers, every row")]
PASS_LEVEL = 95.0   # Havid, meeting 2026-12-01 (pilot/README.md)

# Reference palette, categorical slots 1 and 2 (light surface); text in text inks, never the series colour.
BLUE, ORANGE = "#257de0", "#f47230"
TEXT, TEXT2, GRID, SURFACE = "#191919", "#666666", "#e5e5e5", "#ffffff"
SERIES = [("TOTAL", "All checked rows", BLUE), ("module_cost", "module_cost rows", ORANGE)]

W, H = 400, 300
LEFT, RIGHT, TOP, BOTTOM = 40, 12, 70, 238   # plot area
BAR, GAP = 26, 2                             # bar width, surface gap between the two bars of a group


def read_set(label):
    path = EVAL / f"accuracy_{label}.csv"
    if not path.exists():
        return None
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    out = {}
    for r in rows:
        if r["name"] in ("TOTAL", "module_cost"):
            out[r["name"]] = (float(r["accuracy_pct"]), int(r["correct"]), int(r["rows_judged"]))
    return out


def y_of(pct):
    return BOTTOM - (BOTTOM - TOP) * pct / 100.0


def bar_path(x, y, w, h, r=4):
    """Bar with 4 px rounded data end (top) and square base on the baseline."""
    r = min(r, w / 2, h)
    return (f"M{x:.1f},{y + h:.1f} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} "
            f"H{x + w - r:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} V{y + h:.1f} Z")


def main():
    data = [(lab, name, sub, read_set(lab)) for lab, name, sub in SETS]
    shown = [d for d in data if d[3]]
    missing = [d[1] for d in data if not d[3]]

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'font-family="-apple-system, Helvetica, Arial, sans-serif" role="img" '
         f'aria-label="Share of hand-checked extraction rows judged correct, per test set">',
         f'<rect width="{W}" height="{H}" fill="{SURFACE}"/>',
         f'<text x="12" y="20" font-size="13" font-weight="600" fill="{TEXT}">'
         f'Extraction rows judged correct by the student</text>',
         f'<text x="12" y="36" font-size="10.5" fill="{TEXT2}">Share of the hand-checked sample, per test set (%)</text>']
    # legend (two series), swatches beside text
    lx = 12
    for _, name, colour in SERIES:
        s.append(f'<rect x="{lx}" y="43" width="10" height="10" rx="2" fill="{colour}"/>')
        s.append(f'<text x="{lx + 14}" y="52" font-size="10.5" fill="{TEXT}">{name}</text>')
        lx += 14 + len(name) * 5.6 + 14
    # grid and y axis labels
    for pct in (0, 25, 50, 75, 100):
        y = y_of(pct)
        s.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(f'<text x="{LEFT - 6}" y="{y + 3.5:.1f}" font-size="10" fill="{TEXT2}" text-anchor="end">{pct}</text>')
    # pass level line
    yp = y_of(PASS_LEVEL)
    s.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{yp:.1f}" y2="{yp:.1f}" stroke="{TEXT}" '
             f'stroke-width="1" stroke-dasharray="4 3"/>')
    s.append(f'<text x="{W - RIGHT}" y="{yp - 4:.1f}" font-size="10" fill="{TEXT}" text-anchor="end">'
             f'pass level 95 %</text>')
    # bars
    n = max(len(shown), 1)
    group_w = (W - RIGHT - LEFT) / n
    for i, (lab, name, sub, vals) in enumerate(shown):
        cx = LEFT + group_w * (i + 0.5)
        x0 = cx - BAR - GAP / 2
        for j, (key, sname, colour) in enumerate(SERIES):
            pct, correct, judged = vals[key]
            x = x0 + j * (BAR + GAP)
            y = y_of(pct)
            s.append(f'<path d="{bar_path(x, y, BAR, BOTTOM - y)}" fill="{colour}">'
                     f'<title>{name} ({sub}), {sname}: {correct} of {judged} correct = {pct:.1f} %</title></path>')
            # value label above the bar, but below the 95 % line text: place inside the top of the bar
            s.append(f'<text x="{x + BAR / 2:.1f}" y="{y + 13:.1f}" font-size="9.5" font-weight="600" '
                     f'fill="#ffffff" text-anchor="middle">{pct:.0f}</text>')
        s.append(f'<text x="{cx:.1f}" y="{BOTTOM + 14}" font-size="10.5" fill="{TEXT}" text-anchor="middle">{name}</text>')
        s.append(f'<text x="{cx:.1f}" y="{BOTTOM + 26}" font-size="9.5" fill="{TEXT2}" text-anchor="middle">{sub}</text>')
    s.append(f'<line x1="{LEFT}" x2="{W - RIGHT}" y1="{BOTTOM}" y2="{BOTTOM}" stroke="{TEXT2}" stroke-width="1"/>')
    caveat = "Seeded random samples of rows, checked by hand."
    if missing:
        caveat += " Not yet checked: " + ", ".join(missing) + "."
    s.append(f'<text x="12" y="{H - 10}" font-size="9.5" fill="{TEXT2}">{caveat}</text>')
    s.append("</svg>")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(s), encoding="utf-8")
    for lab, name, sub, vals in shown:
        print(f"{name} ({sub}): all rows {vals['TOTAL'][0]:.1f} %, module_cost {vals['module_cost'][0]:.1f} %")
    if missing:
        print("not yet checked: " + ", ".join(missing))
    print(f"-> {OUT.relative_to(PILOT.parent)}")


if __name__ == "__main__":
    main()
