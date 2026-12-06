"""Accuracy of the agent's screening against the student's final decisions on the check sample.

Usage (from the repo folder), after the student exported the disagreement page:
    python3 -I pilot/tools/screen_final.py pilot/screening/reconcile_seed20261202.csv
Final decision per sampled record: where agent and student agreed, that decision; where they disagreed, the
student's final decision from the disagreement page (CLAUDE.md 1.4.2: the student makes the final call).
Prints and writes pilot/eval/screening_final_seed<seed>.csv:
  - agent accuracy = share of sampled records where the agent's decision equals the final decision
    (3 classes, and 2 classes: goes on = include or unclear, dropped = exclude)
  - the student's blind accuracy, the same way (the student can be wrong too)
  - who was wrong in each disagreement, and how many had an unclear rule
"""
import csv
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from screen_agreement import CLASSES, NOT_BLIND, two_class  # noqa: E402

PILOT = TOOLS.parent


def finals(agreement_rows, reconcile):
    out = []
    for r in agreement_rows:
        a, s = r["agent_decision"], r["student_decision"]
        if a == s:
            final, rule = a, ""
        else:
            rec = reconcile.get(r["record_id"])
            if not rec or rec["final_decision"] not in CLASSES:
                sys.exit(f"{r['record_id']}: no final decision in the disagreement file")
            final, rule = rec["final_decision"], rec.get("rule_unclear", "")
        wrong = [w for w, d in (("agent", a), ("student", s)) if d != final]
        out.append({"record_id": r["record_id"], "agent_decision": a, "student_decision": s,
                    "final_decision": final, "agent_right": a == final, "student_right": s == final,
                    "agent_right_2_class": two_class(a) == two_class(final),
                    "who_was_wrong": " and ".join(wrong) or "nobody", "rule_unclear": rule,
                    "blind": r["record_id"] not in NOT_BLIND})
    return out


def pct(rows, key):
    return f"{sum(r[key] for r in rows)}/{len(rows)} = {100 * sum(r[key] for r in rows) / len(rows):.1f} %"


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    rec_file = Path(argv[1])
    seed = re.search(r"seed(\d+)", rec_file.name).group(1)
    agreement = list(csv.DictReader(open(PILOT / "eval" / f"screening_agreement_seed{seed}.csv", encoding="utf-8")))
    reconcile = {r["record_id"]: r for r in csv.DictReader(open(rec_file, encoding="utf-8"))}
    rows = finals(agreement, reconcile)
    out = PILOT / "eval" / f"screening_final_seed{seed}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for label, subset in [("all 50", rows), ("blind only", [r for r in rows if r["blind"]])]:
        print(f"== {label}")
        print(f"  agent right, 3 classes: {pct(subset, 'agent_right')}")
        print(f"  agent right, 2 classes (goes on / dropped): {pct(subset, 'agent_right_2_class')}")
        print(f"  student's blind answer right: {pct(subset, 'student_right')}")
    dis = [r for r in rows if r["agent_decision"] != r["student_decision"]]
    print(f"disagreements {len(dis)}: " + ", ".join(f"{r['record_id']} wrong: {r['who_was_wrong']}"
                                                + (" (rule unclear)" if r["rule_unclear"] else "") for r in dis))
    lost = [r for r in rows if r["agent_decision"] == "exclude" and r["final_decision"] != "exclude"]
    print(f"studies the agent wrongly dropped: {len(lost)} {[r['record_id'] for r in lost]}")
    print(f"-> {out}")


if __name__ == "__main__":
    main(sys.argv)
