"""Draw the seeded random sample of extracted rows (other than module_cost) for the student's check.

Usage (from the repo folder):
    python3 -I pilot/tools/draw_extract_sample.py v2
    python3 -I pilot/tools/draw_extract_sample.py v2 set2     a later test set of the same prompt version
A test set (added 2026-12-09) is a list of study ids in pilot/eval/extract_<version>_<set>_studies.txt (one per line); its
sample, check sheets and accuracy carry the label <version>_<set> (for example v2_set2), so they are never mixed with
the first test set. The seed of a set is written in SET_SEEDS below.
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
SET_SEEDS = {"set2": 20261209, "set3": 20261210}  # the seed of each later test set, written before the draw


def study_list(label):
    """Study ids of a test set, or None for the first test set (all of them)."""
    path = PILOT / "eval" / f"extract_{label}_studies.txt"
    if "_set" not in label:
        return None
    return {line.strip() for line in open(path, encoding="utf-8") if line.strip()}


def population(version, studies=None):
    rows = []
    for gated in sorted(g for g in (PILOT / "out").glob(f"*_{version}_gated.csv")
                        if version.startswith("stack_") or "_stack_" not in g.name):  # keep stack rows apart
        if studies is not None and gated.name[: -len(f"_{version}_gated.csv")] not in studies:
            continue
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
    if len(argv) not in (2, 3) or not re.fullmatch(r"v\d+", argv[1]) or (len(argv) == 3 and argv[2] not in SET_SEEDS):
        sys.exit(__doc__)
    version = argv[1]
    label = version if len(argv) == 2 else f"{version}_{argv[2]}"
    seed = SEED if len(argv) == 2 else SET_SEEDS[argv[2]]
    out = PILOT / "eval" / f"extract_sample_{label}_seed{seed}.csv"
    if out.exists():
        sys.exit(f"{out} already exists; not overwritten")
    rows, n_others = draw(population(version, study_list(label)), seed=seed)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["study_id", "row_id", "field", "case", "why"])
        w.writeheader()
        w.writerows(rows)
    n_full = sum(r["why"].startswith("module_cost") for r in rows)
    print(f"{n_full} module_cost rows + {len(rows) - n_full} of {n_others} other rows (seed {seed}) -> "
          f"{out.relative_to(PILOT.parent)}")


if __name__ == "__main__":
    main(sys.argv)
