"""Structural checks for the committed R696 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r696" / "stem_equations.json"
TSV_PATH = ROOT / "reports" / "r696" / "stem_equations.tsv"
RESULTS_PATH = ROOT / "analysis" / "r696_onomastic_stem_equations_results.txt"
ALLOWED = {"EQUATIONS_ENRICHED", "EQUATIONS_NOT_ENRICHED", "INDETERMINATE"}


class R696Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        p1, p2, fdr = d["t1"]["p"], d["t2"]["p"], d["t2"]["fdr"]
        if p1 < 0.01 and p2 < 0.01 and fdr is not None and fdr < 0.5:
            self.assertEqual(d["verdict"], "EQUATIONS_ENRICHED")
        elif p1 >= 0.05 or p2 >= 0.05:
            self.assertEqual(d["verdict"], "EQUATIONS_NOT_ENRICHED")
        else:
            self.assertEqual(d["verdict"], "INDETERMINATE")

    def test_equation_table_consistent(self):
        rows = TSV_PATH.read_text(encoding="utf-8").splitlines()
        self.assertEqual(rows[0].split("\t"), ["la_word", "lb_name", "lcp", "kind", "la_len", "lb_len"])
        self.assertEqual(len(rows) - 1, self.data["equations"])
        la_words = {r.split("\t")[0] for r in rows[1:]}
        self.assertEqual(len(la_words), self.data["observed"]["matched_in_names"])
        for r in rows[1:]:
            _, _, lcp, kind, la_len, lb_len = r.split("\t")
            self.assertIn(kind, {"FULL", "STEM"})
            self.assertGreaterEqual(int(lcp), 3)
            self.assertGreaterEqual(int(lcp), int(la_len) - 1)

    def test_results_file(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)
        self.assertIn(self.data["t3"]["status"], {"DETECTED", "NOT_DETECTED", "UNDERPOWERED"})


if __name__ == "__main__":
    unittest.main()
