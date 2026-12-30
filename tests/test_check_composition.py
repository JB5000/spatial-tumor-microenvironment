import subprocess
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


class CheckCompositionCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_composition.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli("AA1\tT cells\t0.9\t0.1\tfalse\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: composition sums to 1 per barcode, unassigned shown.")

    def test_cli_bad_sum_fails(self) -> None:
        result = self._run_cli("AA1\tT cells\t0.5\t0.1\tfalse\n")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class CompositionBoundaryTests(unittest.TestCase):
    HEADER = "barcode\tcell_type\tproportion\tunassigned\tlow_confidence\n"

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "composition.tsv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_sum_within_tolerance_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "B1\tT1\t0.5\t0.4999995\tno\n")
            self.assertEqual(check(path), [])

    def test_sum_outside_tolerance_fails_with_total(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "B1\tT1\t0.5\t0.499998\tno\n")
            problems = check(path)
            self.assertTrue(any("proportions + unassigned = 0.999998" in p for p in problems))

    def test_proportion_bounds_are_inclusive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(
                tmp,
                "B1\tT1\t1.0\t0\tno\n"
                "B2\tT1\t0.0\t0.3\tno\n"
                "B2\tT2\t0.7\t0.3\tno\n",
            )
            self.assertEqual(check(path), [])


class CompositionConsistencyTests(unittest.TestCase):
    HEADER = "barcode\tcell_type\tproportion\tunassigned\tlow_confidence\n"

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "composition.tsv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_unassigned_spellings_differing_as_text_are_inconsistent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "B1\tT1\t0.4\t0.2\tno\nB1\tT2\t0.4\t0.20\tno\n")
            problems = check(path)
            self.assertTrue(any("inconsistent unassigned" in p for p in problems))

    def test_y_and_n_flags_are_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "B1\tT1\t0.7\t0.3\ty\nB2\tT1\t0.7\t0.3\tn\n")
            self.assertEqual(check(path), [])

    def test_t_flag_is_not_a_yes_no_flag_here(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "B1\tT1\t0.7\t0.3\tt\n")
            problems = check(path)
            self.assertTrue(any("not a yes/no flag" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
