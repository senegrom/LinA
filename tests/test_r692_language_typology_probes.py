"""Structural checks for the committed R692 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r692" / "typology_probes.json"
TSV_PATH = ROOT / "reports" / "r692" / "probe_summary.tsv"
RESULTS_PATH = ROOT / "analysis" / "r692_language_typology_probes_results.txt"

OUTCOMES = {"DETECTED", "NOT_DETECTED", "UNDERPOWERED"}
PROBES = {"Q1_formants_initial", "Q1_formants_final", "Q2_ordering_initial_sign", "Q2_ordering_initial_series",
          "Q3_final_restricted", "Q4_reduplication_excess", "Q5_register_subinventory", "Q6_final_lower_entropy"}


class R692Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_outcomes_complete_and_consistent(self):
        d = self.data
        self.assertEqual(set(d["outcomes"]), PROBES)
        self.assertTrue(set(d["outcomes"].values()) <= OUTCOMES)
        self.assertEqual(sorted(d["detected"]), sorted(k for k, v in d["outcomes"].items() if v == "DETECTED"))

    def test_probability_ranges_and_controls(self):
        d = self.data
        for part in ("initial", "final"):
            for block in ("q1_entry", "q1_non_entry"):
                p = d[block][part]["p"]
                self.assertGreater(p, 0.0)
                self.assertLessEqual(p, 1.0)
        for k in ("same_initial_sign", "same_initial_series", "same_initial_vowel", "same_final_sign"):
            self.assertLessEqual(d["q2"][k]["observed"], d["q2"]["adjacent_pairs"])
        for block in ("q3q4q6_la", "q3q4q6_lb"):
            self.assertGreater(d[block]["words"], 300)
            self.assertLessEqual(d[block]["identical_adjacent"]["observed"], d[block]["words"] * 10)
        self.assertGreater(d["census"]["la_entry_types"], 100)

    def test_tsv_matches_json(self):
        rows = TSV_PATH.read_text(encoding="utf-8").splitlines()[1:]
        self.assertEqual(len(rows), len(PROBES))
        for row in rows:
            probe, outcome, p = row.split("\t")
            self.assertEqual(outcome, self.data["outcomes"][probe])
            self.assertGreater(float(p), 0.0)

    def test_results_file_carries_verdict_and_hashes(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn("VERDICT", text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)
        for k in PROBES:
            self.assertIn(k, text)


if __name__ == "__main__":
    unittest.main()
