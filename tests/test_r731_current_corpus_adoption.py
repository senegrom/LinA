"""R731: the leads R730 left open, adopted into the current corpus. The layer before the adoption and its change log
rebuild byte for byte; the text moves in exactly step T's and G3's records and the records whose step H rows change; the
change log moves only by T, G3 and H rows, every lost H row explained; the annotations move only where R731 changes
them, and a record that loses its 'r710' key equals the baseline; every reader of the current corpus is accounted for;
the snapshot of the values before this round reproduces from git. The adoption's report
(reports/r731/current_corpus_adoption.json) must exist and its results file must be the real transcript, not a
placeholder: the word census, R717's TY 2 check, the recorded KU-RO / KI-RO outcomes, the R711-R714 values, R727's
re-run and the rescoring agree with the committed reports, and none of the scripts run on the current corpus names
translatedWords; the two post-hoc test layers rebuild byte for byte, each differs from its neighbour in exactly the
tokens it should (step H's withheld marks; the restoration forms), and the recorded sources of the moves stand. The
sandbox and R727 re-runs are not repeated here.
Since R732 added step G4 and edge marks to step H, R731's own layer is R710's build without R732 (it rebuilds byte for
byte), and its R711-R714 values and manifest are those R732 found before regenerating them
(reports/r732/before_r732.json)."""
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
REPORT = ROOT / "reports" / "r731"
# R733 (a registered round) names the current corpus's path only to read R731's and R732's layers from git blobs
# at pinned revisions: it reads no current corpus and has no adoption round of its own to classify it.
NOT_CONSUMERS = {"analysis/r733_r525_notation_retest.py"}
ADOPTION = REPORT / "current_corpus_adoption.json"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R731CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r731_adoption_test", "analysis/r731_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r731_adoption_test", "analysis/r710_current_corpus.py")
        cls.prev = json.loads((REPORT / "before_r731.json").read_text(encoding="utf-8"))
        cls.prev732 = json.loads((ROOT / "reports" / "r732" / "before_r732.json").read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8"))     # the adoption has run: its report is committed
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r731=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build(with_r732=False)          # R731's layer (R732 came later)
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r710.r731)

    def need_report(self):
        self.assertIsNotNone(self.data)

    def test_results_file_is_the_transcript_not_a_placeholder(self):
        text = (ROOT / "analysis" / "r731_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        self.assertFalse(text.lstrip().upper().startswith("PLACEHOLDER"))
        self.assertIn("R731 -- THE LEADS R730 LEFT OPEN, ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES", text)
        self.assertIn("R727     repository benchmark pairs against R730's layer", text)
        self.assertIn("SOURCES  (post hoc): where the moves come from.", text)

    def test_pre_r731_layer_and_change_log_rebuild_byte_for_byte(self):
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R731_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R731_LOG_SHA)
        self.assertEqual(self.prev["layer"]["sha256"], self.mod.PRE_R731_SHA)
        self.assertEqual(self.prev["layer"]["changelog_sha256"], self.mod.PRE_R731_LOG_SHA)

    def test_text_annotations_and_change_log_move_as_expected(self):
        inv, r731 = self.inv, self.r710.r731
        self.assertTrue(inv["text_moves_as_expected"])
        self.assertEqual(len(inv["changed_records"]), 164)
        self.assertLessEqual(set(r731.GLOSSES) | set(r731.TEXT), set(inv["changed_records"]))
        self.assertTrue(inv["annotations_move_as_expected"])
        log = inv["changelog"]
        self.assertTrue(log["holds"])
        self.assertEqual((log["gained_by_class"], log["lost_by_class"]), ({"G3": 46, "H": 44, "T": 72}, {"H": 153}))
        self.assertEqual(self.prev["layer"]["corrections"]["H"] - 153 + 44, 607)
        self.assertEqual(len(inv["r710_key_dropped"]), 30)
        self.assertTrue(inv["r710_key_dropped_equal_baseline"])
        if self.data is not None:
            self.assertEqual(self.data["invariants"], json.loads(json.dumps(inv)))

    def test_adoption_records(self):
        self.need_report()
        manifest = self.prev732["layer"]                       # the manifest as R731 left it, before R732
        self.assertEqual(self.data["changed_records"], self.inv["changed_records"])
        self.assertEqual(self.data["annotated_records"], self.inv["annotated_records"])
        self.assertEqual((self.data["corrections_T"], self.data["corrections_G3"], self.data["corrections_H"]),
                         (manifest["corrections"]["T"], manifest["corrections"]["G3"], manifest["corrections"]["H"]))
        self.assertEqual((self.data["corrections_T"], self.data["corrections_G3"], self.data["corrections_H"]),
                         (72, 46, 607))
        self.assertEqual(self.data["corrections_H_before"], self.prev["layer"]["corrections"]["H"])      # 716
        self.assertEqual(self.data["withheld_h_marks"], 107)
        text = self.mod.layer_text(self.after).encode("utf-8")                     # R731's layer, rebuilt
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.POST_R731_SHA)
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R731_SHA)
        self.assertEqual(manifest["sha256"], self.mod.POST_R731_SHA)
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]),
                         (manifest["open_variant_records"], manifest["resolved_variant_records"]))

    def test_word_census_and_r717(self):
        self.need_report()
        wc = self.data["word_census"]
        self.assertEqual(wc, self.mod.word_census(self.before, self.after))
        for name in ("standard", "r705"):
            self.assertEqual(wc[name]["types_lost"], ["GRA-TI-E", "OLE-*307", "OLE-JA", "OLE-TA"], name)
            self.assertEqual(wc[name]["types_gained"], [], name)
        lex = self.data["r711"]["r705_lexicon_current"][1]       # R711's own R705 run on the new layer agrees
        self.assertEqual([lex["LA_types"], lex["LA_tokens"]], [wc["r705"]["types"][1], wc["r705"]["tokens"][1]])
        self.assertTrue(self.data["r717_ty2"]["current"]["holds"])
        self.assertEqual(self.data["r717_ty2"]["current"], self.mod.r717_ty2(self.after))

    def test_kuro_outcomes(self):
        self.need_report()
        runs = self.data["kuro_kiro_runs"]
        self.assertEqual(runs["r459"]["current"]["HT127b"][3], "MISMATCH")   # R716's finding stands
        diff = self.data["kuro_kiro_results_diff"]
        self.assertEqual(sorted(diff), sorted(r for r, same in self.data["kuro_kiro_results_identical_pre_vs_current"]
                                              .items() if not same))
        for rnd, d in diff.items():                           # every differing line is recorded, aligned
            self.assertEqual(d["removed"], sum(len(b["before"]) for b in d["blocks"]), rnd)
            self.assertEqual(d["added"], sum(len(b["after"]) for b in d["blocks"]), rnd)
            self.assertTrue(all(b["op"] in ("replace", "insert", "delete") for b in d["blocks"]), rnd)

    def test_no_script_run_on_the_current_corpus_reads_translated_words(self):
        self.need_report()
        rec = self.data["translated_words_readers"]
        self.assertEqual(rec, self.mod.translated_words_readers())
        self.assertEqual((rec["read_translatedWords"], rec["missing"]), ({}, []))
        self.assertEqual(rec["n_scripts"], len(rec["scripts"]))

    def test_r711_to_r714_values_are_the_committed_ones(self):
        """R731's values are those R711-R714 committed until R732 regenerated them on its own layer."""
        self.need_report()
        prev = self.prev732
        self.assertEqual(self.data["r711"]["verdict"], [self.prev["r711"]["verdict"], prev["r711"]["verdict"]])
        self.assertEqual(self.data["r712"]["verdict"], [self.prev["r712"]["verdict"], prev["r712"]["verdict"]])
        self.assertEqual(prev["layer"]["sha256"], self.data["layer_sha256"]["current"])
        for cid, m in self.data["r712"]["claims_moved"].items():
            self.assertEqual(m["status"][1], prev["r712"]["claims"][cid]["status"], cid)
            self.assertEqual(m["current"][1], prev["r712"]["claims"][cid]["current"], cid)
        self.assertEqual(self.data["r714"]["important_results_that_hold"][1], prev["r714"]["important_results_that_hold"])
        self.assertEqual(prev["r714"]["corrections_refreshed_by"], "r731")

    def test_sources_of_moves(self):
        """Post hoc: two test layers split R731's change into steps T/G3, the edge brackets and the wide line. The
        second (the new layer with step H's withheld marks put back) differs from the new layer in exactly those tokens;
        the first (steps T and G3 with R710's whole step H) differs from the second in exactly the restoration forms.
        R699's label moves with T/G3; R712's entry count and ladder and R713's ledger with the wide line; R712's formula
        share with the edge brackets; its held-out accuracy and operator expectation with T/G3; R397's changed lines go
        with the wide line, R459's with T/G3."""
        self.need_report()
        s = self.data["sources_of_moves"]
        self.assertEqual((s["path"], s["steps"]), (list(self.mod.PATH), list(self.mod.STEPS)))
        self.assertEqual((s["marks_put_back"], s["restoration_forms"]), (107, 12))
        r731 = self.r710.r731
        wide = self.mod.wide_line_off(self.after, self.after_log.held)
        first = self.mod.r710_step_h(wide, self.after_log.rows,
                                     {rid: rec.get("words") or [] for rid, rec in self.after.items()},
                                     self.r710.mark_damage, (r731.REF_EDGE, r731.REF_SPACE))
        for name, text in (("wide_line_off", wide), ("r710_step_h", first)):
            self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), s["layers_sha256"][name], name)

        def differ(x, y):
            return sorted((rid, i) for rid, rec in x.items()
                          for i, (a, b) in enumerate(zip(rec.get("transliteratedWords") or [],
                                                         y[rid].get("transliteratedWords") or [])) if a != b)
        w_layer, f_layer = json.loads(wide), json.loads(first)
        self.assertEqual(differ(self.after, w_layer), sorted(self.after_log.held))
        self.assertEqual(differ(w_layer, f_layer), sorted((rid, i) for rid, d in r731.RESTORED_SIGNS.items() for i in d))
        self.assertEqual([s["r699"][k]["label"] for k in ("pre_r731", "current")],
                         ["INDETERMINATE", "NO_GEOGRAPHIC_GRADIENT"])
        self.assertEqual(self.mod.steps_of_move(*s["r699"].values()), "T/G3")
        claims = s["r712_claims"]
        self.assertEqual(sorted(claims), sorted(self.data["r712"]["claims_moved"]))
        for cid, key, steps in (("C01", "entries", "wide line"), ("C26", "rho_claimed", "wide line"),
                                ("C15", "formula_pct", "edge brackets"), ("C02", "acc", "T/G3"),
                                ("C25", "expected", "T/G3")):
            self.assertEqual(claims[cid][key]["steps"], steps, (cid, key))
            self.assertEqual(claims[cid][key]["steps"], self.mod.steps_of_move(*claims[cid][key]["values"]))
        self.assertEqual([x["ledger_total"] for x in s["r713_X2"]], [187.0, 187.0, 187.0, 200.0])
        ku = s["kuro_lines"]
        r397, r459 = ku["r397"]["wide_line_off"], ku["r459"]["r710_step_h"]
        self.assertEqual((r397["only_before_on_test"], r397["only_after_on_test"]), (r397["only_before"], 0))
        self.assertEqual((r459["only_before_on_test"], r459["only_after_on_test"]), (0, r459["only_after"]))
        ex = s["r558_exclusions"]                        # R558's glyph-lacuna count goes with the wide line
        self.assertEqual([x["glyph lacuna"] for x in ex], [13, 13, 13, 55])

    def test_r727_rerun(self):
        self.need_report()
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        old = json.loads(self.mod.R727_REPORT.read_text(encoding="utf-8"))
        r730 = json.loads(self.mod.R730_R727.read_text(encoding="utf-8"))
        for name, ref in (("vs_registered", old), ("vs_r730_rerun", r730)):
            c = cmp[name]
            self.assertTrue(c["linear_a_free_arms_reproduce"], name)
            self.assertEqual(c["verdict_A"], [ref["verdict_A"], rep["verdict_A"]], name)
            self.assertEqual(c["verdict_B"], [ref["verdict_B"], rep["verdict_B"]], name)
        # the repository benchmark is the corpus's attested sign pairs: PE Ws's relabel removes TI-E, its only attestation
        self.assertEqual(cmp["repo_pairs_vs_r730_layer"], {"lost": ["TI-E"], "gained": []})
        self.assertEqual(cmp["vs_r730_rerun"]["repo_LA_pairs"], [144, 143])
        self.assertIn("A_LB_to_LA_repo", cmp["vs_r730_rerun"]["arms_moved"])
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.POST_R731_SHA)  # R731's layer
        self.assertEqual(rep["local_inputs"]["registered_linear_a_pin"],
                         old["local_inputs"]["repository_lf"][self.mod.LA_PIN])
        text = (REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8")   # R727's licensing boundary
        self.assertIsNone(re.search("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]", text))
        self.assertIsNone(re.search(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])", text))
        self.assertIsNone(re.search(r"\bAB\d\d\b", text))

    def test_rescore_recorded(self):
        """No held-out document is a record whose gold R731 moves: the restoration forms keep their gold signs
        (tools/signreader/scoring.py), and HT 24a, KH 85, KH 103, PE Ws and PE Wy 5 are not held out."""
        self.need_report()
        resc = self.data["rescore"]
        self.assertIsNotNone(resc)
        self.assertEqual(resc["gold_changed"], {})
        for tag in self.mod.TAGS:
            self.assertEqual(resc["readers"][tag]["pre_r731"], resc["readers"][tag]["current"], tag)
        if resc.get("default_reader"):
            self.assertEqual(resc["default_reader"]["pre_r731"], resc["default_reader"]["current"])

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        """R731's readers, and the scripts R732-R741 added (classified by their adoption rounds,
        R736's census by R737's, R739's by R740's, R741's by R741's); R733's is none."""
        cons = self.mod.consumers()
        r732 = _load("r732_adoption_for_r731_test", "analysis/r732_current_corpus_adoption.py")
        r734 = _load("r734_adoption_for_r731_test", "analysis/r734_current_corpus_adoption.py")
        r735 = _load("r735_adoption_for_r731_test", "analysis/r735_current_corpus_adoption.py")
        r737 = _load("r737_adoption_for_r731_test", "analysis/r737_current_corpus_adoption.py")
        r738 = _load("r738_adoption_for_r731_test", "analysis/r738_current_corpus_adoption.py")
        r740 = _load("r740_adoption_for_r731_test", "analysis/r740_current_corpus_adoption.py")
        r741 = _load("r741_adoption_for_r731_test", "analysis/r741_current_corpus_adoption.py")
        new = ((set(r732.CONSUMERS) | set(r734.CONSUMERS) | set(r735.CONSUMERS) | set(r737.CONSUMERS)
                | set(r738.CONSUMERS) | set(r740.CONSUMERS) | set(r741.CONSUMERS)) - set(self.mod.CONSUMERS))
        new |= NOT_CONSUMERS | R742_SCRIPTS | R743_SCRIPTS | R744_SCRIPTS | R745_SCRIPTS | R746_SCRIPTS
        self.assertEqual(set(cons["unclassified"]) - new, set())
        self.assertEqual(cons["classified_not_found"], [])
        if self.data is not None:
            self.assertEqual(sorted(set(cons["found"]) - new), self.data["consumers"]["found"])

    def test_snapshot_before_reproduces_from_git(self):
        try:
            snap = self.mod.snapshot_before(self.mod.SNAPSHOT_REV)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        self.assertEqual(snap, self.prev)

    def test_recorded_inputs(self):
        self.need_report()
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R731 left it, before R732 regenerated it
                self.assertEqual(self.prev732["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r731.json": REPORT / "before_r731.json",
                    "r731_module": ROOT / "analysis" / "r731_open_leads_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
