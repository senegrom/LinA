"""Structural checks for the committed R694 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r694" / "final_restricted_marker_class.json"
RESULTS_PATH = ROOT / "analysis" / "r694_final_restricted_marker_class_results.txt"


class R694Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], {"MARKER_CLASS_CANDIDATE", "NO_MARKER_CLASS"})
        signs = d["final_restricted_signs"]
        qualifying = [s for s in signs if d["detail"][s]["distinct_stems"] >= 3]
        candidate = len(signs) >= 2 and d["final_restricted"]["p_greater"] < 0.01 and len(qualifying) == len(signs) and len(qualifying) >= 2
        self.assertEqual(d["verdict"] == "MARKER_CLASS_CANDIDATE", candidate)

    def test_operators_removed_and_details_consistent(self):
        d = self.data
        removed = {t.replace("₂", "2") for t in d["operators_removed"]}
        self.assertIn("KU-RO", removed)
        self.assertIn("KI-RO", removed)
        for sign, det in d["detail"].items():
            self.assertLessEqual(det["final_occurrences"], det["occurrences"])
            self.assertLessEqual(det["distinct_stems"], len(det["word_types_closed"]))
            for t in det["word_types_closed"]:
                self.assertNotIn(t.replace("₂", "2"), removed)

    def test_results_file(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)


if __name__ == "__main__":
    unittest.main()
