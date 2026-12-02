"""Compare the student's blind screening check with the agent's decisions: agreement and Cohen's kappa.

Usage (from the repo folder), after the student exported the check page:
    python3 -I pilot/tools/screen_agreement.py pilot/screening/screen_check_seed20261202.csv
Reads the student's file, pilot/screening/sample_seed<seed>.csv and pilot/screening/screening_v1.csv, and
writes pilot/eval/screening_agreement_seed<seed>.csv (one row per sampled record) and prints a summary.

Two comparisons:
  3 classes  include / unclear / exclude, as answered
  2 classes  "goes on" (include or unclear: it reaches the full-text check) versus "dropped" (exclude).
             This is the decision that matters: a wrong "dropped" loses a study for good.
Cohen's kappa: kappa = (p_o - p_e) / (1 - p_e), where p_o is the share of records where both agree and
p_e = sum over classes of (agent's share in that class) x (student's share in that class) (CLAUDE.md 3.9).
Records whose agent decision the student saw before the check are listed in NOT_BLIND; the summary is
given with and without them.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
CLASSES = ["include", "unclear", "exclude"]
# R0019 (Bhati 2025): its agent decision (include) was shown in chat on 2026-12-01, before the draw.
NOT_BLIND = {"R0019"}


def two_class(decision):
    return "dropped" if decision == "exclude" else "goes_on"


def kappa(pairs):
    """pairs: list of (agent, student). Returns (p_o, p_e, kappa); kappa is None when p_e is 1."""
    n = len(pairs)
    if n == 0:
        return None, None, None
    p_o = sum(a == s for a, s in pairs) / n
    agent, student = Counter(a for a, _ in pairs), Counter(s for _, s in pairs)
    p_e = sum(agent[c] * student[c] for c in set(agent) | set(student)) / (n * n)
    return p_o, p_e, (None if p_e == 1 else (p_o - p_e) / (1 - p_e))


def describe(label, pairs):
    p_o, p_e, k = kappa(pairs)
    if p_o is None:
        return f"{label}: no records"
    k_text = "not defined (everyone in one class)" if k is None else f"{k:.2f}"
    return f"{label}: n {len(pairs)}, agreement {100 * p_o:.1f} %, chance agreement {100 * p_e:.1f} %, kappa {k_text}"


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    student_file = Path(argv[1])
    m = re.search(r"seed(\d+)", student_file.name)
    if not m:
        sys.exit("the student's file name must contain seed<number>")
    seed = m.group(1)
    sample = [r["record_id"] for r in csv.DictReader(open(PILOT / "screening" / f"sample_seed{seed}.csv",
                                                           encoding="utf-8"))]
    student = {r["record_id"]: r for r in csv.DictReader(open(student_file, encoding="utf-8"))}
    agent = {r["record_id"]: r for r in csv.DictReader(open(PILOT / "screening" / "screening_v1.csv",
                                                            encoding="utf-8"))}
    bad = [rid for rid in sample if student.get(rid, {}).get("student_decision", "") not in CLASSES]
    if bad:
        sys.exit(f"these sampled records have no valid student decision (include, unclear, exclude): {bad}")
    if set(student) - set(sample):
        sys.exit(f"records not in the sample: {sorted(set(student) - set(sample))}")

    rows = []
    for rid in sample:
        a, s = agent[rid]["decision"], student[rid]["student_decision"]
        rows.append({"record_id": rid, "title": agent[rid]["title"], "agent_decision": a,
                     "agent_code": agent[rid]["reason_code"], "student_decision": s,
                     "same_3_class": a == s, "same_2_class": two_class(a) == two_class(s),
                     "blind": rid not in NOT_BLIND, "student_note": student[rid].get("student_note", "")})
    out = PILOT / "eval" / f"screening_agreement_seed{seed}.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    for label, subset in [("all sampled records", rows), ("blind records only", [r for r in rows if r["blind"]])]:
        print(f"== {label}")
        print("  " + describe("3 classes", [(r["agent_decision"], r["student_decision"]) for r in subset]))
        print("  " + describe("2 classes", [(two_class(r["agent_decision"]), two_class(r["student_decision"]))
                                            for r in subset]))
    print("table (rows: agent, columns: student):")
    print("            " + "".join(f"{c:>10}" for c in CLASSES))
    for a in CLASSES:
        print(f"  {a:<10}" + "".join(f"{sum(r['agent_decision'] == a and r['student_decision'] == s for r in rows):>10}"
                                     for s in CLASSES))
    lost = [r for r in rows if r["agent_decision"] == "exclude" and r["student_decision"] != "exclude"]
    print(f"agent dropped but the student would keep (the costly error): {len(lost)}")
    for r in rows:
        if not r["same_3_class"]:
            print(f"  {r['record_id']}: agent {r['agent_decision']} ({r['agent_code']}), student "
                  f"{r['student_decision']}  | {r['title'][:70]}")
    print(f"-> {out}")


if __name__ == "__main__":
    main(sys.argv)
