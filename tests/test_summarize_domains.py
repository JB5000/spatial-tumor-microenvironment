import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_domains import summarize


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "domains.tsv"
    path.write_text("barcode\tdomain\n" + body, encoding="utf-8")
    return path


class SummarizeDomainsTests(unittest.TestCase):
    def test_counts_per_domain(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\tD2\nAA2\tD1\nAA3\tD2\n")
            self.assertEqual(summarize(path), {"by_domain": {"D1": 1, "D2": 2}, "total": 3})

    def test_duplicate_barcode_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "AA1\tD1\nAA1\tD2\n")
            with self.assertRaises(ValueError):
                summarize(path)


class SummarizeDomainsCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_domains.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_sorted_counts_and_total(self) -> None:
        result = self._run_cli("AA1\tD2\nAA2\tD1\nAA3\tD2\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["D1: 1", "D2: 2", "total: 3"])

    def test_cli_duplicate_barcode_fails(self) -> None:
        result = self._run_cli("AA1\tD1\nAA1\tD2\n")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class DomainLabelToleranceTests(unittest.TestCase):
    def test_padded_domain_labels_count_together(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "domains.tsv"
            path.write_text(
                "barcode\tdomain\nB1\t domA \nB2\tdomA\nB3\tdomB\n",
                encoding="utf-8",
            )
            self.assertEqual(
                summarize(path),
                {"by_domain": {"domA": 2, "domB": 1}, "total": 3},
            )


if __name__ == "__main__":
    unittest.main()
