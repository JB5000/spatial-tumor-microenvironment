import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_composition import check

HEADER = "barcode\tcell_type\tproportion\tunassigned\tlow_confidence\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "composition.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class CheckCompositionTests(unittest.TestCase):
    def test_valid_composition_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "AA1\tT cells\t0.6\t0.1\tfalse\n"
                "AA1\ttumor\t0.3\t0.1\tfalse\n"
                "AA2\ttumor\t0.9\t0.1\ttrue\n",
            )
            self.assertEqual(check(path), [])

    def test_sum_not_one_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\tT cells\t0.5\t0.1\tfalse\n")
            problems = check(path)
            self.assertTrue(any("expected 1" in p for p in problems))

    def test_inconsistent_unassigned_and_duplicate_type_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "AA1\tT cells\t0.5\t0.1\tfalse\n"
                "AA1\tT cells\t0.4\t0.2\tfalse\n",
            )
            problems = check(path)
            self.assertTrue(any("duplicate cell_type" in p for p in problems))
            self.assertTrue(any("inconsistent unassigned" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
