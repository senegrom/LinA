"""Structural checks for the committed R693 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r693" / "formant_transfer.json"
TSV_PATH = ROOT / "reports" / "r693" / "shared_formants.tsv"
RESULTS_PATH = ROOT / "analysis" / "r693_onomastic_formant_transfer_results.txt"
ALLOWED = {"FORMANT_TRANSFER_SUPPORTED", "PHONOTACTIC_EXPLANATION_FAVOURED", "INDETERMINATE"}


class R693Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        p_u = d["c1_surrogates"]["unattested"]["p"]
        c3h, c3n = d["c3_site"]["ht_only"], d["c3_site"]["non_ht"]
        c2s = d["c2_frequency"]["singleton"]
        supported = (p_u < 0.01 and c3h["difference"] > 0 and c3n["difference"] > 0
                     and (c3h["p"] < 0.05 or c3n["p"] < 0.05) and c2s["difference"] > 0)
        if supported:
            self.assertEqual(d["verdict"], "FORMANT_TRANSFER_SUPPORTED")
        elif p_u >= 0.20:
            self.assertEqual(d["verdict"], "PHONOTACTIC_EXPLANATION_FAVOURED")
        else:
            self.assertEqual(d["verdict"], "INDETERMINATE")

    def test_shared_formants_table(self):
        rows = TSV_PATH.read_text(encoding="utf-8").splitlines()
        self.assertEqual(rows[0].split("\t"), ["element", "in_lb_nonnames", "la_entry_words", "lb_name_words"])
        self.assertEqual(len(rows) - 1, self.data["shared_elements"])
        names_only = sum(1 for r in rows[1:] if r.split("\t")[1] == "0")
        self.assertEqual(names_only, self.data["shared_elements_names_only"])

    def test_probabilities_and_results_file(self):
        d = self.data
        for block in ("c2_frequency", "c3_site", "c4_length"):
            for r in d[block].values():
                self.assertGreater(r["p"], 0.0)
                self.assertLessEqual(r["p"], 1.0)
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(d["verdict"], text)
        self.assertIn(d["input_hashes"]["corpus"], text)


if __name__ == "__main__":
    unittest.main()
