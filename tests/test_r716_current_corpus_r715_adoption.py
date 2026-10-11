"""R716: R715's errata adopted into the current corpus. The layer before the adoption rebuilds byte for byte; the
adoption touches exactly R715's records; the recorded KU-RO / KI-RO outcomes and the R711-R713 verdicts agree with the
committed reports. The sandbox re-runs are not repeated here. Since R728 added step F, R716's own layer is R710's build
without step F (it rebuilds byte for byte), and its R711-R713 values are those R728 found before regenerating them
(reports/r728/before_r728.json)."""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r716"
BEFORE_R728 = ROOT / "reports" / "r728" / "before_r728.json"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R716CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r716_test", "analysis/r716_current_corpus_r715_adoption.py")
        cls.r710 = _load("r710_for_r716_test", "analysis/r710_current_corpus.py")
        cls.r715 = _load("r715_for_r716_test", "analysis/r715_reader_collation_errata.py")
        cls.data = json.loads((REPORT / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        cls.before_r728 = json.loads(BEFORE_R728.read_text(encoding="utf-8"))

    def test_pre_r716_layer_rebuilds_byte_for_byte(self):
        before = self.r710.build(with_r715=False, with_r728=False)[1]
        text = self.mod.layer_text(before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R716_SHA)

    def test_adoption_touches_exactly_r715s_records(self):
        expected = sorted(set(self.r715.ERASED_LIVE) | set(self.r715.NUMERAL_MISREAD))
        self.assertEqual(self.data["changed_records"], expected)
        manifest = json.loads(self.mod.MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(self.data["corrections_E"], manifest["corrections"]["E"])
        layer = self.mod.layer_text(self.r710.build(with_r728=False)[1]).encode("utf-8")   # R716's layer, rebuilt
        self.assertEqual(hashlib.sha256(layer).hexdigest(), self.mod.POST_R716_SHA)
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R716_SHA)

    def test_kuro_outcomes(self):
        r459 = self.data["kuro_kiro_runs"]["r459"]
        self.assertEqual(r459["pre_r716"]["HT127b"][3], "NEAR-FRAC")       # 292 (erased entry live) vs 291
        self.assertEqual(r459["current"]["HT127b"][3], "MISMATCH")         # 278 vs 292: the total counts the erasure
        self.assertEqual(r459["current"]["HT127b"][:3], ["278", "292", "-14"])
        self.assertEqual(self.data["kuro_kiro_runs"]["r558"]["current"]["HT34_kiro"], ["30"])
        for tag in ("baseline", "pre_r716", "current"):                     # R533's tiers do not move
            self.assertEqual(self.data["kuro_kiro_runs"]["r533"][tag]["kiro_median"][1], "1.00")

    def test_r711_to_r713_verdicts_are_the_committed_ones(self):
        """R716's values are those R711-R713 committed until R728 regenerated them on its own layer."""
        prev = self.before_r728
        self.assertEqual(self.data["r711"]["verdict"][1], prev["r711"]["verdict"])
        self.assertEqual(self.data["r712"]["verdict"][1], prev["r712"]["verdict"])
        for cid, m in self.data["r712"]["claims_moved"].items():
            self.assertEqual(m["status"][1], prev["r712"]["claims"][cid]["status"], cid)
            self.assertEqual(m["current"][1], prev["r712"]["claims"][cid]["current"], cid)

    def test_recorded_inputs(self):
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R716 / R717 left it, before R728 regenerated it
                self.assertEqual(self.before_r728["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r716.json": REPORT / "before_r716.json",
                    "r715_module": ROOT / "analysis" / "r715_reader_collation_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
