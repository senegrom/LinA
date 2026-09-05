"""Structural checks for the committed R699 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r699" / "formant_geography.json"
RESULTS_PATH = ROOT / "analysis" / "r699_formant_geography_results.txt"
ALLOWED = {"KNOSSOS_GRADIENT_SUPPORTED", "NO_GEOGRAPHIC_GRADIENT", "INDETERMINATE"}


class R699Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        e, ne = d["results"]["entry_initial"], d["results"]["non_entry_initial"]
        if e["difference"] > 0 and e["p"] < 0.01 and ne["p"] >= 0.05:
            self.assertEqual(d["verdict"], "KNOSSOS_GRADIENT_SUPPORTED")
        elif e["p"] >= 0.20:
            self.assertEqual(d["verdict"], "NO_GEOGRAPHIC_GRADIENT")
        else:
            self.assertEqual(d["verdict"], "INDETERMINATE")

    def test_census_and_ranges(self):
        c = self.data["census"]
        self.assertGreater(c["kn_only"], 50)
        self.assertGreater(c["mainland_only"], 50)
        for r in self.data["results"].values():
            self.assertGreater(r["p"], 0.0)
            self.assertLessEqual(r["p"], 1.0)
            self.assertAlmostEqual(r["difference"], r["share_kn"] - r["share_mainland"], places=9)
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)


if __name__ == "__main__":
    unittest.main()
