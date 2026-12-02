"""Tests of Cohen's kappa in pilot/tools/screen_agreement.py, on examples counted by hand.

Example A (10 records, 3 classes):
  agent   : I I E E E E E E U E
  student : I E E E E E E E U U
  agree on records 1, 3-8, 9 -> 8 of 10, p_o = 0.80
  agent shares   I 2/10, U 1/10, E 7/10;  student shares I 1/10, U 2/10, E 7/10
  p_e = 0.2*0.1 + 0.1*0.2 + 0.7*0.7 = 0.02 + 0.02 + 0.49 = 0.53
  kappa = (0.80 - 0.53) / (1 - 0.53) = 0.27 / 0.47 = 0.5745 (to 4 places)
Example B: perfect agreement with two classes used -> kappa 1.
Example C: both raters put everything in one class -> p_e = 1, kappa not defined (None).
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import screen_agreement as sa  # noqa: E402

A_AGENT = ["include", "include", "exclude", "exclude", "exclude", "exclude", "exclude", "exclude", "unclear",
           "exclude"]
A_STUDENT = ["include", "exclude", "exclude", "exclude", "exclude", "exclude", "exclude", "exclude", "unclear",
             "unclear"]


class TestKappa(unittest.TestCase):
    def test_hand_example(self):
        p_o, p_e, k = sa.kappa(list(zip(A_AGENT, A_STUDENT)))
        self.assertAlmostEqual(p_o, 0.80)
        self.assertAlmostEqual(p_e, 0.53)
        self.assertAlmostEqual(k, 0.27 / 0.47)

    def test_perfect_agreement(self):
        pairs = [("include", "include"), ("exclude", "exclude"), ("exclude", "exclude")]
        self.assertAlmostEqual(sa.kappa(pairs)[2], 1.0)

    def test_one_class_only(self):
        self.assertIsNone(sa.kappa([("exclude", "exclude")] * 5)[2])

    def test_two_class_merges_include_and_unclear(self):
        self.assertEqual(sa.two_class("unclear"), sa.two_class("include"))
        self.assertNotEqual(sa.two_class("exclude"), sa.two_class("include"))

    def test_hand_example_two_classes(self):
        # 2 classes: agent G G D D D D D D G D, student G D D D D D D D G G -> agree 8 of 10;
        # agent G 3/10, D 7/10; student G 3/10, D 7/10; p_e = 0.09 + 0.49 = 0.58; kappa = 0.22 / 0.42
        pairs = [(sa.two_class(a), sa.two_class(s)) for a, s in zip(A_AGENT, A_STUDENT)]
        p_o, p_e, k = sa.kappa(pairs)
        self.assertAlmostEqual(p_o, 0.80)
        self.assertAlmostEqual(p_e, 0.58)
        self.assertAlmostEqual(k, 0.22 / 0.42)


if __name__ == "__main__":
    unittest.main()
