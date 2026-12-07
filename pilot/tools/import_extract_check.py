"""Turn the student's export from the extraction check page into the check sheets evaluate.py reads.

Usage (from the repo folder):
    python3 -I pilot/tools/import_extract_check.py pilot/out/extract_check_v2.csv
Writes pilot/eval/<study_id>_<version>_check.csv, one per paper, with the columns of make_check_sheet.py plus
checked_at. The export itself is kept unchanged. An existing sheet is never overwritten (checks are never lost).
Then run: python3 -I pilot/tools/evaluate.py v2
"""
import csv
import re
import sys
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
COLUMNS = ["row_id", "study_id", "field", "case", "value", "value_low", "value_high", "unit", "pdf_page",
           "source_loc", "quote", "evidence", "check_status", "gate_notes", "student_verdict", "correct_value",
           "student_note", "checked_at"]


def split(rows):
    by_study = {}
    for r in rows:
        by_study.setdefault(r["study_id"], []).append({c: r.get(c, "") for c in COLUMNS})
    return by_study


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    export = Path(argv[1])
    version = re.search(r"_(v\d+)", export.name).group(1)
    with open(export, newline="", encoding="utf-8") as f:
        by_study = split(list(csv.DictReader(f)))
    for study, rows in sorted(by_study.items()):
        out = PILOT / "eval" / f"{study}_{version}_check.csv"
        if out.exists():
            print(f"{out} already exists; not overwritten")
            continue
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            w.writeheader()
            w.writerows(rows)
        print(f"{len(rows)} rows -> {out.relative_to(PILOT.parent)}")


if __name__ == "__main__":
    main(sys.argv)
