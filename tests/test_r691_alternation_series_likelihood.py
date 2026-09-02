"""Structural checks for the committed R691 outputs (no regeneration)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r691" / "series_likelihood.json"
LB_PATH = ROOT / "reports" / "r691" / "lb_leave_one_out.tsv"
UNL_PATH = ROOT / "reports" / "r691" / "unlabelled_sign_leans.tsv"
RESULTS_PATH = ROOT / "analysis" / "r691_alternation_series_likelihood_results.txt"

DECISIONS = {"PROVISIONAL_SERIES_LEAN", "SERIES_LEAN_UNCALIBRATED", "ABSTAIN_TOO_FEW_PARTNERS",
             "ABSTAIN_NO_POSITIVE_EVIDENCE", "ABSTAIN_BELOW_THRESHOLD"}


class R691Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_matches_control_rule(self):
        d = self.data
        self.assertTrue(re.fullmatch(r"CONTROL_PASS_WITH_\d+_LEANS|CONTROL_PASS_ALL_ABSTAIN|CONTROL_FAIL", d["verdict"]))
        s = d["lb_series"]
        expected = (s["accuracy_non_abstained"] >= 0.80
                    and s["accuracy_non_abstained"] - s["majority_acc_non_abstained"] >= 0.20
                    and s["abstention_rate"] <= 0.50)
        self.assertEqual(d["control_pass"], expected)
        self.assertEqual(d["verdict"] == "CONTROL_FAIL", not expected)

    def test_leave_one_out_rows_cover_all_lb_plain_signs(self):
        rows = LB_PATH.read_text(encoding="utf-8").splitlines()[1:]
        self.assertEqual(len(rows), self.data["lb_series"]["signs"])
        self.assertGreaterEqual(len(rows), 60)

    def test_unlabelled_decisions_and_lean_gate(self):
        rows = [r.split("\t") for r in UNL_PATH.read_text(encoding="utf-8").splitlines()[1:]]
        self.assertEqual(len(rows), len(self.data["unlabelled"]))
        for r in rows:
            self.assertIn(r[7], DECISIONS)
            if r[7] == "PROVISIONAL_SERIES_LEAN":
                self.assertTrue(self.data["control_pass"])
                self.assertGreaterEqual(float(r[5]), self.data["threshold"])
        leans = sum(1 for r in rows if r[7] == "PROVISIONAL_SERIES_LEAN")
        if self.data["verdict"].startswith("CONTROL_PASS_WITH_"):
            self.assertEqual(int(self.data["verdict"].split("_")[3]), leans)

    def test_results_file_and_no_value_claims(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)
        # the unlabelled table must print series letters, never a syllable value for a numbered sign
        block = text.split("LINEAR A UNLABELLED SIGNS")[1].split("VERDICT")[0]
        for line in block.splitlines()[2:]:
            cells = line.split()
            if cells and cells[0].startswith("*"):
                self.assertTrue(re.fullmatch(r"[A-Z]+|VOWEL", cells[2]), line)


if __name__ == "__main__":
    unittest.main()
