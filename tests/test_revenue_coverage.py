"""Revenue coverage across imports, analysis and all four local outputs."""
import csv
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

from channel_income_os.analysis import analyze
from channel_income_os.ingest import load_summary, load_videos
from channel_income_os.reporting import write_outputs


class RevenueCoverageTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def run_case(self, amounts, supplied=None, column="Estimated revenue (USD)"):
        path = self.root / "videos.csv"
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["Video ID", "Views", column])
            for n, value in enumerate(amounts):
                writer.writerow([f"video{n}", 100, value])
        videos = load_videos(path)
        summary_file = None
        if supplied is not None:
            summary_file = self.root / "summary.csv"
            summary_file.write_text(supplied, encoding="utf-8")
        summary, warnings = load_summary(summary_file, videos, "USD")
        return analyze(videos, summary, 350), warnings

    def test_blank_and_readable_zero_are_distinct(self):
        unknown, warnings = self.run_case(["", "N/A"])
        self.assertIsNone(unknown["summary"]["estimated_revenue"])
        self.assertIsNone(unknown["effective_rpm"])
        self.assertIsNone(unknown["video_revenue_coverage"]["observed_subtotal"])
        self.assertTrue(any("2 of 2" in message for message in warnings))
        result, _ = self.run_case(["0", "0.00"])
        self.assertEqual(result["summary"]["estimated_revenue"], 0.0)
        self.assertEqual(result["effective_rpm"], 0.0)
        self.assertIsNone(result["views_required_at_current_rpm"])
        self.assertIsNone(result["target_multiple"])

    def test_rate_or_other_column_cannot_become_an_amount(self):
        for column in ("Revenue per 1000 views", "RPM", "Other", "Revenue RPM"):
            with self.subTest(column=column):
                result, _ = self.run_case(["4.50"], column=column)
                self.assertIsNone(result["summary"]["estimated_revenue"])

    def test_partial_and_missing_coverage(self):
        # Independent observed-sum rule, equivalent to pandas sum(min_count=1).
        for values in product((None, "0", "3.50"), repeat=4):
            known = [float(n) for n in values if n is not None]
            result, _ = self.run_case(values)
            if len(known) < 4:
                coverage = result["video_revenue_coverage"]
                self.assertEqual(coverage["observed"], len(known))
                self.assertEqual(coverage["missing"], 4 - len(known))
                self.assertEqual(coverage["observed_subtotal"], sum(known) if known else None)
                for key in ("effective_rpm", "views_required_at_current_rpm", "target_multiple",
                            "captured_revenue", "captured_share_of_summary_revenue", "top10_revenue_share"):
                    self.assertIsNone(result[key], key)
                self.assertIsNone(result["other"]["revenue"])
            else:
                self.assertEqual(result["captured_revenue"], sum(known))
                self.assertNotIn("video_revenue_coverage", result)

    def test_supplied_summary_preserves_its_own_coverage(self):
        for table in ("metric,value\nviews,200\nestimated_revenue,5.00\n",
                      "Views,Revenue\n200,5.00\n"):
            result, _ = self.run_case(["", "1.00"], table)
            self.assertEqual(result["effective_rpm"], 25)
            self.assertIsNone(result["captured_revenue"])
            self.assertEqual(result["views_required_at_current_rpm"], 14000)
        for table in ("metric,value\nviews,200\n", "Views,Revenue\n200,N/A\n"):
            result, warnings = self.run_case(["0", "1.00"], table)
            self.assertIsNone(result["effective_rpm"])
            self.assertEqual(result["captured_revenue"], 1)
            self.assertTrue(any("Channel revenue" in w for w in warnings))

    def test_invalid_values_remain_unavailable(self):
        for value in ("NaN", "Inf", "1e309", "$-", "N/A", "0.00%", "1,2", "5.1.0"):
            with self.subTest(value=value):
                result, _ = self.run_case([value])
                self.assertIsNone(result["captured_revenue"])
                json.dumps(result, allow_nan=False)
        for value in ("$1,000.25", "USD 1000.25", "1000.25 USD"):
            result, _ = self.run_case([value])
            self.assertEqual(result["captured_revenue"], 1000.25)

    def test_outputs_are_readable_and_machine_distinguishable(self):
        report, warnings = self.run_case(["", "0", "3.50"])
        md, html, queue, scorecard = write_outputs(report, warnings, self.root)
        for txt in (md, html):
            self.assertIn("Unavailable", txt.read_text(encoding="utf-8"))
            self.assertIn("1 of 3", txt.read_text(encoding="utf-8"))
        with queue.open(encoding="utf-8", newline="") as stream:
            values = {r["video_id"]: r["estimated_revenue"] for r in csv.DictReader(stream)}
        self.assertEqual(values, {"video0": "", "video1": "0.0", "video2": "3.5"})
        self.assertIsNone(json.loads(scorecard.read_text())["summary"]["estimated_revenue"])
