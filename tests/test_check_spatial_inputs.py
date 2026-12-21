import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_spatial_inputs import check

HEADER = "barcode\tx\ty\ttotal_counts\tn_genes\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "spots.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class CheckSpatialInputsTests(unittest.TestCase):
    def test_valid_table_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\t0\t0\t120\t40\nAA2\t0\t1\t0\t0\n")
            self.assertEqual(check(path), [])

    def test_duplicate_barcode_and_coordinates_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\t0\t0\t10\t3\nAA1\t1\t0\t10\t3\nAA2\t0\t0\t10\t3\n")
            problems = check(path)
            self.assertTrue(any("duplicate barcode" in p for p in problems))
            self.assertTrue(any("duplicate coordinates" in p for p in problems))

    def test_bad_numbers_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\teast\t0\t-5\t1.5\n")
            problems = check(path)
            self.assertTrue(any("x is not numeric" in p for p in problems))
            self.assertTrue(any("total_counts is negative" in p for p in problems))
            self.assertTrue(any("n_genes is not an integer" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
