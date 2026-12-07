"""Draw the seeded random sample of extracted rows (other than module_cost) for the student's check.

Usage (from the repo folder):
    python3 -I pilot/tools/draw_extract_sample.py v2
Reads every pilot/out/<study_id>_<version>_gated.csv. All module_cost rows are checked in full; from the other
rows it draws N_SAMPLE at random with the fixed SEED (student's decision 2026-12-07: 53 module_cost rows in full,
40 other rows sampled, to fit the competition deadline). Writes pilot/eval/extract_sample_<version>_seed<SEED>.csv
and never overwrites it. Commit the sample file before checking (CLAUDE.md 3.6).
"""
import csv
import random
import re
import sys
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
SEED = 20261207
N_SAMPLE = 40


def population(version):
    rows = []
    for gated in sorted((PILOT / "out").glob(f"*_{version}_gated.csv")):
        for n, r in enumerate(csv.DictReader(open(gated, encoding="utf-8")), start=1):
            rows.append({"study_id": r["study_id"], "row_id": n, "field": r["field"], "case": r["case"]})
    return rows


def draw(rows, seed=SEED, n=N_SAMPLE):
    """All module_cost rows, plus n of the others drawn with the seed. Order of input does not matter."""
    rows = sorted(rows, key=lambda r: (r["study_id"], int(r["row_id"])))
    full = [{**r, "why": "module_cost (all)"} for r in rows if r["field"] == "module_cost"]
    others = [r for r in rows if r["field"] != "module_cost"]
    picked = random.Random(seed).sample(others, min(n, len(others)))
    picked = sorted(picked, key=lambda r: (r["study_id"], int(r["row_id"])))
    return full + [{**r, "why": f"random sample (seed {seed})"} for r in picked], len(others)


def main(argv):
    if len(argv) != 2 or not re.fullmatch(r"v\d+", argv[1]):
        sys.exit(__doc__)
    version = argv[1]
    out = PILOT / "eval" / f"extract_sample_{version}_seed{SEED}.csv"
    if out.exists():
        sys.exit(f"{out} already exists; not overwritten")
    rows, n_others = draw(population(version))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["study_id", "row_id", "field", "case", "why"])
        w.writeheader()
        w.writerows(rows)
    n_full = sum(r["why"].startswith("module_cost") for r in rows)
    print(f"{n_full} module_cost rows + {len(rows) - n_full} of {n_others} other rows (seed {SEED}) -> "
          f"{out.relative_to(PILOT.parent)}")


if __name__ == "__main__":
    main(sys.argv)
