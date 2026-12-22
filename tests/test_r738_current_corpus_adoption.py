"""R738: step G8 and SKO Zc 1's open variant adopted into the current corpus. The layer before the adoption (R737's)
and its change log rebuild byte for byte; the text moves in exactly step G8's three records, KH 8, MA 6a and MA 6c (four
tokens of transliteratedWords); the change log moves only by the four G8 rows, and no step H row moves; the annotations
move in those three records and in SKO Zc 1, and no record loses its 'r710' key; the word census does not move and
R717's TY 2 check holds; the post-hoc test layer differs from the layer before R738 in the three records' text alone,
and the new layer differs from it only in the annotations of those records and of SKO Zc 1; R525's inputs under R525's
committed parser and R733's parser L do not move, and R733's guard refuses R732's layer; the sign reader's gold does not
move in a step G8 record or a held-out document; every reader of the current corpus is accounted for (28: R737's 26 and
R738's two), R737's adoption stops with a message, and the snapshot of the values before this round reproduces from git,
is R737's state and agrees with the manifest values that R737's errata test pins (R737_MANIFEST).
The values that the chain recorded (R711-R714 regenerated on the new layer, then the adoption, twice, with every output
compared) are pinned: no verdict, label or claim status moves; two of R712's claims move in a value's last digit (C11
read 15.8 -> 15.7, C23 J 0.0209 -> 0.0208) and two of its post-hoc diagnostics by four tokens (D1, D5). The mechanisms
differ: R572 and R559 follow R547's damage rule, under which a token with '[ ]' is damaged, so the four tokens that step
G8 writes leave the lexical universe (C11, D1, D5); R555's line tables do not count '+[ ]' as damage, so KH 8's new token
enters Khania's tablet types as a clean type (C23). R714's corrections column moves in R572 alone, with D1's values. The report's values agree with what this test recomputes and with the committed reports, no value moves
between the test layer and the new layer, and none of the scripts run on the current corpus names translatedWords. The
sandbox, R699, R711-round, R727 and parser-L probe runs are not repeated here.
Since R740 added step G9, R738's own layer is R710's build without R740 (it rebuilds byte for byte), its R711-R714
values and manifest are those R740 found before regenerating them (reports/r740/before_r740.json), and the scripts that
R739 and R740 added are classified by R740's adoption round (R741's by R741's)."""
import hashlib
import importlib
import importlib.util
import inspect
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
REPORT = ROOT / "reports" / "r738"
ADOPTION = REPORT / "current_corpus_adoption.json"
TOOL = ROOT / "tools" / "signreader"
# the reports as R738 left them, before R740 regenerated them (before_r740.json): 96bf2ce, by its full hash
R740_SNAPSHOT_REV = "96bf2cec2f52882f91bc7fb4d75e190d6b8238ba"
G8_RECORDS = ["KH8", "MA6a", "MA6c"]
NAMED = ["KH8", "MA6a", "MA6c", "SKOZc1"]
G8_TOKENS = [("KH8", 19, "VIR+[?]", "VIR+[?]+[ ]"), ("MA6a", 0, "HIDE+[?]", "HIDE+[?]+[ ]"),
             ("MA6c", 3, "HIDE+[?]", "HIDE+[?]+[ ]"), ("MA6c", 6, "HIDE+[?]", "HIDE+[?]+[ ]")]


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


class R738CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r738_adoption_test", "analysis/r738_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r738_adoption_test", "analysis/r710_current_corpus.py")
        cls.prev = json.loads((REPORT / "before_r738.json").read_text(encoding="utf-8"))
        cls.prev740 = json.loads((ROOT / "reports" / "r740" / "before_r740.json").read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8")) if ADOPTION.exists() else None
        cls.r737 = json.loads((ROOT / "reports" / "r737" / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        cls.errata = json.loads((REPORT / "lost_elements_errata.json").read_text(encoding="utf-8"))
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r738=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build(with_r740=False)          # R738's layer (R740 came later)
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r710.r738)

    def need_report(self):
        self.assertIsNotNone(self.data)

    def test_pre_r738_layer_and_change_log_rebuild_byte_for_byte(self):
        """R737's layer and change log rebuild byte for byte from R710 without R738 (build(with_r738=False)): the
        sha256s the adoption pins are those of the layer and change log committed at 8ad9119 (before_r738.json), of the
        layer R737's adoption recorded, and of the layer R738's errata module checked."""
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R738_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R738_LOG_SHA)
        self.assertEqual(self.prev["layer"]["sha256"], self.mod.PRE_R738_SHA)
        self.assertEqual(self.prev["layer"]["changelog_sha256"], self.mod.PRE_R738_LOG_SHA)
        self.assertEqual(self.r737["layer_sha256"]["current"], self.mod.PRE_R738_SHA)     # as R737 recorded it
        self.assertEqual((self.errata["layer"]["r737_sha256"], self.errata["layer"]["r737_changelog_sha256"]),
                         (self.mod.PRE_R738_SHA, self.mod.PRE_R738_LOG_SHA))
        self.assertEqual(self.mod.POST_R738_SHA, self.errata["layer"]["sha256"])    # the layer R738 regenerated
        text = self.mod.layer_text(self.after).encode("utf-8")                     # R738's layer, rebuilt
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.POST_R738_SHA)
        if self.data is not None:
            self.assertEqual((self.data["layer_sha256"]["pre_r738"], self.data["changelog_sha256"]["pre_r738"]),
                             (self.mod.PRE_R738_SHA, self.mod.PRE_R738_LOG_SHA))

    def test_text_annotations_and_change_log_move_as_expected(self):
        """The text moves in exactly step G8's three records; G8 writes four rows, and no row of step H goes or comes
        (607 rows on both layers); the annotations move in the three records and SKO Zc 1, and no record loses its
        'r710' key (KH 8, MA 6a and MA 6c keep it: their corrections gain G8)."""
        inv, r738 = self.inv, self.r710.r738
        self.assertTrue(inv["text_moves_as_expected"])
        self.assertEqual(inv["changed_records"], sorted(r738.TEXT))
        self.assertEqual(inv["changed_records"], G8_RECORDS)
        self.assertEqual(inv["h_moved_records"], [])
        self.assertTrue(inv["annotations_move_as_expected"])
        self.assertEqual(inv["annotated_records"], NAMED)
        log = inv["changelog"]
        self.assertTrue(log["holds"])
        self.assertEqual((log["gained_by_class"], log["lost_by_class"]), ({"G8": 4}, {}))
        self.assertEqual((log["h_rows_lost"], log["h_rows_gained"]), ([], []))
        self.assertEqual((self.mod.H_ROWS_GONE, self.mod.H_ROWS_ADDED), ([], []))
        self.assertEqual(self.prev["layer"]["corrections"]["H"], 607)
        self.assertEqual(inv["r710_key_dropped"], [])
        step_h = self.errata["step_h"]
        self.assertEqual((step_h["gone"], step_h["added"], step_h["changed"]), ([], [], []))    # R738's census agrees
        for rid, i, old, new in G8_TOKENS:
            self.assertEqual((self.before[rid]["transliteratedWords"][i], self.after[rid]["transliteratedWords"][i]),
                             (old, new), (rid, i))
        if self.data is not None:
            self.assertEqual(self.data["invariants"], json.loads(json.dumps(inv)))

    def test_word_census_and_r717(self):
        """Words 593 / 852 on both layers under the standard damage filter and under R705's lexicon (recomputed: the
        four tokens have no hyphen, so no reader of words sees them); R738's errata report counts the same; R717's TY 2
        check holds. After the chain: the report records the same, and R711's own R705 runs agree."""
        wc = self.mod.word_census(self.before, self.after)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"]), ([593, 593], [852, 852]), name)
            self.assertEqual((wc[name]["types_lost"], wc[name]["types_gained"], wc[name]["tokens_moved"]),
                             ([], [], {}), name)
        self.assertEqual(self.errata["word_census"], json.loads(json.dumps(wc)))
        self.assertTrue(self.mod.r717_ty2(self.after)["holds"])
        self.need_report()
        self.assertEqual(self.data["word_census"], json.loads(json.dumps(wc)))
        self.assertEqual(self.data["r717_ty2"]["current"], self.mod.r717_ty2(self.after))
        self.assertEqual(self.data["sources_of_moves"]["words"], {})         # no word moves, so none is attributed
        lex = self.data["r711"]["r705_lexicon_current"]              # R711's own R705 runs on the two layers agree
        self.assertEqual([[x["LA_types"], x["LA_tokens"]] for x in lex],
                         [[wc["r705"]["types"][i], wc["r705"]["tokens"][i]] for i in (0, 1)])
        self.assertEqual([self.prev["r711"]["lexicons_r705"]["current"],          # R711 as committed until R740
                          self.prev740["r711"]["lexicons_r705"]["current"]], lex)

    def test_test_layer(self):
        """Post hoc: the test layer is R737's with step G8's three records carrying the new layer's text and R737's
        annotations; it differs from R737's layer in those records' text alone (the four tokens of transliteratedWords),
        and the new layer differs from it in those three records and SKO Zc 1, in their 'r710' key only. A record whose
        fields differ between the two layers cannot be swapped."""
        r738 = self.r710.r738
        k = self.mod.kinds(r738)
        self.assertEqual(k, {"the tokens": G8_RECORDS})
        texts = self.mod.test_layers(self.before, self.after, r738)
        self.assertEqual((list(texts), list(self.mod.PATH), list(self.mod.STEPS), self.mod.REST),
                         (["tokens"], ["pre_r738", "tokens", "current"], ["the tokens", "the rest"], "the rest"))
        lay = json.loads(texts["tokens"])
        self.assertEqual(list(lay), list(self.before))
        self.assertEqual(sorted(r for r in lay if lay[r] != self.before[r]), G8_RECORDS)
        for rid in G8_RECORDS:
            self.assertEqual(lay[rid]["r710"], self.before[rid]["r710"], rid)                # R737's annotations
            self.assertEqual(self.mod.content(lay[rid]), self.mod.content(self.after[rid]), rid)   # the new text
            self.assertEqual(list(lay[rid]), list(self.before[rid]), rid)
            moved = sorted(f for f in self.before[rid] if lay[rid][f] != self.before[rid][f])
            self.assertEqual(moved, ["transliteratedWords"], rid)
        rest = sorted(r for r in lay if lay[r] != self.after[r])
        self.assertEqual(rest, NAMED)
        self.assertEqual([r for r in rest if self.mod.content(lay[r]) != self.mod.content(self.after[r])], [])
        self.assertTrue(set(rest) <= set(r738.TEXT) | set(r738.OPEN_VARIANTS) | set(r738.FLAGS_WITHDRAWN))
        broken = json.loads(json.dumps(self.after))
        broken["KH8"]["extra"] = 1
        with self.assertRaises(AssertionError):
            self.mod.token_swapped(self.before, broken, ["KH8"])
        self.need_report()
        s = self.data["sources_of_moves"]
        self.assertEqual((s["path"], s["steps"]), (list(self.mod.PATH), list(self.mod.STEPS)))
        self.assertEqual(hashlib.sha256(texts["tokens"].encode("utf-8")).hexdigest(), s["layers_sha256"]["tokens"])
        self.assertEqual(self.data["kinds"], k)

    def test_steps_of_move_names_the_rest(self):
        """steps_of_move names the step at which a value moves along the three layers; a value that differs between the
        test layer and the new layer is one that moves at 'the rest', which stops the adoption."""
        self.assertEqual(self.mod.steps_of_move(1, 2, 2), "the tokens")
        self.assertEqual(self.mod.steps_of_move(1, 1, 2), "the rest")
        self.assertEqual(self.mod.steps_of_move(1, 2, 3), "the tokens + the rest")
        self.assertEqual(self.mod.steps_of_move(1, 1, 1), "unchanged")
        src = inspect.getsource(self.mod.main)
        self.assertIn("raise SystemExit(\"R738's adoption stops: a value moves between the test layer", src)
        self.assertLess(src.index("if rest_moves:"), src.index("OUT_JSON.write_text("))    # it stops before writing

    def _r733(self):
        return _load("r733_for_r738_adoption_test", self.mod.R733)

    def test_r525_inputs_under_r733s_parsers(self):
        """R714's mark, on the new layer: R525's inputs (R733's load_r525 and pools_of) do not move, under R525's
        committed parser or under parser L: KH 8 and MA 6 are not Haghia Triada tablets, which R525 reads. Every pool is
        the same list on both layers, with the units R737's adoption recorded on its new layer (the layer before R738).
        R733's guard refuses R732's layer, one of its registered targets, under any other name."""
        r733 = self._r733()
        layers = {"pre_r738": self.before, "current": self.after}
        shas = {t: hashlib.sha256(self.mod.layer_text(x).encode("utf-8")).hexdigest() for t, x in layers.items()}
        self.assertEqual(shas["pre_r738"], self.mod.PRE_R738_SHA)
        try:
            mods = {p: r733.load_r525(p) for p in self.mod.R525_PARSERS}
        except (OSError, subprocess.CalledProcessError, r733.GateFailure):
            self.skipTest("R525's pinned blob is not in the git object database")
        moved = {}
        for p in self.mod.R525_PARSERS:
            inp = {t: self.mod.r525_inputs(r733, mods[p], t, x, shas[t]) for t, x in layers.items()}
            moved[p] = self.mod.inputs_moved(inp["pre_r738"], inp["current"])
        for p in self.mod.R525_PARSERS:
            mv = moved[p]
            units = {t: self.r737["r525_parser_l"]["units"][p]["current"][t] for t in self.mod.R525_TESTS}
            self.assertEqual({t: mv[t]["units"] for t in self.mod.R525_TESTS}, {t: [u, u] for t, u in units.items()}, p)
            self.assertEqual({t: mv[t]["moved"] for t in self.mod.R525_TESTS}, {t: {} for t in self.mod.R525_TESTS}, p)
            self.assertTrue(all(mv[t]["pool_equal"] for t in self.mod.R525_TESTS), p)
            self.assertEqual(mv["n_admin"][0], mv["n_admin"][1], p)
            self.assertEqual(mv["grain_lead"][0], mv["grain_lead"][1], p)
        _, r732_layer, *_ = self.r710.build(with_r734=False)              # R732's layer: one of R733's targets
        r732_sha = hashlib.sha256(self.mod.layer_text(r732_layer).encode("utf-8")).hexdigest()
        self.assertEqual(r732_sha, r733.LAYERS["r732"]["sha256"])
        with self.assertRaises(SystemExit):
            self.mod.r525_inputs(r733, mods["L"], "pre_r738", r732_layer, r732_sha)
        self.need_report()
        rec = self.data["r525_parser_l"]
        self.assertEqual(rec["inputs_moved"], json.loads(json.dumps(moved)))
        self.assertEqual(rec["layers_sha256"], shas)
        self.assertIsNone(self.data["r525_test_layer"])          # the inputs do not move, so not computed there

    def test_r525_parser_l_recorded(self):
        """The recorded check of R714's mark under parser L: each test's calls, label and branch are R733's rules applied
        to its recorded result; it ran at R525's own count or, where a call was not decided on one of the layers, at
        R733's registered count on both, with R733's fresh seeds; C22's status on each layer is R733's over every
        combination of the calls; R733's registered statuses are its report's; the pools are the same on both layers,
        so every test gives one result on both, and that result is R737's on the same layer, engine, seed and count."""
        self.need_report()
        r733 = self._r733()
        rec = self.data["r525_parser_l"]
        rep = json.loads(self.mod.R733_REPORT.read_text(encoding="utf-8"))
        self.assertEqual(list(rec["probes"]), list(r733.LABELLED))
        for t, by_layer in rec["probes"].items():
            self.assertEqual(sorted(by_layer), sorted(self.mod.R525_LAYERS), t)
            self.assertIn(rec["nperm"][t], (r733.OWN["nperm"][t], r733.FRESH["nperm"]), t)
            for tag, r in by_layer.items():
                self.assertEqual((r["nperm"], r["seed"]), (rec["nperm"][t], r733.FRESH["seeds"][t]), (t, tag))
                self.assertEqual((r["label"], r["branch"], r["calls"]),
                                 (r733.label_of(t, r), r733.branch(t, r), r733.calls(t, r)), (t, tag))
            if rec["nperm"][t] == r733.OWN["nperm"][t]:
                self.assertTrue(all(len(r["calls"]) == 1 for r in by_layer.values()), t)
            self.assertEqual(by_layer["pre_r738"], by_layer["current"], t)                 # the same pools
            ref = self.r737["r525_parser_l"]["probes"][t]["current"]          # R737's run: this layer, engine and seed
            if ref["nperm"] == rec["nperm"][t]:
                self.assertEqual(by_layer["pre_r738"], ref, t)                # at the same count, the same result
        for tag in self.mod.R525_LAYERS:
            self.assertEqual(rec["c22_under_L"][tag], r733.decided(r733.c22_statuses(
                {t: rec["probes"][t][tag]["calls"] for t in r733.COMMITTED_LABELS})), tag)
        self.assertEqual(rec["r733_registered"], {"verdict": rep["verdict"], "L": rep["label_statuses"]["L"],
                                                  "calls_L_on_r732": rep["states"]["r732"]["L"]["calls"]})
        self.assertEqual(rec["mark_premise_holds"], rec["c22_under_L"]["current"] == "HOLDS")
        # the run's values: R525's own counts (none escalated), R733's registered calls on both layers, the same pools
        self.assertEqual((rep["round"], rep["mode"]), ("R733", "registered"))
        self.assertEqual(rec["nperm"], {"H1": 20000, "H2": 20000, "H4": 20000, "H3": 50000})
        self.assertEqual(rec["nperm"], {t: r733.OWN["nperm"][t] for t in rec["nperm"]})
        self.assertEqual({t: [v[tag]["n_units"] for tag in self.mod.R525_LAYERS] for t, v in rec["probes"].items()},
                         {"H1": [193, 193], "H2": [48, 48], "H4": [13, 13], "H3": [7, 7]})
        for tag in self.mod.R525_LAYERS:
            self.assertEqual({t: rec["probes"][t][tag]["calls"] for t in r733.LABELLED},
                             rec["r733_registered"]["calls_L_on_r732"], tag)
        self.assertEqual(rec["c22_under_L"], {"pre_r738": "HOLDS", "current": "HOLDS"})
        self.assertEqual({t: [(round(v[tag]["obs_mean"] - v[tag]["null_mean"], 4), round(v[tag]["p"], 4))
                              for tag in self.mod.R525_LAYERS] for t, v in rec["probes"].items()},
                         {"H1": [(0.0415, 0.0001)] * 2, "H2": [(0.1286, 0.0068)] * 2, "H4": [(0.119, 0.0458)] * 2,
                          "H3": [(-0.0014, 0.5212)] * 2})
        self.assertTrue(rec["mark_premise_holds"], "C22 does not hold under parser L on the new layer: R714's mark "
                                                   "rests on R733's verdict, and whether it stays is the user's call")

    def test_sign_reader_gold(self):
        """The gold does not move in a step G8 record or in a held-out document (recomputed with
        tools/signreader/scoring.py on tools/signreader/config.py's held-out documents and on the three records: the
        reader's gold does not split '+[ ]' from the site's label); none of the three is held out. After the chain: the
        report records the same, on the three layers."""
        sc, cfg = _signreader("scoring"), _signreader("config")
        r738 = self.r710.r738
        held = sorted(set(r738.TEXT) & set(cfg.HELDOUT_DOCS))
        self.assertEqual(held, [])
        moved_held = [d for d in cfg.HELDOUT_DOCS if sc.gold_tokens(d, self.before) != sc.gold_tokens(d, self.after)]
        self.assertEqual(moved_held, [])
        gold = {d: [[list(x) for x in sc.gold_tokens(d, lay)] for lay in (self.before, self.after)]
                for d in sorted(r738.TEXT)}
        self.assertEqual([d for d, g in gold.items() if g[0] != g[1]], [])
        self.need_report()
        resc = self.data["rescore"]
        self.assertEqual(sorted(resc["g8_gold"]), G8_RECORDS)
        self.assertEqual({d: [g["pre_r738"], g["current"]] for d, g in resc["g8_gold"].items()}, gold)
        self.assertEqual({d: g["tokens"] for d, g in resc["g8_gold"].items()}, {d: g[1] for d, g in gold.items()})
        self.assertEqual({d: (g["moves"], g["held_out"]) for d, g in resc["g8_gold"].items()},
                         {d: (False, False) for d in G8_RECORDS})
        self.assertEqual((resc["g8_new_gold_signs"], resc["g8_gold_signs_gone"]), ({}, {}))
        self.assertEqual(resc["gold_changed"], {})
        self.assertTrue(resc["test_layer_equals_new_layer"])

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        """28 tracked scripts named the current corpus when R738 ran (R737's 26 and R738's two), every one of them
        classified (R733's script among them, which reads no current corpus); R737's two are reclassified (its errata
        module is not re-run after R738, its adoption stops with a message), R736's census still runs, and the report
        records the same. The scripts that R739 and R740 added are classified by R740's adoption round and taken out of
        the scan here."""
        cons = self.mod.consumers()
        r740 = _load("r740_adoption_for_r738_test", "analysis/r740_current_corpus_adoption.py")
        r741 = _load("r741_adoption_for_r738_test", "analysis/r741_current_corpus_adoption.py")
        later = (set(r740.CONSUMERS) | set(r741.CONSUMERS)) - set(self.mod.CONSUMERS)
        self.assertEqual(sorted(later), ["analysis/r739_younger_later_pages_census.py",
                                         "analysis/r740_current_corpus_adoption.py",
                                         "analysis/r740_younger_later_text_errata.py",
                                         "analysis/r741_current_corpus_adoption.py",
                                         "analysis/r741_first_editions_errata.py"])
        later |= R742_SCRIPTS | R743_SCRIPTS | R744_SCRIPTS | R745_SCRIPTS | R746_SCRIPTS
        self.assertEqual(set(cons["unclassified"]) - later, set())
        cons = {"found": [f for f in cons["found"] if f not in later],
                "unclassified": [f for f in cons["unclassified"] if f not in later],
                "classified_not_found": cons["classified_not_found"]}
        self.assertEqual(cons["unclassified"], [])
        self.assertEqual(cons["classified_not_found"], [])
        self.assertEqual(len(cons["found"]), 28)
        self.assertEqual(cons["found"], sorted(self.mod.CONSUMERS))
        r737 = _load("r737_adoption_for_r738_test", "analysis/r737_current_corpus_adoption.py")
        self.assertEqual(sorted(set(self.mod.CONSUMERS) - set(r737.CONSUMERS)),
                         ["analysis/r738_current_corpus_adoption.py", "analysis/r738_lost_elements_errata.py"])
        self.assertEqual(set(r737.CONSUMERS) - set(self.mod.CONSUMERS), set())
        self.assertIn("with_r738=False", self.mod.CONSUMERS["analysis/r737_current_corpus_adoption.py"])
        self.assertIn("not re-run after R738", self.mod.CONSUMERS["analysis/r737_younger_census_errata.py"])
        self.assertIn("it still runs", self.mod.CONSUMERS["analysis/r736_younger_bullets_census.py"])
        self.assertIn("build(with_r738)", self.mod.CONSUMERS["analysis/r710_current_corpus.py"])
        self.need_report()
        self.assertEqual(self.data["consumers"], cons)

    def test_r737_adoption_stops_with_a_message(self):
        """R737's adoption script stops with a message before it builds anything (its layer is no longer the current
        corpus), and builds R737's layer with build(with_r738=False) where it would run (R737's change to R735's)."""
        r737 = _load("r737_adoption_stop_for_r738_test", "analysis/r737_current_corpus_adoption.py")
        self.assertEqual(r737.POST_R737_SHA, self.mod.PRE_R738_SHA)
        self.assertNotEqual(self.mod.sha(self.mod.CURRENT), r737.POST_R737_SHA)
        src = inspect.getsource(r737.main)
        stop = src.index("if sha(CURRENT) != POST_R737_SHA:")
        self.assertLess(stop, src.index("r710.build("))
        self.assertIn("raise SystemExit(", src[stop:src.index("r710.build(")])
        self.assertIn("_, after, log_after, *_ = r710.build(with_r738=False)", src)
        with self.assertRaises(SystemExit) as cm:                 # and it does stop
            r737.main()
        self.assertIn("the current corpus has moved on since R737", str(cm.exception))

    def test_r714_names_the_refresh(self):
        """R714's docstring names R738's refresh (--refresh-corrections r738), as it names R735's and R737's."""
        r714 = (ROOT / "analysis" / "r714_round_inventory.py").read_text(encoding="utf-8")
        self.assertIn("R738's: r738,\non the layer with step G8", r714)
        self.assertIn("reports/r738/, reports/r740/, reports/r741/, reports/r742/, reports/r743/ and "
                      "reports/r746/current_corpus_adoption.json", r714)     # R746's wording

    def test_no_script_run_on_the_current_corpus_reads_translated_words(self):
        """None of the scripts run on the current corpus names translatedWords, itself or in a local module it names,
        and R733's script (the parser-L check calls its functions) does not name it itself: 46 distinct scripts (R711's
        17 rounds, R712's 21 sources, R713's 2 re-runs, the 4 KU-RO / KI-RO rounds and 3 other readers). Five of them
        name the site's labels VIR+[?] or HIDE+[?] in their own text (recorded, not a guard); the report records the
        same."""
        rec = self.mod.translated_words_readers()
        self.assertEqual((rec["read_translatedWords"], rec["missing"]), ({}, []))
        self.assertEqual(rec["harness_names_translatedWords"], {self.mod.R733: False})
        self.assertEqual(rec["n_scripts"], len(rec["scripts"]))
        self.assertEqual((rec["n_scripts"], rec["lists"]), (46, {"r711": 17, "r712": 21, "r713": 2, "kuro_kiro": 4,
                                                                 "other": 3}))
        lab = self.mod.label_readers(rec["scripts"])
        self.assertEqual(lab, ["analysis/r458_diachronic_axis.py", "analysis/r527_arithmetic_error_typology.py",
                               "analysis/r532_number_agreement_test.py", "analysis/r547_damage_survivorship_audit.py",
                               "analysis/r564_target_309family.py"])
        self.need_report()
        self.assertEqual(self.data["translated_words_readers"], rec)
        self.assertEqual(self.data["label_readers"], lab)

    def test_snapshot_before_reproduces_from_git(self):
        try:
            snap = self.mod.snapshot_before(self.mod.SNAPSHOT_REV)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        self.assertEqual(snap, self.prev)

    def test_snapshot_before_is_r737s_state(self):
        """The values before this round are those R737's adoption recorded after its own regeneration: R711's and R712's
        verdicts (no R712 claim moved in R737), R713's X1 retraction, R714's 136 results, its downgrades and its mark on
        R525 (refreshed by r737, one MARKED line), and R737's layer, change log and manifest (G7 2, H 607; open variants
        198 in 147 records; 11 resolved); the reports' input hashes name R737's layer."""
        p, r737 = self.prev, self.r737
        self.assertEqual((p["r711"]["verdict"], p["r712"]["verdict"]), (r737["r711"]["verdict"][1],
                                                                        r737["r712"]["verdict"][1]))
        self.assertEqual(r737["r712"]["claims_moved"], {})
        self.assertEqual(r737["r713"]["moved"], {})                     # R737 moved no R713 value
        self.assertTrue(p["r713"]["X1_retract_1_87x"])
        self.assertEqual((p["r714"]["important_results_that_hold"], p["r714"]["downgraded"]),
                         (r737["r714"]["important_results_that_hold"][1], r737["r714"]["downgraded"][1]))
        self.assertEqual((p["r714"]["corrections_refreshed_by"], p["r714"]["downgrades_marked"]),
                         ("r737", r737["r714"]["marks"]))
        self.assertEqual([x.split(" (")[0] for x in p["r714"]["marked_lines"]], ["MARKED   R525"])
        self.assertEqual((p["layer"]["sha256"], p["layer"]["manifest_text_sha256"]),
                         (r737["layer_sha256"]["current"], r737["input_hashes"]["manifest"]))
        for rep in ("r711", "r712", "r713"):
            self.assertEqual(p[rep]["input_hashes"]["current"], r737["layer_sha256"]["current"], rep)
        lay = p["layer"]
        self.assertEqual((lay["corrections"]["G7"], lay["corrections"]["H"], lay["open_variants"],
                          lay["open_variant_records"], lay["resolved_variant_records"]), (2, 607, 198, 147, 11))
        self.assertNotIn("G8", lay["corrections"])
        c22 = p["r712"]["claims"]["C22"]
        seen = json.loads(self.mod.R733_REPORT.read_text(encoding="utf-8"))["controls"]["expected_G6_G7"]["r732"]
        self.assertEqual((c22["status"], c22["current"]), (seen["r712_status"], seen["labels"]))

    def test_snapshot_agrees_with_r737s_errata_test(self):
        """R737's errata test pins the manifest's values as R737 left them in a constant (R737_MANIFEST); the snapshot
        holds the same values, read from the manifest committed at 8ad9119, so the two tests cannot drift apart."""
        t737 = _load("test_r737_errata_for_r738_test", "tests/test_r737_younger_census_errata.py")
        m, lay = t737.R737_MANIFEST, self.prev["layer"]
        self.assertEqual((m["outputs"]["linear_a_current.json"], m["outputs"]["changelog.tsv"]),
                         (lay["sha256"], lay["changelog_sha256"]))
        for key in ("changed_records", "corrections", "open_variant_records", "open_variants", "resolved_variant_records"):
            self.assertEqual(m[key], lay[key], key)

    def test_layer_counts(self):
        """The new layer and its change log are R710's build, as the manifest pins them: G8 4 rows, H 607 (111 marks
        withheld and 11 edge marks on both layers, recomputed from R710's change logs), corrections in 459 records
        (458 before), open variants 199 in 148 records (198 in 147), 11 resolved, flags 44 -> 41. The manifest is the
        one R738 left, before R740 regenerated it (before_r740.json)."""
        manifest = self.prev740["layer"]                       # the manifest as R738 left it, before R740
        self.assertEqual((manifest["corrections"]["G8"], manifest["corrections"]["H"]), (4, 607))
        self.assertEqual((manifest["changed_records"], self.prev["layer"]["changed_records"]), (459, 458))
        self.assertEqual((manifest["open_variants"], manifest["open_variant_records"],
                          manifest["resolved_variant_records"]), (199, 148, 11))
        self.assertEqual([len(self.before_log.held), len(self.after_log.held)], [111, 111])
        self.assertEqual([sum(1 for r in log.rows if r[1] == "H" and r[6] == self.r710.r732.EDGE_REF)
                          for log in (self.before_log, self.after_log)], [11, 11])
        self.assertEqual([sum(len((r.get("r710") or {}).get("flags", [])) for r in lay.values())
                          for lay in (self.before, self.after)], [44, 41])
        text = self.mod.layer_text(self.after).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), manifest["sha256"])
        log = self.mod.log_text(self.after_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), manifest["changelog_sha256"])

    def test_adoption_records(self):
        """The report's layer block: step G8's four rows in its three records and step H's 607 on both layers, the
        withheld and edge marks, the open and resolved variant records and the flags, as the manifest and R710's change
        logs give them; the report pins the regenerated layer."""
        self.need_report()
        r738 = self.r710.r738
        manifest = self.prev740["layer"]                       # the manifest as R738 left it, before R740
        self.assertEqual(self.data["changed_records"], self.inv["changed_records"])
        self.assertEqual(self.data["annotated_records"], self.inv["annotated_records"])
        self.assertEqual((self.data["corrections_G8"], self.data["corrections_H"]),
                         (manifest["corrections"]["G8"], manifest["corrections"]["H"]))
        self.assertEqual((self.data["corrections_G8"], self.data["corrections_H"]), (4, 607))
        self.assertEqual(self.data["corrections_H_before"], self.prev["layer"]["corrections"]["H"])      # 607
        self.assertEqual((self.data["withheld_h_marks"], self.data["edge_marks"]), ([111, 111], [11, 11]))
        self.assertEqual(self.data["flags"], [44, 41])
        g8 = [r for r in self.after_log.rows if r[1] == "G8"]                 # recomputed: R710's change log
        self.assertEqual((len(g8), sorted({r[0] for r in g8})), (self.data["corrections_G8"], sorted(r738.TEXT)))
        self.assertEqual(self.data["kinds"], self.mod.kinds(r738))
        self.assertEqual(self.data["decisions"], r738.DECISIONS)
        self.assertEqual(self.data["adopted"], "r738_lost_elements_errata")
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R738_SHA)
        self.assertEqual(manifest["sha256"], self.mod.POST_R738_SHA)
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]),
                         (manifest["open_variant_records"], manifest["resolved_variant_records"]))
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]), (148, 11))

    def test_results_file_is_the_transcript_not_a_placeholder(self):
        """The results file is the adoption's transcript, and its summary lines state the report's numbers: the LAYER
        block, both WORDS lines, the R711 block, the R712 block, R713's line, the R714 block, R525's premise line, the
        SOURCES verdict line, the RESCORE line and the CONSUMERS line."""
        self.need_report()
        text = (ROOT / "analysis" / "r738_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        self.assertFalse(text.lstrip().upper().startswith("PLACEHOLDER"))
        self.assertIn("R738 -- STEP G8 AND SKO ZC 1'S OPEN VARIANT ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES", text)
        self.assertIn("SOURCES  (post hoc): where the moves come from.", text)
        self.assertIn("SOURCES  every value that moves, moves at the test layer (step G8's tokens); none moves between "
                      "the test layer and the new layer", text)
        self.assertIn("the column moves by R714's marks alone in: ", text)
        self.assertIn("R525     R714's mark, checked on the new layer", text)
        self.assertIn("RESIDUE  R735's translated_words_residue knows no step G8 and is not called here", text)
        d, lines = self.data, text.splitlines()
        self.assertIn(f"LAYER    step G8 adopted (the lead's decision of 2026-11-23, on the user's answer of 2026-11-22; "
                      f"{len(d['decisions'])} decisions): G8 {d['corrections_G8']} rows in {len(d['changed_records'])} "
                      f"records ({', '.join(d['kinds']['the tokens'])}: the tokens); H {d['corrections_H_before']} -> "
                      f"{d['corrections_H']} ({d['withheld_h_marks'][1]} marks withheld, {d['withheld_h_marks'][0]} "
                      f"before; edge marks {d['edge_marks'][0]} -> {d['edge_marks'][1]})", lines)
        inv, log = d["invariants"], d["invariants"]["changelog"]
        self.assertIn(f"         text moves in {len(inv['changed_records'])} records (step G8's); annotations move in "
                      f"{len(inv['annotated_records'])}; records that lose their 'r710' key: "
                      f"{len(inv['r710_key_dropped'])}", lines)
        self.assertIn(f"         change log: {log['gained']} rows gained ({log['gained_by_class']}), {log['lost']} "
                      f"lost ({log['lost_by_class']}); only G8 and H rows move, the H rows as R738's census found "
                      f"them: {log['holds']}", lines)
        for name, label in (("standard", "standard damage filter (R687/R692/R698)"), ("r705", "R705's lexicon")):
            c = d["word_census"][name]
            self.assertIn(f"WORDS    {label}: {c['types'][0]} types / {c['tokens'][0]} tokens -> {c['types'][1]} / "
                          f"{c['tokens'][1]}; types lost: {', '.join(c['types_lost']) or 'none'}; gained: "
                          f"{', '.join(c['types_gained']) or 'none'}", lines)
        self.assertIn("  corpora handed to the sandbox (sha256): "
                      + " | ".join(f"{v[:16]}..." for v in d["kuro_kiro_corpora_sha256"].values()), lines)
        self.assertIn("R711     verdict {} -> {}; rounds whose current-corpus labels move: ".format(*d["r711"]["verdict"])
                      + str(d["r711"]["labels_moved"] or "none"), lines)
        self.assertIn("         current-corpus p-values and powers that move (seed 0): "
                      + str(sorted(d["r711"]["numbers_moved"]) or "none"), lines)
        self.assertIn("R712     verdict {} -> {}; claims that move: {}".format(*d["r712"]["verdict"],
                                                                            len(d["r712"]["claims_moved"])), lines)
        for cid, m in d["r712"]["claims_moved"].items():
            self.assertIn(f"  {cid}: {m['status'][0]} -> {m['status'][1]}; {m['current'][0]} -> {m['current'][1]}",
                          lines)
        self.assertIn(f"         post-hoc diagnostics that move: {d['r712']['post_hoc_moved'] or 'none'}", lines)
        self.assertIn(f"R713     re-runs that move: {sorted(d['r713']['moved']) or 'none'}", lines)
        rec = d["r714"]
        self.assertIn("R714     important results that hold {} -> {}; downgraded {} -> {}; corrections column moves "
                      "in: {} (refreshed by r738)".format(*rec["important_results_that_hold"], *rec["downgraded"],
                                                          rec["column_moved"] or "none"), lines)
        self.assertIn(f"         the column moves by R714's marks alone in: "
                      f"{rec['column_moved_by_marks_alone'] or 'none'}; with R712 / R713's values on the new layer in: "
                      f"{rec['column_moved_with_values'] or 'none'}", lines)
        self.assertIn(f"         the premise of R714's mark holds on the new layer (C22 holds under L): "
                      f"{d['r525_parser_l']['mark_premise_holds']}", lines)
        resc = d["rescore"]
        self.assertIn("RESCORE  held-out documents whose gold moves with R738: "
                      + str(sorted(resc["gold_changed"]) or "none"), lines)
        self.assertIn(f"CONSUMERS of the current corpus (tracked scripts in analysis/ and tools/): "
                      f"{len(d['consumers']['found'])}; unclassified: {d['consumers']['unclassified'] or 'none'}", lines)
        # the SOURCES lines: one for each value that moves, and what did not run because nothing moved
        s = d["sources_of_moves"]
        self.assertIn("  R711: no current-corpus label or seed-0 value moves, so no round runs on the test layer", lines)
        for cid, key in (("C11", "read"), ("C23", "J")):
            v = s["r712_claims"][cid][key]
            self.assertIn(f"  R712 {cid} {key}: " + " | ".join(str(x) for x in v["values"]) + f" -> {v['steps']}", lines)
        d1 = [x["tokens"] for x in s["r712_D1"]]
        self.assertIn("  R712 D1 tokens, read / function / opaque of all: " + " | ".join(
            f"{x['read']} / {x['function']} / {x['opaque']} of {x['total']}" for x in d1)
            + " -> read the tokens, total the tokens", lines)
        self.assertIn("  R712 D5 lexical tokens / types / damaged tokens dropped: " + " | ".join(
            f"{x['lexical_tokens']} / {x['types']} / {x['damaged_lexical_dropped']}" for x in s["r712_D5"])
            + " -> lexical_tokens the tokens, damaged_lexical_dropped the tokens", lines)
        self.assertIn("  R727 repository benchmark pairs lost / gained against R737's layer: none", lines)
        self.assertIn("R727     against R737's re-run nothing moves, so it does not run on the test layer", lines)
        self.assertEqual(sum(x.startswith("  R712 C") and " -> " in x and " | " in x for x in lines),
                         len(d["r712"]["claims_moved"]))                  # a line for each claim that moves, no other

    def test_kuro_outcomes(self):
        """Every tracked KU-RO / KI-RO value parses on the new layer; R716's finding stands (HT 127b MISMATCH); the runs on
        the baseline and on the layer before R738 are those R737's adoption recorded on the baseline and on its new layer
        (the same scripts on the same corpora); the report records the sha256 of the three corpora the sandbox runs were
        handed; where a results file differs between the layer before R738 and the new layer, the test layer's file is
        the new layer's."""
        self.need_report()
        runs = self.data["kuro_kiro_runs"]
        self.assertEqual(sorted(runs), sorted(self.mod.SCRIPTS))
        self.assertEqual(runs["r459"]["current"]["HT127b"][3], "MISMATCH")   # R716's finding stands
        for rnd, v in runs.items():
            self.assertNotIn(None, v["current"].values(), rnd)                 # every tracked value is parsed
            self.assertEqual((v["baseline"], v["pre_r738"]),                   # the layer before R738 is R737's
                             (self.r737["kuro_kiro_runs"][rnd]["baseline"], self.r737["kuro_kiro_runs"][rnd]["current"]),
                             rnd)
        self.assertEqual(self.data["kuro_kiro_corpora_sha256"],              # the files the sandbox runs were handed
                         {"baseline": self.mod.sha(self.mod.BASELINE), "pre_r738": self.mod.PRE_R738_SHA,
                          "current": self.mod.POST_R738_SHA})                 # R738's layer (R740 came later)
        self.assertEqual(len(set(self.data["kuro_kiro_corpora_sha256"].values())), 3)
        same = self.data["kuro_kiro_results_identical_pre_vs_current"]
        self.assertEqual(sorted(self.data["kuro_kiro_results_diff"]), sorted(r for r, v in same.items() if not v))
        s = self.data["sources_of_moves"]
        self.assertEqual(sorted(s["kuro_test_equals_new"]), sorted(r for r, v in same.items() if not v))
        self.assertTrue(all(s["kuro_test_equals_new"].values()))
        # the run's values: no outcome moves, and the four results files are identical on the two layers (step G8
        # changes four logogram tokens of two tablets). R397's closure 60.9 % = 14/23 (60.0 % = 15/25 on the baseline),
        # R459's 15/25 closing sections and HT 127b's 278 vs 292 MISMATCH, R533's medians 1.00 vs 90.25, p 0.0002 and
        # mass ratio 0.191, R558's HT 34 KI-RO 30 (37 on the baseline) and its verdict (e), the same on all three
        for rnd, v in runs.items():
            self.assertEqual(v["pre_r738"], v["current"], rnd)
        self.assertEqual([runs["r397"][t]["closure"] for t in ("baseline", "current")],
                         [["60.0", "15", "25"], ["60.9", "14", "23"]])
        self.assertEqual([[runs["r459"][t]["closing_sections"], runs["r459"][t]["HT127b"]]
                          for t in ("baseline", "current")],
                         [[["16", "26", "61.5"], ["292", "291", "+1", "NEAR-FRAC"]],
                          [["15", "25", "60.0"], ["278", "292", "-14", "MISMATCH"]]])
        r533 = runs["r533"]["current"]
        self.assertEqual((r533["kiro_median"][1], r533["kuro_median"][1], r533["kiro_vs_kuro"][1], r533["mass_ratio"]),
                         ("1.00", "90.25", "0.0002", ["0.191"]))
        self.assertEqual([runs["r558"][t]["HT34_kiro"] for t in ("baseline", "current")], [["37"], ["30"]])
        self.assertEqual(len({tuple(v["verdict_e"]) for v in runs["r558"].values()}), 1)     # verdict (e) unchanged
        self.assertEqual(same, {"r397": True, "r459": True, "r533": True, "r558": True})
        self.assertEqual((self.data["kuro_kiro_results_diff"], s["kuro_lines"], s["r558_exclusions"]), ({}, {}, None))

    def test_r711_to_r714_values_are_the_committed_ones(self):
        """R711-R714's values after the round are those the reports held until R740 regenerated them on its own layer
        (before_r740.json; regenerated on R738's layer, R714 by --refresh-corrections r738), and before it the snapshot's;
        the moved sets are recomputed from those reports against the snapshot; R714 keeps its one mark, R525's, where
        R712's C22 row is the one R733 examined."""
        self.need_report()
        d, prev = self.data, self.prev
        r711, r712, r713, r714 = (self.prev740[x] for x in ("r711", "r712", "r713", "r714"))   # R738's, before R740
        self.assertEqual(d["r711"]["verdict"], [prev["r711"]["verdict"], r711["verdict"]])
        self.assertEqual(d["r712"]["verdict"], [prev["r712"]["verdict"], r712["verdict"]])
        for rep in (r711, r712, r713):
            self.assertEqual(rep["input_hashes"]["current"], d["layer_sha256"]["current"])
        self.assertEqual(self.prev740["layer"]["sha256"], d["layer_sha256"]["current"])
        lab_now = r711["labels_current"]
        self.assertEqual(d["r711"]["labels_moved"],
                         sorted(x for x, v in lab_now.items() if prev["r711"]["labels_current"].get(x) != v))
        moved711 = d["r711"]["numbers_moved"]
        for rnd, now in r711["moved_p_or_power"].items():
            old = {p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(rnd, [])}
            new = {p: b for p, _, b in now}
            vals = {p: [old.get(p), new.get(p)] for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)}
            n = [prev["r711"]["n_moved"].get(rnd), r711["n_moved"][rnd]]
            self.assertEqual(moved711.get(rnd), {"n_moved": n, "values": vals} if vals or n[0] != n[1] else None, rnd)
        self.assertNotEqual(r711["fingerprint"], prev["r711"]["fingerprint"])      # its fingerprint moves with the layer
        rows = r712["claims"]
        self.assertEqual(sorted(c for c in rows if rows[c] != prev["r712"]["claims"].get(c)),
                         sorted(d["r712"]["claims_moved"]))
        for cid, m in d["r712"]["claims_moved"].items():
            self.assertEqual([m["status"][1], m["current"][1]], [rows[cid]["status"], rows[cid]["current"]], cid)
        self.assertEqual(d["r712"]["post_hoc_moved"],
                         sorted(x for x, v in r712["post_hoc"].items() if prev["r712"]["post_hoc"].get(x) != v))
        now713 = {x: r713[x] for x in ("X1_w_findspot_0", "X2_current", "X3_current")}
        self.assertEqual(d["r713"]["moved"], {x: [prev["r713"][x], v] for x, v in now713.items() if prev["r713"][x] != v})
        self.assertEqual(prev["r713"]["X1_w_findspot_0"], now713["X1_w_findspot_0"])      # X1 runs on the baseline
        self.assertTrue(r713["X1_retract_1_87x"])
        self.assertEqual(r714["corrections_refreshed_by"], "r738")
        column = r714["corrected_by_r712_r713"]
        marks = r714["downgrades_marked"]
        col = self.mod.r714_column_moves(prev["r714"]["corrected_by_r712_r713"], column, marks)
        rec = d["r714"]
        self.assertEqual((rec["column_moved"], rec["column_moved_by_marks_alone"], rec["column_moved_with_values"]),
                         (col["moved"], col["by_marks_alone"], col["with_values"]))
        self.assertEqual(rec["marks"], marks)
        self.assertEqual(rec["marks_as_before"], marks == prev["r714"]["downgrades_marked"])
        self.assertEqual(rec["important_results_that_hold"], [prev["r714"]["important_results_that_hold"],
                                                              r714["important_results_that_hold"]])
        self.assertEqual(rec["downgraded"], [prev["r714"]["downgraded"], r714["downgraded"]])
        c22 = r712["claims"]["C22"]                  # R714 wrote the mark: the row R733 examined
        seen = json.loads(self.mod.R733_REPORT.read_text(encoding="utf-8"))["controls"]["expected_G6_G7"]["r732"]
        self.assertEqual((c22["status"], c22["current"]), (seen["r712_status"], seen["labels"]))
        self.assertEqual([x.split(" (")[0] for x in r714["marked_lines"]], ["MARKED   R525"])
        # the run's values. R711: nothing moves
        self.assertEqual(d["r711"]["verdict"], ["CURRENT_CORPUS_RUN_FAIL"] * 2)
        self.assertEqual((d["r711"]["labels_moved"], d["r711"]["numbers_moved"]), ([], {}))
        self.assertEqual(d["r711"]["r703_diagnostic_labels_equal"], [True, True])
        self.assertEqual(d["r711"]["r705_lexicon_current"][0], d["r711"]["r705_lexicon_current"][1])
        # R712: the verdict and every status hold; two claims move in a value's last digit, and two diagnostics
        self.assertEqual(d["r712"]["verdict"], ["SYNOPSIS_REVISED"] * 2)
        self.assertEqual({c: v["status"] for c, v in rows.items() if not v["status"].startswith("HOLDS")},
                         {"C10": "FAILS", "C22": "FAILS", "C21": "NOT_REPRODUCED", "C28": "RUN_FAIL"})
        self.assertEqual({c: v["status"] for c, v in rows.items()},
                         {c: v["status"] for c, v in prev["r712"]["claims"].items()})          # no status moves
        self.assertEqual({c: [m["status"], m["current"]] for c, m in d["r712"]["claims_moved"].items()},
                         {"C11": [["HOLDS_MOVED"] * 2, [{"tokens": 3591.0, "read": 15.8, "func": 56.4, "opaque": 11.1},
                                                         {"tokens": 3591.0, "read": 15.7, "func": 56.4, "opaque": 11.1}]],
                          "C23": [["HOLDS"] * 2, [{"J": 0.0209, "p": 0.0005}, {"J": 0.0208, "p": 0.0005}]]})
        self.assertEqual(d["r712"]["post_hoc_moved"], ["D1_coverage_actual_denominators", "D5_lexical_universe"])
        d1 = [x["D1_coverage_actual_denominators"] for x in (prev["r712"]["post_hoc"], r712["post_hoc"])]
        self.assertEqual(d1[0]["types"], d1[1]["types"])                  # the types do not move: 84 / 627 / 242 of 953
        self.assertEqual([[x["tokens"][k] for k in ("read", "function", "opaque", "total")] for x in d1],
                         [[567, 2026, 399, 2992], [563, 2026, 399, 2988]])      # four read tokens leave the universe
        self.assertEqual([x["tokens"]["shares_pct"] for x in d1], [[19.0, 67.7, 13.3], [18.8, 67.8, 13.4]])
        d5 = [x["D5_lexical_universe"]["current"] for x in (prev["r712"]["post_hoc"], r712["post_hoc"])]
        self.assertEqual([[x[k] for k in ("lexical_tokens", "types", "numerals", "damaged_lexical_dropped")] for x in d5],
                         [[2992, 953, 1664, 621], [2988, 953, 1664, 625]])       # ... as four more damaged tokens
        # R713: no re-run moves
        self.assertEqual(d["r713"]["moved"], {})
        # R714: its results, its downgraded list and its one mark as before; the column moves in R572, with D1's values
        self.assertEqual(rec["important_results_that_hold"], [136, 136])
        self.assertEqual((r714["important_results_that_hold"], len(column)), (136, 136))
        self.assertEqual(rec["downgraded"], [["R433", "R450", "R476", "R479", "R480", "R525", "R564", "R572"]] * 2)
        self.assertEqual(r714["corrected_rounds"], prev["r714"]["corrected_rounds"])
        self.assertEqual(len(r714["corrected_rounds"]), 23)
        self.assertEqual((rec["column_moved"], rec["column_moved_by_marks_alone"], rec["column_moved_with_values"]),
                         (["R572"], [], ["R572"]))
        old572, new572 = prev["r714"]["corrected_by_r712_r713"]["R572"], column["R572"]
        self.assertEqual(old572.replace("19.0/67.7/13.3% of 2992 tokens", "18.8/67.8/13.4% of 2988 tokens"), new572)
        self.assertEqual(old572.count("19.0/67.7/13.3% of 2992 tokens"), 2)          # in C10's note and in C11's
        self.assertTrue(rec["marks_as_before"])
        self.assertEqual([(m["round"], m["claim"], m["marked_by"], m["verdict"], m["decision"], m["source"])
                          for m in marks], [("R525", "C22", "R733", "NOTATION_ARTEFACT",
                                             "the user's decision of 2026-10-26", "reports/r733/notation_retest.json")])
        self.assertEqual(sorted(r for r, x in column.items() if marks[0]["note"] in x), ["R525"])     # R525's row alone

    def test_r714_was_refreshed_from_r712_and_r713_as_r738_left_them(self):
        """R714's refresh by r738 read R712's and R713's reports as they were committed until R740 regenerated them:
        the hashes that its snapshot records are those of the files at the commit before R740 (git history; skipped
        where the history is not available)."""
        r714 = self.prev740["r714"]
        for rel in ("reports/r712/synopsis_recheck.json", "reports/r713/inventory_corrections.json"):
            try:
                blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{R740_SNAPSHOT_REV}:{rel}"],
                                      capture_output=True, check=True).stdout
            except (OSError, subprocess.CalledProcessError):
                self.skipTest("git history not available")
            self.assertEqual(r714["input_hashes"][rel], hashlib.sha256(blob.replace(b"\r\n", b"\n")).hexdigest(), rel)

    def test_sources_of_moves(self):
        """Every value that moves, moves at the test layer (step G8's tokens): no value moves at 'the rest' (R738's
        annotations), the run recorded none, and every recorded step is 'the tokens' or 'unchanged'. Each R711 round
        whose labels or values move was run on the test layer, and its row there is the new layer's. R699's three values
        are recorded along the path."""
        self.need_report()
        s = self.data["sources_of_moves"]
        self.assertEqual(s["moves_at_the_rest"], [])
        steps = []
        for rnd, v in s["r711"].items():
            self.assertTrue(v["test_row_equals_new_layer"], rnd)
            steps += [v["labels"]["steps"], v["n_moved"]["steps"]] + [x["steps"] for x in v["values"].values()]
        self.assertEqual(sorted(s["r711"]), sorted(set(self.data["r711"]["labels_moved"])
                                                   | set(self.data["r711"]["numbers_moved"])))
        for group in ("r712_claims",):
            steps += [x["steps"] for c in s[group].values() for x in c.values()]
        steps += [x["steps"] for x in s["r712_runs"].values()] + [x["steps"] for x in s["r712_status"].values()]
        steps += [x["steps"] for v in s["words"].values() for x in v.values()]
        steps += [x["steps"] for x in s["r727_pairs"].values()]
        steps.append(self.mod.steps_of_move(*s["r699"].values()))
        self.assertTrue(all(x in ("the tokens", "unchanged") for x in steps), steps)
        self.assertEqual(list(s["r699"]), list(self.mod.PATH))
        self.assertEqual(s["r699"]["pre_r738"], self.r737["sources_of_moves"]["r699"]["current"])  # R737's run, same layer
        if s["r713_X2"] is not None or s["r713_X3"] is not None:
            for vals in (s["r713_X2"], s["r713_X3"]):
                if vals is not None:
                    self.assertEqual(vals[1], vals[2])                  # the test layer's values are the new layer's
        if s["r712_D1"] is not None:
            self.assertEqual(s["r712_D1"][1], s["r712_D1"][2])
            self.assertEqual(s["r712_D5"][1], s["r712_D5"][2])
        if s["r558_exclusions"] is not None:
            self.assertEqual(s["r558_exclusions"][1], s["r558_exclusions"][2])
        # the run's values: two R712 claims and two diagnostics move, each at the tokens; nothing else that is tracked
        self.assertEqual((s["r711"], s["r712_status"], s["r712_runs"], s["r713_X2"], s["r713_X3"], s["kuro_lines"],
                          s["r558_exclusions"], s["words"], s["r727_pairs"]), ({}, {}, {}, None, None, {}, None, {}, {}))
        self.assertEqual(s["r712_claims"], {"C11": {"read": {"values": [15.8, 15.7, 15.7], "steps": "the tokens"}},
                                            "C23": {"J": {"values": [0.0209, 0.0208, 0.0208], "steps": "the tokens"}}})
        self.assertEqual([x["tokens"]["total"] for x in s["r712_D1"]], [2992, 2988, 2988])
        self.assertEqual([x["tokens"]["read"] for x in s["r712_D1"]], [567, 563, 563])
        self.assertEqual(len({json.dumps(x["types"], sort_keys=True) for x in s["r712_D1"]}), 1)
        self.assertEqual([(x["lexical_tokens"], x["damaged_lexical_dropped"]) for x in s["r712_D5"]],
                         [(2992, 621), (2988, 625), (2988, 625)])
        r699 = s["r699"]
        self.assertEqual(len({json.dumps(v, sort_keys=True) for v in r699.values()}), 1)
        cur = r699["current"]
        self.assertEqual((cur["label"], cur["elements"], *(round(cur[k], 3) for k in self.mod.R699_KEYS[1:])),
                         ("INDETERMINATE", 198, 0.288, 0.197, 0.091, 0.151))
        self.assertEqual(self.mod.steps_of_move(*r699.values()), "unchanged")
        marks = self.data["r714"]["marks"]
        self.assertEqual(s["r714_marks"],
                         [{"round": m["round"], "claim": m["claim"], "marked_by": m["marked_by"], "verdict": m["verdict"],
                           "decision": m["decision"], "source": m["source"], "steps": "none"} for m in marks])

    def test_r727_rerun(self):
        """R727, run again on the new layer, is compared with its registered report and R737's re-run (both comparisons
        recomputed from the committed reports); the arms that do not read the Linear A corpus reproduce in both; its
        report pins the new layer and the registered Linear A pin, and holds no Linear B glyph, transliteration or AB
        code (R727's licensing boundary); where it moves against R737's re-run, its run on the test layer moves nothing
        against the new layer."""
        self.need_report()
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        old = json.loads(self.mod.R727_REPORT.read_text(encoding="utf-8"))
        r737 = json.loads(self.mod.R737_R727.read_text(encoding="utf-8"))
        for name, ref in (("vs_registered", old), ("vs_r737_rerun", r737)):
            c = cmp[name]
            self.assertEqual(c, self.mod.r727_compare(ref, rep), name)        # recomputed from the committed reports
            self.assertTrue(c["linear_a_free_arms_reproduce"], name)
        if self.mod.r727_moves(cmp["vs_r737_rerun"]):
            self.assertIsNotNone(cmp["test_layer_vs_new_layer"])
            self.assertFalse(self.mod.r727_moves(cmp["test_layer_vs_new_layer"]))
        else:
            self.assertIsNone(cmp["test_layer_vs_new_layer"])
        self.assertEqual(cmp["repo_pairs_vs_r737_layer"]["lost"] + cmp["repo_pairs_vs_r737_layer"]["gained"],
                         sorted(self.data["sources_of_moves"]["r727_pairs"]))
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.POST_R738_SHA)  # R738's layer
        self.assertEqual(rep["local_inputs"]["registered_linear_a_pin"],
                         old["local_inputs"]["repository_lf"][self.mod.LA_PIN])
        text = (REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8")   # R727's licensing boundary
        self.assertIsNone(re.search("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]", text))
        self.assertIsNone(re.search(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])", text))
        self.assertIsNone(re.search(r"\bAB\d\d\b", text))
        # the run's values: the verdicts hold in both comparisons (A UNRELIABLE, B DEGREE_NULL_UNPOWERED, qualifier
        # CH_LA_INTERMEDIATE); against the registered report three rates move and the Linear A words go 1,381 -> 1,337
        # on 144 -> 139 repository pairs, as on R737's re-run; against R737's re-run nothing moves
        for name, ref in (("vs_registered", old), ("vs_r737_rerun", r737)):
            c = cmp[name]
            self.assertEqual(c["verdict_A"], [ref["verdict_A"], rep["verdict_A"]], name)
            self.assertEqual(c["verdict_B"], [ref["verdict_B"], rep["verdict_B"]], name)
            self.assertEqual((c["verdict_A"], c["verdict_B"], c["qualifiers"]),
                             (["UNRELIABLE"] * 2, ["DEGREE_NULL_UNPOWERED"] * 2, [["CH_LA_INTERMEDIATE"]] * 2), name)
        reg, last = cmp["vs_registered"], cmp["vs_r737_rerun"]
        self.assertEqual(reg["rates_moved"], {"C1_deg_fire": [0.025, 0.0375], "C2_deg_fire": [0.015, 0.05],
                                              "C2_fire_present": [0.045, 0.0625]})
        self.assertEqual(([x["words"] for x in reg["census_linear_a"]], reg["repo_LA_pairs"]),
                         ([1381, 1337], [144, 139]))
        self.assertEqual((last["rates_moved"], last["arms_moved"], last["stage_c_moved"]), ({}, {}, {}))
        self.assertEqual(([x["words"] for x in last["census_linear_a"]], last["repo_LA_pairs"]),
                         ([1337, 1337], [139, 139]))
        self.assertEqual(cmp["repo_pairs_vs_r737_layer"], {"lost": [], "gained": []})
        self.assertIsNone(cmp["test_layer_vs_new_layer"])

    def test_rescore_recorded(self):
        """The rescoring on the four corpora: the held-out documents whose gold moves are recorded (none: no G8 record is
        held out and no held-out gold moves), every reader scores on the layer before R738 as R737's adoption recorded on
        its new layer (the same readings on the same corpus), and the test layer scores as the new layer."""
        self.need_report()
        resc = self.data["rescore"]
        self.assertIsNotNone(resc)
        self.assertEqual(resc["gold_changed"], {})
        for tag in self.mod.TAGS:
            self.assertEqual(sorted(resc["readers"][tag]), ["baseline", "current", "pre_r738", "tokens"], tag)
            self.assertEqual(resc["readers"][tag]["tokens"], resc["readers"][tag]["current"], tag)
            r737 = self.r737["rescore"]["readers"][tag]                # the same readings on the same corpora
            self.assertEqual((resc["readers"][tag]["baseline"], resc["readers"][tag]["pre_r738"]),
                             (r737["baseline"], r737["current"]), tag)
        self.assertEqual(resc["default_reader"]["pre_r738"], self.r737["rescore"]["default_reader"]["current"])
        self.assertEqual(resc["default_reader"]["tokens"], resc["default_reader"]["current"])
        # the run's values: no reader's score moves (the gold does not), and the default reader's cells are R737's
        # (signs 324/510 = 0.635 in photos, 442/528 = 0.837 in drawings)
        for tag in self.mod.TAGS:
            self.assertEqual(resc["readers"][tag]["pre_r738"], resc["readers"][tag]["current"], tag)
        self.assertEqual(resc["default_reader"]["pre_r738"], resc["default_reader"]["current"])
        self.assertTrue(resc["test_layer_equals_new_layer"])
        self.assertEqual(sorted(resc["g8_gold"]), G8_RECORDS)
        self.assertEqual({r: (g["moves"], g["held_out"]) for r, g in resc["g8_gold"].items()},
                         {r: (False, False) for r in G8_RECORDS})
        self.assertEqual((resc["g8_new_gold_signs"], resc["g8_gold_signs_gone"]), ({}, {}))
        cells = {k: resc["default_reader"]["current"]["detected+lm+wb"][k]["reader"] for k in ("photo", "drawing")}
        self.assertEqual({k: (v["sign_matches"], v["gold_signs"], round(v["sign_recall"], 3))
                          for k, v in cells.items()}, {"photo": (324, 510, 0.635), "drawing": (442, 528, 0.837)})

    def test_r714_column_moves_attribute_the_marks(self):
        """A round whose correction text moves only by a mark's note moves by R714's marks alone (R525's, citing R733, on
        the user's decision of 2026-10-26); any other move is a move with R712 / R713's values (synthetic columns); a
        mark already there on both sides moves nothing."""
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
        self.assertEqual(self.mod.r714_column_moves(after, moved_too, [mark])["with_values"], ["R525"])
        self.assertEqual(self.mod.r714_column_moves(before, after, [])["by_marks_alone"], [])   # no mark, no attribution

    def test_recorded_inputs(self):
        """The report's three input hashes (the snapshot before R738, the manifest and R738's module) are the committed
        files'."""
        self.need_report()
        self.assertEqual(sorted(self.data["input_hashes"]), ["before_r738.json", "manifest", "r738_module"])
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R738 left it, before R740 regenerated it
                self.assertEqual(self.prev740["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r738.json": REPORT / "before_r738.json",
                    "r738_module": ROOT / "analysis" / "r738_lost_elements_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
