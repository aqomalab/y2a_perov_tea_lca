"""Evaluate the agent's full-text eligibility decisions against the student's check.

Usage (from the repo folder):
    python3 -I pilot/tools/fulltext_eval.py
Reads
  pilot/fulltext_screening/fulltext_v1.csv              agent decisions and fields (after the gates)
  pilot/fulltext_screening/fulltext_check_v1.csv        the student's export from the check page, unchanged
  pilot/fulltext_screening/fulltext_check_v1_fixes.csv  what the student settled after the export, with source:
      item = decision      student_value is the final code (overrides the export)
      item = a field name  status wrong (student_value is the right value) or open (not decided yet)
and writes pilot/eval/fulltext_eval_v1.csv (one row per paper) and prints a summary.

Rules:
  decision correct  agent code == student's final code (UNC counts as wrong when the student decided)
  fields            judged only for papers the student finally included; a field with no fix row is counted
                    as accepted (the student was told to write every field error in the note); open fields are
                    left out of the field accuracy and listed.
The check was not blind: the student saw the agent's decision while checking.
"""
import csv
import sys
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
FIELDS = ["cost_basis", "scale", "device"]


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def evaluate(agent_rows, check_rows, fix_rows):
    agent = {r["study_id"]: r for r in agent_rows}
    final = {}
    for r in check_rows:
        final[r["study_id"]] = r["agent_code"] if r["verdict"] == "correct" else r["final_code"]
    fields = {}
    for f in fix_rows:
        if f["item"] == "decision":
            final[f["study_id"]] = f["student_value"]
        else:
            fields[(f["study_id"], f["item"])] = (f["status"], f["student_value"])
    missing = sorted(set(agent) - set(final))
    blank = sorted(s for s, c in final.items() if not c)
    if missing or blank:
        raise ValueError(f"no final code for: {missing + blank}")
    rows = []
    for sid in sorted(agent):
        a = agent[sid]
        row = {"study_id": sid, "record_id": a["record_id"], "agent_code": a["reason_code"],
               "final_code": final[sid], "decision_correct": a["reason_code"] == final[sid]}
        for fld in FIELDS:
            if final[sid] != "INC":
                row[fld] = "not judged"
                continue
            status, value = fields.get((sid, fld), ("accepted", a[fld]))
            row[fld] = "accepted" if status == "accepted" else f"{status}: agent {a[fld]!r}, student {value!r}"
        rows.append(row)
    return rows


def summary(rows):
    n = len(rows)
    ok = sum(r["decision_correct"] for r in rows)
    agent_inc = [r for r in rows if r["agent_code"] == "INC"]
    out = {"papers": n, "decision_correct": ok,
           "agent_INC_confirmed": f"{sum(r['final_code'] == 'INC' for r in agent_inc)} of {len(agent_inc)}"}
    for fld in FIELDS:
        judged = [r[fld] for r in rows if r[fld] != "not judged"]
        decided = [v for v in judged if not v.startswith("open")]
        out[fld] = f"{sum(v == 'accepted' for v in decided)} of {len(decided)} (open {len(judged) - len(decided)})"
    return out


def main(argv):
    """Optional argument: the batch tag, "v1" (default) or "v1_batch2"."""
    tag = argv[1] if len(argv) > 1 else "v1"
    base = PILOT / "fulltext_screening"
    rows = evaluate(read(base / f"fulltext_{tag}.csv"), read(base / f"fulltext_check_{tag}.csv"),
                    read(base / f"fulltext_check_{tag}_fixes.csv"))
    out = PILOT / "eval" / f"fulltext_eval_{tag}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for k, v in summary(rows).items():
        print(f"{k}: {v}")
    for r in rows:
        if not r["decision_correct"] or any(r[f] not in ("accepted", "not judged") for f in FIELDS):
            print(" ", r["study_id"], r["agent_code"], "->", r["final_code"],
                  *[f"{f}={r[f]}" for f in FIELDS if r[f] not in ("accepted", "not judged")])
    print("wrote", out.relative_to(PILOT.parent))


if __name__ == "__main__":
    main(sys.argv)
