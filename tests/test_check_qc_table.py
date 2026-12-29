import subprocess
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


class CheckQcTableCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_qc_table.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli("AA1\t120\t40\ttrue\t\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: QC table satisfies the QC_TABLE.md format.")

    def test_cli_failed_without_rule_fails(self) -> None:
        result = self._run_cli("AA1\t0\t0\tfalse\t\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("does not name its rule", result.stdout)

    def test_cli_missing_file_fails(self) -> None:
        missing = ROOT / "scripts" / "does_not_exist_qc.tsv"
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check_qc_table.py"), str(missing)],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL: input file not found:"))



class BooleanSpellingTests(unittest.TestCase):
    def test_all_passed_spellings_are_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for spelling in ("TRUE", "Yes", "t", "1", " true "):
                with self.subTest(spelling=spelling):
                    path = write(tmp, f"AA1\t120\t40\t{spelling}\t\n")
                    self.assertEqual(check(path), [])

    def test_all_failed_spellings_are_accepted_with_a_rule(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for spelling in ("FALSE", "No", "f", "0"):
                with self.subTest(spelling=spelling):
                    path = write(tmp, f"AA1\t0\t0\t{spelling}\ttotal_counts below recorded threshold\n")
                    self.assertEqual(check(path), [])

    def test_passed_row_with_none_rule_spellings_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for rule in ("none", "None", "NONE", " none "):
                with self.subTest(rule=rule):
                    path = write(tmp, f"AA1\t120\t40\ttrue\t{rule}\n")
                    self.assertEqual(check(path), [])


class IntegerFormatTests(unittest.TestCase):
    def test_decimal_and_scientific_spellings_are_not_integers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\t5.0\t40\ttrue\t\nAA2\t120\t1e3\ttrue\t\n")
            problems = check(path)
            self.assertTrue(any("total_counts is not an integer: '5.0'" in p for p in problems))
            self.assertTrue(any("n_genes is not an integer: '1e3'" in p for p in problems))

    def test_signed_integer_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\t+120\t40\ttrue\t\n")
            self.assertEqual(check(path), [])

    def test_padded_barcode_duplicates_after_stripping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, " AA1\t120\t40\ttrue\t\nAA1\t120\t40\ttrue\t\n")
            self.assertTrue(any("duplicate barcode AA1" in p for p in check(path)))


if __name__ == "__main__":
    unittest.main()
