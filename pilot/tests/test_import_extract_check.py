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
