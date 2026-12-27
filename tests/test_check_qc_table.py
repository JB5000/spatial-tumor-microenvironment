import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_qc_table import check

HEADER = "barcode\ttotal_counts\tn_genes\tpassed\trule_applied\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "qc.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class CheckQcTableTests(unittest.TestCase):
    def test_valid_table_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\t120\t40\ttrue\t\nAA2\t0\t0\tfalse\ttotal_counts below recorded threshold\n")
            self.assertEqual(check(path), [])

    def test_failed_without_rule_and_passed_with_rule_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\t120\t40\ttrue\ttotal_counts below recorded threshold\nAA2\t0\t0\tfalse\t\n")
            problems = check(path)
            self.assertTrue(any("carries removal rule" in p for p in problems))
            self.assertTrue(any("does not name its rule" in p for p in problems))

    def test_duplicate_barcode_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\t120\t40\ttrue\t\nAA1\t120\t40\ttrue\t\n")
            self.assertTrue(any("duplicate barcode" in p for p in check(path)))


if __name__ == "__main__":
    unittest.main()
