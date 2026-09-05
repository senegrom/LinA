"""Structural checks for the committed R697 outputs (no regeneration)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r697" / "bridge_masked_recovery.json"
APPLY_PATH = ROOT / "reports" / "r697" / "numbered_sign_hypotheses.tsv"
RESULTS_PATH = ROOT / "analysis" / "r697_bridge_masked_recovery_results.txt"
DECISIONS = {"PROVISIONAL_VALUE_HYPOTHESIS", "VALUE_LEAN_UNCALIBRATED", "ABSTAIN_NO_OR_CONFLICTING_MATCHES", "ABSTAIN_DISAGREEMENT"}


class R697Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_follows_control(self):
        d = self.data
        self.assertTrue(re.fullmatch(r"CONTROL_PASS_WITH_\d+_HYPOTHESES|CONTROL_PASS_ALL_ABSTAIN|CONTROL_FAIL", d["verdict"]))
        c = d["control"]
        self.assertEqual(d["verdict"] == "CONTROL_FAIL", not c["pass"])
        n_hyp = d["application"]["decisions"].get("PROVISIONAL_VALUE_HYPOTHESIS", 0)
        if c["pass"]:
            self.assertEqual(d["verdict"], f"CONTROL_PASS_WITH_{n_hyp}_HYPOTHESES" if n_hyp else "CONTROL_PASS_ALL_ABSTAIN")
        else:
            self.assertEqual(n_hyp, 0)

    def test_application_rows(self):
        rows = APPLY_PATH.read_text(encoding="utf-8").splitlines()[1:]
        self.assertEqual(len(rows), self.data["application"]["words"])
        for r in rows:
            cells = r.split("\t")
            self.assertIn(cells[8], DECISIONS)
            self.assertTrue(cells[1].startswith("*") or cells[1][-1].isdigit(), cells[1])
            if cells[8] == "PROVISIONAL_VALUE_HYPOTHESIS":
                self.assertGreaterEqual(int(cells[5]), 2)

    def test_control_numbers(self):
        c = self.data["control"]
        self.assertGreater(c["cases"], 0)
        self.assertLessEqual(c["with_two_agreeing"], c["with_match"])
        for cell in c["cells"].values():
            if cell["accuracy"] is not None:
                self.assertGreaterEqual(cell["accuracy"], 0.0)
                self.assertLessEqual(cell["accuracy"], 1.0)
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)


if __name__ == "__main__":
    unittest.main()
