"""Demo step 5 (cost agent) and the one-command report read the frozen agent's outputs. Agent code (Claude), 2026-12-13."""
import contextlib
import io
import sys
import unittest
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PILOT))
sys.path.insert(0, str(PILOT / "tea"))
sys.path.insert(0, str(PILOT / "tools"))


class DemoCostStep(unittest.TestCase):
    def test_report_uses_frozen_version(self):
        import run_paper_tea
        import run_swap_agent
        self.assertEqual(run_paper_tea.VERSION, run_swap_agent.VERSION)

    def test_step5_prints_final_test_score(self):
        if not (PILOT / "out" / "cao2022a_swap_v4.csv").exists():
            self.skipTest("cao2022a swap table not on this computer")
        import run_demo
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            run_demo.step5_cost_agent()
        out = buf.getvalue()
        self.assertIn("97 of 99 judged rows correct (98.0 %)", out)
        self.assertIn("Swap table proposed by the agent: 35 rows", out)
        self.assertIn("LOWER BOUND", out)


if __name__ == "__main__":
    unittest.main()
