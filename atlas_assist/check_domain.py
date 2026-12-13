import unittest
from domain import EXAMPLE, analyse


class TrafficTests(unittest.TestCase):
    def test_strict_reversal(self):
        result = analyse(EXAMPLE)
        self.assertTrue(result["strict_reversal"])
        self.assertAlmostEqual(result["before_ctr_percent"], 9.2)
        self.assertAlmostEqual(result["after_ctr_percent"], 3.8)
        self.assertAlmostEqual(result["change_pp"], -5.4)
        self.assertAlmostEqual(result["within_pp"], 1)
        self.assertAlmostEqual(result["mix_pp"], -6.4)

    def test_single_segment(self):
        report = analyse({"segments": EXAMPLE["segments"][:1]})
        self.assertEqual(report["mix_pp"], 0)
        self.assertEqual(report["within_pp"], 1)
        self.assertFalse(report["strict_reversal"])

    def test_mix_only(self):
        rows = [dict(r, after_ctr_percent=r["before_ctr_percent"]) for r in EXAMPLE["segments"]]
        report = analyse({"segments": rows})
        self.assertEqual(report["within_pp"], 0)
        self.assertEqual(report["change_pp"], report["mix_pp"])
        self.assertFalse(report["strict_reversal"])

    def test_sum_and_direction(self):
        rows = [dict(r, after_ctr_percent=3.14) for r in EXAMPLE["segments"]]
        report = analyse({"segments": rows})
        self.assertFalse(report["strict_reversal"])
        self.assertAlmostEqual(report["within_pp"] + report["mix_pp"], report["change_pp"])
