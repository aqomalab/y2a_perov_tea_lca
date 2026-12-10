"""Compare the code gates before and after Gate 4 (added 2026-12-10) on the rows the student has checked.

Usage (from the repo folder):
    python3 -I pilot/tools/gate_compare.py
Reads every pilot/eval/<study_id>_<label>_check.csv of the extraction test sets (labels v2 and v2_set2): these hold
the rows the student judged, with the gate notes the student saw. For each judged row it asks two questions:

  code_old  Did the old code rules (gates 1 to 3, inferred or figure values) send the row to a person?
            Read from gate_notes, leaving out the note "the agent flagged this row itself".
  code_new  Would the code send it now, with Gate 4 (gates.meaning_problems) added?

The agent's own flag is left out on purpose: the question is how many errors the code catches by itself.
Writes pilot/eval/gate_compare.csv (one row per judged row) and prints the counts.

Caution: Gate 4 was written after looking at these errors, so on these rows the new numbers are a development
result, not a test result. A fair test needs papers the gates have not seen.
"""
import csv
import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import gates  # noqa: E402
from evaluate import SHEET_NAME  # noqa: E402

PILOT = TOOLS.parent
LABELS = ("v2", "v2_set2")
SELF_FLAG = "the agent flagged this row itself (see note)"


def code_flag_old(row):
    notes = [n.strip() for n in row.get("gate_notes", "").split(";") if n.strip()]
    return any(n != SELF_FLAG for n in notes)


def load_pages():
    """{study_id: page texts} from pilot/papers.csv and the saved pages.json files."""
    pages = {}
    for p in csv.DictReader(open(PILOT / "papers.csv", encoding="utf-8")):
        path = PILOT / p["fulltext_file"].replace(".pdf", ".pages.json")
        if path.exists():
            pages[p["study_id"]] = json.load(open(path, encoding="utf-8"))["pages"]
    return pages


def compare(rows, pages=None):
    """rows: judged check-sheet rows; pages: {study_id: page texts}. Returns one result dict per row."""
    pages = pages or {}
    out = []
    for r in rows:
        meaning = gates.meaning_problems(r, pages.get(r["study_id"])) or []
        old = code_flag_old(r)
        out.append({"label": r["label"], "study_id": r["study_id"], "row_id": r["row_id"], "field": r["field"],
                    "student_verdict": r["student_verdict"], "wrong": r["student_verdict"] != "correct",
                    "agent_flag": SELF_FLAG in r.get("gate_notes", ""), "code_old": old,
                    "code_new": old or bool(meaning), "gate4_notes": "; ".join(meaning)})
    return out


def counts(results):
    wrong = [x for x in results if x["wrong"]]
    right = [x for x in results if not x["wrong"]]
    return {
        "rows": len(results), "wrong": len(wrong),
        "wrong_caught_code_old": sum(x["code_old"] for x in wrong),
        "wrong_caught_code_new": sum(x["code_new"] for x in wrong),
        "wrong_caught_agent_or_code_old": sum(x["code_old"] or x["agent_flag"] for x in wrong),
        "wrong_caught_agent_or_code_new": sum(x["code_new"] or x["agent_flag"] for x in wrong),
        "right_flagged_code_old": sum(x["code_old"] for x in right),
        "right_flagged_code_new": sum(x["code_new"] for x in right),
        "flagged_agent_or_code_old": sum(x["code_old"] or x["agent_flag"] for x in results),
        "flagged_agent_or_code_new": sum(x["code_new"] or x["agent_flag"] for x in results),
    }


def main():
    rows = []
    for path in sorted((PILOT / "eval").glob("*_check.csv")):
        m = SHEET_NAME.match(path.name)
        if not m or m["version"] not in LABELS:
            continue
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if r.get("student_verdict") and r["student_verdict"] != "missed":
                rows.append({**r, "label": m["version"]})
    results = compare(rows, load_pages())
    out = PILOT / "eval" / "gate_compare.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]))
        w.writeheader()
        w.writerows(results)
    for label in LABELS + ("both",):
        part = results if label == "both" else [x for x in results if x["label"] == label]
        print(label, counts(part))
    for x in results:
        if x["wrong"]:
            print(f"  {x['label']:8s} {x['study_id']:16s} {x['field']:14s} agent={x['agent_flag']!s:5s} "
                  f"code_old={x['code_old']!s:5s} code_new={x['code_new']!s:5s} {x['gate4_notes'][:70]}")
    print("wrote", out.relative_to(PILOT.parent))


if __name__ == "__main__":
    main()
