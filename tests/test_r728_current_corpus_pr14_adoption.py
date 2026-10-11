"""R728: PR #14's reading corrections adopted into the current corpus. The layer before the adoption rebuilds byte for
byte; the adoption touches exactly R728's records (and annotates MA 4a); the recorded KU-RO / KI-RO outcomes, the
R711-R714 values and R727's re-run agree with the committed reports; every reader of the current corpus is accounted
for. The sandbox and R727 re-runs are not repeated here."""
import hashlib
import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r728"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R728CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r728_adoption_test", "analysis/r728_current_corpus_pr14_adoption.py")
        cls.r710 = _load("r710_for_r728_test", "analysis/r710_current_corpus.py")
        cls.data = json.loads((REPORT / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        cls.before = cls.r710.build(with_r728=False)[1]

    def test_pre_r728_layer_rebuilds_byte_for_byte(self):
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R728_SHA)

    def test_adoption_touches_exactly_r728s_records(self):
        self.assertEqual(self.data["changed_records"], sorted(self.r710.r728.TEXT))
        self.assertEqual(self.data["annotated_records"], sorted(set(self.r710.r728.TEXT) | {"MA4a"}))
        manifest = json.loads(self.mod.MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(self.data["corrections_F"], manifest["corrections"]["F"])
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.sha(self.mod.CURRENT))
        self.assertEqual(manifest["outputs"]["linear_a_current.json"], self.mod.sha(self.mod.CURRENT))

    def test_kuro_outcomes(self):
        runs = self.data["kuro_kiro_runs"]
        for rnd in ("r397", "r459", "r533", "r558"):
            self.assertEqual(runs[rnd]["pre_r728"], runs[rnd]["current"], rnd)
        self.assertEqual(runs["r459"]["current"]["HT127b"][3], "MISMATCH")   # R716's finding stands
        self.assertEqual(runs["r397"]["current"]["closure"], ["60.9", "14", "23"])
        diff = self.data["kuro_kiro_results_diff"]
        self.assertEqual(sorted(diff), sorted(r for r, same in self.data["kuro_kiro_results_identical_pre_vs_current"]
                                              .items() if not same))
        for rnd, d in diff.items():                    # one count line at most (R558: HT W 231d-f's 'None' tokens)
            self.assertLessEqual(len(d["after"]), 1, rnd)

    def test_r711_to_r714_values_are_the_committed_ones(self):
        r711 = json.loads((ROOT / "reports" / "r711" / "current_corpus_reruns.json").read_text(encoding="utf-8"))
        r712 = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
        r714 = json.loads((ROOT / "reports" / "r714" / "inventory.json").read_text(encoding="utf-8"))
        self.assertEqual(self.data["r711"]["verdict"][1], r711["verdict"])
        self.assertEqual(self.data["r712"]["verdict"][1], r712["verdict"])
        self.assertEqual(r711["input_hashes"]["current"], self.data["layer_sha256"]["current"])
        self.assertEqual(r712["input_hashes"]["current"], self.data["layer_sha256"]["current"])
        now = {r["id"]: r for r in r712["rows"]}
        for cid, m in self.data["r712"]["claims_moved"].items():
            self.assertEqual(m["status"][1], now[cid]["status"], cid)
            self.assertEqual(m["current"][1], now[cid]["current"], cid)
        self.assertEqual(self.data["r714"]["important_results_that_hold"][1], r714["important_results_that_hold"])
        self.assertEqual(r714["corrections_refreshed_by"], "r728")

    def test_r727_rerun(self):
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        self.assertTrue(cmp["linear_a_free_arms_reproduce"])
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        self.assertEqual(cmp["verdict_A"][1], rep["verdict_A"])
        self.assertEqual(cmp["verdict_B"][1], rep["verdict_B"])
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.text_sha(self.mod.CURRENT))
        old = json.loads(self.mod.R727_REPORT.read_text(encoding="utf-8"))
        self.assertEqual(cmp["verdict_A"][0], old["verdict_A"])
        self.assertEqual(rep["local_inputs"]["registered_linear_a_pin"],
                         old["local_inputs"]["repository_lf"][self.mod.LA_PIN])
        text = (REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8")   # R727's licensing boundary
        self.assertIsNone(re.search("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]", text))
        self.assertIsNone(re.search(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])", text))
        self.assertIsNone(re.search(r"\bAB\d\d\b", text))

    def test_rescore_recorded(self):
        resc = self.data["rescore"]
        self.assertIsNotNone(resc)
        self.assertEqual(sorted(resc["gold_changed"]), ["PE1", "SYZa2"])        # the held-out documents F touches
        for tag in self.mod.TAGS:
            self.assertEqual(resc["readers"][tag]["baseline"].keys(), resc["readers"][tag]["current"].keys())

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        cons = self.mod.consumers()
        self.assertEqual(cons["unclassified"], [])
        self.assertEqual(cons["classified_not_found"], [])
        self.assertEqual(cons["found"], self.data["consumers"]["found"])

    def test_recorded_inputs(self):
        for name, digest in self.data["input_hashes"].items():
            path = {"before_r728.json": REPORT / "before_r728.json", "manifest": self.mod.MANIFEST,
                    "r728_module": ROOT / "analysis" / "r728_pr14_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
