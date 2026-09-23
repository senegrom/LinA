"""Structural checks for the committed R708 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r708" / "collation.json"
TSV_PATH = ROOT / "reports" / "r708" / "collation.tsv"
RESULTS_PATH = ROOT / "analysis" / "r708_printed_edition_collation_results.txt"
EDITION = ROOT / "CORPUS_TRANSLATION_2026_09.md"
LEDGER = ROOT / "reports" / "r700" / "reading_edition_ledger.json"


class R708Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_baseline_checks_hold(self):
        self.assertTrue(all(self.data["baseline_checks"].values()), self.data["baseline_checks"])
        self.assertEqual(len(self.data["shared"]), 5)
        for rid, roster in self.data["rosters"].items():
            self.assertEqual(len(roster), 6, rid)

    def test_falsifier_and_errata(self):
        self.assertEqual(self.data["l1_falsifier"], "NOT_TRIGGERED")
        self.assertEqual(sorted(self.data["errata_edition_anchored"]), ["C1", "C2"])
        kinds = {c["id"]: c["kind"] for c in self.data["collation"]}
        self.assertEqual(kinds["C1"], "ERRATUM_SPURIOUS_DIVIDER")
        self.assertEqual(kinds["C2"], "ERRATUM_ERASED_TEXT")
        for c in self.data["collation"]:
            self.assertIn("GORILA I", c["ref"])

    def test_nothing_redistributed(self):
        for s in self.data["consulted"]:
            self.assertRegex(s["sha256"], r"^[0-9a-f]{64}$")
            self.assertIn("not redistributed", s["rights"])
        self.assertFalse(list((ROOT / "reports" / "r708").glob("*.pdf")))
        self.assertFalse(list((ROOT / "reports" / "r708").glob("*.jpg")))
        self.assertFalse(list((ROOT / "reports" / "r708").glob("*.png")))

    def test_edition_carries_the_notes(self):
        text = EDITION.read_text(encoding="utf-8")
        for rid, notes in self.data["edition_notes"].items():
            block = text.split(f"### {rid}\n", 1)[1].split("\n### ", 1)[0]
            for n in notes:
                self.assertIn(n, block, rid)
        ledger = json.loads(LEDGER.read_text(encoding="utf-8"))
        self.assertRegex(ledger["input_hashes"]["r708_collation"], r"^[0-9a-f]{64}$")

    def test_tsv_and_results(self):
        rows = TSV_PATH.read_text(encoding="utf-8").strip().split("\n")
        self.assertEqual(len(rows) - 1, len(self.data["collation"]))
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn("NOT_TRIGGERED", text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)


if __name__ == "__main__":
    unittest.main()
