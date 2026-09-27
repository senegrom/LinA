"""R718: the affiliation nulls, positive-controlled. The restored procedures reproduce their printed Linear A numbers;
the spelling rules give the Linear B forms the orthography predicts; the committed report is what the round computes;
none of the three procedures reaches the power bar."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R718AffiliationNullControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r718_test", "analysis/r718_affiliation_null_controls.py")
        cls.data = json.loads((ROOT / "reports" / "r718" / "affiliation_null_controls.json").read_text(encoding="utf-8"))

    def test_spelling_rules(self):
        for greek, lb in (("pater", "PA-TE"), ("leukos", "RE-U-KO"), ("schoinos", "KO-NO"), ("anemos", "A-NE-MO"),
                          ("eruthros", "E-RU-TO-RO"), ("palaios", "PA-RA-JO"), ("xanthos", "KA-SA-TO"),
                          ("sperma", "PE-MA"), ("anthropos", "A-TO-RO-PO")):
            self.assertEqual(self.mod.lb_spelling(greek), lb, greek)

    def test_report_reproduces(self):
        self.assertEqual(self.mod.compute(), self.data)

    def test_fidelity_matches_printed_numbers(self):
        fid, rep = self.data["fidelity"], self.data["reported"]
        self.assertEqual(fid["all"], {k: list(v) for k, v in rep["swadesh_all"].items()})
        self.assertEqual(fid["3plus"], {k: list(v) for k, v in rep["swadesh_3plus"].items()})
        self.assertEqual((fid["sct_valid"], fid["sct_nontrivial"]), (21, 0))
        self.assertEqual(fid["r317"][2], "FAIL")

    def test_verdicts(self):
        self.assertEqual(set(self.data["verdicts"].values()), {"UNPOWERED"})
        self.assertLess(self.data["swadesh_control"]["3plus"]["p"], 0.05)     # the full lexicon does detect it
        self.assertEqual(self.data["sct_full_pool"], 0)                          # even 64 true pairs give none
        self.assertEqual(self.data["excludes"]["r317_p_as_irregular_if_as_close"], 0.0)


if __name__ == "__main__":
    unittest.main()
