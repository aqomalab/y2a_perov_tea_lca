"""Seeded draw of the final test papers for the frozen layer-swap agent (frozen at commit 156520b, 2026-12-12).
One paper per device class from the saved OpenAlex candidate lists (search/device_candidates_*.csv), leaving out
every DOI already in papers.csv. The draw is saved before anyone opens the papers. Agent code (Claude), 2026-12-12.
Usage (from the repo folder): python3 -I pilot/tools/draw_final_test.py"""
import csv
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


if __name__ == "__main__":
    main()
