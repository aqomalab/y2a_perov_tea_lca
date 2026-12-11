"""Score the student's check of the layer-swap agent: share of rows judged correct, per paper and in total.

Usage: python3 -I pilot/tools/score_swap_check.py swap_v2
Reads pilot/eval/swap_check_<version>.csv (exported from swap_check_page_<version>.html, or typed from the student's
verdicts) and writes pilot/eval/swap_check_<version>_score.csv. Agent code (Claude), 2026-12-11.
"unsure" rows are counted apart and left out of the accuracy (they wait for Havid); missed decisions are counted.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

EVAL = Path(__file__).resolve().parent.parent / "eval"


def main(version):
    rows = list(csv.DictReader(open(EVAL / f"swap_check_{version}.csv", newline="", encoding="utf-8")))
    out, total = [], Counter()
    for sid in dict.fromkeys(r["study_id"] for r in rows):
        c = Counter(r["verdict"] for r in rows if r["study_id"] == sid and r["row_no"] != "missed")
        # verdict "missed_fixed": a decision missed in the checked version and added later (not counted)
        missed = sum(1 for r in rows if r["study_id"] == sid and r["row_no"] == "missed" and r["verdict"] == "missed"
                     and r["note"].strip())
        judged = sum(c.values()) - c["unsure"]
        out.append({"study_id": sid, "rows": sum(c.values()), "correct": c["correct"], "unsure": c["unsure"],
                    "wrong_decision": c["wrong_decision"], "wrong_value": c["wrong_value"],
                    "wrong_source": c["wrong_source"], "wrong_unit": c["wrong_unit"], "missed": missed,
                    "accuracy_pct": round(100 * c["correct"] / judged, 1) if judged else ""})
        total.update(c)
        total["missed"] += missed
    judged = sum(v for k, v in total.items() if k not in ("unsure", "missed"))
    out.append({"study_id": "ALL", "rows": judged + total["unsure"], "correct": total["correct"],
                "unsure": total["unsure"], "wrong_decision": total["wrong_decision"],
                "wrong_value": total["wrong_value"], "wrong_source": total["wrong_source"],
                "wrong_unit": total["wrong_unit"], "missed": total["missed"],
                "accuracy_pct": round(100 * total["correct"] / judged, 1)})
    with open(EVAL / f"swap_check_{version}_score.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(r)


if __name__ == "__main__":
    main(sys.argv[1])
