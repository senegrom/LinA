"""Structural checks for the committed R703 outputs (no regeneration)."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r703" / "reading_leads.json"
TRANSCRIPT = ROOT / "reports" / "r703" / "corpus_reading_transcript.txt"
RESULTS_PATH = ROOT / "analysis" / "r703_reading_leads_audit_results.txt"
ALLOWED = {"POST_HOC_LEAD", "WEAK_LEAD", "OBSERVATION"}


class R703Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_statuses_follow_the_declared_rules(self):
        d = self.data
        for key, lead in (("L1", "L1_roster"), ("L2", "L2_architecture"), ("L3", "L3_nasi_headings")):
            expected = "POST_HOC_LEAD" if d[lead]["p_corrected"] < 0.05 else "WEAK_LEAD"
            self.assertEqual(d["status"][key], expected, key)
            self.assertEqual(d[lead]["status"], expected, key)
            self.assertGreaterEqual(d[lead]["multiplicity_factor"], 10, key)
        l6 = d["L6_within_document_pairs"]
        self.assertEqual(d["status"]["L6"], "POST_HOC_LEAD" if l6["indel_p"] < 0.01 else "WEAK_LEAD")
        for key in ("L4", "L5", "L7"):
            self.assertEqual(d["status"][key], "OBSERVATION")
        self.assertTrue(set(d["status"].values()) <= ALLOWED)

    def test_roster_facts(self):
        l1 = self.data["L1_roster"]
        self.assertEqual(l1["shared"], ["DA-ME", "DI-DE-RU", "KU-NI-SU", "MI-NU-TE", "SA-RU"])
        self.assertEqual(l1["only_HT86"], ["QA-RA₂-WA"])
        self.assertEqual(l1["only_HT95"], ["QE-RA₂-U"])
        self.assertAlmostEqual(l1["p_corrected"], min(1.0, l1["base_rate"] * l1["multiplicity_factor"]))

    def test_transcript_matches_recorded_hash(self):
        digest = hashlib.sha256(TRANSCRIPT.read_bytes()).hexdigest()
        self.assertEqual(digest, self.data["hashes"]["transcript"])
        lines = TRANSCRIPT.read_text(encoding="utf-8").splitlines()
        records = [ln for ln in lines if " :: " in ln]
        self.assertEqual(len(records), self.data["profile"]["records"])

    def test_results_file_carries_the_claim_ceiling(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn("post hoc", text)
        self.assertIn("No lead is a finding", text)
        self.assertIn(self.data["hashes"]["corpus"], text)


if __name__ == "__main__":
    unittest.main()
