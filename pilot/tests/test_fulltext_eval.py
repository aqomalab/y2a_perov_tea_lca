import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import fulltext_eval as fe  # noqa: E402


def agent(sid, code, basis="per m2", scale="factory", device="single junction"):
    return {"study_id": sid, "record_id": "R" + sid, "reason_code": code,
            "cost_basis": basis, "scale": scale, "device": device}


def check(sid, code, verdict, final=""):
    return {"study_id": sid, "agent_code": code, "verdict": verdict, "final_code": final}


class FulltextEvalTest(unittest.TestCase):
    def test_toy_example(self):
        agents = [agent("a", "INC"), agent("b", "INC"), agent("c", "UNC"), agent("d", "INC")]
        checks = [check("a", "INC", "correct"), check("b", "INC", "wrong"),
                  check("c", "UNC", "wrong"), check("d", "INC", "wrong", "E4")]
        fixes = [{"study_id": "b", "item": "decision", "student_value": "INC", "status": "confirmed_in_chat"},
                 {"study_id": "c", "item": "decision", "student_value": "E2", "status": "confirmed_in_chat"},
                 {"study_id": "b", "item": "scale", "student_value": "pilot", "status": "wrong"},
                 {"study_id": "a", "item": "cost_basis", "student_value": "", "status": "open"}]
        rows = fe.evaluate(agents, checks, fixes)
        s = fe.summary(rows)
        self.assertEqual(s["decision_correct"], 2)          # a and b right; c (UNC->E2) and d (INC->E4) wrong
        self.assertEqual(s["agent_INC_confirmed"], "2 of 3")
        self.assertEqual(s["scale"], "1 of 2 (open 0)")     # judged on a and b only (final INC)
        self.assertEqual(s["cost_basis"], "1 of 1 (open 1)")
        self.assertEqual(s["device"], "2 of 2 (open 0)")

    def test_missing_final_code_is_an_error(self):
        with self.assertRaises(ValueError):
            fe.evaluate([agent("a", "INC")], [check("a", "INC", "wrong")], [])


if __name__ == "__main__":
    unittest.main()
