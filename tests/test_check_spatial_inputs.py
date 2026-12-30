import subprocess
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


class CheckSpatialInputsCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_spatial_inputs.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli("AA1\t0\t0\t120\t40\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: spot table satisfies the QC input columns.")

    def test_cli_duplicate_barcode_fails(self) -> None:
        result = self._run_cli("AA1\t0\t0\t10\t3\nAA1\t1\t0\t10\t3\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicate barcode", result.stdout)



class SpatialInputEdgeTests(unittest.TestCase):
    HEADER = "barcode\tx\ty\ttotal_counts\tn_genes\n"

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "spots.tsv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_nan_coordinate_passes_the_numeric_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "AA1\tnan\t0\t10\t5\n")
            self.assertEqual(check(path), [])

    def test_coordinates_compare_as_strings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "AA1\t1.0\t2\t10\t5\nAA2\t1\t2\t10\t5\n")
            self.assertEqual(check(path), [])

    def test_padded_barcode_duplicates_after_stripping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, " AA1 \t0\t0\t10\t5\nAA1\t0\t1\t10\t5\n")
            problems = check(path)
            self.assertTrue(any("duplicate barcode AA1" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
