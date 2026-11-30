"""Tests of pilot/tools/evaluate.py on a small made-up check sheet whose answers were counted by hand.

Hand count for SHEET below (study fake2026a, prompt v1):
  f1: row 1 correct, row 2 wrong_value           -> 1 correct of 2          = 50.0 %
  f2: row 3 correct (rule gap), row 4 wrong_unit,
      missed-1                                   -> 1 correct of 2 + 1 missed = 33.3 %, 1 rule gap
  f3: row 5 not judged yet                       -> not counted, listed as not judged
  TOTAL                                          -> 2 correct of 4 + 1 missed = 40.0 %
  wrong rows: 2 and 4; the gates sent row 2 to a human (needs_human_check), not row 4 -> 1 of 2
"""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import evaluate  # noqa: E402

COLUMNS = ["row_id", "study_id", "field", "evidence", "check_status", "student_verdict", "student_note"]
SHEET = [
    ["1", "fake2026a", "f1", "quoted", "agent_only", "correct", ""],
    ["2", "fake2026a", "f1", "quoted", "needs_human_check", "wrong_value", ""],
    ["3", "fake2026a", "f2", "inferred", "needs_human_check", "correct", "Rule gap: no option for X"],
    ["4", "fake2026a", "f2", "quoted", "agent_only", "wrong_unit", ""],
    ["missed-1", "fake2026a", "f2", "", "", "missed", ""],
    ["5", "fake2026a", "f3", "quoted", "agent_only", "", ""],
]


def write_sheet(folder, name, rows):
    with open(Path(folder) / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        writer.writerows(rows)


class TestEvaluate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        write_sheet(self.tmp.name, "fake2026a_v1_check.csv", SHEET)

    def tearDown(self):
        self.tmp.cleanup()

    def summary(self):
        rows = evaluate.load_sheets(self.tmp.name)["v1"]
        table, facts = evaluate.summarise(rows)
        return {(t["group"], t["name"]): t for t in table}, facts

    def test_field_counts_match_hand_count(self):
        table, _ = self.summary()
        self.assertEqual(table[("field", "f1")]["accuracy_pct"], 50.0)
        f2 = table[("field", "f2")]
        self.assertEqual((f2["correct"], f2["rows_judged"], f2["rows_missed"]), (1, 2, 1))
        self.assertEqual(f2["accuracy_pct"], 33.3)
        self.assertEqual(f2["rule_gaps"], 1)

    def test_total_counts_missed_as_errors(self):
        table, _ = self.summary()
        total = table[("total", "TOTAL")]
        self.assertEqual((total["correct"], total["rows_judged"], total["rows_missed"]), (2, 4, 1))
        self.assertEqual(total["accuracy_pct"], 40.0)

    def test_unjudged_rows_are_listed_not_counted(self):
        table, facts = self.summary()
        self.assertEqual(facts["not_judged"], [("fake2026a_v1_check.csv", "5")])
        self.assertNotIn(("field", "f3"), table)

    def test_gate_catch_count(self):
        _, facts = self.summary()
        self.assertEqual((facts["wrong_flagged_by_gates"], facts["wrong"]), (1, 2))

    def test_evidence_groups(self):
        table, _ = self.summary()
        self.assertEqual(table[("evidence", "quoted")]["accuracy_pct"], 33.3)   # rows 1, 2, 4
        self.assertEqual(table[("evidence", "inferred")]["accuracy_pct"], 100.0)

    def test_versions_are_kept_apart(self):
        write_sheet(self.tmp.name, "fake2026b_v2_check.csv",
                    [["1", "fake2026b", "f1", "quoted", "agent_only", "correct", ""]])
        by_version = evaluate.load_sheets(self.tmp.name)
        self.assertEqual(sorted(by_version), ["v1", "v2"])
        self.assertEqual(len(by_version["v2"]), 1)
        self.assertEqual(list(evaluate.load_sheets(self.tmp.name, "v2")), ["v2"])

    def test_unknown_verdict_stops(self):
        rows = evaluate.load_sheets(self.tmp.name)["v1"]
        rows[0]["student_verdict"] = "corect"
        with self.assertRaises(SystemExit):
            evaluate.check_verdicts(rows)


if __name__ == "__main__":
    unittest.main()
