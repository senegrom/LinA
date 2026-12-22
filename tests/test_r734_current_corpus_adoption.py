"""R734: GORILA V's corrigenda, duplicate records and R732's leads, adopted into the current corpus. The layer before the
adoption (R732's) and its change log rebuild byte for byte; the text moves in exactly step G5's records; the change log
moves only by G5 rows and by the step H rows the synthesis's simulation names (HT 9b's, HT 128a's and KH 79's go, HT
128a's MA-RI[ comes three tokens on); the annotations move only where R734 changes them, and no record loses its 'r710'
key; the word census (FO Zc 1's *306-TA-JE leaves with the emptied duplicates) and R717's TY 2 check hold; the two
post-hoc test layers differ from their neighbours in exactly the records of their kind; every reader of the current
corpus is accounted for; the snapshot of the values before this round reproduces from git. The adoption's report
(reports/r734/current_corpus_adoption.json) must exist and its results file must be the real transcript, not a
placeholder, and state the report's numbers; the recorded KU-RO / KI-RO outcomes, R711-R714 values, R727's re-run, the
rescoring and the sources of the moves agree with the committed reports, and none of the scripts run on the current
corpus names translatedWords. The recorded values are asserted: step G5 writes 24 rows in 18 records (7 corrected; 11
duplicates emptied, whose three token lists are empty while their glyph strings stay), step H 615 -> 613 rows (110 ->
111 marks withheld), open variants in 146 records (88 before) and resolved variants in 10 (9 before); the new layer and
its change log are R710's build, and R732's layer, as R732's adoption recorded it, rebuilds byte for byte without R734;
words 594 / 854 -> 594 / 853 (R711's own R705 runs agree); R711's and R712's verdicts hold, and no current-corpus label
and no claim status moves (R711 moves p-values of R692 and R698 and R705's power 0.675 -> 0.7, R712 the values of nine
claims, R713 its X2 values, its X1 retraction standing; R699's label and values do not move); no KU-RO / KI-RO outcome
that R716 tracks moves (R533's and R558's results files move by 34 and 1 lines); R714 keeps its 136 results that hold
and its downgraded list and marks one downgrade, R525's; R727 keeps its verdicts, and against R732's re-run no rate,
arm or stage C value moves and its benchmark keeps 139 pairs, while its Linear A word count moves 1,337 -> 1,335; its
report holds no Linear B text; no held-out sign-reader gold moves (recomputed with tools/signreader/scoring.py on
tools/signreader/config.py's held-out documents, none of them a G5 record), and the gold of the ten G5 records whose
gold moves is recomputed; the 21 scripts that name the current corpus are the classified ones. The sandbox, R699 and
R727 re-runs are not repeated here.
R714's marks (since 2026-10-26: R525's downgrade marked as a notation artefact, citing R733, on the user's decision of
that day) are attributed to R714 and that decision, not to R734's corrections: the comparison of R714's corrections
column splits the rounds that move by the marks alone from those that move with R712 / R713's values (a synthetic
check, and the recorded split, the marks and their source entries against R714's committed outputs). R733 ran on R731's
and R732's layers; on the new layer R714 checks only that R712's regenerated C22 row has the status and labels of the
row R733 examined, which the committed R712 and R733 reports show.
Since R735 added step G6, R734's own layer is R710's build without R735 (it rebuilds byte for byte), its R711-R714
values and manifest are those R735 found before regenerating them (reports/r735/before_r735.json), and the scripts R735
added are classified by R735's adoption round."""
import collections
import hashlib
import importlib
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
REPORT = ROOT / "reports" / "r734"
ADOPTION = REPORT / "current_corpus_adoption.json"
TOOL = ROOT / "tools" / "signreader"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _signreader(name):
    """A module of tools/signreader, imported by name as the sign reader's own tests import it (its modules import each
    other by name)."""
    if str(TOOL) not in sys.path:
        sys.path.insert(0, str(TOOL))
    return importlib.import_module(name)


class R734CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r734_adoption_test", "analysis/r734_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r734_adoption_test", "analysis/r710_current_corpus.py")
        cls.prev = json.loads((REPORT / "before_r734.json").read_text(encoding="utf-8"))
        cls.prev735 = json.loads((ROOT / "reports" / "r735" / "before_r735.json").read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8"))     # the adoption has run: its report is committed
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r734=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build(with_r735=False)          # R734's layer (R735 came later)
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r710.r734)

    def need_report(self):
        self.assertIsNotNone(self.data)

    def test_pre_r734_layer_and_change_log_rebuild_byte_for_byte(self):
        """R732's layer and change log rebuild byte for byte from R710 without R734 (build(with_r734=False)): the
        sha256s the adoption pins are those of the layer and change log committed at 394ce85 (before_r734.json), of
        the layer R732's adoption recorded, and of the report."""
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R734_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R734_LOG_SHA)
        self.assertEqual(self.prev["layer"]["sha256"], self.mod.PRE_R734_SHA)
        self.assertEqual(self.prev["layer"]["changelog_sha256"], self.mod.PRE_R734_LOG_SHA)
        r732 = json.loads((ROOT / "reports" / "r732" / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        self.assertEqual(r732["layer_sha256"]["current"], self.mod.PRE_R734_SHA)      # R732's layer, as R732 recorded it
        self.assertEqual((self.data["layer_sha256"]["pre_r734"], self.data["changelog_sha256"]["pre_r734"]),
                         (self.mod.PRE_R734_SHA, self.mod.PRE_R734_LOG_SHA))

    def test_text_annotations_and_change_log_move_as_expected(self):
        inv, r734 = self.inv, self.r710.r734
        self.assertTrue(inv["text_moves_as_expected"])
        self.assertEqual(inv["changed_records"], sorted(r734.TEXT))
        self.assertEqual(len(inv["changed_records"]), 18)
        self.assertEqual(inv["h_moved_records"], ["HT128a", "HT9b", "KH79"])
        self.assertTrue(inv["annotations_move_as_expected"])
        log = inv["changelog"]
        self.assertTrue(log["holds"])
        self.assertEqual((log["gained_by_class"], log["lost_by_class"]), ({"G5": 24, "H": 1}, {"H": 3}))
        self.assertEqual(log["h_rows_lost"], [list(x) for x in sorted(self.mod.H_ROWS_GONE)])
        self.assertEqual(log["h_rows_gained"], [list(x) for x in sorted(self.mod.H_ROWS_ADDED)])
        self.assertEqual(self.prev["layer"]["corrections"]["H"] - 3 + 1, 613)
        self.assertEqual(inv["r710_key_dropped"], [])
        self.assertEqual(self.data["invariants"], json.loads(json.dumps(inv)))

    def test_word_census_and_r717(self):
        """Words 594 / 854 -> 594 / 853 under the standard damage filter and under R705's lexicon (recomputed: FO Zc 1's
        *306-TA-JE leaves with the emptied duplicates); R711's own R705 runs, on the layer before R734 and on the new
        layer, count the same."""
        wc = self.mod.word_census(self.before, self.after)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"]), ([594, 594], [854, 853]), name)
            self.assertEqual((wc[name]["types_lost"], wc[name]["types_gained"]), ([], []), name)
            self.assertEqual(wc[name]["tokens_moved"], {"*306-TA-JE": [2, 1]}, name)
        self.assertTrue(self.mod.r717_ty2(self.after)["holds"])
        self.assertEqual(self.data["word_census"], wc)
        self.assertEqual(self.data["r717_ty2"]["current"], self.mod.r717_ty2(self.after))
        for name in ("standard", "r705"):
            s = self.data["sources_of_moves"]["words"][name]["*306-TA-JE"]
            self.assertEqual((s["values"], s["steps"], s["records"]), ([2, 2, 1, 1], "emptied duplicates",
                                                                        {"FOZc1": 1}), name)
        lex = self.data["r711"]["r705_lexicon_current"]              # R711's own R705 runs on the two layers agree
        self.assertEqual([[x["LA_types"], x["LA_tokens"]] for x in lex],
                         [[wc["r705"]["types"][i], wc["r705"]["tokens"][i]] for i in (0, 1)])
        self.assertEqual([self.prev["r711"]["lexicons_r705"]["current"],          # R711 as committed until R735
                          self.prev735["r711"]["lexicons_r705"]["current"]], lex)

    def test_test_layers(self):
        """Post hoc: the first test layer is R732's with step G5's seven corrections, the second adds the eleven emptied
        records; each differs from its neighbours in exactly those records (text and annotations), and the new layer
        differs from the second only in the annotations of records outside step G5."""
        r734 = self.r710.r734
        k = self.mod.kinds(r734)
        self.assertEqual(k["corrections"], ["HT128a", "HT9b", "KAMZb1", "KNWa51", "KNZc6", "MA6a", "MYZf2"])
        self.assertEqual(k["emptied duplicates"], sorted(r734.DUPLICATES))
        texts = self.mod.test_layers(self.before, self.after, r734)
        lays = [self.before, *(json.loads(texts[t]) for t in self.mod.PATH[1:3]), self.after]
        self.assertEqual(list(texts), list(self.mod.PATH[1:3]))
        differ = [sorted(r for r in a if a[r] != b[r]) for a, b in zip(lays, lays[1:])]
        self.assertEqual(differ[0], k["corrections"])
        self.assertEqual(differ[1], k["emptied duplicates"])
        self.assertEqual(sorted(r for r in lays[2] if self.mod.content(lays[2][r]) != self.mod.content(self.after[r])), [])
        self.assertFalse(set(differ[2]) & set(r734.TEXT))
        self.assertTrue(set(differ[2]) <= set(r734.OPEN_VARIANTS) | set(r734.FLAGS))
        s = self.data["sources_of_moves"]
        self.assertEqual((s["path"], s["steps"]), (list(self.mod.PATH), list(self.mod.STEPS)))
        for tag in self.mod.PATH[1:3]:
            self.assertEqual(hashlib.sha256(texts[tag].encode("utf-8")).hexdigest(), s["layers_sha256"][tag], tag)

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        """21 tracked scripts named the current corpus when R734 ran, every one of them classified (R733's script among
        them, which reads no current corpus), and the report records the same; the scripts R735 to R741 added are
        classified by R735's, R737's, R738's, R740's and R741's adoption rounds (R736's census by R737's,
        R739's by R740's)."""
        cons = self.mod.consumers()
        r735 = _load("r735_adoption_for_r734_test", "analysis/r735_current_corpus_adoption.py")
        r737 = _load("r737_adoption_for_r734_test", "analysis/r737_current_corpus_adoption.py")
        r738 = _load("r738_adoption_for_r734_test", "analysis/r738_current_corpus_adoption.py")
        r740 = _load("r740_adoption_for_r734_test", "analysis/r740_current_corpus_adoption.py")
        r741 = _load("r741_adoption_for_r734_test", "analysis/r741_current_corpus_adoption.py")
        new = ((set(r735.CONSUMERS) | set(r737.CONSUMERS) | set(r738.CONSUMERS) | set(r740.CONSUMERS)
                | set(r741.CONSUMERS))
               - set(self.mod.CONSUMERS))
        new |= R742_SCRIPTS | R743_SCRIPTS | R744_SCRIPTS | R745_SCRIPTS | R746_SCRIPTS
        self.assertEqual(set(cons["unclassified"]) - new, set())
        self.assertEqual(cons["classified_not_found"], [])
        self.assertEqual(len(set(cons["found"]) - new), 21)      # 20, and R733's script (classified: not a reader)
        self.assertEqual(sorted(set(cons["found"]) - new), sorted(self.mod.CONSUMERS))
        self.assertEqual(sorted(set(cons["found"]) - new), self.data["consumers"]["found"])
        self.assertEqual((self.data["consumers"]["unclassified"], self.data["consumers"]["classified_not_found"]),
                         ([], []))

    def test_snapshot_before_reproduces_from_git(self):
        try:
            snap = self.mod.snapshot_before(self.mod.SNAPSHOT_REV)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        self.assertEqual(snap, self.prev)

    def test_results_file_is_the_transcript_not_a_placeholder(self):
        """The results file is the adoption's transcript, and its summary lines state the report's numbers."""
        self.need_report()
        text = (ROOT / "analysis" / "r734_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        self.assertFalse(text.lstrip().upper().startswith("PLACEHOLDER"))
        self.assertIn("R734 -- GORILA V'S CORRIGENDA, DUPLICATE RECORDS AND R732'S LEADS, ADOPTED INTO THE CURRENT CORPUS, "
                      "AND WHAT MOVES", text)
        self.assertIn("SOURCES  (post hoc): where the moves come from.", text)
        self.assertIn("the column moves by R714's marks alone in: ", text)
        d, k, lines = self.data, self.data["kinds"], text.splitlines()
        self.assertIn(f"LAYER    step G5 adopted: G5 {d['corrections_G5']} rows in {len(d['changed_records'])} records "
                      f"({len(k['corrections'])} corrected, {len(k['emptied duplicates'])} emptied); H "
                      f"{d['corrections_H_before']} -> {d['corrections_H']} ({d['withheld_h_marks'][1]} marks withheld, "
                      f"{d['withheld_h_marks'][0]} before)", lines)
        self.assertIn(f"         open variants in {d['open_variant_records']} records (manifest "
                      f"{d['open_variant_records']}); variants resolved in {d['resolved_variant_records']} records "
                      f"(manifest {d['resolved_variant_records']})", lines)
        for name, label in (("standard", "standard damage filter (R687/R692/R698)"), ("r705", "R705's lexicon")):
            c = d["word_census"][name]
            self.assertIn(f"WORDS    {label}: {c['types'][0]} types / {c['tokens'][0]} tokens -> {c['types'][1]} / "
                          f"{c['tokens'][1]}; types lost: {', '.join(c['types_lost']) or 'none'}; gained: "
                          f"{', '.join(c['types_gained']) or 'none'}", lines)
        self.assertIn("R711     verdict {} -> {}; rounds whose current-corpus labels move: ".format(*d["r711"]["verdict"])
                      + str(d["r711"]["labels_moved"] or "none"), lines)
        self.assertIn("R712     verdict {} -> {}; claims that move: {}".format(*d["r712"]["verdict"],
                                                                            len(d["r712"]["claims_moved"])), lines)
        self.assertEqual(sum(x.startswith("R714     important results that hold {} -> {}; ".format(
            *d["r714"]["important_results_that_hold"])) for x in lines), 1)
        self.assertIn("RESCORE  held-out documents whose gold moves with R734: "
                      + str(sorted(d["rescore"]["gold_changed"]) or "none"), lines)
        self.assertIn(f"CONSUMERS of the current corpus (tracked scripts in analysis/ and tools/): "
                      f"{len(d['consumers']['found'])}; unclassified: {d['consumers']['unclassified'] or 'none'}", lines)

    def test_adoption_records(self):
        """Step G5 writes 24 rows in its 18 records (R710's change log): 7 records corrected and 11 duplicates emptied,
        whose three token lists are empty on the new layer, as they were not before, while their parsedInscription and
        transcription stay; step H writes 615 -> 613 rows, with 110 -> 111 marks withheld; open variants in 146 records
        (88 before) and resolved variants in 10 (9 before). The new layer and its change log are R710's build, as the
        manifest pinned them until R735 (before_r735.json)."""
        self.need_report()
        r734 = self.r710.r734
        manifest = self.prev735["layer"]                       # the manifest as R734 left it, before R735
        self.assertEqual(self.data["changed_records"], self.inv["changed_records"])
        self.assertEqual(self.data["annotated_records"], self.inv["annotated_records"])
        self.assertEqual((self.data["corrections_G5"], self.data["corrections_H"]),
                         (manifest["corrections"]["G5"], manifest["corrections"]["H"]))
        self.assertEqual((self.data["corrections_G5"], self.data["corrections_H"]), (24, 613))
        self.assertEqual(self.data["corrections_H_before"], self.prev["layer"]["corrections"]["H"])      # 615
        self.assertEqual(self.data["withheld_h_marks"], [110, 111])
        g5 = collections.Counter(r[0] for r in self.after_log.rows if r[1] == "G5")    # recomputed: R710's change log
        self.assertEqual((sum(g5.values()), sorted(g5)), (self.data["corrections_G5"], sorted(r734.TEXT)))
        self.assertEqual((len(g5), len(self.data["changed_records"])), (18, 18))
        self.assertEqual(self.data["kinds"], self.mod.kinds(r734))
        self.assertEqual({x: len(v) for x, v in self.data["kinds"].items()}, {"corrections": 7, "emptied duplicates": 11})
        for rid in self.data["kinds"]["emptied duplicates"]:              # the record stays; its token lists go
            lists, glyphs = ("transliteratedWords", "words", "translatedWords"), ("parsedInscription", "transcription")
            self.assertEqual([self.after[rid].get(f) or [] for f in lists], [[], [], []], rid)
            self.assertTrue(self.before[rid].get("transliteratedWords"), rid)
            self.assertEqual([self.after[rid].get(f) for f in glyphs], [self.before[rid].get(f) for f in glyphs], rid)
        self.assertEqual([sum(1 for r in log.rows if r[1] == "H") for log in (self.before_log, self.after_log)],
                         [self.data["corrections_H_before"], self.data["corrections_H"]])
        self.assertEqual([len(self.before_log.held), len(self.after_log.held)], self.data["withheld_h_marks"])
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R734_SHA)
        self.assertEqual(manifest["sha256"], self.mod.POST_R734_SHA)
        text = self.mod.layer_text(self.after).encode("utf-8")                       # R734's layer, rebuilt
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.data["layer_sha256"]["current"])
        log = self.mod.log_text(self.after_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), manifest["changelog_sha256"])
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]),
                         (manifest["open_variant_records"], manifest["resolved_variant_records"]))
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]), (146, 10))
        self.assertEqual((self.prev["layer"]["open_variant_records"], self.prev["layer"]["resolved_variant_records"]),
                         (88, 9))

    def test_kuro_outcomes(self):
        """No KU-RO / KI-RO outcome that R716 tracks moves between the layer before R734 and the new layer (R397's
        closure 60.9 % = 14/23, R459's HT 127b mismatch, R533's medians, p and mass ratio, R558's HT 34 KI-RO 30 and its
        verdict), every tracked value parses on the new layer, and the runs on the baseline and on the layer before R734
        are those R732's adoption recorded on the baseline and on its new layer; R397's and R459's results files are
        identical, R533's moves by 34 lines and R558's by 1."""
        self.need_report()
        runs = self.data["kuro_kiro_runs"]
        self.assertEqual(runs["r459"]["current"]["HT127b"][3], "MISMATCH")   # R716's finding stands
        self.assertEqual(sorted(runs), sorted(self.mod.SCRIPTS))
        r732 = json.loads((ROOT / "reports" / "r732" / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        for rnd, v in runs.items():
            self.assertEqual(v["pre_r734"], v["current"], rnd)
            self.assertNotIn(None, v["current"].values(), rnd)                 # every tracked value is parsed
            self.assertEqual((v["baseline"], v["pre_r734"]),                   # the layer before R734 is R732's
                             (r732["kuro_kiro_runs"][rnd]["baseline"], r732["kuro_kiro_runs"][rnd]["current"]), rnd)
        self.assertEqual((runs["r397"]["current"]["closure"], runs["r558"]["current"]["HT34_kiro"]),
                         (["60.9", "14", "23"], ["30"]))
        self.assertEqual(self.data["kuro_kiro_results_identical_pre_vs_current"],
                         {"r397": True, "r459": True, "r533": False, "r558": False})
        diff = self.data["kuro_kiro_results_diff"]
        self.assertEqual({r: (d["removed"], d["added"]) for r, d in diff.items()}, {"r533": (34, 34), "r558": (1, 1)})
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
        """R734's values are those R711-R714 committed until R735 regenerated them on its own layer (before_r735.json)."""
        self.need_report()
        prev = self.prev735
        self.assertEqual(self.data["r711"]["verdict"], [self.prev["r711"]["verdict"], prev["r711"]["verdict"]])
        self.assertEqual(self.data["r712"]["verdict"], [self.prev["r712"]["verdict"], prev["r712"]["verdict"]])
        self.assertEqual(prev["layer"]["sha256"], self.data["layer_sha256"]["current"])
        for cid, m in self.data["r712"]["claims_moved"].items():
            self.assertEqual(m["status"][1], prev["r712"]["claims"][cid]["status"], cid)
            self.assertEqual(m["current"][1], prev["r712"]["claims"][cid]["current"], cid)
        self.assertEqual(self.data["r714"]["important_results_that_hold"][1], prev["r714"]["important_results_that_hold"])
        self.assertEqual(prev["r714"]["corrections_refreshed_by"], "r734")
        # R714's marks: R714's and the user's decision's (R733's verdict), not R734's corrections
        marks = prev["r714"]["downgrades_marked"]
        col = self.mod.r714_column_moves(self.prev["r714"]["corrected_by_r712_r713"], prev["r714"]["corrected_by_r712_r713"],
                                         marks)
        rec = self.data["r714"]
        self.assertEqual((rec["column_moved"], rec["column_moved_by_marks_alone"], rec["column_moved_with_values"]),
                         (col["moved"], col["by_marks_alone"], col["with_values"]))
        self.assertEqual(rec["marks"], marks)
        self.assertEqual(self.data["sources_of_moves"]["r714_marks"],
                         [{"round": m["round"], "claim": m["claim"], "marked_by": m["marked_by"], "verdict": m["verdict"],
                           "decision": m["decision"], "source": m["source"], "steps": "none"} for m in marks])
        for m in marks:
            if m["claim"] == "C22":
                self.assertEqual((m["round"], m["marked_by"], m["verdict"], m["decision"], m["source"]),
                                 ("R525", "R733", "NOTATION_ARTEFACT", "the user's decision of 2026-10-26",
                                  "reports/r733/notation_retest.json"))
            # the marks are new in R734's refresh, and the rounds they mark move by them alone
            self.assertNotIn(m["note"], self.prev["r714"]["corrected_by_r712_r713"].get(m["round"], ""))
            self.assertIn(m["round"], rec["column_moved_by_marks_alone"], m["round"])

    def test_verdicts_hold_and_what_moves(self):
        """R711's and R712's verdicts hold, and no current-corpus label and no claim status moves. R711 moves p-values
        of R692 and R698 and R705's power (0.675 -> 0.7), and its R703 diagnostic keeps its labels;
        R712 moves the values of nine claims, none in status, and no source's run moves; R713 moves its X2 only
        (libation 197 -> 195, ledger 200 -> 199) and its X1 retraction stands; R699's label and values do not move
        (INDETERMINATE, p 0.151; run on the layer before R734 and on the new layer, so the test layers are not run). The
        moved sets are recomputed from R711-R713's values as committed until R735 (before_r735.json) and the snapshot
        before this round."""
        d, prev = self.data, self.prev
        r711, r712, r713 = (self.prev735[x] for x in ("r711", "r712", "r713"))       # R734's R711-R713, before R735
        self.assertEqual(d["r711"]["verdict"], ["CURRENT_CORPUS_RUN_FAIL"] * 2)
        self.assertEqual(d["r711"]["labels_moved"], [])
        self.assertEqual(r711["labels_current"], prev["r711"]["labels_current"])
        self.assertEqual(sorted(d["r711"]["numbers_moved"]), ["r692", "r698", "r705"])
        self.assertEqual(d["r711"]["numbers_moved"]["r705"], {"n_moved": [7, 7], "values": {".power.power": [0.675, 0.7]}})
        for rnd, now_moved in r711["moved_p_or_power"].items():   # each moved value is R711's against the snapshot's
            old = {p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(rnd, [])}
            new = {p: b for p, _, b in now_moved}
            vals = {p: [old.get(p), new.get(p)] for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)}
            n = [prev["r711"]["n_moved"].get(rnd), r711["n_moved"][rnd]]
            self.assertEqual(d["r711"]["numbers_moved"].get(rnd),
                             {"n_moved": n, "values": vals} if vals or n[0] != n[1] else None, rnd)
        self.assertEqual(d["r711"]["r703_diagnostic_labels_equal"], [True, True])
        self.assertEqual(d["r712"]["verdict"], ["SYNOPSIS_REVISED"] * 2)
        moved = d["r712"]["claims_moved"]
        self.assertEqual(sorted(moved), ["C02", "C07", "C08", "C10", "C11", "C14", "C16", "C23", "C25"])
        now = r712["claims"]
        self.assertEqual(sorted(c for c in now if now[c] != prev["r712"]["claims"].get(c)), sorted(moved))
        self.assertEqual({c: m["status"] for c, m in moved.items() if m["status"][0] != m["status"][1]}, {})
        self.assertEqual({c: v["status"] for c, v in now.items()},
                         {c: v["status"] for c, v in prev["r712"]["claims"].items()})
        s = d["sources_of_moves"]
        self.assertEqual((s["r712_status"], s["r712_runs"]), ({}, {}))
        self.assertEqual(d["r713"]["moved"], {"X2_current": [prev["r713"]["X2_current"], r713["X2_current"]]})
        self.assertEqual([[x["libation_total"], x["ledger_total"]] for x in d["r713"]["moved"]["X2_current"]],
                         [[197.0, 200.0], [195.0, 199.0]])
        self.assertEqual((r713["X1_w_findspot_0"], r713["X3_current"]),
                         (prev["r713"]["X1_w_findspot_0"], prev["r713"]["X3_current"]))
        self.assertTrue(r713["X1_retract_1_87x"])
        r699 = s["r699"]
        self.assertEqual(list(r699), list(self.mod.PATH))
        self.assertEqual(r699["pre_r734"], r699["current"])
        self.assertEqual((r699["current"]["label"], r699["current"]["elements"], round(r699["current"]["p"], 3)),
                         ("INDETERMINATE", 198, 0.151))
        self.assertEqual(self.mod.steps_of_move(*r699.values()), "unchanged")
        self.assertEqual(prev["r711"]["labels_current"]["r699"], [{"verdict": "INDETERMINATE"}])

    def test_r714_keeps_its_results_and_marks_r525_only(self):
        """R714 keeps its 136 important results that hold (current_results.tsv's rows) and its downgraded list, R525 on
        it; its one mark is R525's (R712's C22 FAILS marked as a notation artefact, citing R733's registered verdict, on
        the user's decision of 2026-10-26), written in R525's row alone and named in one MARKED line of its results file;
        the column moves by the mark alone in R525's row and with R712 / R713's values in R458's, R476's, R547's and
        R572's. R712's C22 row on the new layer has the status and labels of the row R733 examined (R712 on R732's
        layer): R733 ran on R731's and R732's layers, and that is all R714 checks of it on the new layer. R714's
        outputs are read as R734's refresh left them, before R735's (before_r735.json)."""
        rec = self.data["r714"]
        r714 = self.prev735["r714"]
        col = r714["corrected_by_r712_r713"]
        self.assertEqual(rec["important_results_that_hold"], [136, 136])
        self.assertEqual((r714["important_results_that_hold"], len(col)), (136, 136))
        self.assertEqual(rec["downgraded"], [self.prev["r714"]["downgraded"], r714["downgraded"]])
        self.assertEqual(rec["downgraded"][0], rec["downgraded"][1])
        self.assertIn("R525", rec["downgraded"][1])
        marks = r714["downgrades_marked"]
        self.assertEqual(rec["marks"], marks)
        self.assertEqual([(m["round"], m["claim"], m["r712_status"], m["mark"], m["marked_by"], m["verdict"])
                          for m in marks], [("R525", "C22", "FAILS", "a notation artefact", "R733", "NOTATION_ARTEFACT")])
        self.assertEqual(sorted(r for r, t in col.items() if marks[0]["note"] in t), ["R525"])
        self.assertEqual([x.split(" (")[0] for x in r714["marked_lines"]], ["MARKED   R525"])
        self.assertEqual((rec["column_moved"], rec["column_moved_by_marks_alone"], rec["column_moved_with_values"]),
                         (["R458", "R476", "R525", "R547", "R572"], ["R525"], ["R458", "R476", "R547", "R572"]))
        self.assertEqual([m["steps"] for m in self.data["sources_of_moves"]["r714_marks"]], ["none"])
        r733 = json.loads((ROOT / "reports" / "r733" / "notation_retest.json").read_text(encoding="utf-8"))
        self.assertEqual((r733["round"], r733["mode"], r733["verdict"]), ("R733", "registered", "NOTATION_ARTEFACT"))
        c22 = self.prev735["r712"]["claims"]["C22"]                  # R712's C22 row on R734's layer
        seen = r733["controls"]["expected_G6_G7"]["r732"]
        self.assertEqual((c22["status"], c22["current"]), (seen["r712_status"], seen["labels"]))
        self.assertEqual(c22, self.prev["r712"]["claims"]["C22"])

    def test_r714_column_moves_attribute_the_marks(self):
        """A round whose correction text moves only by a mark's note moves by R714's marks alone (R525's, citing R733, on
        the user's decision of 2026-10-26); any other move is a move with R712 / R713's values (synthetic columns)."""
        mark = {"round": "R525", "claim": "C22", "r712_status": "FAILS", "mark": "a notation artefact",
                "marked_by": "R733", "verdict": "NOTATION_ARTEFACT", "decision": "the user's decision of 2026-10-26",
                "source": "reports/r733/notation_retest.json", "values": {}, "note": "the downgrade is marked"}
        before = {"R525": "R712 C22 fails as registered", "R458": "R712 C16 holds; p 0.12 -> 0.10", "R433": "R713 X1"}
        after = {"R525": "R712 C22 fails as registered; the downgrade is marked", "R458": "R712 C16 holds; p 0.12 -> 0.09",
                 "R433": "R713 X1"}
        got = self.mod.r714_column_moves(before, after, [mark])
        self.assertEqual(got, {"moved": ["R458", "R525"], "by_marks_alone": ["R525"], "with_values": ["R458"],
                               "marks": [mark]})
        self.assertEqual(self.mod.r714_column_moves(after, after, [mark])["moved"], [])        # a mark already there
        moved_too = dict(after, R525="R712 C22 fails as registered (H1); the downgrade is marked")
        self.assertEqual(self.mod.r714_column_moves(before, moved_too, [mark])["with_values"], ["R458", "R525"])
        self.assertEqual(self.mod.r714_column_moves(before, after, [])["by_marks_alone"], [])   # no mark, no attribution

    def test_sources_of_moves(self):
        """Every recorded step of a moved value is what its values give along the four layers."""
        self.need_report()
        s = self.data["sources_of_moves"]
        self.assertEqual(sorted(s["r712_claims"]), sorted(self.data["r712"]["claims_moved"]))
        for cid, vals in s["r712_claims"].items():
            for key, v in vals.items():
                self.assertEqual(v["steps"], self.mod.steps_of_move(*v["values"]), (cid, key))
        for cid, v in s["r712_status"].items():
            self.assertEqual([v["states"][0], v["states"][-1]], self.data["r712"]["claims_moved"][cid]["status"], cid)
            self.assertEqual(v["steps"], self.mod.steps_of_move(*v["states"]), cid)
        self.assertEqual(len(s["r699"]), 4)
        for pair, v in s["r727_pairs"].items():
            self.assertEqual(v["steps"], self.mod.steps_of_move(*v["present"]), pair)

    def test_r727_rerun(self):
        """R727 keeps its verdicts against its registered report and R732's re-run; against R732's re-run no rate, arm or
        stage C value moves and its benchmark keeps its 139 pairs (none lost or gained), while its Linear A word count
        moves (1,337 -> 1,335). Its report on the new layer holds no Linear B glyph, transliteration or AB code (R727's
        licensing boundary)."""
        self.need_report()
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        old = json.loads(self.mod.R727_REPORT.read_text(encoding="utf-8"))
        r732 = json.loads(self.mod.R732_R727.read_text(encoding="utf-8"))
        for name, ref in (("vs_registered", old), ("vs_r732_rerun", r732)):
            c = cmp[name]
            self.assertTrue(c["linear_a_free_arms_reproduce"], name)
            self.assertEqual(c["verdict_A"], [ref["verdict_A"], rep["verdict_A"]], name)
            self.assertEqual(c["verdict_B"], [ref["verdict_B"], rep["verdict_B"]], name)
            self.assertEqual(c["verdict_A"], ["UNRELIABLE"] * 2, name)                       # R727's verdicts hold
            self.assertEqual(c["verdict_B"], ["DEGREE_NULL_UNPOWERED"] * 2, name)
            self.assertEqual(c["qualifiers"], [["CH_LA_INTERMEDIATE"]] * 2, name)
        c = cmp["vs_r732_rerun"]
        self.assertEqual((c["rates_moved"], c["arms_moved"], c["stage_c_moved"]), ({}, {}, {}))
        self.assertEqual(c["repo_LA_pairs"], [r732["sizes"]["benchmarks"]["repo_LA"], rep["sizes"]["benchmarks"]["repo_LA"]])
        self.assertEqual(c["repo_LA_pairs"], [139, 139])
        self.assertEqual(c["census_linear_a"], [r732["census"]["linear_a"], rep["census"]["linear_a"]])
        self.assertEqual([x["words"] for x in c["census_linear_a"]], [1337, 1335])
        self.assertEqual(cmp["repo_pairs_vs_r732_layer"], {"lost": [], "gained": []})
        self.assertEqual(self.data["sources_of_moves"]["r727_pairs"], {})
        self.assertEqual(cmp["repo_pairs_vs_r732_layer"]["lost"] + cmp["repo_pairs_vs_r732_layer"]["gained"],
                         sorted(self.data["sources_of_moves"]["r727_pairs"]))
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.POST_R734_SHA)  # R734's layer
        self.assertEqual(rep["local_inputs"]["registered_linear_a_pin"],
                         old["local_inputs"]["repository_lf"][self.mod.LA_PIN])
        text = (REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8")   # R727's licensing boundary
        self.assertIsNone(re.search("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]", text))
        self.assertIsNone(re.search(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])", text))
        self.assertIsNone(re.search(r"\bAB\d\d\b", text))

    def test_rescore_recorded(self):
        """No held-out document's gold moves (no step G5 record is held out), so every reader, the current default among
        them, scores on the new layer as on the layer before R734; recomputed here with tools/signreader/scoring.py on
        tools/signreader/config.py's held-out documents. The gold of the ten G5 records whose gold moves (six emptied
        duplicates, HT 128a, KN Wa 51, MA 6a and MY Zf 2; none held out) is recomputed too; neither reader's class list
        holds MY Zf 2's AI."""
        self.need_report()
        resc = self.data["rescore"]
        self.assertIsNotNone(resc)
        self.assertEqual(resc["gold_changed"], {})
        for d, g in resc["g5_gold"].items():
            self.assertIn(d, self.r710.r734.TEXT, d)
            self.assertNotEqual(g["pre_r734"], g["current"], d)
        for tag in self.mod.TAGS:
            self.assertEqual(resc["readers"][tag]["baseline"].keys(), resc["readers"][tag]["current"].keys(), tag)
            self.assertEqual(resc["readers"][tag]["pre_r734"], resc["readers"][tag]["current"], tag)
        self.assertEqual(resc["default_reader"]["pre_r734"], resc["default_reader"]["current"])
        sc, cfg = _signreader("scoring"), _signreader("config")
        r734 = self.r710.r734
        self.assertEqual(sorted(set(r734.TEXT) & set(cfg.HELDOUT_DOCS)), [])
        self.assertEqual([d for d in cfg.HELDOUT_DOCS
                          if sc.gold_tokens(d, self.before) != sc.gold_tokens(d, self.after)], [])
        gold = {d: [[list(x) for x in sc.gold_tokens(d, lay)] for lay in (self.before, self.after)]
                for d in sorted(r734.TEXT)}
        self.assertEqual({d: [g["pre_r734"], g["current"]] for d, g in resc["g5_gold"].items()},
                         {d: g for d, g in gold.items() if g[0] != g[1]})
        self.assertEqual(len(resc["g5_gold"]), 10)
        self.assertFalse(any(g["held_out"] for g in resc["g5_gold"].values()))
        self.assertEqual(resc["ai_is_a_class"], {"previous": False, "default": False})

    def test_recorded_inputs(self):
        self.need_report()
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R734 left it, before R735 regenerated it
                self.assertEqual(self.prev735["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r734.json": REPORT / "before_r734.json",
                    "r734_module": ROOT / "analysis" / "r734_corrigenda_duplicates_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
