import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from qc_summary import summarize

HEADER = "barcode\tx\ty\ttotal_counts\tn_genes\n"


class QcSummaryTests(unittest.TestCase):
    def test_distributions_per_metric(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(
                HEADER
                + "AA1\t0\t0\t100\t10\n"
                + "AA2\t0\t1\t300\t30\n"
                + "AA3\t1\t0\t200\t20\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(summary["total_counts"], {"n": 3, "min": 100, "median": 200, "max": 300})
            self.assertEqual(summary["n_genes"], {"n": 3, "min": 10, "median": 20, "max": 30})

    def test_empty_table_gives_zeroes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(HEADER, encoding="utf-8")
            summary = summarize(path)
            self.assertEqual(summary["total_counts"]["n"], 0)
            self.assertEqual(summary["n_genes"]["max"], 0)


if __name__ == "__main__":
    unittest.main()
