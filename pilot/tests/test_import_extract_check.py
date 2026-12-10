import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import import_extract_check as imp  # noqa: E402
import make_extract_check_page as page  # noqa: E402
import evaluate  # noqa: E402


class ImportExtractCheckTest(unittest.TestCase):
    def test_split_keeps_columns_and_missed_rows(self):
        rows = [{"row_id": "1", "study_id": "a", "field": "module_cost", "student_verdict": "correct", "extra": "x"},
                {"row_id": "1", "study_id": "b", "field": "device", "student_verdict": "wrong_value"},
                {"row_id": "missed-1", "study_id": "a", "field": "module_cost", "student_verdict": "missed"}]
        out = imp.split(rows)
        self.assertEqual(sorted(out), ["a", "b"])
        self.assertEqual([r["row_id"] for r in out["a"]], ["1", "missed-1"])
        self.assertEqual(list(out["a"][0]), imp.COLUMNS)

    def test_fixes_need_matching_old_value(self):
        rows = [{"study_id": "a", "row_id": "1", "student_verdict": "wrong_location"}]
        fx = {"study_id": "a", "row_id": "1", "column": "student_verdict", "old_value": "wrong_location",
              "new_value": "wrong_case"}
        self.assertEqual(imp.apply_fixes(rows, [fx])[0]["student_verdict"], "wrong_case")
        with self.assertRaises(ValueError):   # old value no longer matches: never fix the wrong cell
            imp.apply_fixes(rows, [fx])

    def test_only_sample_rows_are_counted(self):
        rows = [{"study_id": "a", "row_id": "1", "student_verdict": "correct"},
                {"study_id": "a", "row_id": "2", "student_verdict": "correct"},
                {"study_id": "a", "row_id": "3", "student_verdict": ""},
                {"study_id": "a", "row_id": "missed-1", "student_verdict": "missed"}]
        keep, outside = imp.in_sample(rows, {("a", "1")})
        self.assertEqual([r["row_id"] for r in keep], ["1", "missed-1"])
        self.assertEqual([r["row_id"] for r in outside], ["2"])

    def test_page_verdicts_match_evaluate(self):
        page_verdicts = {v for v, _, _ in page.VERDICTS} | {"missed"}
        self.assertEqual(page_verdicts, evaluate.VERDICTS)


if __name__ == "__main__":
    unittest.main()


class DrawExtractSampleTest(unittest.TestCase):
    def test_all_cost_rows_and_seeded_others(self):
        import draw_extract_sample as d
        rows = [{"study_id": "a", "row_id": n, "field": "module_cost" if n % 5 == 0 else "device", "case": ""}
                for n in range(1, 51)]
        s1, n_others = d.draw(rows, seed=1, n=10)
        s2, _ = d.draw(list(reversed(rows)), seed=1, n=10)
        self.assertEqual(n_others, 40)
        self.assertEqual(sum(r["field"] == "module_cost" for r in s1), 10)
        self.assertEqual(len(s1), 20)
        self.assertEqual(s1, s2)   # same seed, same sample, whatever the input order


class RuleGapTest(unittest.TestCase):
    def test_both_colons(self):
        self.assertTrue(evaluate.is_rule_gap("Rule gap: x"))
        self.assertTrue(evaluate.is_rule_gap("Rule gap：x"))
        self.assertFalse(evaluate.is_rule_gap("no gap"))


class TestSetLabelTest(unittest.TestCase):
    """A later test set is labelled v2_set2 and is never mixed with the first test set."""

    def test_sheet_name_with_set(self):
        import evaluate
        m = evaluate.SHEET_NAME.match("rolston2021a_v2_set2_check.csv")
        self.assertEqual((m["study"], m["version"]), ("rolston2021a", "v2_set2"))
        m = evaluate.SHEET_NAME.match("rolston2021a_v2_check.csv")
        self.assertEqual((m["study"], m["version"]), ("rolston2021a", "v2"))

    def test_population_only_listed_studies(self):
        import draw_extract_sample as d
        everyone = d.population("v2")
        some = d.population("v2", {"song2018a"})
        self.assertTrue(some and {r["study_id"] for r in some} == {"song2018a"})
        self.assertGreater(len(everyone), len(some))


class RestOfTestSetTest(unittest.TestCase):
    """The _rest page completes a test set: every row not in the sample, and only those (added 2026-12-10)."""

    def test_sheet_name_with_rest(self):
        m = evaluate.SHEET_NAME.match("wang2025a_v3_set3_rest_check.csv")
        self.assertEqual((m["study"], m["version"]), ("wang2025a", "v3_set3_rest"))

    def test_rest_rows_leave_out_the_sample(self):
        rows = [{"study_id": "a", "row_id": "1"}, {"study_id": "a", "row_id": "2"},
                {"study_id": "b", "row_id": "1"}, {"study_id": "a", "row_id": "missed-1"}]
        kept = imp.rest_rows(rows, {("a", "1")})
        self.assertEqual([(r["study_id"], r["row_id"]) for r in kept], [("a", "2"), ("b", "1"), ("a", "missed-1")])

    def test_sample_and_rest_pages_split_every_row_once(self):
        sample = page.build_rows("v3_set3")
        rest = page.build_rows("v3_set3_rest")
        key = lambda r: (r["study_id"], r["row_id"])  # noqa: E731
        self.assertEqual([key(r) for r in sample], [key(r) for r in rest])   # same rows, same order
        in_s = {key(r) for r in sample if r["in_sample"]}
        in_r = {key(r) for r in rest if r["in_sample"]}
        self.assertFalse(in_s & in_r)                                        # no row checked twice
        self.assertEqual(in_s | in_r, {key(r) for r in sample})             # every row checked once
