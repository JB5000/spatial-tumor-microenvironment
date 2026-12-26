import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from freeze_block import freeze_block

HEADER = "barcode\tx\ty\ttotal_counts\tn_genes\n"


class FreezeBlockTests(unittest.TestCase):
    def test_block_with_spot_counts_and_medians(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(
                HEADER + "AA1\t0\t0\t100\t10\nAA2\t0\t1\t300\t30\nAA3\t1\t0\t200\t20\n",
                encoding="utf-8",
            )
            block = freeze_block(path)
            self.assertIn("- spots: 3", block)
            self.assertIn("- total_counts: min=100 median=200 max=300", block)
            self.assertIn("- n_genes: min=10 median=20 max=30", block)
            self.assertIn("- checker: PASS", block)


if __name__ == "__main__":
    unittest.main()
