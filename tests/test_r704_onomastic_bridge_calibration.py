"""Structural checks for the committed R704 outputs (no regeneration)."""
import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r704" / "onomastic_bridge_calibration.json"
TSV_PATH = ROOT / "reports" / "r704" / "planted_layer_curve.tsv"
RESULTS_PATH = ROOT / "analysis" / "r704_onomastic_bridge_calibration_results.txt"
R701_JSON = ROOT / "reports" / "r701" / "formant_transfer_crossfit.json"
ALLOWED = {"CONTROL_FAIL", "FORMANT_LINK_CALIBRATED", "POSITIONAL_NULL_EXPLAINS", "INDETERMINATE"}


class R704Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_observed_reproduces_r701(self):
        r701 = json.loads(R701_JSON.read_text(encoding="utf-8"))
        self.assertAlmostEqual(self.data["observed"]["difference"], r701["observed"]["difference"], places=12)
        self.assertEqual(self.data["r701_p"]["F1"], r701["families"]["F1"]["p"])
        self.assertEqual(self.data["r701_p"]["F2"], r701["families"]["F2"]["p"])

    def test_control_rule(self):
        c1 = self.data["c1"]
        names = [c for c in c1["curve"] if c["layer"] == "name"]
        words = [c for c in c1["curve"] if c["layer"] == "word"]
        f80 = next((c["f"] for c in names if c["power"] >= 0.80), None)
        self.assertEqual(c1["f80"], f80)
        self.assertEqual(c1["word_layer_max_detection"], max(c["power"] for c in words))
        self.assertEqual(c1["pass"], c1["fpr"] <= 0.02 and f80 is not None and c1["word_layer_max_detection"] <= 0.05)

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        p1, p2, p3 = d["r701_p"]["F1"], d["r701_p"]["F2"], d["c3"]["p"]
        if not d["c1"]["pass"]:
            expected = "CONTROL_FAIL"
        elif p1 < 0.01 and p2 < 0.01 and p3 < 0.01:
            expected = "FORMANT_LINK_CALIBRATED"
        elif p3 >= 0.05:
            expected = "POSITIONAL_NULL_EXPLAINS"
        else:
            expected = "INDETERMINATE"
        self.assertEqual(d["verdict"], expected)

    def test_positional_null_not_degenerate(self):
        acc = self.data["c3"]["instrument"]["accepted"]
        total = sum(acc.values())
        self.assertGreater(acc.get("positional_initial", 0) / total, 0.2)
        self.assertEqual(self.data["c3"]["instrument"]["incomplete_sets"], 0)

    def test_curve_tsv_matches_json(self):
        with TSV_PATH.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(rows), len(self.data["c1"]["curve"]))
        for row, c in zip(rows, self.data["c1"]["curve"]):
            self.assertEqual(float(row["f"]), c["f"])
            self.assertEqual(row["layer"], c["layer"])
            self.assertAlmostEqual(float(row["power"]), c["power"], places=4)

    def test_results_file(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)
        self.assertIn("DISCLOSURE", text)


if __name__ == "__main__":
    unittest.main()
