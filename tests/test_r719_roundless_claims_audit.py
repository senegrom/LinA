"""R719: the purge audit of the synopsis. The audit reproduces from its pinned revisions, every sentence it could not
settle mechanically carries a hand verdict, none is LOST, and the stale wording it found is corrected."""
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R719RoundlessClaimsAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r719_test", "analysis/r719_roundless_claims_audit.py")
        cls.data = json.loads((ROOT / "reports" / "r719" / "roundless_claims_audit.json").read_text(encoding="utf-8"))

    def test_audit_reproduces(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            self.mod.OUT_DIR, self.mod.OUT_TSV = t, t / "claims.tsv"
            self.mod.OUT_JSON, self.mod.OUT_RESULTS = t / "audit.json", t / "results.txt"
            self.mod._out.clear()
            self.mod.main()
            self.assertEqual(json.loads((t / "audit.json").read_text(encoding="utf-8")), self.data)

    def test_every_hard_sentence_is_reviewed_and_none_is_lost(self):
        self.assertEqual(self.data["verdict"], "NO_EVIDENCE_LOST")
        self.assertEqual(self.data["unreviewed"], [])
        self.assertEqual(self.data["lost"], [])
        stale = {r["id"] for r in self.data["reviewed"] if r["review"]["verdict"] == "STALE_TEXT"}
        self.assertEqual(stale, set(self.mod.STALE_FIXES))

    def test_stale_wording_is_corrected(self):
        readme = (ROOT / "docs/HISTORY.md").read_text(encoding="utf-8")   # the long front page, until R757
        abstract = (ROOT / "ABSTRACT.md").read_text(encoding="utf-8")
        self.assertIn("closes on 60% of testable sections (one-sided bound 79%)", readme)
        self.assertNotIn("fails its within-corpus null", readme)
        self.assertNotIn("no randomness", readme)
        period = re.search(r"Program period: Rounds 1-(\d+) ", abstract)
        self.assertIsNotNone(period)
        self.assertGreaterEqual(int(period.group(1)), 719)
        self.assertNotIn("573-round", abstract)
        self.assertNotIn("maintained through Round 717", (ROOT / "STATE.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
