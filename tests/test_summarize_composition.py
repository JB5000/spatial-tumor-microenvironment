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


if __name__ == "__main__":
    unittest.main()
