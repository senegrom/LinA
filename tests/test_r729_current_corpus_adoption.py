"""R729: what R728 left open, adopted into the current corpus. The layer before the adoption and its change log rebuild
byte for byte; the adoption changes the text of exactly step G's records and the annotations of exactly R729's records;
the change log moves only by G rows and the step H rows of G records; the recorded KU-RO / KI-RO outcomes, the
R711-R714 values and R727's re-run agree with the committed reports; the results files' differences are recorded line by
line; every reader of the current corpus is accounted for, and none of the scripts run on it names translatedWords; the
snapshot of the values before this round reproduces from git. The sandbox and R727 re-runs are not repeated here.
Since R730 added step G2, R729's own layer is R710's build without step G2 (it rebuilds byte for byte), and its R711-R714
values and manifest are those R730 found before regenerating them (reports/r730/before_r730.json)."""
import hashlib
import importlib.util
import json
import re
import subprocess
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
REPORT = ROOT / "reports" / "r729"
# R733 (a registered round) names the current corpus's path only to read R731's and R732's layers from git blobs
# at pinned revisions: it reads no current corpus and has no adoption round of its own to classify it.
NOT_CONSUMERS = {"analysis/r733_r525_notation_retest.py"}


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R729CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r729_adoption_test", "analysis/r729_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r729_adoption_test", "analysis/r710_current_corpus.py")
        cls.data = json.loads((REPORT / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        cls.prev = json.loads((REPORT / "before_r729.json").read_text(encoding="utf-8"))
        cls.prev730 = json.loads((ROOT / "reports" / "r730" / "before_r730.json").read_text(encoding="utf-8"))
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r729=False)
        cls.layer = cls.r710.build(with_r730=False)[1]                        # R729's layer, rebuilt

    def test_pre_r729_layer_and_change_log_rebuild_byte_for_byte(self):
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R729_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R729_LOG_SHA)
        self.assertEqual(self.prev["layer"]["sha256"], self.mod.PRE_R729_SHA)

    def test_adoption_touches_exactly_r729s_records(self):
        r729 = self.r710.r729
        self.assertEqual(self.data["changed_records"], sorted(r729.TEXT))
        expected = set(r729.TEXT) | set(r729.OPEN_VARIANTS) | set(r729.VARIANT_NOTES) | set(r729.RESOLVED_VARIANTS) \
            | {r for rids in r729.VARIANT_RECORDS.values() for r in rids}
        self.assertEqual(self.data["annotated_records"], sorted(expected))
        self.assertEqual(len(self.data["annotated_records"]), 22)
        manifest = self.prev730["layer"]                       # the manifest as R729 left it, before R730
        self.assertEqual(self.data["corrections_G"], manifest["corrections"]["G"])
        self.assertEqual(self.data["corrections_H"], manifest["corrections"]["H"])
        self.assertEqual(self.data["corrections_H"], self.prev["layer"]["corrections"]["H"])      # 710, as before
        text = self.mod.layer_text(self.layer).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.POST_R729_SHA)
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R729_SHA)
        self.assertEqual(manifest["sha256"], self.mod.POST_R729_SHA)
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]),
                         (manifest["open_variant_records"], manifest["resolved_variant_records"]))

    def test_change_log_moves_only_by_step_g(self):
        inv = self.data["changelog_invariant"]
        self.assertTrue(inv["holds"])
        for row in inv["gained_not_G"] + inv["lost"]:
            self.assertEqual(row[1], "H", row)
            self.assertIn(row[0], self.r710.r729.TEXT, row)

    def test_kuro_outcomes(self):
        runs = self.data["kuro_kiro_runs"]
        for rnd in ("r397", "r459", "r533", "r558"):
            self.assertEqual(runs[rnd]["pre_r729"], runs[rnd]["current"], rnd)
        self.assertEqual(runs["r459"]["current"]["HT127b"][3], "MISMATCH")   # R716's finding stands
        self.assertEqual(runs["r397"]["current"]["closure"], ["60.9", "14", "23"])
        diff = self.data["kuro_kiro_results_diff"]
        self.assertEqual(sorted(diff), sorted(r for r, same in self.data["kuro_kiro_results_identical_pre_vs_current"]
                                              .items() if not same))
        for rnd, d in diff.items():                           # every differing line is recorded, aligned
            self.assertEqual(d["removed"], sum(len(b["before"]) for b in d["blocks"]), rnd)
            self.assertEqual(d["added"], sum(len(b["after"]) for b in d["blocks"]), rnd)
            self.assertTrue(all(b["op"] in ("replace", "insert", "delete") for b in d["blocks"]), rnd)
        head = "SA-RA2 vs KU-RO n=15 vs 28 med 10.0 vs 90.2 z=-3.02 p_perm="      # R533's inputs for this test
        pairs = [(x, y) for b in diff["r533"]["blocks"] for x, y in zip(b["before"], b["after"])
                 if " ".join(x.split()).startswith(head)]
        self.assertEqual(len(pairs), 1)
        self.assertTrue(" ".join(pairs[0][1].split()).startswith(head))      # the same inputs, and yet its p moves:
        self.assertNotEqual(pairs[0][0], pairs[0][1])                         # R533's one seeded stream shifted

    def test_no_script_run_on_the_current_corpus_reads_translated_words(self):
        rec = self.data["translated_words_readers"]
        self.assertEqual(rec, self.mod.translated_words_readers())
        self.assertEqual((rec["read_translatedWords"], rec["missing"]), ({}, []))
        self.assertEqual(rec["n_scripts"], len(rec["scripts"]))

    def test_r711_to_r714_values_are_the_committed_ones(self):
        """R729's values are those R711-R714 committed until R730 regenerated them on its own layer."""
        prev = self.prev730
        self.assertEqual(self.data["r711"]["verdict"], [self.prev["r711"]["verdict"], prev["r711"]["verdict"]])
        self.assertEqual(self.data["r712"]["verdict"], [self.prev["r712"]["verdict"], prev["r712"]["verdict"]])
        self.assertEqual(prev["layer"]["sha256"], self.data["layer_sha256"]["current"])
        for cid, m in self.data["r712"]["claims_moved"].items():
            self.assertEqual(m["status"][1], prev["r712"]["claims"][cid]["status"], cid)
            self.assertEqual(m["current"][1], prev["r712"]["claims"][cid]["current"], cid)
        self.assertEqual(self.data["r714"]["important_results_that_hold"][1], prev["r714"]["important_results_that_hold"])
        self.assertEqual(prev["r714"]["corrections_refreshed_by"], "r729")

    def test_r727_rerun(self):
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        old = json.loads(self.mod.R727_REPORT.read_text(encoding="utf-8"))
        r728 = json.loads(self.mod.R728_R727.read_text(encoding="utf-8"))
        for name, ref in (("vs_registered", old), ("vs_r728_rerun", r728)):
            c = cmp[name]
            self.assertTrue(c["linear_a_free_arms_reproduce"], name)
            self.assertEqual(c["verdict_A"], [ref["verdict_A"], rep["verdict_A"]], name)
            self.assertEqual(c["verdict_B"], [ref["verdict_B"], rep["verdict_B"]], name)
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.POST_R729_SHA)  # R729's layer
        self.assertEqual(rep["local_inputs"]["registered_linear_a_pin"],
                         old["local_inputs"]["repository_lf"][self.mod.LA_PIN])
        text = (REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8")   # R727's licensing boundary
        self.assertIsNone(re.search("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]", text))
        self.assertIsNone(re.search(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])", text))
        self.assertIsNone(re.search(r"\bAB\d\d\b", text))

    def test_rescore_recorded(self):
        resc = self.data["rescore"]
        self.assertIsNotNone(resc)
        self.assertEqual(resc["gold_changed"], {})            # step G touches no held-out document's text
        for tag in self.mod.TAGS:
            self.assertEqual(resc["readers"][tag]["pre_r729"], resc["readers"][tag]["current"], tag)

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        """R729's readers, and the scripts R730-R741 added (classified by their adoption rounds,
        R736's census by R737's, R739's by R740's, R741's by R741's); R733's is none."""
        cons = self.mod.consumers()
        r730 = _load("r730_adoption_for_r729_test", "analysis/r730_current_corpus_adoption.py")
        r731 = _load("r731_adoption_for_r729_test", "analysis/r731_current_corpus_adoption.py")
        r732 = _load("r732_adoption_for_r729_test", "analysis/r732_current_corpus_adoption.py")
        r734 = _load("r734_adoption_for_r729_test", "analysis/r734_current_corpus_adoption.py")
        r735 = _load("r735_adoption_for_r729_test", "analysis/r735_current_corpus_adoption.py")
        r737 = _load("r737_adoption_for_r729_test", "analysis/r737_current_corpus_adoption.py")
        r738 = _load("r738_adoption_for_r729_test", "analysis/r738_current_corpus_adoption.py")
        r740 = _load("r740_adoption_for_r729_test", "analysis/r740_current_corpus_adoption.py")
        r741 = _load("r741_adoption_for_r729_test", "analysis/r741_current_corpus_adoption.py")
        new = ((set(r730.CONSUMERS) | set(r731.CONSUMERS) | set(r732.CONSUMERS) | set(r734.CONSUMERS)
                | set(r735.CONSUMERS) | set(r737.CONSUMERS) | set(r738.CONSUMERS) | set(r740.CONSUMERS)
                | set(r741.CONSUMERS))
               - set(self.mod.CONSUMERS))
        new |= NOT_CONSUMERS | R742_SCRIPTS | R743_SCRIPTS | R744_SCRIPTS | R745_SCRIPTS | R746_SCRIPTS
        self.assertEqual(set(cons["unclassified"]) - new, set())
        self.assertEqual(cons["classified_not_found"], [])
        self.assertEqual(sorted(set(cons["found"]) - new), self.data["consumers"]["found"])

    def test_snapshot_before_reproduces_from_git(self):
        try:
            snap = self.mod.snapshot_before(self.mod.SNAPSHOT_REV)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        self.assertEqual(snap, self.prev)

    def test_recorded_inputs(self):
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R729 left it, before R730 regenerated it
                self.assertEqual(self.prev730["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r729.json": REPORT / "before_r729.json",
                    "r729_module": ROOT / "analysis" / "r729_open_items_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
