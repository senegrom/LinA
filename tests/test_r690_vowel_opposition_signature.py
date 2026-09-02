"""Structural checks for the committed R690 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r690" / "vowel_opposition_signature.json"
TSV_PATH = ROOT / "reports" / "r690" / "opposition_tables.tsv"
RESULTS_PATH = ROOT / "analysis" / "r690_vowel_opposition_signature_results.txt"

ALLOWED = {
    "MORPHOLOGICAL_SIGNATURE_CANDIDATE",
    "ORTHOGRAPHIC_VARIATION_FAVOURED",
    "INDETERMINATE",
    "CONTROL_FAILED",
    "UNDERPOWERED",
}
OPPOSITIONS = {"A~E", "A~I", "A~O", "A~U", "E~I", "E~O", "E~U", "I~O", "I~U", "O~U"}


class R690Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_allowed_and_rule_consistent(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        g = d["gates"]
        if not g["power_ok"]:
            self.assertEqual(d["verdict"], "UNDERPOWERED")
        elif not g["s2_lb_control_pass"]:
            self.assertEqual(d["verdict"], "CONTROL_FAILED")
        elif g["p1"] < 0.01 and g["s1_concentration_final_gt_nonfinal"]:
            self.assertEqual(d["verdict"], "MORPHOLOGICAL_SIGNATURE_CANDIDATE")
        elif g["p1"] >= 0.20:
            self.assertEqual(d["verdict"], "ORTHOGRAPHIC_VARIATION_FAVOURED")
        else:
            self.assertEqual(d["verdict"], "INDETERMINATE")

    def test_histograms_sum_to_pair_counts(self):
        for block in ("linear_a", "linear_b"):
            for name, res in self.data[block].items():
                self.assertEqual(set(res["observed"]), OPPOSITIONS, name)
                self.assertEqual(sum(res["observed"].values()), res["n_pairs"], name)
                self.assertGreater(res["p_g"], 0.0)
                self.assertLessEqual(res["p_g"], 1.0)

    def test_tsv_matches_json(self):
        rows = TSV_PATH.read_text(encoding="utf-8").splitlines()[1:]
        self.assertEqual(len(rows), 4 * len(OPPOSITIONS))
        for row in rows:
            stratum, opp, obs, _ = row.split("\t")
            block = "linear_a" if stratum.startswith("la_") else "linear_b"
            self.assertEqual(int(obs), self.data[block][stratum]["observed"][opp])

    def test_results_file_carries_verdict(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)


if __name__ == "__main__":
    unittest.main()
