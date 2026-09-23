"""Structural checks for the committed R705 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r705" / "edge_addition_direction.json"
RESULTS_PATH = ROOT / "analysis" / "r705_edge_addition_direction_results.txt"
ALLOWED = {"CONTROL_FAIL", "LEFT_EDGE_BIAS", "RIGHT_EDGE_BIAS", "NO_EDGE_BIAS_POWERED", "UNDERPOWERED"}


class R705Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        lb_ok = all(d["results"]["LB"][k]["p_right"] < 0.01 for k in ("primary", "S1", "S2"))
        self.assertEqual(d["control_pass"], lb_ok)
        la = d["results"]["LA"]["primary"]
        if not lb_ok:
            expected = "CONTROL_FAIL"
        elif la["p_left"] < 0.01:
            expected = "LEFT_EDGE_BIAS"
        elif la["p_right"] < 0.01:
            expected = "RIGHT_EDGE_BIAS"
        elif d["power"]["power"] >= 0.80:
            expected = "NO_EDGE_BIAS_POWERED"
        else:
            expected = "UNDERPOWERED"
        self.assertEqual(d["verdict"], expected)

    def test_statistics_are_consistent(self):
        import math
        for script in ("LA", "LB"):
            for kind in ("primary", "S1", "S2"):
                r = self.data["results"][script][kind]
                self.assertAlmostEqual(r["rho"], math.log((r["right"] + 0.5) / (r["left"] + 0.5)), places=12)
                self.assertAlmostEqual(r["delta"], r["rho"] - r["null_rho_mean"], places=12)
                self.assertEqual(r["incomplete_surrogates"], 0, f"{script}/{kind}")
        self.assertEqual(self.data["power"]["detected"], round(self.data["power"]["power"] * self.data["power"]["samples"]))

    def test_results_file(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)
        self.assertIn("DISCLOSURE", text)


if __name__ == "__main__":
    unittest.main()
