"""Structural checks for the committed R687 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r687" / "grid_consistency.json"
PAIRS_PATH = ROOT / "reports" / "r687" / "minimal_pairs_la.tsv"
RESULTS_PATH = ROOT / "analysis" / "r687_grid_consistency_minimal_pairs_results.txt"

ALLOWED = {
    "CONSONANT_SERIES_INTERNALLY_SUPPORTED",
    "CONSONANT_SERIES_INTERNALLY_SUPPORTED+VOWEL_CLASSES_NOT_DETECTED",
    "UNDERPOWERED_OR_NULL",
    "CONTROL_FAILED",
}


class R687Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_is_allowed_and_consistent_with_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        la = d["la_full_null"]
        wv = d["la_within_vowel_null"]
        loo = d["leave_one_pair_out_worst"]
        supported = (d["control_pass"] and la["la_all_L2"]["p_sc"] < 0.025 and la["la_final_L2"]["p_sc"] < 0.025
                     and wv["la_all_L2"]["p_sc"] < 0.05 and la["la_ht_only_all_L2"]["p_sc"] < 0.05
                     and la["la_nonht_only_all_L2"]["p_sc"] < 0.05 and loo["p_sc"] < 0.05)
        self.assertEqual(d["verdict"].startswith("CONSONANT_SERIES_INTERNALLY_SUPPORTED"), supported)

    def test_control_and_counts(self):
        d = self.data
        self.assertTrue(d["control_pass"], "Linear B positive control must pass for the test to be powered")
        for block in ("la_full_null", "lb_full_null"):
            for name, r in d[block].items():
                self.assertLessEqual(r["obs_sc"], r["n"], name)
                self.assertLessEqual(r["obs_sv"], r["n"], name)
                self.assertGreater(r["p_sc"], 0.0)
                self.assertLessEqual(r["p_sc"], 1.0)
        self.assertGreater(d["census"]["la_minimal_pairs"], 100)
        self.assertGreater(d["census"]["lb_minimal_pairs"], 1000)

    def test_pairs_file_matches_census(self):
        rows = PAIRS_PATH.read_text(encoding="utf-8").splitlines()
        self.assertEqual(rows[0].split("\t")[0], "word_a")
        self.assertEqual(len(rows) - 1, self.data["census"]["la_minimal_pairs"])
        classes = {r.split("\t")[6] for r in rows[1:]}
        self.assertTrue(classes <= {"SAME_CONSONANT", "SAME_VOWEL", "NEITHER", "IDENTICAL_LABEL", "UNCLASSIFIABLE"})
        classifiable = sum(1 for r in rows[1:] if r.split("\t")[6] != "UNCLASSIFIABLE")
        self.assertEqual(classifiable, self.data["la_full_null"]["la_all_L2"]["n"])

    def test_results_file_carries_verdict_and_hashes(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)
        self.assertNotIn("READ", text.split("VERDICT")[1].split("INPUT HASHES")[0].replace("Reading:", ""))


if __name__ == "__main__":
    unittest.main()
