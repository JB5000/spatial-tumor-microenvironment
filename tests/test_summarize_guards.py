import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from qc_summary import summarize


class SummarizeGuardTests(unittest.TestCase):
    def test_invalid_table_raises_instead_of_summarising(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(
                "barcode\tx\ty\ttotal_counts\tn_genes\n"
                "AA1\t0\t0\t10\t3\n"
                "AA1\t1\t0\t10\t3\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                summarize(path)


if __name__ == "__main__":
    unittest.main()
