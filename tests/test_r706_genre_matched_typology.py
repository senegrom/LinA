"""Structural checks for the committed R706 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r706" / "genre_matched_typology.json"
RESULTS_PATH = ROOT / "analysis" / "r706_genre_matched_typology_results.txt"


class R706Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_status_is_post_hoc(self):
        self.assertEqual(self.data["status"], "POST_HOC_DIAGNOSTIC")

    def test_q6_label_follows_rule(self):
        d2, d3 = self.data["d2_entropy"], self.data["d3_power"]
        lbn, lan = d2["LB names"], d2["LA name-slot types"]
        if lbn["p_less"] >= 0.01:
            expected = "Q6_GENRE_CONFOUNDED"
        elif d3["power"] >= 0.80 and lan["p_less"] >= 0.01:
            expected = "Q6_GENRE_ROBUST"
        else:
            expected = "Q6_UNRESOLVED"
        self.assertEqual(self.data["labels"]["q6"], expected)
        self.assertEqual(d3["detected"], round(d3["power"] * d3["subsets"]))

    def test_r705_label_follows_rule(self):
        d1 = self.data["d1_edge_direction"]
        if d1["LB non-names"]["p_right"] < 0.01 and d1["LB names"]["p_right"] >= 0.01:
            expected = "R705_GENRE_LIMITED"
        elif d1["LB names"]["p_right"] < 0.01:
            expected = "R705_GENRE_ROBUST"
        else:
            expected = "R705_UNRESOLVED"
        self.assertEqual(self.data["labels"]["r705"], expected)

    def test_results_file(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn("post-hoc", text.lower())
        self.assertIn(self.data["labels"]["q6"], text)
        self.assertIn(self.data["labels"]["r705"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)


if __name__ == "__main__":
    unittest.main()
