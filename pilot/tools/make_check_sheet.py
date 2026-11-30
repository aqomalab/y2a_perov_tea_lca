"""Make the student's checking sheet from a gated agent output.

Usage (from the repo folder):
    python3 -I pilot/tools/make_check_sheet.py pilot/out/chang2017a_v1_gated.csv
writes pilot/eval/chang2017a_v1_check.csv. It never overwrites an existing sheet, so your
checks are never lost.

How to fill the sheet (with the PDF open; write your accuracy prediction first):
  student_verdict  one of:
      correct                 value, unit, case and page are all right
      wrong_value             the number or category is wrong
      wrong_unit              the unit is wrong
      wrong_case              the value belongs to another scenario or case
      wrong_location          the value is right, but the page or table is wrong
      not_supported           the quote does not support the value (for inferred rows: wrong inference)
      should_be_not_reported  the paper does not give this; the agent should have said not_reported
      should_be_reported      the agent said not_reported, but the paper gives it
  correct_value    only if the verdict is not "correct": what the paper really says (and where)
  student_note     anything you want to remember
Judge each row by the rules of the prompt version that made it (a v1 row by prompt v1, fields.csv and
units.csv as they were when v1 ran). If those rules had a gap and the agent's choice is a fair reading,
the row is not an agent error: give the verdict and write "Rule gap:" and the gap in student_note.
Breaking a rule that the prompt did state is still an error. (Student's decision, 2026-11-30.)
Then add one row at the bottom for each item the agent missed completely:
  row_id "missed-1", "missed-2", ...; fill field, case, correct_value; verdict "missed".
"""
import csv
import sys
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
SHOW = ["field", "case", "value", "value_low", "value_high", "unit", "pdf_page", "source_loc",
        "quote", "evidence", "check_status", "gate_notes"]
FILL = ["student_verdict", "correct_value", "student_note"]


def main(argv):
    if len(argv) != 2:
        sys.exit("usage: python3 -I pilot/tools/make_check_sheet.py pilot/out/<study_id>_v1_gated.csv")
    gated = Path(argv[1])
    name = gated.stem.replace("_gated", "") + "_check.csv"
    out = PILOT / "eval" / name
    if out.exists():
        sys.exit(f"{out} already exists; not overwritten (your checks are kept)")
    with open(gated, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["row_id", "study_id"] + SHOW + FILL)
        writer.writeheader()
        for i, r in enumerate(rows, start=1):
            writer.writerow({"row_id": i, "study_id": r["study_id"],
                             **{k: r.get(k, "") for k in SHOW}, **{k: "" for k in FILL}})
    print(f"{len(rows)} rows -> {out}")


if __name__ == "__main__":
    main(sys.argv)
