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


if __name__ == "__main__":
    unittest.main()
