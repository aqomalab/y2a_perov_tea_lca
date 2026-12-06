"""Put the records that passed title and abstract screening in a seeded random download order (CLAUDE.md 3.6).

Usage (from the repo folder):
    python3 -I pilot/tools/make_download_order.py
Reads pilot/screening/screening_v2.csv (the agent's decisions), pilot/eval/screening_final_seed20261202.csv
(the student's final decisions for the 50 checked records; they replace the agent's) and pilot/papers.csv.
Writes pilot/screening/download_order_seed<SEED>.csv. It never overwrites an existing order.
Commit the order file before downloading anything.

Method (stratified):
  1. Pool = every record whose final decision is include or unclear.
  2. Papers already used to write a prompt (role "development" in papers.csv, for example chang2017a) are left
     out: they are not a fair test.
  3. Stratum 1 = include, stratum 2 = unclear. Stratum 1 comes first because those papers are more likely to
     pass the full-text check, so fewer downloads are wasted.
  4. Inside each stratum: random.Random(SEED).shuffle on the record ids in sorted order (stratum 1 first, then
     stratum 2, with the same generator). Never change SEED after the order is committed.
The student downloads in this order, about 10 at a time. A paper that cannot be obtained is E6; the next one in the
order takes its place. Skipping a paper for any other reason is not allowed (it would make the set non-random).
"""
import csv
import random
import sys
from pathlib import Path

SEED = 20261206
PILOT = Path(__file__).resolve().parent.parent
SCREENING = PILOT / "screening" / "screening_v2.csv"
FINALS = PILOT / "eval" / "screening_final_seed20261202.csv"
PAPERS = PILOT / "papers.csv"
RECORDS = PILOT / "search" / "records_2026-12-01_2231_abstracts.csv"
STRATA = ["include", "unclear"]
COLUMNS = ["order", "stratum", "record_id", "decision_from", "known_as", "doi", "link", "is_oa", "oa_status",
           "year", "type", "title"]


def final_decisions(screening_rows, final_rows):
    """record_id -> (decision, where it came from). The student's final decision replaces the agent's."""
    out = {r["record_id"]: (r["decision"], "agent v2") for r in screening_rows}
    for r in final_rows:
        out[r["record_id"]] = (r["final_decision"], "student final")
    return out


def order(decisions, doi_of, development_dois, seed=SEED):
    """Return [(record_id, stratum)] in download order, and the record ids left out as development papers."""
    rng = random.Random(seed)
    left_out = sorted(rid for rid, (d, _) in decisions.items()
                      if d in STRATA and doi_of.get(rid, "").lower() in development_dois)
    result = []
    for stratum in STRATA:
        ids = sorted(rid for rid, (d, _) in decisions.items() if d == stratum and rid not in left_out)
        rng.shuffle(ids)
        result += [(rid, stratum) for rid in ids]
    return result, left_out


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    out = PILOT / "screening" / f"download_order_seed{SEED}.csv"
    if out.exists():
        sys.exit(f"{out} already exists; the order is made once and never redrawn")
    screening = list(csv.DictReader(open(SCREENING, encoding="utf-8")))
    finals = list(csv.DictReader(open(FINALS, encoding="utf-8")))
    papers = list(csv.DictReader(open(PAPERS, encoding="utf-8")))
    records = {r["record_id"]: r for r in csv.DictReader(open(RECORDS, encoding="utf-8"))}
    decisions = final_decisions(screening, finals)
    doi_of = {r["record_id"]: r["doi"] for r in screening}
    development = {p["doi"].lower() for p in papers if p["role"] == "development"}
    known = {p["doi"].lower(): p["study_id"] for p in papers}
    ranked, left_out = order(decisions, doi_of, development)
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for n, (rid, stratum) in enumerate(ranked, start=1):
            rec, doi = records[rid], doi_of[rid]
            writer.writerow({"order": n, "stratum": stratum, "record_id": rid, "decision_from": decisions[rid][1],
                             "known_as": known.get(doi.lower(), ""), "doi": doi,
                             "link": f"https://doi.org/{doi}" if doi else f"https://openalex.org/{rec['openalex_id']}",
                             "is_oa": rec["is_oa"], "oa_status": rec["oa_status"], "year": rec["year"],
                             "type": rec["type"], "title": rec["title"]})
    from collections import Counter
    print(f"seed {SEED}; per stratum: {dict(Counter(s for _, s in ranked))}; left out (development): {left_out}")
    print(f"{len(ranked)} records -> {out}")


if __name__ == "__main__":
    main(sys.argv)
