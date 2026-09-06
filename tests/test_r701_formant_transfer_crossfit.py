"""Structural checks for the committed R701 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r701" / "formant_transfer_crossfit.json"
RESULTS_PATH = ROOT / "analysis" / "r701_formant_transfer_crossfit_results.txt"
ALLOWED = {"CONTROL_FAIL", "FORMANT_TRANSFER_SUPPORTED_REVISED", "PHONOTACTIC_EXPLANATION_FAVOURED", "INDETERMINATE"}


class R701Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        p1, p2 = d["families"]["F1"]["p"], d["families"]["F2"]["p"]
        if not d["lb_control"]["pass"]:
            self.assertEqual(d["verdict"], "CONTROL_FAIL")
        elif p1 < 0.01 and p2 < 0.01:
            self.assertEqual(d["verdict"], "FORMANT_TRANSFER_SUPPORTED_REVISED")
        elif p1 >= 0.20:
            self.assertEqual(d["verdict"], "PHONOTACTIC_EXPLANATION_FAVOURED")
        else:
            self.assertEqual(d["verdict"], "INDETERMINATE")
        self.assertEqual(d["lb_control"]["pass"], d["lb_control"]["detected"] >= 8)

    def test_surrogates_are_phonotactic_not_marginal(self):
        """The Astra A07 defect: accepted surrogates must come predominantly from the observed-transition branch."""
        for fam in ("F1", "F2"):
            acc = self.data["families"][fam]["instrument"]["accepted"]
            total = sum(acc.values())
            self.assertGreater(acc.get("observed_transition", 0) / total, 0.5, fam)
            self.assertEqual(self.data["families"][fam]["instrument"]["incomplete_sets"], 0, fam)

    def test_results_file(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)
        self.assertIn("supersede", text.lower())


if __name__ == "__main__":
    unittest.main()
