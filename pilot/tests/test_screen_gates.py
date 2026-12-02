"""Tests of the screening quote gate (pilot/tools/screen_gates.py) with made-up records."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import screen_gates  # noqa: E402

TITLE = "A techno-economic analysis of perovskite solar module manufacturing"
ABSTRACT = "We estimate the manufacturing cost of a perovskite module at US$31.7/m² in a 1 GW factory."


class TestQuoteGate(unittest.TestCase):
    def test_quote_from_abstract_passes(self):
        self.assertTrue(screen_gates.quote_ok("estimate the manufacturing cost of a perovskite module",
                                              TITLE, ABSTRACT)[0])

    def test_quote_from_title_passes(self):
        self.assertTrue(screen_gates.quote_ok("techno-economic analysis of perovskite", TITLE, ABSTRACT)[0])

    def test_extra_spaces_and_case_still_pass(self):
        self.assertTrue(screen_gates.quote_ok("We  estimate the MANUFACTURING cost", TITLE, ABSTRACT)[0])

    def test_paraphrase_fails(self):
        ok, why = screen_gates.quote_ok("we calculate the production cost of the module", TITLE, ABSTRACT)
        self.assertFalse(ok)
        self.assertIn("not found", why)

    def test_ellipsis_and_short_quotes_fail(self):
        self.assertFalse(screen_gates.quote_ok("We estimate ... 1 GW factory", TITLE, ABSTRACT)[0])
        self.assertFalse(screen_gates.quote_ok("cost", TITLE, ABSTRACT)[0])

    def test_codes_fit_decisions(self):
        self.assertIn("E4", screen_gates.CODES["exclude"])
        self.assertNotIn("INC", screen_gates.CODES["exclude"])


if __name__ == "__main__":
    unittest.main()
