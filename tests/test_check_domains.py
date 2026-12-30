import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_domains import check


def write(directory: str, name: str, text: str) -> Path:
    path = Path(directory) / name
    path.write_text(text, encoding="utf-8")
    return path


class CheckDomainsTests(unittest.TestCase):
    def test_valid_domains_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "domains.tsv", "barcode\tdomain\nAA1\tD1\nAA2\tD2\n")
            self.assertEqual(check(path), [])

    def test_duplicate_and_empty_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "domains.tsv", "barcode\tdomain\nAA1\tD1\nAA1\t\n")
            problems = check(path)
            self.assertTrue(any("duplicate barcode" in p for p in problems))
            self.assertTrue(any("empty domain" in p for p in problems))

    def test_composition_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            domains = write(tmp, "domains.tsv", "barcode\tdomain\nAA1\tD1\n")
            composition = write(
                tmp,
                "composition.tsv",
                "barcode\tcell_type\tproportion\tunassigned\tlow_confidence\nAA1\ttumor\t0.9\t0.1\tfalse\nAA2\ttumor\t1.0\t0.0\tfalse\n",
            )
            problems = check(domains, composition)
            self.assertTrue(any("missing from domains" in p for p in problems))


class CheckDomainsCliTests(unittest.TestCase):
    def _run_cli(self, domains_text: str, composition_text: str | None = None) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            domains = write(tmp, "domains.tsv", domains_text)
            argv = [sys.executable, str(ROOT / "scripts" / "check_domains.py"), str(domains)]
            if composition_text is not None:
                comp = write(tmp, "composition.tsv", composition_text)
                argv += ["--composition", str(comp)]
            return subprocess.run(argv, capture_output=True, text=True)

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli("barcode\tdomain\nAA1\tD1\nAA2\tD2\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: domains table covers each barcode exactly once.")

    def test_cli_composition_match_and_mismatch(self) -> None:
        comp_header = "barcode\tcell_type\tproportion\tunassigned\tlow_confidence\n"
        matching = self._run_cli(
            "barcode\tdomain\nAA1\tD1\n",
            comp_header + "AA1\ttumor\t0.9\t0.1\tfalse\n",
        )
        self.assertEqual(matching.returncode, 0, msg=matching.stderr)
        mismatching = self._run_cli(
            "barcode\tdomain\nAA1\tD1\n",
            comp_header + "AA1\ttumor\t0.9\t0.1\tfalse\nAA2\ttumor\t1.0\t0.0\tfalse\n",
        )
        self.assertEqual(mismatching.returncode, 1)
        self.assertIn("missing from domains", mismatching.stdout)



class DomainMismatchTests(unittest.TestCase):
    HEADER = "barcode\tdomain\n"

    def _write(self, directory: str, name: str, body: str) -> Path:
        path = Path(directory) / name
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_mismatch_lists_are_truncated_to_five(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            domains = self._write(tmp, "domains.tsv", "D1\tdomA\n")
            composition = self._write(
                tmp,
                "composition.tsv",
                "".join(f"C0{i}\tT1\n" for i in range(1, 8)),
            )
            problems = check(domains, composition)
            self.assertTrue(
                any("barcodes missing from domains table: ['C01', 'C02', 'C03', 'C04', 'C05']" in p for p in problems)
            )
            self.assertFalse(any("C06" in p for p in problems))
            self.assertTrue(any("barcodes in domains but not in composition: ['D1']" in p for p in problems))

    def test_mismatch_is_skipped_when_rows_are_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            domains = self._write(tmp, "domains.tsv", "D1\tdomA\nD1\tdomB\n")
            composition = self._write(tmp, "composition.tsv", "X1\tT1\n")
            problems = check(domains, composition)
            self.assertTrue(any("duplicate barcode" in p for p in problems))
            self.assertFalse(any("missing from domains" in p for p in problems))

    def test_missing_composition_file_is_a_single_problem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            domains = self._write(tmp, "domains.tsv", "D1\tdomA\n")
            missing = Path(tmp) / "nao_existe.tsv"
            self.assertEqual(check(domains, missing), [f"input file not found: {missing}"])


if __name__ == "__main__":
    unittest.main()
