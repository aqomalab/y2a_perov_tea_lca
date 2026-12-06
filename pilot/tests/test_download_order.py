"""Tests of the download order, on made-up records."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from make_download_order import final_decisions, order  # noqa: E402

SCREENING = [{"record_id": f"R{i:04d}", "decision": d} for i, d in
             enumerate(["include", "include", "include", "unclear", "unclear", "exclude", "exclude"], start=1)]
DOI = {r["record_id"]: f"10.1/x{r['record_id']}" for r in SCREENING}


class TestDownloadOrder(unittest.TestCase):
    def test_student_final_replaces_agent(self):
        d = final_decisions(SCREENING, [{"record_id": "R0006", "final_decision": "unclear"},
                                        {"record_id": "R0001", "final_decision": "exclude"}])
        self.assertEqual(d["R0006"], ("unclear", "student final"))
        self.assertEqual(d["R0001"], ("exclude", "student final"))
        self.assertEqual(d["R0002"], ("include", "agent v2"))

    def test_includes_come_before_unclears_and_excludes_are_out(self):
        ranked, _ = order(final_decisions(SCREENING, []), DOI, set())
        self.assertEqual([s for _, s in ranked], ["include"] * 3 + ["unclear"] * 2)
        self.assertEqual({r for r, _ in ranked}, {"R0001", "R0002", "R0003", "R0004", "R0005"})

    def test_development_paper_left_out(self):
        ranked, left_out = order(final_decisions(SCREENING, []), DOI, {"10.1/xr0002"})
        self.assertEqual(left_out, ["R0002"])
        self.assertNotIn("R0002", [r for r, _ in ranked])

    def test_same_seed_same_order_and_input_order_does_not_matter(self):
        d = final_decisions(SCREENING, [])
        a, _ = order(d, DOI, set(), seed=7)
        b, _ = order(dict(reversed(list(d.items()))), DOI, set(), seed=7)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
