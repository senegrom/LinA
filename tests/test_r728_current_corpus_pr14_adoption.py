"""R728: PR #14's reading corrections adopted into the current corpus. The layer before the adoption rebuilds byte for
byte; the adoption touches exactly R728's records (and annotates MA 4a); the recorded KU-RO / KI-RO outcomes, the
R711-R714 values and R727's re-run agree with the committed reports; every reader of the current corpus is accounted
for. The sandbox and R727 re-runs are not repeated here. Since R729 added step G, R728's own layer is R710's build
without step G (it rebuilds byte for byte), and its R711-R714 values are those R729 found before regenerating them
(reports/r729/before_r729.json)."""
import hashlib
import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# R742's scripts (its errata module, its claims script and its adoption), which read the layer and are classified
# by R742's adoption round: taken out of the scan here
R742_SCRIPTS = {"analysis/r742_metadata_errata.py", "analysis/r742_claims_examined.py",
                "analysis/r742_current_corpus_adoption.py"}
# R743's scripts (its errata module and its adoption), classified by R743's adoption round: taken out too
R743_SCRIPTS = {"analysis/r743_petras_first_edition_errata.py", "analysis/r743_current_corpus_adoption.py"}
# R744's two scripts (its dating table and its test of the commodity mix by date) read the layer as R743 left it;
# R746's adoption round classifies them: taken out of the scan here
R744_SCRIPTS = {"analysis/r744_dating_table.py", "analysis/r744_commodity_mix_by_date.py"}
# R745's script (the synopsis on computed quantities) reads the layer as R743 left it, through R712's sandbox and,
# for R525 under parser L, directly; R746's adoption round classifies it: taken out of the scan here
R745_SCRIPTS = {"analysis/r745_synopsis_on_computed_quantities.py"}
# R746's scripts (its errata module and its adoption), classified by R746's adoption round: taken out too
R746_SCRIPTS = {"analysis/r746_dates_sites_phaistos_errata.py", "analysis/r746_current_corpus_adoption.py"}
REPORT = ROOT / "reports" / "r728"
# R733 (a registered round) names the current corpus's path only to read R731's and R732's layers from git blobs
# at pinned revisions: it reads no current corpus and has no adoption round of its own to classify it.
NOT_CONSUMERS = {"analysis/r733_r525_notation_retest.py"}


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
        cls.layer = cls.r710.build(with_r729=False)[1]                       # R728's layer, rebuilt
        cls.prev = json.loads((ROOT / "reports" / "r729" / "before_r729.json").read_text(encoding="utf-8"))

    def test_pre_r728_layer_rebuilds_byte_for_byte(self):
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R728_SHA)

    def test_adoption_touches_exactly_r728s_records(self):
        self.assertEqual(self.data["changed_records"], sorted(self.r710.r728.TEXT))
        self.assertEqual(self.data["annotated_records"], sorted(set(self.r710.r728.TEXT) | {"MA4a"}))
        self.assertEqual(self.data["corrections_F"], self.prev["layer"]["corrections"]["F"])
        text = self.mod.layer_text(self.layer).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.POST_R728_SHA)
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R728_SHA)
        self.assertEqual(self.prev["layer"]["sha256"], self.mod.POST_R728_SHA)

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
        """R728's values are those R711-R714 committed until R729 regenerated them on its own layer."""
        prev = self.prev
        self.assertEqual(self.data["r711"]["verdict"][1], prev["r711"]["verdict"])
        self.assertEqual(self.data["r712"]["verdict"][1], prev["r712"]["verdict"])
        for cid, m in self.data["r712"]["claims_moved"].items():
            self.assertEqual(m["status"][1], prev["r712"]["claims"][cid]["status"], cid)
            self.assertEqual(m["current"][1], prev["r712"]["claims"][cid]["current"], cid)
        self.assertEqual(self.data["r714"]["important_results_that_hold"][1], prev["r714"]["important_results_that_hold"])
        self.assertEqual(prev["r714"]["corrections_refreshed_by"], "r728")

    def test_r727_rerun(self):
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        self.assertTrue(cmp["linear_a_free_arms_reproduce"])
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        self.assertEqual(cmp["verdict_A"][1], rep["verdict_A"])
        self.assertEqual(cmp["verdict_B"][1], rep["verdict_B"])
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.POST_R728_SHA)   # R728's layer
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
        """R728's readers, and the scripts R729-R741 added (classified by their adoption rounds,
        R736's census by R737's, R739's by R740's, R741's by R741's); R733's is none."""
        cons = self.mod.consumers()
        r729 = _load("r729_adoption_for_r728_test", "analysis/r729_current_corpus_adoption.py")
        r730 = _load("r730_adoption_for_r728_test", "analysis/r730_current_corpus_adoption.py")
        r731 = _load("r731_adoption_for_r728_test", "analysis/r731_current_corpus_adoption.py")
        r732 = _load("r732_adoption_for_r728_test", "analysis/r732_current_corpus_adoption.py")
        r734 = _load("r734_adoption_for_r728_test", "analysis/r734_current_corpus_adoption.py")
        r735 = _load("r735_adoption_for_r728_test", "analysis/r735_current_corpus_adoption.py")
        r737 = _load("r737_adoption_for_r728_test", "analysis/r737_current_corpus_adoption.py")
        r738 = _load("r738_adoption_for_r728_test", "analysis/r738_current_corpus_adoption.py")
        r740 = _load("r740_adoption_for_r728_test", "analysis/r740_current_corpus_adoption.py")
        r741 = _load("r741_adoption_for_r728_test", "analysis/r741_current_corpus_adoption.py")
        new = ((set(r729.CONSUMERS) | set(r730.CONSUMERS) | set(r731.CONSUMERS) | set(r732.CONSUMERS)
                | set(r734.CONSUMERS) | set(r735.CONSUMERS) | set(r737.CONSUMERS) | set(r738.CONSUMERS)
                | set(r740.CONSUMERS) | set(r741.CONSUMERS))
               - set(self.mod.CONSUMERS))
        new |= NOT_CONSUMERS | R742_SCRIPTS | R743_SCRIPTS | R744_SCRIPTS | R745_SCRIPTS | R746_SCRIPTS
        self.assertEqual(set(cons["unclassified"]) - new, set())
        self.assertEqual(cons["classified_not_found"], [])
        self.assertEqual(sorted(set(cons["found"]) - new), self.data["consumers"]["found"])

    def test_recorded_inputs(self):
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R728 left it, before R729 regenerated it
                self.assertEqual(self.prev["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r728.json": REPORT / "before_r728.json",
                    "r728_module": ROOT / "analysis" / "r728_pr14_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
