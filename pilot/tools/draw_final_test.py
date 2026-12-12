"""Seeded draw of the final test papers for the frozen layer-swap agent (frozen at commit 156520b, 2026-12-12).
One paper per device class from the saved OpenAlex candidate lists (search/device_candidates_*.csv), leaving out
every DOI already in papers.csv. The draw is saved before anyone opens the papers. Agent code (Claude), 2026-12-12.
Usage (from the repo folder): python3 -I pilot/tools/draw_final_test.py"""
import csv
import sys
from pathlib import Path

import numpy as np

PILOT = Path(__file__).resolve().parents[1]
SEED = 20261212          # written here before the draw; never changed after it
CLASSES = ["nip_spiro_au", "carbon", "pin_ptaa_c60_v2"]


def main():
    used = {r["doi"].lower().replace("https://doi.org/", "") for r in csv.DictReader(open(PILOT / "papers.csv", encoding="utf-8"))}
    cands = []
    for f in sorted((PILOT / "search").glob("device_candidates_*.csv")):
        cands += list(csv.DictReader(open(f, encoding="utf-8")))
    rng = np.random.default_rng(SEED)
    out = []
    for c in CLASSES:
        pool = sorted({r["doi"]: r for r in cands if r["class"] == c and r["oa_url"]
                       and r["doi"].lower().replace("https://doi.org/", "") not in used}.values(), key=lambda r: r["doi"])
        pick = pool[int(rng.integers(len(pool)))]
        out.append({k: pick[k] for k in ("class", "doi", "title", "year", "venue", "oa_status", "oa_url")} | {"pool_size": len(pool)})
    path = PILOT / "search" / f"final_test_seed{SEED}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n"); w.writeheader(); w.writerows(out)
    for r in out:
        print(f"{r['class']:16s} pool {r['pool_size']:2d}  {r['doi']}  ({r['year']}) {r['title'][:90]}\n{'':20s}{r['oa_status']} {r['oa_url']}")
    print("->", path)


if __name__ == "__main__" and "--redraw3" not in sys.argv:
    main()


# ---------------------------------------------------------------- deviation, 2026-12-12
# The pin_ptaa_c60_v2 draw (10.1088/1402-4896/aea655) is a SCAPS-1D simulation with no device made. Student's decision
# in chat ("换掉，只测实验论文"), set before any paper was opened: test only papers that made a device. The other two
# draws are kept. The third class is drawn again from its pool without simulation-only abstracts (rule SIM below),
# with seed SEED + 1, written here before the redraw. Usage: python3 -I pilot/tools/draw_final_test.py --redraw3
import re  # noqa: E402

SIM = re.compile(r"SCAPS|numerical(ly)? (simulat|study|model|insight)|simulated numerically|device simulation|"
                 r"drift.diffusion|DFT|first.principles", re.I)


def redraw3():
    used = {r["doi"].lower().replace("https://doi.org/", "") for r in csv.DictReader(open(PILOT / "papers.csv", encoding="utf-8"))}
    cands = []
    for f in sorted((PILOT / "search").glob("device_candidates_*.csv")):
        cands += list(csv.DictReader(open(f, encoding="utf-8")))
    c = CLASSES[2]
    pool = sorted({r["doi"]: r for r in cands if r["class"] == c and r["oa_url"] and not SIM.search(r["abstract"])
                   and r["doi"].lower().replace("https://doi.org/", "") not in used}.values(), key=lambda r: r["doi"])
    pick = pool[int(np.random.default_rng(SEED + 1).integers(len(pool)))]
    path = PILOT / "search" / f"final_test_seed{SEED}.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    rows[2] = {k: pick[k] for k in ("class", "doi", "title", "year", "venue", "oa_status", "oa_url")} | {"pool_size": len(pool)}
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(f"{c}: pool {len(pool)} (simulation-only left out), seed {SEED + 1}: {pick['doi']} ({pick['year']}) "
          f"{pick['title'][:90]}\n    {pick['oa_status']} {pick['oa_url']}\n    abstract: {pick['abstract'][:300]}")


if __name__ == "__main__" and "--redraw3" in sys.argv:
    redraw3()
