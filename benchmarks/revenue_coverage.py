"""Optional local comparison using pandas. No data leaves the temporary directory."""
import csv
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from channel_income_os.analysis import analyze
from channel_income_os.ingest import load_summary, load_videos


def main():
    combinations = list(product((None, 0.0, 3.5), repeat=8))
    table = pd.DataFrame(combinations, dtype=float)
    observed = table.sum(axis=1, min_count=1)
    complete = table.sum(axis=1, min_count=8)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "synthetic.csv"
        for index, values in enumerate(combinations):
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["Content", "Views", "Revenue"])
                writer.writerows((f"video{n}", 100, value) for n, value in enumerate(values))
            videos = load_videos(path)
            summary, _ = load_summary(None, videos, "USD")
            report = analyze(videos, summary, 100)
            coverage = report.get("video_revenue_coverage")
            subtotal = coverage["observed_subtotal"] if coverage else report["captured_revenue"]
            for actual, series in [(subtotal, observed), (summary.estimated_revenue, complete),
                                   (report["captured_revenue"], complete)]:
                expected = None if pd.isna(series.iat[index]) else series.iat[index]
                if actual != expected:
                    raise AssertionError(f"Disagreement on {values}, expected {expected}, got {actual}")
    print(f"{len(combinations)} synthetic tables matched pandas {pd.__version__}.")


if __name__ == "__main__":
    main()
