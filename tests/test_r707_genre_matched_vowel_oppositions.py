"""Structural checks for the committed R707 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r707" / "genre_matched_vowel_oppositions.json"
RESULTS_PATH = ROOT / "analysis" / "r707_genre_matched_vowel_oppositions_results.txt"
R690_JSON = ROOT / "reports" / "r690" / "vowel_opposition_signature.json"
ALLOWED = {"REPRODUCTION_FAIL", "R690_GENRE_CONFOUNDED", "R690_GENRE_ROBUST", "R690_GENRE_UNDERPOWERED"}


class R707Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_r690_reproduced(self):
        self.assertTrue(self.data["reproduction"]["ok"], self.data["reproduction"]["mismatches"])
        pub = json.loads(R690_JSON.read_text(encoding="utf-8"))
        self.assertEqual(self.data["strata"]["la_final"]["n_pairs"], pub["linear_a"]["la_final"]["n_pairs"])
        self.assertAlmostEqual(self.data["strata"]["lb_final"]["g_obs"], pub["linear_b"]["lb_final"]["g_obs"], places=9)

    def test_gates_follow_rules(self):
        d = self.data
        g1 = d["strata"]["lb_names_final"]
        self.assertEqual(d["g1"]["pass"], g1["n_pairs"] >= 30 and g1["p_g"] < 0.001)
        self.assertEqual(d["g2"]["pass"], d["g2"]["power_lb_names"] >= 0.80)

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        if not d["reproduction"]["ok"]:
            expected = "REPRODUCTION_FAIL"
        elif not d["g1"]["pass"]:
            expected = "R690_GENRE_CONFOUNDED"
        elif d["g2"]["pass"]:
            expected = "R690_GENRE_ROBUST"
        else:
            expected = "R690_GENRE_UNDERPOWERED"
        self.assertEqual(d["verdict"], expected)

    def test_results_file(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)


if __name__ == "__main__":
    unittest.main()
