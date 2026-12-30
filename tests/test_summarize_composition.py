import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_composition import summarize

HEADER = "barcode\tcell_type\tproportion\tunassigned\tlow_confidence\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "composition.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class SummarizeCompositionTests(unittest.TestCase):
    def test_mean_proportion_per_cell_type(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "AA1\tT cells\t0.6\t0.1\tfalse\n"
                "AA1\ttumor\t0.3\t0.1\tfalse\n"
                "AA2\tT cells\t0.2\t0.1\tfalse\n"
                "AA2\ttumor\t0.7\t0.1\tfalse\n",
            )
            summary = summarize(path)
            self.assertEqual(summary["spots"], 2)
            self.assertEqual(summary["cell_types"]["T cells"]["barcodes"], 2)
            self.assertAlmostEqual(summary["cell_types"]["T cells"]["mean_proportion"], 0.4)
            self.assertAlmostEqual(summary["cell_types"]["tumor"]["mean_proportion"], 0.5)

    def test_bad_sum_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\tT cells\t0.5\t0.1\tfalse\n")
            with self.assertRaises(ValueError):
                summarize(path)


class SummarizeCompositionCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_composition.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_sorted_means(self) -> None:
        result = self._run_cli(
            "AA1\tT cells\t0.6\t0.1\tfalse\n"
            "AA1\ttumor\t0.3\t0.1\tfalse\n"
            "AA2\tT cells\t0.2\t0.1\tfalse\n"
            "AA2\ttumor\t0.7\t0.1\tfalse\n"
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "spots: 2",
                "T cells: barcodes=2 mean_proportion=0.4000",
                "tumor: barcodes=2 mean_proportion=0.5000",
            ],
        )

    def test_cli_bad_sum_fails(self) -> None:
        result = self._run_cli("AA1\tT cells\t0.5\t0.1\tfalse\n")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class CompositionAbsenceTests(unittest.TestCase):
    HEADER = "barcode\tcell_type\tproportion\tunassigned\tlow_confidence\n"

    def test_mean_is_over_barcodes_where_the_type_appears(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "composition.tsv"
            path.write_text(
                self.HEADER
                + "B1\tT1\t0.6\t0.4\tno\n"
                + "B2\tT1\t0.5\t0.4\tno\n"
                + "B2\tT2\t0.1\t0.4\tno\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(summary["spots"], 2)
            self.assertEqual(summary["cell_types"]["T2"]["barcodes"], 1)
            self.assertAlmostEqual(summary["cell_types"]["T2"]["mean_proportion"], 0.1)
            self.assertEqual(summary["cell_types"]["T1"]["barcodes"], 2)
            self.assertAlmostEqual(summary["cell_types"]["T1"]["mean_proportion"], 0.55)


if __name__ == "__main__":
    unittest.main()
