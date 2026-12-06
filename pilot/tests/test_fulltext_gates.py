"""Tests of the full-text gates, on made-up page texts."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from fulltext_gates import check, check_quote  # noqa: E402

PAGES = ["Title page. A techno-economic analysis of perovskite modules.",
         "Table 3. Total module cost 31.7 $/m2 for the base case.\nThe LCOE uses the module cost of ref. 12.",
         "We did not estimate the manufacturing cost ourselves in this work."]
GOOD = {"decision": "include", "reason_code": "INC", "quote": "A techno-economic analysis of perovskite modules",
        "page": 1, "cost_evidence": [{"quote": "Total module cost 31.7 $/m2", "page": 2, "what": "module cost"}],
        "cost_basis": "per m2", "scale": "factory", "device": "single junction"}


class TestFulltextGates(unittest.TestCase):
    def test_good_include_passes(self):
        gates, problems = check(GOOD, PAGES)
        self.assertEqual(problems, [])
        self.assertEqual(set(gates.values()), {"pass"})

    def test_quote_on_wrong_page_fails_and_says_where(self):
        self.assertEqual(check_quote("Total module cost 31.7 $/m2", 3, PAGES), "not on page 3 (found on page 2)")

    def test_line_break_and_hyphen_do_not_matter(self):
        self.assertEqual(check_quote("cost 31.7 $/m2 for the base case. The LCOE uses", 2, PAGES), "")

    def test_evidence_needs_a_number(self):
        d = dict(GOOD, cost_evidence=[{"quote": "for the base case. The LCOE uses the", "page": 2, "what": "x"}])
        gates, problems = check(d, PAGES)
        self.assertEqual(gates["gate_evidence"], "fail")
        self.assertIn("no number", problems[0])

    def test_include_without_evidence_and_exclude_with_evidence_fail(self):
        self.assertEqual(check(dict(GOOD, cost_evidence=[]), PAGES)[0]["gate_evidence"], "fail")
        ex = dict(GOOD, decision="exclude", reason_code="E4", quote="The LCOE uses the module cost of ref. 12", page=2)
        self.assertEqual(check(ex, PAGES)[0]["gate_evidence"], "fail")

    def test_code_must_fit_decision_and_fields_must_be_allowed(self):
        gates, _ = check(dict(GOOD, reason_code="E2", device="tandem"), PAGES)
        self.assertEqual((gates["gate_code"], gates["gate_fields"]), ("fail", "fail"))


if __name__ == "__main__":
    unittest.main()
