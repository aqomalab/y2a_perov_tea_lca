"""Draw the seeded random sample of screening records that the student checks blind (CLAUDE.md 1.8, 3.6).

Usage (from the repo folder):
    python3 -I pilot/tools/draw_screen_sample.py pilot/search/records_2026-12-01_2231_abstracts.csv
Writes pilot/screening/sample_seed<SEED>.csv with what the agent saw (record_id, title, year, type,
abstract) and nothing about the agent's decisions. It never overwrites an existing sample.
Commit the sample file before anyone looks at the sampled records.

Method: a simple random sample of N records from all screened records (Havid: "pick random 50 or 100"),
with Python's random.Random(SEED).sample on the record ids in sorted order. Never change SEED after the draw.
"""
import csv
import random
import sys
from pathlib import Path

SEED = 20261202
N = 50
PILOT = Path(__file__).resolve().parent.parent
COLUMNS = ["record_id", "title", "year", "type", "abstract"]


def draw(record_ids, seed=SEED, n=N):
    return sorted(random.Random(seed).sample(sorted(record_ids), n))


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    out = PILOT / "screening" / f"sample_seed{SEED}.csv"
    if out.exists():
        sys.exit(f"{out} already exists; the sample is drawn once and never redrawn")
    rows = {r["record_id"]: r for r in csv.DictReader(open(argv[1], encoding="utf-8"))}
    picked = draw(rows)
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for rid in picked:
            writer.writerow({k: rows[rid][k] for k in COLUMNS})
    print(f"{len(picked)} of {len(rows)} records, seed {SEED} -> {out}")
    print("without abstract:", sum(not rows[r]["abstract"] for r in picked))


if __name__ == "__main__":
    main(sys.argv)
