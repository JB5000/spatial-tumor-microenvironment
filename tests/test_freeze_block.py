import subprocess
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


class FreezeBlockExactTests(unittest.TestCase):
    HEADER = "barcode\tx\ty\ttotal_counts\tn_genes\n"

    def test_block_text_is_exact_for_two_spots(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(
                self.HEADER + "AA1\t0\t0\t100\t10\nAA2\t0\t1\t300\t30\n",
                encoding="utf-8",
            )
            self.assertEqual(
                freeze_block(path),
                "## Freeze record (from validated spot table)\n"
                "\n"
                "- spots: 2\n"
                "- total_counts: min=100 median=200.0 max=300\n"
                "- n_genes: min=10 median=20.0 max=30\n"
                "- checker: PASS\n",
            )

    def test_cli_invalid_table_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(
                self.HEADER + "AA1\t0\t0\t100\t10\nAA1\t0\t1\t100\t10\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "freeze_block.py"), str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stdout.startswith("FAIL:"))
            self.assertIn("duplicate barcode", result.stdout)


if __name__ == "__main__":
    unittest.main()
