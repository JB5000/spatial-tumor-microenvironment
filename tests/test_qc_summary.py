import subprocess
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

    def test_empty_table_is_refused_by_the_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(HEADER, encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)


class QcSummaryEdgeTests(unittest.TestCase):
    def test_even_count_median_averages_middle_pair(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(
                HEADER
                + "AA1\t0\t0\t100\t10\n"
                + "AA2\t0\t1\t200\t20\n"
                + "AA3\t1\t0\t300\t30\n"
                + "AA4\t1\t1\t400\t40\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(summary["total_counts"]["median"], 250.0)
            self.assertEqual(summary["n_genes"]["median"], 25.0)

    def test_single_row_median_is_the_value(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(HEADER + "AA1\t5\t7\t42\t9\n", encoding="utf-8")
            summary = summarize(path)
            self.assertEqual(
                summary["total_counts"], {"n": 1, "min": 42, "median": 42, "max": 42}
            )

    def test_duplicate_barcode_refused_with_message(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(
                HEADER + "AA1\t0\t0\t100\t10\n" + "AA1\t1\t1\t100\t10\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError) as ctx:
                summarize(path)
            self.assertIn("AA1", str(ctx.exception))


class QcSummaryCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(HEADER + body, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "qc_summary.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_success_prints_distributions(self) -> None:
        result = self._run_cli("AA1\t0\t0\t100\t10\nAA2\t0\t1\t300\t30\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("total_counts: n=2 min=100 median=200.0 max=300", result.stdout)
        self.assertIn("n_genes: n=2", result.stdout)

    def test_cli_invalid_table_fails(self) -> None:
        result = self._run_cli("")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class QcSummaryEdgeTests(unittest.TestCase):
    def test_all_equal_values_collapse_the_distribution(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(
                HEADER
                + "AA1\t0\t0\t100\t7\n"
                + "AA2\t0\t1\t100\t7\n"
                + "AA3\t1\t0\t100\t7\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(summary["total_counts"], {"n": 3, "min": 100, "median": 100, "max": 100})
            self.assertEqual(summary["n_genes"], {"n": 3, "min": 7, "median": 7, "max": 7})

    def test_cli_median_formatting_keeps_decimal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(
                HEADER + "AA1\t0\t0\t100\t10\nAA2\t0\t1\t300\t30\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "qc_summary.py"), str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("total_counts: n=2 min=100 median=200.0 max=300", result.stdout)


class QcSummaryCliInvalidTests(unittest.TestCase):
    def test_cli_duplicate_coordinates_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(
                HEADER + "AA1\t0\t0\t100\t10\nAA2\t0\t0\t120\t12\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "qc_summary.py"), str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stdout.startswith("FAIL:"))


class QcSummaryCliSingleRowTests(unittest.TestCase):
    def test_cli_single_row_reports_n1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "spots.tsv"
            path.write_text(HEADER + "AA1\t0\t0\t100\t10\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "qc_summary.py"), str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("n=1", result.stdout)
            self.assertIn("min=100", result.stdout)


if __name__ == "__main__":
    unittest.main()
