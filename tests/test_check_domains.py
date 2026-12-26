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


if __name__ == "__main__":
    unittest.main()
