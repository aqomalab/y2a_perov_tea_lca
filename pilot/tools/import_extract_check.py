"""Turn the student's export from the extraction check page into the check sheets evaluate.py reads.

Usage (from the repo folder):
    python3 -I pilot/tools/import_extract_check.py pilot/out/extract_check_v2.csv
Writes pilot/eval/<study_id>_<version>_check.csv, one per paper, with the columns of make_check_sheet.py plus
checked_at. The export itself is kept unchanged. An existing sheet is never overwritten (checks are never lost).

Two extra steps (added 2026-12-08):
- Fixes. If pilot/eval/extract_check_<version>_fixes.csv exists, each of its rows changes one cell
  (study_id, row_id, column: old_value -> new_value), with the reason and the student's approval. The old value
  must match the export exactly, or the import stops: a fix is never applied to the wrong cell.
- Sample. If pilot/eval/extract_sample_<version>_seed*.csv exists, only the sampled rows (and rows the student
  added as missed) go into the check sheets, so the accuracy is computed on the seeded sample. Judged rows
  outside the sample are written to pilot/eval/extract_check_<version>_outside_sample.csv and not counted.
- Rest (added 2026-12-10). An export named extract_check_<label>_rest.csv holds the rows of a test set that are NOT
  in its sample (make_extract_check_page.py <label>_rest). Only those rows are kept; they go to
  pilot/eval/<study_id>_<label>_rest_check.csv, so the sample's own sheets are never touched.
Then run: python3 -I pilot/tools/evaluate.py v2   (or <label>_all for the sample and the rest together)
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


def apply_fixes(rows, fixes):
    """Change one cell per fix row; stop if the row is not found or the old value does not match."""
    index = {(r["study_id"], r["row_id"]): r for r in rows}
    for fx in fixes:
        key = (fx["study_id"], fx["row_id"])
        if key not in index:
            raise ValueError(f"fix for a row not in the export: {key}")
        if index[key][fx["column"]] != fx["old_value"]:
            raise ValueError(f"old value does not match for {key} {fx['column']}: "
                             f"{index[key][fx['column']]!r} != {fx['old_value']!r}")
        index[key][fx["column"]] = fx["new_value"]
    return rows


def in_sample(rows, sample_keys):
    """Return (rows to evaluate, judged rows outside the sample). Missed rows always count."""
    keep, outside = [], []
    for r in rows:
        if (r["study_id"], r["row_id"]) in sample_keys or r["row_id"].startswith("missed"):
            keep.append(r)
        elif r.get("student_verdict", "").strip():
            outside.append(r)
    return keep, outside


def rest_rows(rows, sample_keys):
    """Rows of a _rest export: everything not in the sample (missed rows always count)."""
    return [r for r in rows if r["row_id"].startswith("missed") or (r["study_id"], r["row_id"]) not in sample_keys]


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    export = Path(argv[1])
    version = re.search(r"_((?:stack_)?v\d+(?:_set\d+(?:_rest)?)?)", export.name).group(1)  # a later test set is labelled v2_set2
    rest = version.endswith("_rest")
    with open(export, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fixes_path = PILOT / "eval" / f"extract_check_{version}_fixes.csv"
    if fixes_path.exists():
        with open(fixes_path, newline="", encoding="utf-8") as f:
            fixes = list(csv.DictReader(f))
        rows = apply_fixes(rows, fixes)
        print(f"{len(fixes)} fixes applied from {fixes_path.relative_to(PILOT.parent)}")
    samples = sorted((PILOT / "eval").glob(f"extract_sample_{version.removesuffix('_rest')}_seed*.csv"))
    if rest:
        if not samples:
            sys.exit("a _rest export needs the committed sample of its test set")
        with open(samples[-1], newline="", encoding="utf-8") as f:
            sample_keys = {(r["study_id"], r["row_id"]) for r in csv.DictReader(f)}
        before = len(rows)
        rows = rest_rows(rows, sample_keys)
        print(f"rest of {samples[-1].name}: {len(rows)} rows kept, {before - len(rows)} sample rows left out "
              f"(they are counted in the sample's own sheets)")
    elif samples:
        with open(samples[-1], newline="", encoding="utf-8") as f:
            sample_keys = {(r["study_id"], r["row_id"]) for r in csv.DictReader(f)}
        rows, outside = in_sample(rows, sample_keys)
        missing = sample_keys - {(r["study_id"], r["row_id"]) for r in rows}
        print(f"sample {samples[-1].name}: {len(sample_keys)} rows, {len(missing)} missing from the export; "
              f"{len(outside)} judged rows outside the sample (not counted)")
        if outside:
            out = PILOT / "eval" / f"extract_check_{version}_outside_sample.csv"
            with open(out, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
                w.writeheader()
                w.writerows(outside)
            print(f"   -> {out.relative_to(PILOT.parent)}")
    for study, study_rows in sorted(split(rows).items()):
        out = PILOT / "eval" / f"{study}_{version}_check.csv"
        if out.exists():
            print(f"{out} already exists; not overwritten")
            continue
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            w.writeheader()
            w.writerows(study_rows)
        print(f"{len(study_rows)} rows -> {out.relative_to(PILOT.parent)}")


if __name__ == "__main__":
    main(sys.argv)
