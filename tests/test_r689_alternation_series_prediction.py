"""Structural checks for the committed R689 outputs (no regeneration)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r689"
JSON_PATH = REPORT / "series_prediction.json"
LB_LOO_PATH = REPORT / "lb_leave_one_out.tsv"
LA_LOO_PATH = REPORT / "la_plain_leave_one_out.tsv"
PRED_PATH = REPORT / "unlabeled_sign_predictions.tsv"
RESULTS_PATH = ROOT / "analysis" / "r689_alternation_series_prediction_results.txt"
R687_JSON = ROOT / "reports" / "r687" / "grid_consistency.json"

VERDICT_RE = re.compile(r"^(POSITIVE_CONTROL_FAIL|POSITIVE_CONTROL_PASS_ALL_ABSTAIN|POSITIVE_CONTROL_PASS_WITH_\d+_HYPOTHESES)$")
ALLOWED_DECISIONS = {
    "PROVISIONAL_SERIES_HYPOTHESIS",
    "SERIES_LEAN_UNCALIBRATED",
    "ABSTAIN_TOO_FEW_PARTNERS",
    "ABSTAIN_BELOW_THRESHOLD",
    "ABSTAIN_CONFLICTING_PARTNERS",
}
LOO_DECISIONS = {"PREDICT", "ABSTAIN_TOO_FEW_PARTNERS", "ABSTAIN_BELOW_THRESHOLD", "ABSTAIN_CONFLICTING_PARTNERS"}
SERIES_RE = re.compile(r"^(VOWEL|[A-Z]{1,2})$")  # a consonant class, never a CV syllable


def read_tsv(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    header = lines[0].split("\t")
    return header, [dict(zip(header, line.split("\t"))) for line in lines[1:]]


class R689Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_outputs_exist(self):
        for path in (JSON_PATH, LB_LOO_PATH, LA_LOO_PATH, PRED_PATH, RESULTS_PATH):
            self.assertTrue(path.exists(), path)

    def test_verdict_is_allowed_and_mechanical(self):
        d = self.data
        self.assertRegex(d["verdict"], VERDICT_RE)
        lb = d["lb_leave_one_out"]["series"]
        acc, maj = lb["accuracy_non_abstained"], lb["majority_accuracy_non_abstained"]
        expected_pass = (acc is not None and acc >= d["parameters"]["control_acc"]
                         and (acc - maj) >= d["parameters"]["control_margin"])
        self.assertEqual(d["control_pass"], expected_pass)
        n_hyp = d["unlabelled_decisions"].get("PROVISIONAL_SERIES_HYPOTHESIS", 0)
        if not d["control_pass"]:
            self.assertEqual(d["verdict"], "POSITIVE_CONTROL_FAIL")
        elif n_hyp:
            self.assertEqual(d["verdict"], f"POSITIVE_CONTROL_PASS_WITH_{n_hyp}_HYPOTHESES")
        else:
            self.assertEqual(d["verdict"], "POSITIVE_CONTROL_PASS_ALL_ABSTAIN")

    def test_leave_one_out_rows_match_plain_sign_counts(self):
        _, lb_rows = read_tsv(LB_LOO_PATH)
        _, la_rows = read_tsv(LA_LOO_PATH)
        self.assertEqual(len(lb_rows), self.data["census"]["lb_plain_signs"])
        self.assertEqual(len(la_rows), self.data["census"]["la_plain_signs"])
        for rows in (lb_rows, la_rows):
            for r in rows:
                self.assertIn(r["series_decision"], LOO_DECISIONS)
                p = float(r["series_posterior"])
                self.assertGreaterEqual(p, 0.0)
                self.assertLessEqual(p, 1.0)
        predicted = [r for r in lb_rows if r["series_decision"] == "PREDICT"]
        lb = self.data["lb_leave_one_out"]["series"]
        self.assertEqual(len(predicted), lb["predicted"])
        self.assertEqual(sum(int(r["series_correct"]) for r in predicted), lb["correct"])

    def test_unlabelled_sign_decisions(self):
        d = self.data
        _, rows = read_tsv(PRED_PATH)
        self.assertEqual(len(rows), d["census"]["la_unlabelled_signs"])
        counts = {}
        for r in rows:
            self.assertIn(r["decision"], ALLOWED_DECISIONS)
            counts[r["decision"]] = counts.get(r["decision"], 0) + 1
            self.assertRegex(r["top_series"], SERIES_RE)
            if r["decision"] in {"PROVISIONAL_SERIES_HYPOTHESIS", "SERIES_LEAN_UNCALIBRATED"}:
                self.assertGreaterEqual(float(r["series_posterior"]), d["parameters"]["T"])
                self.assertGreaterEqual(int(r["n_labelled_partners"]), 2)
        self.assertEqual(counts, d["unlabelled_decisions"])
        n_hyp = counts.get("PROVISIONAL_SERIES_HYPOTHESIS", 0)
        if not d["control_pass"]:
            self.assertEqual(n_hyp, 0, "no series hypothesis may be emitted when the positive control failed")
        self.assertEqual(len(d["provisional_series_hypotheses"]), n_hyp)
        self.assertFalse(d["post_hoc_diagnostic"]["applied_to_linear_a_unlabelled"])

    def test_census_agrees_with_r687(self):
        r687 = json.loads(R687_JSON.read_text(encoding="utf-8"))
        for key in ("la_minimal_pairs", "la_plain_signs", "lb_plain_signs", "lb_minimal_pairs"):
            self.assertEqual(self.data["census"][key], r687["census"][key], key)
        self.assertEqual(self.data["input_hashes"]["corpus"], r687["input_hashes"]["corpus"])

    def test_results_file_carries_verdict_and_hashes(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        for h in self.data["input_hashes"].values():
            self.assertIn(h, text)


if __name__ == "__main__":
    unittest.main()
