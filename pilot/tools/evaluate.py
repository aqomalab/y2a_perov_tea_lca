"""How accurate is the agent? Counts the student's verdicts in the check sheets.

Usage (from the repo folder):
    python3 -I pilot/tools/evaluate.py          every prompt version found in pilot/eval/
    python3 -I pilot/tools/evaluate.py v2       only the check sheets of prompt version v2
    python3 -I pilot/tools/evaluate.py v3_set3_all   a completed test set: its sample sheets plus its _rest sheets
                                                     (every extracted field checked, CLAUDE.md 1.8; added 2026-12-10)
For each version it prints a summary and writes pilot/eval/accuracy_<version>.csv
(one row per field, then one row per evidence type, then a TOTAL row).

Counting rules:
- A row is correct only if student_verdict is "correct". Every other verdict is an error.
- Items the agent missed (row_id "missed-1", ..., verdict "missed") are errors of their field, so
  accuracy = correct / (rows judged + rows missed).
- Rows with no verdict yet are not counted; they are listed, and the summary says the check is incomplete.
- "Rule gap:" (or "Rule gap：" with a Chinese colon) in student_note marks a gap in the rules (student's decision, 2026-11-30). The row keeps its
  verdict; rule gaps are counted on their own so the rules can be fixed.
- Versions are never mixed: v1 and v2 are judged by different rules.
- Gate check: of the agent's wrong rows, how many had check_status needs_human_check? This shows how
  many errors the gates sent to a human.
"""
import csv
import re
import sys
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
EVAL_DIR = PILOT / "eval"
SHEET_NAME = re.compile(r"^(?P<study>.+?)_(?P<version>(?:stack_)?v\d+(?:_set\d+(?:_rest)?)?)_check\.csv$")
VERDICTS = {"correct", "wrong_value", "wrong_unit", "wrong_case", "wrong_location", "not_supported",
            "should_be_not_reported", "should_be_reported", "missed"}
OUT_COLUMNS = ["version", "group", "name", "rows_judged", "rows_missed", "correct", "accuracy_pct",
               "rule_gaps"]


def load_sheets(eval_dir, version=None):
    """Return {version: [rows]} from every <study>_<version>_check.csv in eval_dir."""
    by_version = {}
    for path in sorted(Path(eval_dir).glob("*_check.csv")):
        m = SHEET_NAME.match(path.name)
        if not m or (version and m["version"] != version):
            continue
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                row["_sheet"] = path.name
                by_version.setdefault(m["version"], []).append(row)
    return by_version


def check_verdicts(rows):
    """Stop on a verdict that is not on the list: a typo must not be counted silently."""
    bad = [(r["_sheet"], r["row_id"], r["student_verdict"]) for r in rows
           if r["student_verdict"].strip() and r["student_verdict"].strip() not in VERDICTS]
    if bad:
        sys.exit(f"unknown verdicts (fix the sheet first): {bad}")


def is_rule_gap(note):
    return "Rule gap:" in note or "Rule gap\uff1a" in note


def count(rows):
    """Counts for one group of rows (judged rows only, missed rows included)."""
    missed = [r for r in rows if r["student_verdict"].strip() == "missed"]
    judged = [r for r in rows if r["student_verdict"].strip() and r not in missed]
    correct = sum(r["student_verdict"].strip() == "correct" for r in judged)
    total = len(judged) + len(missed)
    return {"rows_judged": len(judged), "rows_missed": len(missed), "correct": correct,
            "accuracy_pct": round(100 * correct / total, 1) if total else "",
            "rule_gaps": sum(is_rule_gap(r.get("student_note", "")) for r in rows)}


def summarise(rows):
    """Return (table rows, facts) for one prompt version."""
    table = []
    for group, key in [("field", "field"), ("evidence", "evidence")]:
        names = sorted({r[key] for r in rows if r["student_verdict"].strip() and r[key]})
        for name in names:
            table.append({"group": group, "name": name, **count([r for r in rows if r[key] == name])})
    table.append({"group": "total", "name": "TOTAL", **count(rows)})
    not_judged = [(r["_sheet"], r["row_id"]) for r in rows if not r["student_verdict"].strip()]
    wrong = [r for r in rows
             if r["student_verdict"].strip() not in ("", "correct", "missed")]
    flagged = sum(r.get("check_status", "") == "needs_human_check" for r in wrong)
    facts = {"studies": sorted({r["study_id"] for r in rows}), "not_judged": not_judged,
             "wrong": len(wrong), "wrong_flagged_by_gates": flagged}
    return table, facts


def main(argv):
    version = argv[1] if len(argv) > 1 else None
    if version and version.endswith("_all"):
        # A completed test set: its sample sheets and its _rest sheets together (every field checked, CLAUDE.md 1.8)
        base = version[: -len("_all")]
        sheets = load_sheets(EVAL_DIR)
        by_version = {version: sheets.get(base, []) + sheets.get(base + "_rest", [])}
        if not sheets.get(base + "_rest"):
            sys.exit(f"no {base}_rest check sheets yet")
    else:
        by_version = load_sheets(EVAL_DIR, version)
    if not by_version:
        sys.exit("no check sheets found" + (f" for {version}" if version else ""))
    for ver, rows in sorted(by_version.items()):
        check_verdicts(rows)
        table, facts = summarise(rows)
        out = EVAL_DIR / f"accuracy_{ver}.csv"
        with open(out, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=OUT_COLUMNS)
            writer.writeheader()
            writer.writerows({"version": ver, **t} for t in table)
        total = table[-1]
        print(f"\n== Prompt {ver}: studies {', '.join(facts['studies'])}")
        if facts["not_judged"]:
            print(f"   INCOMPLETE: {len(facts['not_judged'])} rows not judged yet: {facts['not_judged']}")
        print(f"   Overall: {total['correct']} correct of {total['rows_judged']} judged + "
              f"{total['rows_missed']} missed = {total['accuracy_pct']} %")
        print(f"   Rule gaps noted: {total['rule_gaps']}")
        print(f"   Wrong rows sent to a human by the gates: {facts['wrong_flagged_by_gates']} of {facts['wrong']}")
        for t in table[:-1]:
            print(f"   {t['group']:<8} {t['name']:<22} {t['correct']:>3} / {t['rows_judged'] + t['rows_missed']:<3}"
                  f" {t['accuracy_pct']:>6} %" + (f"   rule gaps: {t['rule_gaps']}" if t["rule_gaps"] else ""))
        print(f"   -> {out}")


if __name__ == "__main__":
    main(sys.argv)
