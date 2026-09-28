"""R723: the morphology negatives, positive-controlled. The script that ran is the one registered in 666b318 and the
instruments are the committed R625/R627; the summary and the results file follow from the committed draws; the loader's
two changes behave as documented. The Linear B source is a local research copy, so the draws themselves are not
re-run here."""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "analysis/r723_morphology_positive_controls.py"
REGISTERED_SHA256_LF = "2eb0ddcf32047f9102538150306ad21b28cabf884d013ce33fd09979496c7dea"   # as committed in 666b318


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _lf_sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


class R723MorphologyPositiveControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r723_test", SCRIPT)
        cls.data = json.loads((ROOT / "reports" / "r723" / "morphology_positive_controls.json").read_text(encoding="utf-8"))

    def test_script_is_the_registered_one(self):
        self.assertEqual(_lf_sha(SCRIPT), REGISTERED_SHA256_LF)

    def test_instruments_unchanged(self):
        for rel, digest in self.data["instrument_sha256_lf"].items():
            self.assertEqual(_lf_sha(rel), digest, rel)

    def test_fidelity_and_size(self):
        fid = self.data["fidelity"]
        self.assertTrue(fid["r625_reproduced"])
        self.assertTrue(fid["r627_reproduced"])
        self.assertEqual((fid["r625_rows"], fid["r627_rows"]), (54, 100))
        self.assertEqual(self.data["target_eligible_occurrences"], 1305)
        self.assertEqual(len(self.data["draws"]), self.data["replicates"])
        for d in self.data["draws"]:
            self.assertGreaterEqual(d["sample"]["eligible_occurrences"], 1305)
            self.assertLess(d["sample"]["eligible_occurrences"], 1305 + 60)   # one document's overshoot at most

    def test_summary_and_results_follow_from_draws(self):
        self.assertEqual(self.mod.summarise(self.data["draws"]), self.data["summary"])
        text = (ROOT / "analysis" / "r723_morphology_positive_controls_results.txt").read_text(encoding="utf-8")
        self.assertEqual(self.mod.render(self.data), text.replace("\r\n", "\n"))

    def test_verdict_rule(self):
        for inst in ("r625", "r627"):
            s = self.data["summary"][inst]
            self.assertEqual(s["verdict"], "POWERED" if s["power_truth"] >= 0.8 else "UNPOWERED")
        self.assertEqual(self.data["truth_set"], ["QE", "DE", "PI", "SI", "I"])

    def test_loader_changes(self):
        clean = self.mod.clean_word
        self.assertIsNone(clean("ko-no-"))
        self.assertIsNone(clean("-jo"))
        self.assertEqual(clean("*56-ko-we"), "*056-ko-we")
        self.assertEqual(clean("da-*22-to"), "da-*022-to")
        self.assertEqual(clean("*146"), "*146")          # a logogram, not in a word: untouched
        self.assertEqual(clean("e-ri-ta-ri-jo"), "e-ri-ta-ri-jo")

    def test_no_linear_b_text_in_report(self):
        """Only counts, sign labels and statistics are written: no Linear B word form."""
        blob = json.dumps(self.data)
        for word in ("e-ri-ta-ri-jo", "ko-no-so", "pa-ro", "E-RI-TA-RI-JO", "PA-RO"):
            self.assertNotIn(word, blob)


if __name__ == "__main__":
    unittest.main()
