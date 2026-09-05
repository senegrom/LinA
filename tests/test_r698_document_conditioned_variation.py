"""Structural checks for the committed R698 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r698" / "document_conditioned_variation.json"
PAIRS_PATH = ROOT / "reports" / "r698" / "alternant_attestations.tsv"
RESULTS_PATH = ROOT / "analysis" / "r698_document_conditioned_variation_results.txt"
ALLOWED = {"CONTRASTIVE_FORMS", "ORTHOGRAPHIC_LEANING", "INDETERMINATE", "UNDERPOWERED"}


class R698Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        r = d["results"]["vowel_alternant_final"]
        n = d["classes"]["vowel_alternant_final"]
        obs = r["observed"]["same_document"]
        if n < 20:
            self.assertEqual(d["verdict"], "UNDERPOWERED")
        elif obs > r["null"]["same_document_p99"]:
            self.assertEqual(d["verdict"], "CONTRASTIVE_FORMS")
        elif obs < r["null"]["same_document_p01"]:
            self.assertEqual(d["verdict"], "ORTHOGRAPHIC_LEANING")
        else:
            self.assertEqual(d["verdict"], "INDETERMINATE")

    def test_pairs_table(self):
        rows = PAIRS_PATH.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(rows) - 1, self.data["classes"]["vowel_alternant_final"])
        shared = sum(1 for r in rows[1:] if r.split("\t")[4])
        self.assertEqual(shared, len(self.data["vowel_alternants_sharing_document"]))

    def test_rates_in_range(self):
        for name, r in self.data["results"].items():
            for k in ("same_document", "same_site"):
                self.assertGreaterEqual(r["observed"][k], 0.0)
                self.assertLessEqual(r["observed"][k], 1.0)
            self.assertGreater(r["p_same_document_greater"], 0.0)
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)


if __name__ == "__main__":
    unittest.main()
