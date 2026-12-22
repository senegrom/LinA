"""R737: R736's finds, step G7, adopted into the current corpus. The layer before the adoption (R735's) and its change
log rebuild byte for byte; the text moves in exactly step G7's record, IO Za 2; the change log moves only by the two G7
rows, and no step H row moves; the annotations move in the eleven records that R737's tables name, and no record loses
its 'r710' key; the word census does not move and R717's TY 2 check holds; the post-hoc test layer differs from the
layer before R737 in IO Za 2 alone, and the new layer differs from it only in the annotations of the ten other records;
R525's inputs under R525's committed parser and R733's parser L do not move, and R733's guard refuses R732's layer; the
sign reader's gold moves in IO Za 2 alone (its signs gain DA); every reader of the current corpus is accounted for,
R736's census among them, R735's adoption stops with a message, and the snapshot of the values before this round
reproduces from git and is R735's state. The adoption's report (reports/r737/current_corpus_adoption.json) must exist
and its results file must be the real transcript, not a placeholder; the recorded KU-RO / KI-RO outcomes, R711-R714
values, R714's mark and its check under parser L, R727's re-run, the rescoring and the sources of the moves must agree
with the committed reports, and none of the scripts run on the current corpus may name translatedWords. The sandbox,
R699, R727 and parser-L probe runs are not repeated here. The run's recorded values are asserted (post hoc).
Since R738 added step G8, R737's own layer is R710's build without R738 (it rebuilds byte for byte), its R711-R714
values and manifest are those R738 found before regenerating them (reports/r738/before_r738.json), and the scripts that
R738 added are classified by R738's adoption round (R739's and R740's by R740's, R741's by R741's)."""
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
REPORT = ROOT / "reports" / "r737"
ADOPTION = REPORT / "current_corpus_adoption.json"
TOOL = ROOT / "tools" / "signreader"
NAMED = ["CRZg3", "IOZa2", "KH8", "KN49", "MA6a", "MA6c", "PEZb7", "PSIZa2", "SYZa11", "SYZa12", "SYZa3"]
R738_SNAPSHOT_REV = "8ad9119"           # the reports as R737 left them, before R738 regenerated them (before_r738.json)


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


class R737CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r737_adoption_test", "analysis/r737_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r737_adoption_test", "analysis/r710_current_corpus.py")
        cls.prev = json.loads((REPORT / "before_r737.json").read_text(encoding="utf-8"))
        cls.prev738 = json.loads((ROOT / "reports" / "r738" / "before_r738.json").read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8"))     # the adoption has run: its report is committed
        cls.r735 = json.loads((ROOT / "reports" / "r735" / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r737=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build(with_r738=False)          # R737's layer (R738 came later)
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r710.r737)

    def need_report(self):
        self.assertIsNotNone(self.data)

    def test_pre_r737_layer_and_change_log_rebuild_byte_for_byte(self):
        """R735's layer and change log rebuild byte for byte from R710 without R737 (build(with_r737=False)): the
        sha256s the adoption pins are those of the layer and change log committed at a0dbee0 (before_r737.json), of the
        layer R735's adoption and R735's errata module recorded, and of the report."""
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R737_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R737_LOG_SHA)
        self.assertEqual(self.prev["layer"]["sha256"], self.mod.PRE_R737_SHA)
        self.assertEqual(self.prev["layer"]["changelog_sha256"], self.mod.PRE_R737_LOG_SHA)
        self.assertEqual(self.r735["layer_sha256"]["current"], self.mod.PRE_R737_SHA)     # R735's layer, as R735 recorded it
        errata = json.loads((ROOT / "reports" / "r735" / "pr14_final_errata.json").read_text(encoding="utf-8"))
        self.assertEqual(errata["layer"]["sha256"], self.mod.PRE_R737_SHA)
        self.assertEqual((self.data["layer_sha256"]["pre_r737"], self.data["changelog_sha256"]["pre_r737"]),
                         (self.mod.PRE_R737_SHA, self.mod.PRE_R737_LOG_SHA))

    def test_text_annotations_and_change_log_move_as_expected(self):
        """The text moves in exactly step G7's one record, IO Za 2; G7 writes two rows, and no row of step H goes or
        comes (607 rows on both layers); the annotations move in the eleven records that R737's tables name, and no
        record loses its 'r710' key."""
        inv, r737 = self.inv, self.r710.r737
        self.assertTrue(inv["text_moves_as_expected"])
        self.assertEqual(inv["changed_records"], sorted(r737.TEXT))
        self.assertEqual(inv["changed_records"], ["IOZa2"])
        self.assertEqual(inv["h_moved_records"], [])
        self.assertTrue(inv["annotations_move_as_expected"])
        self.assertEqual(inv["annotated_records"], NAMED)
        log = inv["changelog"]
        self.assertTrue(log["holds"])
        self.assertEqual((log["gained_by_class"], log["lost_by_class"]), ({"G7": 2}, {}))
        self.assertEqual((log["h_rows_lost"], log["h_rows_gained"]), ([], []))
        self.assertEqual((self.mod.H_ROWS_GONE, self.mod.H_ROWS_ADDED), ([], []))
        self.assertEqual(self.prev["layer"]["corrections"]["H"], 607)
        self.assertEqual(inv["r710_key_dropped"], [])
        step_h = json.loads((REPORT / "younger_census_errata.json").read_text(encoding="utf-8"))["step_h"]
        self.assertEqual((step_h["gone"], step_h["added"], step_h["changed"]), ([], [], []))    # R737's census agrees
        self.assertEqual(self.data["invariants"], json.loads(json.dumps(inv)))

    def test_word_census_and_r717(self):
        """Words 593 / 852 on both layers under the standard damage filter and under R705's lexicon (recomputed: IO Za
        2's token carries [?] before and after, so no reader of clean words sees it); R737's errata report counts the
        same, and so do R711's own R705 runs on the layer before R737 (the snapshot) and on the new layer (R711's
        committed report); R717's TY 2 check holds."""
        wc = self.mod.word_census(self.before, self.after)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"]), ([593, 593], [852, 852]), name)
            self.assertEqual((wc[name]["types_lost"], wc[name]["types_gained"], wc[name]["tokens_moved"]),
                             ([], [], {}), name)
        errata = json.loads((REPORT / "younger_census_errata.json").read_text(encoding="utf-8"))
        self.assertEqual(errata["word_census"], wc)
        self.assertTrue(self.mod.r717_ty2(self.after)["holds"])
        self.assertEqual(self.data["word_census"], wc)
        self.assertEqual(self.data["r717_ty2"]["current"], self.mod.r717_ty2(self.after))
        self.assertEqual(self.data["sources_of_moves"]["words"], {})         # no word moves, so none is attributed
        lex = self.data["r711"]["r705_lexicon_current"]              # R711's own R705 runs on the two layers agree
        self.assertEqual([[x["LA_types"], x["LA_tokens"]] for x in lex],
                         [[wc["r705"]["types"][i], wc["r705"]["tokens"][i]] for i in (0, 1)])
        self.assertEqual([self.prev["r711"]["lexicons_r705"]["current"],          # R711 as committed until R738
                          self.prev738["r711"]["lexicons_r705"]["current"]], lex)

    def test_test_layer(self):
        """Post hoc: the test layer is R735's with step G7's record, IO Za 2, as the new layer has it (text and
        annotations); it differs from R735's layer in that record alone, and the new layer differs from it in the ten
        other records that R737 annotates, in their 'r710' key only."""
        r737 = self.r710.r737
        k = self.mod.kinds(r737)
        self.assertEqual(k, {"the reading": ["IOZa2"]})
        texts = self.mod.test_layers(self.before, self.after, r737)
        self.assertEqual((list(texts), list(self.mod.PATH), list(self.mod.STEPS)),
                         (["reading"], ["pre_r737", "reading", "current"], ["the reading", "the rest"]))
        lay = json.loads(texts["reading"])
        self.assertEqual(sorted(r for r in lay if lay[r] != self.before[r]), ["IOZa2"])
        self.assertEqual(lay["IOZa2"], self.after["IOZa2"])
        rest = sorted(r for r in lay if lay[r] != self.after[r])
        self.assertEqual(rest, [r for r in NAMED if r != "IOZa2"])
        self.assertEqual([r for r in rest if self.mod.content(lay[r]) != self.mod.content(self.after[r])], [])
        self.assertTrue(set(rest) <= set(r737.OPEN_VARIANTS) | set(r737.FLAGS) | {u["record"] for u in r737.LAYER_UPDATES})
        s = self.data["sources_of_moves"]
        self.assertEqual((s["path"], s["steps"]), (list(self.mod.PATH), list(self.mod.STEPS)))
        self.assertEqual(hashlib.sha256(texts["reading"].encode("utf-8")).hexdigest(), s["layers_sha256"]["reading"])
        self.assertEqual(self.data["kinds"], k)

    def _r733(self):
        return _load("r733_for_r737_adoption_test", self.mod.R733)

    def test_r525_inputs_under_r733s_parsers(self):
        """R714's mark, on the new layer: R525's inputs (R733's load_r525 and pools_of) do not move, under R525's
        committed parser or under parser L: step G7 changes a libation table, and R525 reads administrative tablets.
        Every pool is the same list on both layers, with the units R735's adoption recorded on its new layer. R733's
        guard refuses R732's layer, one of its registered targets, under any other name."""
        r733 = self._r733()
        layers = {"pre_r737": self.before, "current": self.after}
        shas = {t: hashlib.sha256(self.mod.layer_text(x).encode("utf-8")).hexdigest() for t, x in layers.items()}
        self.assertEqual(shas["pre_r737"], self.mod.PRE_R737_SHA)
        try:
            mods = {p: r733.load_r525(p) for p in self.mod.R525_PARSERS}
        except (OSError, subprocess.CalledProcessError, r733.GateFailure):
            self.skipTest("R525's pinned blob is not in the git object database")
        moved = {}
        for p in self.mod.R525_PARSERS:
            inp = {t: self.mod.r525_inputs(r733, mods[p], t, x, shas[t]) for t, x in layers.items()}
            moved[p] = self.mod.inputs_moved(inp["pre_r737"], inp["current"])
        units = {"original": {"H1": [197, 197], "H2": [48, 48], "H2_hoisted": [66, 66], "H4": [15, 15], "H3": [7, 7]},
                 "L": {"H1": [193, 193], "H2": [48, 48], "H2_hoisted": [65, 65], "H4": [13, 13], "H3": [7, 7]}}
        for p in self.mod.R525_PARSERS:
            mv = moved[p]
            self.assertEqual({t: mv[t]["units"] for t in self.mod.R525_TESTS}, units[p], p)
            self.assertEqual({t: mv[t]["moved"] for t in self.mod.R525_TESTS}, {t: {} for t in self.mod.R525_TESTS}, p)
            self.assertTrue(all(mv[t]["pool_equal"] for t in self.mod.R525_TESTS), p)
            self.assertEqual(mv["n_admin"][0], mv["n_admin"][1], p)
            self.assertEqual(mv["grain_lead"][0], mv["grain_lead"][1], p)
            self.assertEqual({t: u[0] for t, u in units[p].items()},        # the layer before R737 is R735's new layer
                             {t: self.r735["r525_parser_l"]["units"][p]["current"][t] for t in self.mod.R525_TESTS}, p)
        _, r732_layer, *_ = self.r710.build(with_r734=False)              # R732's layer: one of R733's targets
        r732_sha = hashlib.sha256(self.mod.layer_text(r732_layer).encode("utf-8")).hexdigest()
        self.assertEqual(r732_sha, r733.LAYERS["r732"]["sha256"])
        with self.assertRaises(SystemExit):
            self.mod.r525_inputs(r733, mods["L"], "pre_r737", r732_layer, r732_sha)
        rec = self.data["r525_parser_l"]
        self.assertEqual(rec["inputs_moved"], json.loads(json.dumps(moved)))
        self.assertEqual(rec["layers_sha256"], shas)

    def test_r525_parser_l_recorded(self):
        """The recorded check of R714's mark under parser L: each test's calls, label and branch are R733's rules applied
        to its recorded result; it ran at R525's own count or, where a call was not decided on one of the layers, at
        R733's registered count on both, with R733's fresh seeds; C22's status on each layer is R733's over every
        combination of the calls; R733's registered statuses are its report's; and the premise of R714's mark (C22
        holds under L) holds on the new layer. The run's values: the pools are the same on both layers, so every test
        gives one result on both; every call is decided at R525's own count (20,000; H3 50,000), so no test is
        escalated to R733's registered count and none is compared with R733's registered result; H1, H4 and H3 give
        the result R735's adoption recorded on its new layer (the same layer, engine, seed and count), and H2, which
        R735 ran at 1,000,000 (its rule escalates a test whose call is not decided on one of its two layers), gives
        the same call on the same pool (48 tablets, the same observed mean; p 0.0068 at 20,000, 0.0066 at 1,000,000);
        the calls are R733's registered calls under L on R732's layer (H1 REJECTED, H2 SUPPORTED, H4 and H3
        UNDETERMINED) and C22 HOLDS. No run here is a control of engine and seeds against R733's registered results,
        because none is at the registered count, so the block on such controls below is idle in this run (H4's and
        H3's pools are R732's and would be controls at that count; H1's and H2's are not: 193 tablets for 192, 48 for
        47). What ties this run to R733's engine and seeds is R735's record: H1, H4 and H3 reproduce it in every
        field, and R735's own H2 on R734's layer reproduced R733's registered result."""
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
            self.assertEqual(by_layer["pre_r737"], by_layer["current"], t)                 # the same pools
            ref = self.r735["r525_parser_l"]["probes"][t]["current"]          # R735's run: this layer, engine and seed
            kept = [k for k in ref if k not in ("nperm", "null_mean", "null_sd", "p")]
            self.assertEqual({k: by_layer["pre_r737"][k] for k in kept}, {k: ref[k] for k in kept}, t)   # pool and call
            if ref["nperm"] == rec["nperm"][t]:
                self.assertEqual(by_layer["pre_r737"], ref, t)                # at the same count, the same result
        r735_nperm = self.r735["r525_parser_l"]["nperm"]
        self.assertEqual([t for t in rec["nperm"] if rec["nperm"][t] != r735_nperm[t]], ["H2"])
        self.assertEqual(r735_nperm["H2"], r733.FRESH["nperm"])     # R735 escalated H2: undecided on R734's layer
        self.assertEqual(sorted(rec["equal_to_r733_registered_on_r732"]),
                         sorted(t for t, n in rec["nperm"].items() if n == r733.FRESH["nperm"]))
        controls = []
        for t, eq in rec["equal_to_r733_registered_on_r732"].items():
            ref = rep["states"]["r732"]["L"]["fresh"][t]
            for tag, v in eq.items():
                self.assertEqual(v, all(rec["probes"][t][tag][k] == ref[k] for k in ref), (t, tag))
                r = rec["probes"][t][tag]
                if (r["n_units"], r["obs_mean"]) == (ref["n_units"], ref["obs_mean"]):     # R732's pool: a control
                    controls.append((t, tag))                                             # of engine and seed
                    self.assertTrue(v, f"{t} on {tag}: a pool with R732's units and observed mean, R733's engine and "
                                       f"fresh seed at the registered count, and not R733's registered result")
        self.assertEqual(controls, [])
        self.assertEqual(rec["equal_to_r733_registered_on_r732"], {})      # no test ran at the registered count
        reg = rep["states"]["r732"]["L"]["fresh"]                          # R733's registered pools on R732's layer
        self.assertEqual({t: reg[t]["n_units"] for t in r733.LABELLED}, {"H1": 192, "H2": 47, "H4": 13, "H3": 7})
        self.assertEqual(sorted(t for t in r733.LABELLED if all(     # the pools that are R732's: no control without
            rec["probes"][t]["current"][k] == reg[t][k] for k in ("n_units", "obs_mean"))), ["H3", "H4"])  # the count
        r735_h2 = self.r735["r525_parser_l"]["probes"]["H2"]["current"]    # R735's H2 on the pool both layers have
        self.assertEqual((r735_h2["nperm"], round(r735_h2["p"], 4), r735_h2["calls"]),
                         (r733.FRESH["nperm"], 0.0066, rec["probes"]["H2"]["current"]["calls"]))
        self.assertEqual(self.r735["r525_parser_l"]["equal_to_r733_registered_on_r732"],      # R735's control of the
                         {"H2": {"pre_r735": True, "current": False}})                        # engine and the seeds
        for tag in self.mod.R525_LAYERS:
            self.assertEqual(rec["c22_under_L"][tag], r733.decided(r733.c22_statuses(
                {t: rec["probes"][t][tag]["calls"] for t in r733.COMMITTED_LABELS})), tag)
            self.assertEqual({t: rec["probes"][t][tag]["calls"] for t in r733.LABELLED},     # no call moves: R733's
                             rec["r733_registered"]["calls_L_on_r732"], tag)                 # registered ones, on both
        self.assertEqual((rep["round"], rep["mode"]), ("R733", "registered"))          # R733's registered run
        self.assertEqual(rec["r733_registered"], {"verdict": rep["verdict"], "L": rep["label_statuses"]["L"],
                                                  "calls_L_on_r732": rep["states"]["r732"]["L"]["calls"]})
        self.assertEqual(rec["nperm"], {"H1": 20000, "H2": 20000, "H4": 20000, "H3": 50000})       # none escalated
        self.assertEqual(rec["nperm"], {t: r733.OWN["nperm"][t] for t in rec["nperm"]})            # R525's own counts
        self.assertEqual({t: [v[tag]["n_units"] for tag in self.mod.R525_LAYERS] for t, v in rec["probes"].items()},
                         {"H1": [193, 193], "H2": [48, 48], "H4": [13, 13], "H3": [7, 7]})
        self.assertEqual(rec["c22_under_L"], {"pre_r737": "HOLDS", "current": "HOLDS"})
        self.assertEqual({t: [(round(v[tag]["obs_mean"] - v[tag]["null_mean"], 4), round(v[tag]["p"], 4))
                              for tag in self.mod.R525_LAYERS] for t, v in rec["probes"].items()},
                         {"H1": [(0.0415, 0.0001)] * 2, "H2": [(0.1286, 0.0068)] * 2, "H4": [(0.119, 0.0458)] * 2,
                          "H3": [(-0.0014, 0.5212)] * 2})
        self.assertEqual(rec["mark_premise_holds"], rec["c22_under_L"]["current"] == "HOLDS")
        self.assertTrue(rec["mark_premise_holds"], "C22 does not hold under parser L on the new layer: R714's mark "
                                                   "rests on R733's verdict, and whether it stays is the user's call")

    def test_sign_reader_gold(self):
        """The gold moves in step G7's record alone: IO Za 2's signs gain DA, the one gold sign that is new there, and
        its numerals and words stay (recomputed with tools/signreader/scoring.py on tools/signreader/config.py's
        held-out documents and on the record); the report records the same, and whether IO Za 2 is held out."""
        sc, cfg = _signreader("scoring"), _signreader("config")
        r737 = self.r710.r737
        held = sorted(set(r737.TEXT) & set(cfg.HELDOUT_DOCS))
        moved_held = [d for d in cfg.HELDOUT_DOCS if sc.gold_tokens(d, self.before) != sc.gold_tokens(d, self.after)]
        self.assertEqual(moved_held, held)
        gold = {d: [[list(x) for x in sc.gold_tokens(d, lay)] for lay in (self.before, self.after)]
                for d in sorted(r737.TEXT)}
        new = {d: sorted(set(g[1][0]) - set(g[0][0])) for d, g in gold.items()}
        self.assertEqual(new, {"IOZa2": ["DA"]})
        a, b = gold["IOZa2"]
        self.assertEqual([x == y for x, y in zip(a, b)], [False, True, True])     # signs move; numerals and words stay
        self.assertEqual(len(b[0]), len(a[0]) + 1)
        resc = self.data["rescore"]
        self.assertEqual({d: [g["pre_r737"], g["current"]] for d, g in resc["g7_gold"].items()}, gold)
        self.assertEqual(resc["g7_new_gold_signs"], {"IOZa2": ["DA"]})
        self.assertEqual({d: g["held_out"] for d, g in resc["g7_gold"].items()}, {"IOZa2": "IOZa2" in held})
        self.assertEqual(sorted(resc["gold_changed"]), held)

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        """26 tracked scripts named the current corpus when R737 ran (R735's 23, R736's census and R737's two), every one
        of them classified (R733's script among them, which reads no current corpus); R735's two are reclassified (its
        errata module is not re-run after R737, its adoption stops with a message), R736's census is classified for the
        first time (it rebuilds the layer it describes and still runs), and the report records the same. The scripts
        that R738 to R741 added are classified by R738's, R740's and R741's adoption rounds and taken out of the scan
        here."""
        cons = self.mod.consumers()
        r738 = _load("r738_adoption_for_r737_test", "analysis/r738_current_corpus_adoption.py")
        r740 = _load("r740_adoption_for_r737_test", "analysis/r740_current_corpus_adoption.py")
        r741 = _load("r741_adoption_for_r737_test", "analysis/r741_current_corpus_adoption.py")
        later = (set(r738.CONSUMERS) | set(r740.CONSUMERS) | set(r741.CONSUMERS)) - set(self.mod.CONSUMERS)
        self.assertEqual(sorted(later), ["analysis/r738_current_corpus_adoption.py",
                                         "analysis/r738_lost_elements_errata.py",
                                         "analysis/r739_younger_later_pages_census.py",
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
        self.assertEqual(len(cons["found"]), 26)
        self.assertEqual(cons["found"], sorted(self.mod.CONSUMERS))
        r735 = _load("r735_adoption_for_r737_test", "analysis/r735_current_corpus_adoption.py")
        self.assertEqual(sorted(set(self.mod.CONSUMERS) - set(r735.CONSUMERS)),
                         ["analysis/r736_younger_bullets_census.py", "analysis/r737_current_corpus_adoption.py",
                          "analysis/r737_younger_census_errata.py"])
        self.assertIn("with_r737=False", self.mod.CONSUMERS["analysis/r735_current_corpus_adoption.py"])
        self.assertIn("not re-run after R737", self.mod.CONSUMERS["analysis/r735_pr14_final_errata.py"])
        self.assertIn("with_r737=False", self.mod.CONSUMERS["analysis/r736_younger_bullets_census.py"])
        self.assertIn("it still runs", self.mod.CONSUMERS["analysis/r736_younger_bullets_census.py"])
        self.assertEqual(self.data["consumers"], cons)

    def test_r735_adoption_stops_with_a_message(self):
        """R735's adoption script stops with a message before it builds anything (its layer is no longer the current
        corpus), and builds R735's layer with build(with_r737=False) where it would run (R735's change to R734's)."""
        r735 = _load("r735_adoption_stop_for_r737_test", "analysis/r735_current_corpus_adoption.py")
        self.assertEqual(r735.POST_R735_SHA, self.mod.PRE_R737_SHA)
        self.assertNotEqual(self.mod.sha(self.mod.CURRENT), r735.POST_R735_SHA)
        src = inspect.getsource(r735.main)
        stop = src.index("if sha(CURRENT) != POST_R735_SHA:")
        self.assertLess(stop, src.index("r710.build("))
        self.assertIn("raise SystemExit(", src[stop:src.index("r710.build(")])
        self.assertIn("_, after, log_after, *_ = r710.build(with_r737=False)", src)
        with self.assertRaises(SystemExit) as cm:                 # and it does stop
            r735.main()
        self.assertIn("the current corpus has moved on since R735", str(cm.exception))

    def test_no_script_run_on_the_current_corpus_reads_translated_words(self):
        """None of the scripts run on the current corpus names translatedWords, itself or in a local module it names,
        and R733's script (the parser-L check calls its functions) does not name it itself; the report records
        the same: 46 distinct scripts (R711's 17 rounds, R712's 21 sources, R713's 2 re-runs, the 4 KU-RO / KI-RO
        rounds and 3 other readers)."""
        rec = self.mod.translated_words_readers()
        self.assertEqual((rec["read_translatedWords"], rec["missing"]), ({}, []))
        self.assertEqual(rec["harness_names_translatedWords"], {self.mod.R733: False})
        self.assertEqual(rec["n_scripts"], len(rec["scripts"]))
        self.assertEqual((rec["n_scripts"], rec["lists"]), (46, {"r711": 17, "r712": 21, "r713": 2, "kuro_kiro": 4,
                                                                 "other": 3}))
        self.assertIn("analysis/r525_entry_ordering_conventions.py", rec["scripts"])     # R712's source for C22
        self.assertEqual(self.data["translated_words_readers"], rec)

    def test_snapshot_before_reproduces_from_git(self):
        try:
            snap = self.mod.snapshot_before(self.mod.SNAPSHOT_REV)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        self.assertEqual(snap, self.prev)

    def test_snapshot_before_is_r735s_state(self):
        """The values before this round are those R735's adoption recorded after its own regeneration: R711's and R712's
        verdicts, the R712 claims it moved, R713's X1 retraction (R735 moved no R713 value), R714's 136 results, its
        downgrades and its mark on R525 (refreshed by r735, one MARKED line), and R735's layer, change log and manifest
        (G6 18, H 607; open variants 197 in 146 records; 10 resolved)."""
        p, r735 = self.prev, self.r735
        self.assertEqual((p["r711"]["verdict"], p["r712"]["verdict"]), (r735["r711"]["verdict"][1],
                                                                        r735["r712"]["verdict"][1]))
        for cid, m in r735["r712"]["claims_moved"].items():
            self.assertEqual(p["r712"]["claims"][cid], {"status": m["status"][1], "current": m["current"][1]}, cid)
        self.assertEqual(r735["r713"]["moved"], {})                     # R735 moved no R713 value
        self.assertTrue(p["r713"]["X1_retract_1_87x"])
        self.assertEqual((p["r714"]["important_results_that_hold"], p["r714"]["downgraded"]),
                         (r735["r714"]["important_results_that_hold"][1], r735["r714"]["downgraded"][1]))
        self.assertEqual((p["r714"]["corrections_refreshed_by"], p["r714"]["downgrades_marked"]),
                         ("r735", r735["r714"]["marks"]))
        self.assertEqual([x.split(" (")[0] for x in p["r714"]["marked_lines"]], ["MARKED   R525"])
        self.assertEqual((p["layer"]["sha256"], p["layer"]["manifest_text_sha256"]),
                         (r735["layer_sha256"]["current"], r735["input_hashes"]["manifest"]))
        lay = p["layer"]
        self.assertEqual((lay["corrections"]["G6"], lay["corrections"]["H"], lay["open_variants"],
                          lay["open_variant_records"], lay["resolved_variant_records"]), (18, 607, 197, 146, 10))
        self.assertNotIn("G7", lay["corrections"])
        c22 = p["r712"]["claims"]["C22"]
        seen = json.loads(self.mod.R733_REPORT.read_text(encoding="utf-8"))["controls"]["expected_G6_G7"]["r732"]
        self.assertEqual((c22["status"], c22["current"]), (seen["r712_status"], seen["labels"]))

    def test_results_file_is_the_transcript_not_a_placeholder(self):
        """The results file is the adoption's transcript, and its summary lines state the report's numbers: the LAYER
        block, both WORDS lines, the R711 block (verdict and labels, the rounds whose values move, R705's lexicon,
        R703's diagnostic), the R712 block (verdict, each moved claim, the post-hoc diagnostics), R713's line, the R714
        block (results, downgrades and column; its mark; the column's split), R525's premise line, the RESCORE lines
        and the CONSUMERS line."""
        self.need_report()
        text = (ROOT / "analysis" / "r737_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        self.assertFalse(text.lstrip().upper().startswith("PLACEHOLDER"))
        self.assertIn("R737 -- R736'S FINDS, STEP G7, ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES", text)
        self.assertIn("SOURCES  (post hoc): where the moves come from.", text)
        self.assertIn("the column moves by R714's marks alone in: ", text)
        self.assertIn("R525     R714's mark, checked on the new layer", text)
        d, lines = self.data, text.splitlines()
        self.assertIn(f"LAYER    step G7 adopted (the user's decisions of 2026-11-15 on {len(d['decisions'])} places): G7 "
                      f"{d['corrections_G7']} rows in {len(d['changed_records'])} record "
                      f"({', '.join(d['kinds']['the reading'])}: the reading); H {d['corrections_H_before']} -> "
                      f"{d['corrections_H']} ({d['withheld_h_marks'][1]} marks withheld, {d['withheld_h_marks'][0]} "
                      f"before; edge marks {d['edge_marks'][0]} -> {d['edge_marks'][1]})", lines)
        inv, log = d["invariants"], d["invariants"]["changelog"]
        self.assertIn(f"         text moves in {len(inv['changed_records'])} records (step G7's); annotations move in "
                      f"{len(inv['annotated_records'])}; records that lose their 'r710' key: "
                      f"{len(inv['r710_key_dropped'])}", lines)
        self.assertIn(f"         change log: {log['gained']} rows gained ({log['gained_by_class']}), {log['lost']} "
                      f"lost ({log['lost_by_class']}); only G7 and H rows move, the H rows as R737's census found "
                      f"them: {log['holds']}", lines)
        self.assertIn(f"         open variants in {d['open_variant_records']} records (manifest "
                      f"{d['open_variant_records']}); variants resolved in {d['resolved_variant_records']} records "
                      f"(manifest {d['resolved_variant_records']})", lines)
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
        lex = d["r711"]["r705_lexicon_current"]
        self.assertIn(f"         R705 Linear A lexicon on the current corpus: {lex[0]['LA_types']} types / "
                      f"{lex[0]['LA_tokens']} tokens -> {lex[1]['LA_types']} / {lex[1]['LA_tokens']}", lines)
        pairs_same = (self.prev["r711"]["post_hoc_r703"]["pk_pairs"]
                      == self.prev738["r711"]["post_hoc_r703"]["pk_pairs"])        # R711 as committed until R738
        self.assertIn("         R703 post-hoc diagnostic: labels equal the baseline's {} -> {}; L4 pairs unchanged: {}"
                      .format(*d["r711"]["r703_diagnostic_labels_equal"], pairs_same), lines)
        self.assertIn("R712     verdict {} -> {}; claims that move: {}".format(*d["r712"]["verdict"],
                                                                            len(d["r712"]["claims_moved"])), lines)
        for cid, m in d["r712"]["claims_moved"].items():
            self.assertIn(f"  {cid}: {m['status'][0]} -> {m['status'][1]}; {m['current'][0]} -> {m['current'][1]}",
                          lines)
        self.assertIn(f"         post-hoc diagnostics that move: {d['r712']['post_hoc_moved'] or 'none'}", lines)
        self.assertIn(f"R713     re-runs that move: {sorted(d['r713']['moved']) or 'none'}", lines)
        self.assertEqual(sum(x.startswith("R714     important results that hold {} -> {}; ".format(
            *d["r714"]["important_results_that_hold"])) for x in lines), 1)
        rec = d["r714"]
        self.assertIn("R714     important results that hold {} -> {}; downgraded {} -> {}; corrections column moves "
                      "in: {} (refreshed by r737)".format(*rec["important_results_that_hold"], *rec["downgraded"],
                                                          rec["column_moved"] or "none"), lines)
        for m in rec["marks"]:
            self.assertIn(f"         R714 marks {m['round']}'s downgrade (R712 {m['claim']} {m['r712_status']}) as "
                          f"{m['mark']}, citing {m['marked_by']}'s registered verdict {m['verdict']} "
                          f"({m['decision']}): R714's mark, not a correction of R737's; the same mark before this "
                          f"round: {m in (self.prev['r714'].get('downgrades_marked') or [])}", lines)
        self.assertIn(f"         the column moves by R714's marks alone in: "
                      f"{rec['column_moved_by_marks_alone'] or 'none'}; with R712 / R713's values on the new layer in: "
                      f"{rec['column_moved_with_values'] or 'none'}", lines)
        self.assertIn(f"         the premise of R714's mark holds on the new layer (C22 holds under L): "
                      f"{d['r525_parser_l']['mark_premise_holds']}", lines)
        resc = d["rescore"]
        self.assertIn("RESCORE  held-out documents whose gold moves with R737: "
                      + str(sorted(resc["gold_changed"]) or "none"), lines)
        self.assertIn("         gold signs new in a step G7 record: "
                      + (", ".join(f"{doc} {', '.join(s)}" for doc, s in resc["g7_new_gold_signs"].items()) or "none")
                      + f"; a class of the readers: {resc['new_gold_signs_are_classes'] or 'class lists not present'}",
                      lines)
        self.assertIn(f"CONSUMERS of the current corpus (tracked scripts in analysis/ and tools/): "
                      f"{len(d['consumers']['found'])}; unclassified: {d['consumers']['unclassified'] or 'none'}", lines)

    def test_adoption_records(self):
        """Step G7 writes two rows in its one record (R710's change log); step H writes 607 rows on both layers, with
        111 marks withheld and 11 edge marks on both (each recomputed from R710's change logs); open variants in 147
        records (146 before) and resolved variants in 11 (10). The new layer and its change log are R710's build, as
        the manifest pinned them until R738 (before_r738.json)."""
        self.need_report()
        r737 = self.r710.r737
        manifest = self.prev738["layer"]                       # the manifest as R737 left it, before R738
        self.assertEqual(self.data["changed_records"], self.inv["changed_records"])
        self.assertEqual(self.data["annotated_records"], self.inv["annotated_records"])
        self.assertEqual((self.data["corrections_G7"], self.data["corrections_H"]),
                         (manifest["corrections"]["G7"], manifest["corrections"]["H"]))
        self.assertEqual((self.data["corrections_G7"], self.data["corrections_H"]), (2, 607))
        self.assertEqual(self.data["corrections_H_before"], self.prev["layer"]["corrections"]["H"])      # 607
        self.assertEqual((self.data["withheld_h_marks"], self.data["edge_marks"]), ([111, 111], [11, 11]))
        g7 = [r for r in self.after_log.rows if r[1] == "G7"]                 # recomputed: R710's change log
        self.assertEqual((len(g7), sorted({r[0] for r in g7})), (self.data["corrections_G7"], sorted(r737.TEXT)))
        self.assertEqual(self.data["kinds"], self.mod.kinds(r737))
        self.assertEqual(self.data["decisions"], r737.DECISIONS)
        self.assertEqual(self.data["adopted"], "r737_younger_census_errata")
        self.assertEqual([sum(1 for r in log.rows if r[1] == "H") for log in (self.before_log, self.after_log)],
                         [self.data["corrections_H_before"], self.data["corrections_H"]])
        self.assertEqual([len(self.before_log.held), len(self.after_log.held)], self.data["withheld_h_marks"])
        self.assertEqual([sum(1 for r in log.rows if r[1] == "H" and r[6] == self.r710.r732.EDGE_REF)   # edge marks
                          for log in (self.before_log, self.after_log)], self.data["edge_marks"])
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R737_SHA)
        self.assertEqual(manifest["sha256"], self.mod.POST_R737_SHA)
        text = self.mod.layer_text(self.after).encode("utf-8")                       # R737's layer, rebuilt
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.data["layer_sha256"]["current"])
        log = self.mod.log_text(self.after_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), manifest["changelog_sha256"])
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]),
                         (manifest["open_variant_records"], manifest["resolved_variant_records"]))
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]), (147, 11))
        self.assertEqual((self.prev["layer"]["open_variant_records"], self.prev["layer"]["resolved_variant_records"]),
                         (146, 10))

    def test_kuro_outcomes(self):
        """Every tracked KU-RO / KI-RO value parses on the new layer; R716's finding stands (HT 127b MISMATCH); the runs on
        the baseline and on the layer before R737 are those R735's adoption recorded on the baseline and on its new layer
        (the same scripts on the same corpora). No outcome moves, and the four results files are identical on the layer
        before R737 and on the new layer, as the adoption recorded (step G7 changes a libation table). Identical
        results could not tell a run on the new layer from a second run on the old one, so the report also records the
        sha256 of the three corpora the sandbox runs were handed: the baseline, R735's layer and the new layer. The values:
        R397's closure 60.9 % = 14/23 (60.0 % = 15/25 on the baseline), R459's 15/25 closing sections and HT 127b's 278
        vs 292 MISMATCH (292 vs 291 NEAR-FRAC on the baseline), R533's medians 1.00 vs 90.25, p 0.0002 and mass ratio
        0.191, R558's HT 34 KI-RO 30 (37 on the baseline) and its verdict (e), the same on all three corpora."""
        self.need_report()
        runs = self.data["kuro_kiro_runs"]
        self.assertEqual(sorted(runs), sorted(self.mod.SCRIPTS))
        self.assertEqual(runs["r459"]["current"]["HT127b"][3], "MISMATCH")   # R716's finding stands
        for rnd, v in runs.items():
            self.assertNotIn(None, v["current"].values(), rnd)                 # every tracked value is parsed
            self.assertEqual((v["baseline"], v["pre_r737"]),                   # the layer before R737 is R735's
                             (self.r735["kuro_kiro_runs"][rnd]["baseline"], self.r735["kuro_kiro_runs"][rnd]["current"]),
                             rnd)
            self.assertEqual(v["pre_r737"], v["current"], rnd)                 # no tracked outcome moves with R737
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
        self.assertEqual(self.data["kuro_kiro_results_identical_pre_vs_current"],
                         {"r397": True, "r459": True, "r533": True, "r558": True})
        self.assertEqual(self.data["kuro_kiro_results_diff"], {})
        self.assertEqual(self.data["kuro_kiro_corpora_sha256"],              # the files the sandbox runs were handed
                         {"baseline": self.mod.sha(self.mod.BASELINE), "pre_r737": self.mod.PRE_R737_SHA,
                          "current": self.mod.POST_R737_SHA})                 # R737's layer (R738 came later)
        self.assertEqual(len(set(self.data["kuro_kiro_corpora_sha256"].values())), 3)

    def test_r711_to_r714_values_are_the_committed_ones(self):
        """R711-R714's values after the round are those the reports held until R738 regenerated them on its own layer
        (before_r738.json; regenerated on R737's layer, R714 by --refresh-corrections r737), and before it the
        snapshot's. The run's values, recomputed from those reports against the snapshot: nothing moves. R711's verdict holds (CURRENT_CORPUS_RUN_FAIL), no current-corpus
        label moves and no seed-0 p-value or power; R705's lexicon and R703's diagnostic are as before. R712's verdict
        holds (SYNOPSIS_REVISED: fails C10 and C22, unverified C21 and C28; C04's stale text is pinned by R712's own
        test), no claim moves in value or status, and no post-hoc diagnostic. No R713 re-run moves, and its X1 retraction stands. R714 keeps its 136
        results that hold, its downgraded list, its 23 corrected rounds and its one mark, R525's, as it stood before
        this round; its corrections column does not move."""
        self.need_report()
        d, prev = self.data, self.prev
        r711, r712, r713, r714 = (self.prev738[x] for x in ("r711", "r712", "r713", "r714"))   # R737's, before R738
        self.assertEqual(d["r711"]["verdict"], [prev["r711"]["verdict"], r711["verdict"]])
        self.assertEqual(d["r712"]["verdict"], [prev["r712"]["verdict"], r712["verdict"]])
        for rep in (r711, r712, r713):
            self.assertEqual(rep["input_hashes"]["current"], d["layer_sha256"]["current"])
        self.assertEqual(self.prev738["layer"]["sha256"], d["layer_sha256"]["current"])
        # R711: nothing moves
        self.assertEqual(d["r711"]["verdict"], ["CURRENT_CORPUS_RUN_FAIL"] * 2)
        self.assertEqual((d["r711"]["labels_moved"], d["r711"]["numbers_moved"]), ([], {}))
        self.assertEqual(r711["labels_current"], prev["r711"]["labels_current"])
        self.assertEqual(r711["moved_p_or_power"], prev["r711"]["moved_p_or_power"])
        self.assertEqual(r711["n_moved"], prev["r711"]["n_moved"])
        self.assertEqual(d["r711"]["r703_diagnostic_labels_equal"], [True, True])
        self.assertEqual(r711["post_hoc_r703"], prev["r711"]["post_hoc_r703"])
        self.assertNotEqual(r711["fingerprint"], prev["r711"]["fingerprint"])      # its fingerprint moves with the layer
        # R712: nothing moves
        self.assertEqual(d["r712"]["verdict"], ["SYNOPSIS_REVISED"] * 2)
        self.assertEqual({c: v["status"] for c, v in r712["claims"].items() if not v["status"].startswith("HOLDS")},
                         {"C10": "FAILS", "C22": "FAILS", "C21": "NOT_REPRODUCED", "C28": "RUN_FAIL"})
        self.assertEqual((d["r712"]["claims_moved"], d["r712"]["post_hoc_moved"]), ({}, []))
        self.assertEqual(r712["claims"], prev["r712"]["claims"])
        self.assertEqual(r712["post_hoc"], prev["r712"]["post_hoc"])
        # R713: no re-run moves, and its X1 retraction stands
        self.assertEqual(d["r713"]["moved"], {})
        self.assertEqual((r713["X1_w_findspot_0"], r713["X2_current"], r713["X3_current"]),
                         (prev["r713"]["X1_w_findspot_0"], prev["r713"]["X2_current"], prev["r713"]["X3_current"]))
        self.assertTrue(r713["X1_retract_1_87x"])
        # R714: its results, its downgraded list, its corrected rounds, its column and its one mark, as before
        self.assertEqual(r714["corrections_refreshed_by"], "r737")
        column = r714["corrected_by_r712_r713"]
        marks = r714["downgrades_marked"]
        col = self.mod.r714_column_moves(prev["r714"]["corrected_by_r712_r713"], column, marks)
        rec = d["r714"]
        self.assertEqual((rec["column_moved"], rec["column_moved_by_marks_alone"], rec["column_moved_with_values"]),
                         (col["moved"], col["by_marks_alone"], col["with_values"]))
        self.assertEqual((rec["column_moved"], rec["column_moved_by_marks_alone"], rec["column_moved_with_values"]),
                         ([], [], []))
        self.assertEqual(column, prev["r714"]["corrected_by_r712_r713"])
        self.assertEqual(rec["marks"], marks)
        self.assertEqual(marks, prev["r714"]["downgrades_marked"])            # the mark as R735's refresh wrote it
        self.assertTrue(rec["marks_as_before"])
        self.assertEqual([(m["round"], m["claim"], m["marked_by"], m["verdict"], m["decision"], m["source"])
                          for m in marks], [("R525", "C22", "R733", "NOTATION_ARTEFACT",
                                             "the user's decision of 2026-10-26", "reports/r733/notation_retest.json")])
        self.assertEqual([(m["r712_status"], m["mark"]) for m in marks], [("FAILS", "a notation artefact")])
        self.assertEqual(sorted(r for r, x in column.items() if marks[0]["note"] in x), ["R525"])     # R525's row alone
        self.assertEqual(d["sources_of_moves"]["r714_marks"],
                         [{"round": m["round"], "claim": m["claim"], "marked_by": m["marked_by"], "verdict": m["verdict"],
                           "decision": m["decision"], "source": m["source"], "steps": "none"} for m in marks])
        self.assertEqual(rec["important_results_that_hold"], [136, 136])
        self.assertEqual((r714["important_results_that_hold"], len(column)), (136, 136))
        self.assertEqual(rec["downgraded"], [prev["r714"]["downgraded"], r714["downgraded"]])
        self.assertEqual(rec["downgraded"], [["R433", "R450", "R476", "R479", "R480", "R525", "R564", "R572"]] * 2)
        self.assertEqual(r714["corrected_rounds"], prev["r714"]["corrected_rounds"])
        self.assertEqual(len(r714["corrected_rounds"]), 23)
        c22 = r712["claims"]["C22"]                  # R714 wrote the mark: the row R733 examined
        seen = json.loads(self.mod.R733_REPORT.read_text(encoding="utf-8"))["controls"]["expected_G6_G7"]["r732"]
        self.assertEqual((c22["status"], c22["current"]), (seen["r712_status"], seen["labels"]))
        self.assertEqual(r714["marked_lines"], prev["r714"]["marked_lines"])
        self.assertEqual([x.split(" (")[0] for x in r714["marked_lines"]], ["MARKED   R525"])

    def test_r714_was_refreshed_from_r712_and_r713_as_r737_left_them(self):
        """R714's refresh by r737 read R712's and R713's reports as they were committed until R738 regenerated them:
        the hashes that its snapshot records are those of the files at the commit before R738 (git history; skipped
        where the history is not available)."""
        r714 = self.prev738["r714"]
        for rel in ("reports/r712/synopsis_recheck.json", "reports/r713/inventory_corrections.json"):
            try:
                blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{R738_SNAPSHOT_REV}:{rel}"],
                                      capture_output=True, check=True).stdout
            except (OSError, subprocess.CalledProcessError):
                self.skipTest("git history not available")
            self.assertEqual(r714["input_hashes"][rel], hashlib.sha256(blob.replace(b"\r\n", b"\n")).hexdigest(), rel)

    def test_sources_of_moves(self):
        """Nothing that the adoption tracks moves, so nothing is attributed to a step: no R712 claim, status, run, D1
        or D5, no R713 value, no KU-RO line, no word and no R727 repository pair; R712's sources are not run on the
        test layer. R699 is INDETERMINATE on the three layers (198 entry-initial elements, Knossos 0.288 vs mainland
        0.197, difference 0.091, p 0.151; it runs on the layer before R737 and on the new layer, and as the two agree
        its values are carried to the test layer), as R711's committed run reads it on the new layer."""
        self.need_report()
        s = self.data["sources_of_moves"]
        self.assertEqual((s["r712_claims"], s["r712_status"], s["r712_runs"], s["r712_D1"], s["r712_D5"], s["r713_X2"],
                          s["kuro_lines"], s["r558_exclusions"], s["words"], s["r727_pairs"]),
                         ({}, {}, {}, None, None, None, {}, None, {}, {}))
        self.assertEqual(list(s["r699"]), list(self.mod.PATH))
        r699 = s["r699"]
        self.assertEqual(len({json.dumps(v, sort_keys=True) for v in r699.values()}), 1)
        cur = r699["current"]
        self.assertEqual((cur["label"], cur["elements"], *(round(cur[k], 3) for k in self.mod.R699_KEYS[1:])),
                         ("INDETERMINATE", 198, 0.288, 0.197, 0.091, 0.151))
        self.assertEqual(self.mod.steps_of_move(*r699.values()), "unchanged")
        self.assertEqual(r699["pre_r737"], self.r735["sources_of_moves"]["r699"]["current"])    # R735's run, same layer
        r711 = self.prev738["r711"]                               # R711 as R737 left it, before R738
        self.assertEqual(r711["labels_current"]["r699"], [{"verdict": cur["label"]}])
        self.assertEqual([c for p, _, c in r711["moved_p_or_power"]["r699"] if p == ".results.entry_initial.p"],
                         [cur["p"]])
        self.assertEqual(self.prev["r711"]["labels_current"]["r699"], [{"verdict": "INDETERMINATE"}])

    def test_r727_rerun(self):
        """R727, run again on the new layer, keeps its verdicts against its registered report and R735's re-run; the arms
        that do not read the Linear A corpus reproduce in both comparisons; no repository pair is lost or gained; its
        report pins the new layer and the registered Linear A pin, and holds no Linear B glyph, transliteration or AB
        code (R727's licensing boundary). The run's values, both comparisons recomputed from the committed reports: the
        verdicts hold (A UNRELIABLE, B DEGREE_NULL_UNPOWERED, qualifier CH_LA_INTERMEDIATE); against the registered
        report three rates move and the Linear A words go 1,381 -> 1,337 on 144 -> 139 repository pairs, as on R735's
        re-run; against R735's re-run no rate, arm or stage C value moves, and the words stay 1,337 on 139 pairs."""
        self.need_report()
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        old = json.loads(self.mod.R727_REPORT.read_text(encoding="utf-8"))
        r735 = json.loads(self.mod.R735_R727.read_text(encoding="utf-8"))
        for name, ref in (("vs_registered", old), ("vs_r735_rerun", r735)):
            c = cmp[name]
            self.assertEqual(c, self.mod.r727_compare(ref, rep), name)        # recomputed from the committed reports
            self.assertTrue(c["linear_a_free_arms_reproduce"], name)
            self.assertEqual(c["verdict_A"], [ref["verdict_A"], rep["verdict_A"]], name)
            self.assertEqual(c["verdict_B"], [ref["verdict_B"], rep["verdict_B"]], name)
            self.assertEqual(c["repo_LA_pairs"], [ref["sizes"]["benchmarks"]["repo_LA"],
                                                  rep["sizes"]["benchmarks"]["repo_LA"]], name)
            self.assertEqual((c["verdict_A"], c["verdict_B"], c["qualifiers"]),                  # R727's verdicts hold
                             (["UNRELIABLE"] * 2, ["DEGREE_NULL_UNPOWERED"] * 2, [["CH_LA_INTERMEDIATE"]] * 2), name)
        reg, last = cmp["vs_registered"], cmp["vs_r735_rerun"]
        self.assertEqual(reg["rates_moved"], {"C1_deg_fire": [0.025, 0.0375], "C2_deg_fire": [0.015, 0.05],
                                              "C2_fire_present": [0.045, 0.0625]})
        self.assertEqual(([x["words"] for x in reg["census_linear_a"]], reg["repo_LA_pairs"]),
                         ([1381, 1337], [144, 139]))
        self.assertEqual((last["rates_moved"], last["arms_moved"], last["stage_c_moved"]), ({}, {}, {}))
        self.assertEqual(([x["words"] for x in last["census_linear_a"]], last["repo_LA_pairs"]),
                         ([1337, 1337], [139, 139]))
        self.assertEqual(cmp["repo_pairs_vs_r735_layer"], {"lost": [], "gained": []})
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.POST_R737_SHA)  # R737's layer
        self.assertEqual(rep["local_inputs"]["registered_linear_a_pin"],
                         old["local_inputs"]["repository_lf"][self.mod.LA_PIN])
        text = (REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8")   # R727's licensing boundary
        self.assertIsNone(re.search("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]", text))
        self.assertIsNone(re.search(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])", text))
        self.assertIsNone(re.search(r"\bAB\d\d\b", text))

    def test_rescore_recorded(self):
        """The held-out documents whose gold moves are recorded (none: IO Za 2 is not held out), every reader scores on
        the new layer as on the layer before R737, where its scores are those R735's adoption recorded on its new
        layer (the default reader's signs 63.5 % of 510 in photos and 83.7 % of 528 in drawings), and the gold of step
        G7's record is recorded (IO Za 2: 35 signs, then 36 with DA), with whether it is held out; DA is in both class
        lists, the previous reader's and the default reader's (as recorded: the lists are local files)."""
        self.need_report()
        resc = self.data["rescore"]
        self.assertIsNotNone(resc)
        self.assertEqual(resc["gold_changed"], {})
        self.assertEqual(sorted(resc["g7_gold"]), ["IOZa2"])
        g = resc["g7_gold"]["IOZa2"]
        self.assertEqual((g["held_out"], len(g["pre_r737"][0]), len(g["current"][0])), (False, 35, 36))
        self.assertEqual((g["pre_r737"][1:], g["current"][0][-2:]), (g["current"][1:], ["I", "DA"]))
        for tag in self.mod.TAGS:
            self.assertEqual(resc["readers"][tag]["baseline"].keys(), resc["readers"][tag]["current"].keys(), tag)
            self.assertEqual(resc["readers"][tag]["pre_r737"], resc["readers"][tag]["current"], tag)
            r735 = self.r735["rescore"]["readers"][tag]                # the same readings on the same corpora
            self.assertEqual((resc["readers"][tag]["baseline"], resc["readers"][tag]["pre_r737"]),
                             (r735["baseline"], r735["current"]), tag)
        self.assertEqual(resc["default_reader"]["pre_r737"], resc["default_reader"]["current"])
        self.assertEqual(resc["default_reader"]["pre_r737"], self.r735["rescore"]["default_reader"]["current"])
        self.assertEqual(resc["new_gold_signs_are_classes"], {"previous": {"DA": True}, "default": {"DA": True}})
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
        """The report's three input hashes (the snapshot before R737, the manifest and R737's module) are the committed
        files'."""
        self.need_report()
        self.assertEqual(sorted(self.data["input_hashes"]), ["before_r737.json", "manifest", "r737_module"])
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R737 left it, before R738 regenerated it
                self.assertEqual(self.prev738["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r737.json": REPORT / "before_r737.json",
                    "r737_module": ROOT / "analysis" / "r737_younger_census_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
