"""R740: step G9 and R740's annotations adopted into the current corpus. The layer before the adoption (R738's) and
its change log rebuild byte for byte; the text moves in exactly step G9's records (HT 154 ., HT 97b, LACH Za 1, PK Za 27,
taken from the errata module's TEXT table); the change log moves only by G9 rows and by the step H rows that the module's
H_GONE and H_ADDED name; the annotations move in the records that R740's tables name, and no record loses its 'r710'
key; the word census moves only in words that a G9 record holds, as R740's errata report counts it, and R717's TY 2
check holds; the post-hoc test layer differs from R738's layer in the four records' text alone, and the new layer
differs from it only in annotations; R525's inputs under R525's committed parser and R733's parser L are computed on
both layers, and where they move the test layer's inputs are the new layer's; R733's guard refuses R732's layer; the
sign reader's gold is recomputed for the four records and the held-out documents; every reader of the current corpus
is accounted for (R738's 28 and R740's three), R738's adoption stops with a message, and the snapshot of the values
before this round reproduces from git, is R738's state and agrees with the manifest values that R738's errata test pins
(R738_MANIFEST).
Everything above is computed from build() and build(with_r740=False) and from the module's tables, not pinned: the
lead's revision of the tables after the independent review changes the counts. What only the chain yields (R711-R714
regenerated on the new layer, then the adoption) is in the block of pins below, each None until the lead fills it from
the adoption's report; the tests that need the report skip until it exists, and fail on a pin that is still None once it
does. The sandbox, R699, R711-round, R727 and parser-L probe runs are not repeated here.
Since R741 added step G10, R740's own layer is R710's build without R741 (it rebuilds byte for byte), its R711-R714
values and manifest are those R741 found before regenerating them (reports/r741/before_r741.json), and the scripts that
R741 added are classified by R741's adoption round."""
import collections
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
REPORT = ROOT / "reports" / "r740"
ADOPTION = REPORT / "current_corpus_adoption.json"
TOOL = ROOT / "tools" / "signreader"
# the reports as R740 left them, before R741 regenerated them (before_r741.json): 8effb49, by its full hash
R741_SNAPSHOT_REV = "8effb491c4bcd3f711f43e7770e7fabf8dd370ee"
R738_LAYER = "cd5066754f164a09220a809b2c9565cd679479590908a92391f7409f6c1ccec7"
R738_LOG = "49e964153ecb4e4b9e665fbcc33df48c7d556ef856fff4be6880adc73212d824"
NEW_SCRIPTS = ["analysis/r739_younger_later_pages_census.py", "analysis/r740_current_corpus_adoption.py",
               "analysis/r740_younger_later_text_errata.py"]

# ==================================================================================== PINS THAT ONLY THE CHAIN FILLS
# Each is None until the lead fills it from reports/r740/current_corpus_adoption.json (and the regenerated R711-R714
# reports) after the chain. A test that needs one skips while the report is absent and fails while the pin is None.
# report r711.labels_moved: the rounds whose current-corpus labels move (a list)
PIN_R711_LABELS_MOVED = []
# sorted(report r711.numbers_moved): rounds in which a value of R711's seed-0 lists moves
PIN_R711_NUMBERS_MOVED = ['r687', 'r689', 'r692', 'r693', 'r694', 'r695', 'r696', 'r698', 'r699', 'r701', 'r704',
                          'r705', 'r706']
# report r712.claims_moved: {claim: {"status": [a, b], "current": [a, b]}}
PIN_R712_CLAIMS_MOVED = {'C01': {'status': ['HOLDS', 'HOLDS'],
                                 'current': [{'C_hoisted': 0.9941, 'C_raw': 0.9936, 'entries': 932.0, 'p': 5e-05},
                                             {'C_hoisted': 0.9941, 'C_raw': 0.9936, 'entries': 933.0, 'p': 5e-05}]},
                         'C08': {'status': ['HOLDS', 'HOLDS'],
                                 'current': [{'gap': 0.62, 'lo': 0.52, 'label': 'ROBUST'},
                                             {'gap': 0.62, 'lo': 0.51, 'label': 'ROBUST'}]},
                         'C10': {'status': ['FAILS', 'FAILS'],
                                 'current': [{'types': 1237.0, 'read': 6.8, 'func': 50.7, 'opaque': 19.6},
                                             {'types': 1237.0, 'read': 6.8, 'func': 50.6, 'opaque': 19.5}]},
                         'C14': {'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
                                 'current': [{'ceiling_types_pct': 82.2, 'ceiling_tokens_pct': 93.1},
                                             {'ceiling_types_pct': 82.3, 'ceiling_tokens_pct': 93.1}]},
                         'C17': {'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
                                 'current': [{'m0': 0.776, 'm1': 0.823, 'cert_p': 0.2919},
                                             {'m0': 0.772, 'm1': 0.82, 'cert_p': 0.2949}]},
                         'C25': {'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
                                 'current': [{'expected': 20.4, 'observed': 2.0},
                                             {'expected': 20.3, 'observed': 2.0}]}}
# report r712.post_hoc_moved: the post-hoc diagnostics that move (a list)
PIN_R712_POST_HOC_MOVED = ['D1_coverage_actual_denominators', 'D2_ceiling', 'D5_lexical_universe']
# report r713.moved: {} or {X: [before, after]}
PIN_R713_MOVED = {'X2_current': [{'zakros': '53    LEDGER=22, UNCLASSIFIABLE=19, NAMED_ALLOC=4, LIBATION=3, '
                                            'SEAL_TAG=2, SEAL_OTHER=1',
                                  'libation_total': 195.0,
                                  'ledger_total': 199.0},
                                 {'zakros': '53    LEDGER=22, UNCLASSIFIABLE=19, NAMED_ALLOC=4, LIBATION=3, '
                                            'SEAL_TAG=2, SEAL_OTHER=1',
                                  'libation_total': 195.0,
                                  'ledger_total': 200.0}]}
# (column_moved, column_moved_by_marks_alone, column_moved_with_values), lists
PIN_R714_COLUMN = (['R538', 'R547', 'R572'], [], ['R538', 'R547', 'R572'])
# (important_results_that_hold after, downgraded after), e.g. (136, [...])
PIN_R714_HOLD_AND_DOWNGRADED = (136, ['R433', 'R450', 'R476', 'R479', 'R480', 'R525', 'R564', 'R572'])
# report r525_moved: {parser: {test: [tablets]}}, {} where no input moves
PIN_R525_MOVED = {}
# report r525_parser_l.nperm: {test: shuffles}
PIN_R525_NPERM = {'H1': 20000, 'H2': 20000, 'H4': 20000, 'H3': 50000}
# {test: [n_units on pre_r740, n_units on current]} from r525_parser_l.probes
PIN_R525_UNITS = {'H1': [193, 193], 'H2': [48, 48], 'H4': [13, 13], 'H3': [7, 7]}
# {test: [(round(obs - null, 4), round(p, 4)) per layer]} from the probes
PIN_R525_EFFECT_P = {'H1': [(0.0415, 0.0001), (0.0415, 0.0001)],
                     'H2': [(0.1286, 0.0068), (0.1286, 0.0068)],
                     'H4': [(0.119, 0.0458), (0.119, 0.0458)],
                     'H3': [(-0.0014, 0.5212), (-0.0014, 0.5212)]}
# report r525_parser_l.c22_under_L, e.g. {"pre_r740": "HOLDS", "current": "HOLDS"}
PIN_C22_UNDER_L = {'pre_r740': 'HOLDS', 'current': 'HOLDS'}
# report kuro_kiro_results_identical_pre_vs_current: {round: bool}
PIN_KURO_IDENTICAL = {'r397': True, 'r459': True, 'r533': False, 'r558': False}
# {round: report kuro_kiro_runs[round]["current"]} for the four rounds
PIN_KURO_CURRENT = {'r397': {'closure': ['60.9', '14', '23']},
                    'r459': {'closure_full_half_int': ['60.0', '60.0', '56.0'],
                             'closing_sections': ['15', '25', '60.0'],
                             'HT127b': ['278', '292', '-14', 'MISMATCH'],
                             'HT131b_potokuro': ['452+1/2']},
                    'r533': {'kiro_median': ['20', '1.00'],
                             'kuro_median': ['28', '90.25'],
                             'kiro_vs_kuro': ['-4.53', '0.0002'],
                             'mass_ratio': ['0.191']},
                    'r558': {'HT34_kiro': ['30'],
                             'verdict_e': ['NO cross-document individual tracking. The strict repeat-debtor']}}
# report sources_of_moves.r712_claims
PIN_SOURCES_R712_CLAIMS = {'C01': {'entries': {'values': [932.0, 933.0, 933.0], 'steps': 'the tokens'}},
                           'C08': {'lo': {'values': [0.52, 0.51, 0.51], 'steps': 'the tokens'}},
                           'C10': {'func': {'values': [50.7, 50.6, 50.6], 'steps': 'the tokens'},
                                   'opaque': {'values': [19.6, 19.5, 19.5], 'steps': 'the tokens'}},
                           'C14': {'ceiling_types_pct': {'values': [82.2, 82.3, 82.3], 'steps': 'the tokens'}},
                           'C17': {'cert_p': {'values': [0.2919, 0.2949, 0.2949], 'steps': 'the tokens'},
                                   'm0': {'values': [0.776, 0.772, 0.772], 'steps': 'the tokens'},
                                   'm1': {'values': [0.823, 0.82, 0.82], 'steps': 'the tokens'}},
                           'C25': {'expected': {'values': [20.4, 20.3, 20.3], 'steps': 'the tokens'}}}
# sorted(report sources_of_moves.r711): the R711 rounds run on the test layer
PIN_SOURCES_R711 = ['r687', 'r689', 'r692', 'r693', 'r694', 'r695', 'r696', 'r698', 'r699', 'r701', 'r704', 'r705',
                    'r706']
# report sources_of_moves.r699["current"]: (label, elements, share_kn, share_mainland, difference, p), the shares
# rounded to 3 places
PIN_R699 = ('INDETERMINATE', 199, 0.286, 0.196, 0.09, 0.15)
# R711's post-hoc R703 diagnostic: the p-values that move, before R740 | on the test layer | on the new layer (%.4g)
PIN_R703_DIAGNOSTIC = {'.L2_architecture.p_corrected': ['0.00164', '0.001646', '0.001646'],
                       '.L2_architecture.p_raw': ['9.75e-08', '9.8e-08', '9.8e-08'],
                       '.L3_nasi_headings.p_raw': ['0.008396', '0.008145', '0.008145']}
# (rates_moved, [words, words], [pairs, pairs]) of report r727.vs_registered
PIN_R727_REGISTERED = ({'C1_deg_fire': [0.025, 0.0175],
                        'C2_deg_fire': [0.015, 0.0375],
                        'C2_fire_present': [0.045, 0.0625]},
                       [1381, 1335], [144, 139])
# whether R727 moves against R738's re-run (r727_moves(report r727.vs_r738_rerun))
PIN_R727_MOVES_VS_R738 = True
# report r727.repo_pairs_vs_r738_layer: {"lost": [...], "gained": [...]}
PIN_R727_PAIRS = {'lost': [], 'gained': []}
# {kind: (sign_matches, gold_signs, round(sign_recall, 3))} of the default reader on the new layer (detected+lm+wb),
# kind photo and drawing
PIN_DEFAULT_CELLS = {'photo': (324, 510, 0.635), 'drawing': (442, 528, 0.837)}
# whether any reader's score moves between pre_r740 and current
PIN_RESCORE_MOVES = False
# ======================================================================================================================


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


class R740CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r740_adoption_test", "analysis/r740_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r740_adoption_test", "analysis/r710_current_corpus.py")
        cls.r740 = cls.r710.r740
        cls.g9 = sorted(cls.r740.TEXT)
        cls.prev = json.loads((REPORT / "before_r740.json").read_text(encoding="utf-8"))
        cls.prev741 = json.loads((ROOT / "reports" / "r741" / "before_r741.json").read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8")) if ADOPTION.exists() else None
        cls.r738 = json.loads((ROOT / "reports" / "r738" / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        cls.errata = json.loads((REPORT / "younger_later_text_errata.json").read_text(encoding="utf-8"))
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r740=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build(with_r741=False)          # R740's layer (R741 came later)
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r740)
        m = cls.r740
        cls.named = sorted(set(m.TEXT) | set(m.OPEN_VARIANTS) | set(m.RESOLVED_VARIANTS) | set(m.RESOLUTION_UPDATES)
                           | {u["record"] for u in m.LAYER_UPDATES} | set(m.FLAGS_REPLACED) | set(m.FLAGS))

    def need_report(self):
        if self.data is None:
            self.skipTest("the adoption has not run yet (reports/r740/current_corpus_adoption.json is absent)")

    def pin(self, value, name):
        """A pin that only the chain fills: the test fails while it is None (the report exists by then)."""
        if value is None:
            self.fail(f"{name} is not filled: take it from the adoption's report (the block of pins at the top)")
        return value

    def test_pre_r740_layer_and_change_log_rebuild_byte_for_byte(self):
        """R738's layer and change log rebuild byte for byte from R710 without R740 (build(with_r740=False)): the
        sha256s the adoption pins are those of the layer and change log committed at 96bf2ce (before_r740.json), of the
        layer R738's adoption recorded, and of the layer R740's errata module checked."""
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R740_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R740_LOG_SHA)
        self.assertEqual((self.mod.PRE_R740_SHA, self.mod.PRE_R740_LOG_SHA), (R738_LAYER, R738_LOG))
        self.assertEqual(self.prev["layer"]["sha256"], self.mod.PRE_R740_SHA)
        self.assertEqual(self.prev["layer"]["changelog_sha256"], self.mod.PRE_R740_LOG_SHA)
        self.assertEqual(self.r738["layer_sha256"]["current"], self.mod.PRE_R740_SHA)     # as R738 recorded it
        self.assertEqual((self.r740.PRE_R740_SHA256, self.r740.PRE_R740_LOG_SHA256),
                         (self.mod.PRE_R740_SHA, self.mod.PRE_R740_LOG_SHA))              # the errata module's pins
        self.assertEqual((self.errata["layer"]["r738_sha256"], self.errata["layer"]["r738_changelog_sha256"]),
                         (self.mod.PRE_R740_SHA, self.mod.PRE_R740_LOG_SHA))
        new = hashlib.sha256(self.mod.layer_text(self.after).encode("utf-8")).hexdigest()
        self.assertEqual(self.mod.POST_R740_SHA, new)                               # R740's layer, rebuilt
        self.assertEqual(self.errata["layer"]["sha256"], new)                       # ... and the errata report's
        if self.data is not None:
            self.assertEqual((self.data["layer_sha256"]["pre_r740"], self.data["changelog_sha256"]["pre_r740"]),
                             (self.mod.PRE_R740_SHA, self.mod.PRE_R740_LOG_SHA))

    def test_text_annotations_and_change_log_move_as_expected(self):
        """The text moves in exactly step G9's records; the change log gains every G9 row of the new layer's log and
        moves otherwise only by the step H rows that the module's H_GONE and H_ADDED name (the adoption's H_ROWS_GONE and
        H_ROWS_ADDED are the same rows, by record and locus); the annotations move in exactly the records that R740's
        tables name, and no record loses its 'r710' key."""
        inv, m = self.inv, self.r740
        self.assertTrue(inv["text_moves_as_expected"])
        self.assertEqual(inv["changed_records"], self.g9)
        self.assertEqual(self.g9, ["HT154.", "HT97b", "LACHZa1", "PKZa27"])         # the four places of the decision
        self.assertTrue(set(inv["h_moved_records"]) <= set(self.g9))
        self.assertTrue(inv["annotations_move_as_expected"])
        self.assertEqual(inv["annotated_records"], self.named)
        log = inv["changelog"]
        self.assertTrue(log["holds"])
        g9_rows = [r for r in self.after_log.rows if r[1] == "G9"]
        self.assertEqual(log["gained_by_class"].get("G9"), len(g9_rows))
        self.assertEqual(sorted({r[0] for r in g9_rows}), self.g9)
        self.assertTrue(set(log["gained_by_class"]) | set(log["lost_by_class"]) <= {"G9", "H"})
        self.assertEqual(log["rows_of_other_classes"], [])
        gone = sorted((rid, f"token {i}") for rid, i, *_ in m.H_GONE)
        added = sorted((rid, f"token {i}") for rid, i, *_ in m.H_ADDED)
        self.assertEqual((sorted(map(tuple, log["h_rows_lost"])), sorted(map(tuple, log["h_rows_gained"]))),
                         (gone, added))
        self.assertEqual((sorted(self.mod.H_ROWS_GONE), sorted(self.mod.H_ROWS_ADDED)), (gone, added))
        self.assertEqual(self.prev["layer"]["corrections"]["H"], sum(1 for r in self.before_log.rows if r[1] == "H"))
        self.assertEqual(inv["r710_key_dropped"], [])
        step_h = self.errata["step_h"]                                    # R740's census agrees (its report)
        self.assertEqual((step_h["gone"], step_h["added"]),
                         (json.loads(json.dumps(m.H_GONE)), json.loads(json.dumps(m.H_ADDED))))
        if self.data is not None:
            self.assertEqual(self.data["invariants"], json.loads(json.dumps(inv)))

    def test_word_census_and_r717(self):
        """The word census under the standard damage filter and R705's lexicon is R740's errata report's (recomputed),
        and every type whose tokens move is one that a step G9 record holds on one of the two layers; R717's TY 2 check
        holds. After the chain: the report records the same, each moved word is attributed to the tokens and to the
        records that move it alone, and R711's own R705 runs agree."""
        wc = self.mod.word_census(self.before, self.after)
        self.assertEqual(self.errata["word_census"], json.loads(json.dumps(wc)))
        held = {t for rid in self.g9 for lay in (self.before, self.after) for t in lay[rid]["transliteratedWords"]}
        for name in ("standard", "r705"):
            self.assertTrue(set(wc[name]["tokens_moved"]) <= held, name)
            self.assertEqual((wc[name]["types"], wc[name]["tokens"], wc[name]["types_lost"],
                              wc[name]["types_gained"]), ([593, 592], [852, 849], ["SE-JE"], []), name)
        self.assertTrue(self.mod.r717_ty2(self.after)["holds"])
        self.need_report()
        self.assertEqual(self.data["word_census"], json.loads(json.dumps(wc)))
        self.assertEqual(self.data["r717_ty2"]["current"], self.mod.r717_ty2(self.after))
        test_layer = json.loads(self.mod.test_layers(self.before, self.after, self.r740)["tokens"])
        layers = {"pre_r740": self.before, "tokens": test_layer, "current": self.after}
        counts = {tag: self.mod.word_counts(x) for tag, x in layers.items()}
        expected = {}
        for name in ("standard", "r705"):
            for t in wc[name]["tokens_moved"]:
                vals = [counts[tag][name].get(t, 0) for tag in self.mod.PATH]
                recs = self.mod.by_record(lambda lay, n=name: self.mod.word_counts(lay)[n], self.before, self.after,
                                          self.g9, lambda v, t=t: v.get(t, 0))
                expected.setdefault(name, {})[t] = {"values": vals, "steps": self.mod.steps_of_move(*vals),
                                                    "records": recs}
        self.assertEqual(self.data["sources_of_moves"]["words"], json.loads(json.dumps(expected)))
        lex = self.data["r711"]["r705_lexicon_current"]              # R711's own R705 runs on the two layers agree
        self.assertEqual([[x["LA_types"], x["LA_tokens"]] for x in lex],
                         [[wc["r705"]["types"][i], wc["r705"]["tokens"][i]] for i in (0, 1)])
        self.assertEqual([self.prev["r711"]["lexicons_r705"]["current"],          # R711 as committed until R741
                          self.prev741["r711"]["lexicons_r705"]["current"]], lex)

    def test_test_layer(self):
        """Post hoc: the test layer is R738's with step G9's records carrying the new layer's text and R738's
        annotations; it differs from R738's layer in those records' text alone (the fields that move are those in which
        the two builds differ), and the new layer differs from it in the records R740's tables name, in their 'r710' key
        only. A record whose fields differ between the two layers cannot be swapped."""
        k = self.mod.kinds(self.r740)
        self.assertEqual(k, {"the tokens": self.g9})
        texts = self.mod.test_layers(self.before, self.after, self.r740)
        self.assertEqual((list(texts), list(self.mod.PATH), list(self.mod.STEPS), self.mod.REST),
                         (["tokens"], ["pre_r740", "tokens", "current"], ["the tokens", "the rest"], "the rest"))
        lay = json.loads(texts["tokens"])
        self.assertEqual(list(lay), list(self.before))
        self.assertEqual(sorted(r for r in lay if lay[r] != self.before[r]), self.g9)
        for rid in self.g9:
            self.assertEqual(lay[rid].get("r710"), self.before[rid].get("r710"), rid)        # R738's annotations
            self.assertEqual(self.mod.content(lay[rid]), self.mod.content(self.after[rid]), rid)   # the new text
            self.assertEqual(list(lay[rid]), list(self.before[rid]), rid)
            moved = sorted(f for f in self.before[rid] if f != "r710" and lay[rid][f] != self.before[rid][f])
            self.assertEqual(moved, sorted(f for f in self.before[rid] if f != "r710"
                                           and self.after[rid][f] != self.before[rid][f]), rid)
            self.assertTrue(moved and set(moved) <= set(self.r740.TEXT_FIELDS), rid)
        rest = sorted(r for r in lay if lay[r] != self.after[r])
        self.assertEqual(rest, self.named)
        self.assertEqual([r for r in rest if self.mod.content(lay[r]) != self.mod.content(self.after[r])], [])
        broken = json.loads(json.dumps(self.after))
        broken["HT97b"]["extra"] = 1
        with self.assertRaises(AssertionError):
            self.mod.token_swapped(self.before, broken, ["HT97b"])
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
        self.assertIn("raise SystemExit(\"R740's adoption stops: a value moves between the test layer", src)
        self.assertLess(src.index("if rest_moves:"), src.index("OUT_JSON.write_text("))    # it stops before writing

    def _r733(self):
        return _load("r733_for_r740_adoption_test", self.mod.R733)

    def test_r525_inputs_under_r733s_parsers(self):
        """R714's mark, on the new layer: R525's inputs (R733's load_r525 and pools_of) on R738's layer have the units
        R738's adoption recorded on its new layer; HT 154 and HT 97b are Haghia Triada tablets, so the inputs can move:
        r525_moved_tablets names the tests and tablets that move, and where any moves, the test layer's inputs are the
        new layer's under both parsers (r525_on_test_layer, computed here whether or not anything moves). R733's guard
        refuses R732's layer, one of its registered targets, under any other name."""
        r733 = self._r733()
        layers = {"pre_r740": self.before, "current": self.after}
        shas = {t: hashlib.sha256(self.mod.layer_text(x).encode("utf-8")).hexdigest() for t, x in layers.items()}
        self.assertEqual(shas["pre_r740"], self.mod.PRE_R740_SHA)
        try:
            mods = {p: r733.load_r525(p) for p in self.mod.R525_PARSERS}
        except (OSError, subprocess.CalledProcessError, r733.GateFailure):
            self.skipTest("R525's pinned blob is not in the git object database")
        moved = {}
        for p in self.mod.R525_PARSERS:
            inp = {t: self.mod.r525_inputs(r733, mods[p], t, x, shas[t]) for t, x in layers.items()}
            moved[p] = self.mod.inputs_moved(inp["pre_r740"], inp["current"])
        for p in self.mod.R525_PARSERS:
            mv = moved[p]
            units = {t: self.r738["r525_parser_l"]["units"][p]["current"][t] for t in self.mod.R525_TESTS}
            self.assertEqual({t: mv[t]["units"][0] for t in self.mod.R525_TESTS}, units, p)    # R738's new layer
        where = self.mod.r525_moved_tablets(moved)
        for p in self.mod.R525_PARSERS:
            for t in self.mod.R525_TESTS:
                moves = bool(moved[p][t]["moved"]) or not moved[p][t]["pool_equal"]
                self.assertEqual(t in where.get(p, {}), moves, (p, t))
                if moves:
                    self.assertEqual(where[p][t], sorted(moved[p][t]["moved"]), (p, t))
        test_layer = json.loads(self.mod.test_layers(self.before, self.after, self.r740)["tokens"])
        on_test = self.mod.r525_on_test_layer(test_layer, self.after)
        self.assertTrue(on_test["equal_to_new_layer"])                  # the inputs read no annotation
        _, r732_layer, *_ = self.r710.build(with_r734=False)              # R732's layer: one of R733's targets
        r732_sha = hashlib.sha256(self.mod.layer_text(r732_layer).encode("utf-8")).hexdigest()
        self.assertEqual(r732_sha, r733.LAYERS["r732"]["sha256"])
        with self.assertRaises(SystemExit):
            self.mod.r525_inputs(r733, mods["L"], "pre_r740", r732_layer, r732_sha)
        self.need_report()
        rec = self.data["r525_parser_l"]
        self.assertEqual(rec["inputs_moved"], json.loads(json.dumps(moved)))
        self.assertEqual(rec["layers_sha256"], shas)
        self.assertEqual(self.data["r525_moved"], json.loads(json.dumps(where)))
        self.assertEqual(self.data["r525_moved"], self.pin(PIN_R525_MOVED, "PIN_R525_MOVED"))
        if where:
            self.assertEqual(self.data["r525_test_layer"]["inputs_moved_test_to_new"],
                             json.loads(json.dumps(on_test["inputs_moved_test_to_new"])))
            self.assertTrue(self.data["r525_test_layer"]["equal_to_new_layer"])
        else:
            self.assertIsNone(self.data["r525_test_layer"])           # the inputs do not move, so not computed there

    def test_r525_parser_l_recorded(self):
        """The recorded check of R714's mark under parser L: each test's calls, label and branch are R733's rules applied
        to its recorded result; it ran at R525's own count or, where a call was not decided on one of the layers, at
        R733's registered count on both, with R733's fresh seeds; C22's status on each layer is R733's over every
        combination of the calls; R733's registered statuses are its report's; on R738's layer every test gives R738's
        result at the same count; where the pools do not move, a test gives one result on both layers."""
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
            if rec["inputs_moved"]["L"][t]["pool_equal"]:
                self.assertEqual(by_layer["pre_r740"], by_layer["current"], t)             # the same pools
            ref = self.r738["r525_parser_l"]["probes"][t]["current"]          # R738's run: this layer, engine and seed
            if ref["nperm"] == rec["nperm"][t]:
                self.assertEqual(by_layer["pre_r740"], ref, t)                # at the same count, the same result
        for tag in self.mod.R525_LAYERS:
            self.assertEqual(rec["c22_under_L"][tag], r733.decided(r733.c22_statuses(
                {t: rec["probes"][t][tag]["calls"] for t in r733.COMMITTED_LABELS})), tag)
        self.assertEqual(rec["r733_registered"], {"verdict": rep["verdict"], "L": rep["label_statuses"]["L"],
                                                  "calls_L_on_r732": rep["states"]["r732"]["L"]["calls"]})
        self.assertEqual(rec["mark_premise_holds"], rec["c22_under_L"]["current"] == "HOLDS")
        # the run's values (pins)
        self.assertEqual(rec["nperm"], self.pin(PIN_R525_NPERM, "PIN_R525_NPERM"))
        self.assertEqual({t: [v[tag]["n_units"] for tag in self.mod.R525_LAYERS] for t, v in rec["probes"].items()},
                         self.pin(PIN_R525_UNITS, "PIN_R525_UNITS"))
        self.assertEqual({t: [(round(v[tag]["obs_mean"] - v[tag]["null_mean"], 4), round(v[tag]["p"], 4))
                              for tag in self.mod.R525_LAYERS] for t, v in rec["probes"].items()},
                         {t: [tuple(x) for x in v] for t, v in self.pin(PIN_R525_EFFECT_P, "PIN_R525_EFFECT_P").items()})
        self.assertEqual(rec["c22_under_L"], self.pin(PIN_C22_UNDER_L, "PIN_C22_UNDER_L"))
        self.assertTrue(rec["mark_premise_holds"], "C22 does not hold under parser L on the new layer: R714's mark "
                                                   "rests on R733's verdict, and whether it stays is the user's call")

    def test_sign_reader_gold(self):
        """The gold of step G9's records and of the held-out documents, recomputed with tools/signreader/scoring.py on
        tools/signreader/config.py's held-out documents (whether a G9 record is held out is computed too); after the
        chain the report records the same, on the three layers, with the gold signs new and gone in each G9 record."""
        sc, cfg = _signreader("scoring"), _signreader("config")
        held = sorted(set(self.g9) & set(cfg.HELDOUT_DOCS))
        moved_held = sorted(d for d in cfg.HELDOUT_DOCS
                            if sc.gold_tokens(d, self.before) != sc.gold_tokens(d, self.after))
        self.assertTrue(set(moved_held) <= set(self.g9))               # only a G9 record's gold can move
        gold = {d: [[list(x) for x in sc.gold_tokens(d, lay)] for lay in (self.before, self.after)] for d in self.g9}
        self.need_report()
        resc = self.data["rescore"]
        self.assertEqual(sorted(resc["g9_gold"]), self.g9)
        self.assertEqual({d: [g["pre_r740"], g["current"]] for d, g in resc["g9_gold"].items()}, gold)
        self.assertEqual({d: g["tokens"] for d, g in resc["g9_gold"].items()}, {d: g[1] for d, g in gold.items()})
        self.assertEqual({d: (g["moves"], g["held_out"]) for d, g in resc["g9_gold"].items()},
                         {d: (g[0] != g[1], d in held) for d, g in gold.items()})
        self.assertEqual(resc["g9_new_gold_signs"], {d: sorted(set(g[1][0]) - set(g[0][0])) for d, g in gold.items()
                                                     if set(g[1][0]) - set(g[0][0])})
        self.assertEqual(resc["g9_gold_signs_gone"], {d: sorted(set(g[0][0]) - set(g[1][0])) for d, g in gold.items()
                                                      if set(g[0][0]) - set(g[1][0])})
        self.assertTrue(set(moved_held) <= set(resc["gold_changed"]))
        self.assertTrue(resc["test_layer_equals_new_layer"])

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        """31 tracked scripts named the current corpus when R740 ran (R738's 28, R739's census and R740's two), every
        one of them classified (R733's script among them, which reads no current corpus); R738's two are reclassified
        (its errata module is not re-run after R740, its adoption stops with a message), R739's census is classified for
        the first time (it rebuilds R738's layer and still runs), and the report records the same. The scripts that
        R741 added are classified by R741's adoption round and taken out of the scan here."""
        cons = self.mod.consumers()
        r741 = _load("r741_adoption_for_r740_test", "analysis/r741_current_corpus_adoption.py")
        later = set(r741.CONSUMERS) - set(self.mod.CONSUMERS)
        self.assertEqual(sorted(later), ["analysis/r741_current_corpus_adoption.py",
                                         "analysis/r741_first_editions_errata.py"])
        later |= R742_SCRIPTS | R743_SCRIPTS | R744_SCRIPTS | R745_SCRIPTS | R746_SCRIPTS
        self.assertEqual(set(cons["unclassified"]) - later, set())
        cons = {"found": [f for f in cons["found"] if f not in later],
                "unclassified": [f for f in cons["unclassified"] if f not in later],
                "classified_not_found": cons["classified_not_found"]}
        self.assertEqual(cons["unclassified"], [])
        self.assertEqual(cons["classified_not_found"], [])
        self.assertEqual(len(cons["found"]), 31)
        self.assertEqual(cons["found"], sorted(self.mod.CONSUMERS))
        r738 = _load("r738_adoption_for_r740_test", "analysis/r738_current_corpus_adoption.py")
        self.assertEqual(sorted(set(self.mod.CONSUMERS) - set(r738.CONSUMERS)), NEW_SCRIPTS)
        self.assertEqual(set(r738.CONSUMERS) - set(self.mod.CONSUMERS), set())
        self.assertIn("with_r740=False", self.mod.CONSUMERS["analysis/r738_current_corpus_adoption.py"])
        self.assertIn("not re-run after R740", self.mod.CONSUMERS["analysis/r738_lost_elements_errata.py"])
        self.assertIn("with_r740=False", self.mod.CONSUMERS["analysis/r739_younger_later_pages_census.py"])
        self.assertIn("it still runs", self.mod.CONSUMERS["analysis/r739_younger_later_pages_census.py"])
        self.assertIn("it still runs", self.mod.CONSUMERS["analysis/r736_younger_bullets_census.py"])
        self.assertIn("build(with_r740)", self.mod.CONSUMERS["analysis/r710_current_corpus.py"])
        for rel, text in self.mod.CONSUMERS.items():          # R738's entries for the rounds before it stand as written
            if rel in r738.CONSUMERS and rel not in ("analysis/r710_current_corpus.py",
                                                     "analysis/r727_davis_syllabotactic_controls.py",
                                                     "analysis/r733_r525_notation_retest.py",
                                                     "analysis/r738_current_corpus_adoption.py",
                                                     "analysis/r738_lost_elements_errata.py"):
                self.assertEqual(text, r738.CONSUMERS[rel], rel)
        self.need_report()
        self.assertEqual(self.data["consumers"], cons)

    def test_r738_adoption_stops_with_a_message(self):
        """R738's adoption script stops with a message before it builds anything (its layer is no longer the current
        corpus), and builds R738's layer with build(with_r740=False) where it would run (R738's change to R737's)."""
        r738 = _load("r738_adoption_stop_for_r740_test", "analysis/r738_current_corpus_adoption.py")
        self.assertEqual(r738.POST_R738_SHA, self.mod.PRE_R740_SHA)
        self.assertNotEqual(self.mod.sha(self.mod.CURRENT), r738.POST_R738_SHA)
        src = inspect.getsource(r738.main)
        stop = src.index("if sha(CURRENT) != POST_R738_SHA:")
        self.assertLess(stop, src.index("r710.build("))
        self.assertLess(stop, src.index(".mkdir("))                # and before it writes anything
        self.assertIn("raise SystemExit(", src[stop:src.index("r710.build(")])
        self.assertIn("_, after, log_after, *_ = r710.build(with_r740=False)", src)
        with self.assertRaises(SystemExit) as cm:                 # and it does stop
            r738.main()
        self.assertIn("the current corpus has moved on since R738", str(cm.exception))

    def test_r714_names_the_refresh(self):
        """R714's docstring names R740's refresh (--refresh-corrections r740), as it names R735's to R738's."""
        r714 = (ROOT / "analysis" / "r714_round_inventory.py").read_text(encoding="utf-8")
        self.assertIn("R740's: r740, on the layer with step G9", r714)
        self.assertIn("reports/r740/, reports/r741/, reports/r742/, reports/r743/ and "
                      "reports/r746/current_corpus_adoption.json", r714)     # R746's wording

    def test_no_script_run_on_the_current_corpus_reads_translated_words(self):
        """None of the scripts run on the current corpus names translatedWords, itself or in a local module it names,
        and R733's script (the parser-L check calls its functions) does not name it itself: 46 distinct scripts (R711's
        17 rounds, R712's 21 sources, R713's 2 re-runs, the 4 KU-RO / KI-RO rounds and 3 other readers). 22 of them name
        a word that step G9 rewrites (SA-RA₂ or SA-RA2, U-NA-KA-NA-SI, SE-JE) in their own text (recorded, not a guard);
        the report records the same."""
        rec = self.mod.translated_words_readers()
        self.assertEqual((rec["read_translatedWords"], rec["missing"]), ({}, []))
        self.assertEqual(rec["harness_names_translatedWords"], {self.mod.R733: False})
        self.assertEqual(rec["n_scripts"], len(rec["scripts"]))
        self.assertEqual((rec["n_scripts"], rec["lists"]), (46, {"r711": 17, "r712": 21, "r713": 2, "kuro_kiro": 4,
                                                                 "other": 3}))
        self.assertEqual(self.mod.G9_WORDS, ("SA-RA₂", "SA-RA2", "U-NA-KA-NA-SI", "SE-JE"))
        lab = self.mod.label_readers(rec["scripts"])
        self.assertEqual(lab, [f"analysis/{s}.py" for s in (
            "r476_document_genre_typology", "r478_admin_entry_template", "r485_predictive_validation",
            "r489_robustness_audit", "r520_cross_document_linkage", "r522_calendar_temporal_test",
            "r525_entry_ordering_conventions", "r532_number_agreement_test", "r533_archive_flow_reconciliation",
            "r538_orthographic_standardization", "r547_damage_survivorship_audit", "r552_survivorship_corrected_economy",
            "r555_khania_tablet_archive", "r558_kiro_debtor_prosopography", "r559_formulaicity_index",
            "r564_target_309family", "r565_target_815family", "r567_target_whotags", "r572_coverage_v3",
            "r694_final_restricted_marker_class", "r695_register_subinventory_collapsed", "r703_reading_leads_audit")])
        self.need_report()
        self.assertEqual(self.data["translated_words_readers"], rec)
        self.assertEqual(self.data["label_readers"], lab)

    def test_no_script_run_on_the_current_corpus_names_the_annotations(self):
        """None of the 46 scripts run on the current corpus names the records' annotations (the key 'r710' in quotes,
        or its lists open_variants and resolved_variants), itself or in a local module it names: the ground on which
        no re-run value should move between the test layer and the new layer, which differ in annotations alone. The
        needles do find the annotations where they are read (positive controls: R740's errata module and R710's
        build, and, for the recursion, R716's adoption, which reaches R710's build); the report records the same."""
        rec = self.mod.translated_words_readers()
        self.assertEqual(self.mod.annotation_readers(rec["scripts"]), {})
        for rel in ("analysis/r740_younger_later_text_errata.py", "analysis/r710_current_corpus.py"):
            self.assertIn(rel, self.mod.annotation_readers([rel]).get(rel, []), rel)          # positive control
        r716 = "analysis/r716_current_corpus_r715_adoption.py"       # and of the recursion: R716's adoption names
        self.assertFalse(any(re.search(rx, (ROOT / r716).read_text(encoding="utf-8"))    # neither needle itself
                             for rx in self.mod.ANNOTATION_NEEDLES))                     # and reaches R710's build
        self.assertIn("analysis/r710_current_corpus.py", self.mod.annotation_readers([r716]).get(r716, []))
        self.need_report()
        self.assertEqual(self.data["annotation_readers"], {})

    def test_snapshot_before_reproduces_from_git(self):
        try:
            snap = self.mod.snapshot_before(self.mod.SNAPSHOT_REV)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("git history not available")
        self.assertEqual(self.mod.SNAPSHOT_REV, "96bf2cec2f52882f91bc7fb4d75e190d6b8238ba")     # the full hash
        self.assertEqual(snap, self.prev)

    def test_snapshot_before_is_r738s_state(self):
        """The values before this round are those R738's adoption recorded after its own regeneration: R711's and R712's
        verdicts, R712's claims that R738 moved (C11, C23) at R738's values, R713's X1 retraction, R714's 136 results,
        its downgrades and its mark on R525 (refreshed by r738, one MARKED line), and R738's layer, change log and
        manifest (G8 4, H 607; open variants 199 in 148 records; 11 resolved); the reports' input hashes name R738's
        layer."""
        p, r738 = self.prev, self.r738
        self.assertEqual((p["r711"]["verdict"], p["r712"]["verdict"]), (r738["r711"]["verdict"][1],
                                                                        r738["r712"]["verdict"][1]))
        for cid, m in r738["r712"]["claims_moved"].items():
            self.assertEqual(p["r712"]["claims"][cid], {"status": m["status"][1], "current": m["current"][1]}, cid)
        self.assertEqual(r738["r713"]["moved"], {})                     # R738 moved no R713 value
        self.assertTrue(p["r713"]["X1_retract_1_87x"])
        self.assertEqual((p["r714"]["important_results_that_hold"], p["r714"]["downgraded"]),
                         (r738["r714"]["important_results_that_hold"][1], r738["r714"]["downgraded"][1]))
        self.assertEqual((p["r714"]["corrections_refreshed_by"], p["r714"]["downgrades_marked"]),
                         ("r738", r738["r714"]["marks"]))
        self.assertEqual([x.split(" (")[0] for x in p["r714"]["marked_lines"]], ["MARKED   R525"])
        self.assertEqual((p["layer"]["sha256"], p["layer"]["manifest_text_sha256"]),
                         (r738["layer_sha256"]["current"], r738["input_hashes"]["manifest"]))
        for rep in ("r711", "r712", "r713"):
            self.assertEqual(p[rep]["input_hashes"]["current"], r738["layer_sha256"]["current"], rep)
        lay = p["layer"]
        self.assertEqual((lay["corrections"]["G8"], lay["corrections"]["H"], lay["open_variants"],
                          lay["open_variant_records"], lay["resolved_variant_records"]), (4, 607, 199, 148, 11))
        self.assertNotIn("G9", lay["corrections"])
        c22 = p["r712"]["claims"]["C22"]
        seen = json.loads(self.mod.R733_REPORT.read_text(encoding="utf-8"))["controls"]["expected_G6_G7"]["r732"]
        self.assertEqual((c22["status"], c22["current"]), (seen["r712_status"], seen["labels"]))

    def test_snapshot_agrees_with_r738s_errata_test(self):
        """R738's errata test pins the manifest's values as R738 left them in a constant (R738_MANIFEST); the snapshot
        holds the same values, read from the manifest committed at 96bf2ce, so the two tests cannot drift apart."""
        t738 = _load("test_r738_errata_for_r740_test", "tests/test_r738_lost_elements_errata.py")
        m, lay = t738.R738_MANIFEST, self.prev["layer"]
        self.assertEqual((m["outputs"]["linear_a_current.json"], m["outputs"]["changelog.tsv"]),
                         (lay["sha256"], lay["changelog_sha256"]))
        for key in ("changed_records", "corrections", "open_variant_records", "open_variants", "resolved_variant_records"):
            self.assertEqual(m[key], lay[key], key)

    def test_layer_counts(self):
        """The new layer and its change log are R710's build, as the manifest pins them; the manifest's G9 and H counts,
        its changed records and its variant counts are those of R710's change log and layer (recomputed); R738's layer
        has 111 withheld marks and 11 edge marks, and the new layer's are counted from its change log. The manifest is
        the one R740 left, before R741 regenerated it (before_r741.json)."""
        manifest = self.prev741["layer"]                       # the manifest as R740 left it, before R741
        rows = self.after_log.rows
        self.assertEqual((manifest["corrections"]["G9"], manifest["corrections"]["H"]),
                         (sum(1 for r in rows if r[1] == "G9"), sum(1 for r in rows if r[1] == "H")))
        self.assertEqual(sum(manifest["corrections"].values()), len(rows))
        self.assertEqual((manifest["changed_records"], self.prev["layer"]["changed_records"]),
                         (len(self.after_log.by_rec), len(self.before_log.by_rec)))
        self.assertEqual(self.prev["layer"]["changed_records"], 459)
        ann = [(r.get("r710") or {}) for r in self.after.values()]
        self.assertEqual((manifest["open_variants"], manifest["open_variant_records"],
                          manifest["resolved_variant_records"]),
                         (sum(len(a.get("open_variants", [])) for a in ann), sum(1 for a in ann if a.get("open_variants")),
                          sum(1 for a in ann if a.get("resolved_variants"))))
        self.assertEqual([len(self.before_log.held), sum(1 for r in self.before_log.rows
                                                         if r[1] == "H" and r[6] == self.r710.r732.EDGE_REF)], [111, 11])
        text = self.mod.layer_text(self.after).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), manifest["sha256"])
        log = self.mod.log_text(self.after_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), manifest["changelog_sha256"])

    def test_adoption_records(self):
        """The report's layer block: step G9's rows in its records and step H's on both layers, the withheld and edge
        marks, the open and resolved variant records and the flags, as the manifest and R710's change logs give them; the
        report pins the regenerated layer."""
        self.need_report()
        manifest = self.prev741["layer"]                       # the manifest as R740 left it, before R741
        self.assertEqual(self.data["changed_records"], self.inv["changed_records"])
        self.assertEqual(self.data["annotated_records"], self.inv["annotated_records"])
        self.assertEqual((self.data["corrections_G9"], self.data["corrections_H"]),
                         (manifest["corrections"]["G9"], manifest["corrections"]["H"]))
        self.assertEqual(self.data["corrections_H_before"], self.prev["layer"]["corrections"]["H"])
        self.assertEqual(self.data["withheld_h_marks"], [len(self.before_log.held), len(self.after_log.held)])
        self.assertEqual(self.data["edge_marks"], [sum(1 for r in lg.rows if r[1] == "H" and r[6] == self.r710.r732.EDGE_REF)
                                                   for lg in (self.before_log, self.after_log)])
        self.assertEqual(self.data["flags"], [sum(len((r.get("r710") or {}).get("flags", [])) for r in lay.values())
                                              for lay in (self.before, self.after)])
        g9 = [r for r in self.after_log.rows if r[1] == "G9"]                 # recomputed: R710's change log
        self.assertEqual((len(g9), sorted({r[0] for r in g9})), (self.data["corrections_G9"], self.g9))
        self.assertEqual(self.data["kinds"], self.mod.kinds(self.r740))
        self.assertEqual(self.data["decisions"], self.r740.DECISIONS)
        self.assertEqual(self.data["adopted"], "r740_younger_later_text_errata")
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R740_SHA)
        self.assertEqual(manifest["sha256"], self.mod.POST_R740_SHA)
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]),
                         (manifest["open_variant_records"], manifest["resolved_variant_records"]))

    def test_results_file_is_the_transcript_not_a_placeholder(self):
        """The results file is the adoption's transcript, and its summary lines state the report's numbers: the LAYER
        block, both WORDS lines, the R711 block, the R712 block, R713's line, the R714 block, R525's lines, the SOURCES
        lines, the RESCORE line and the CONSUMERS line."""
        self.need_report()
        text = (ROOT / "analysis" / "r740_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        self.assertFalse(text.lstrip().upper().startswith("PLACEHOLDER"))
        self.assertIn("R740 -- STEP G9 AND R740'S ANNOTATIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES", text)
        self.assertIn("SOURCES  (post hoc): where the moves come from.", text)
        self.assertIn("SOURCES  each value that moves and is followed on the test layer moves there (step G9's "
                      "tokens), and none moves between the test layer and the new layer. Followed, each where it "
                      "moves: ", text)
        self.assertIn("ANNOTATIONS scripts run on the current corpus that name the records' annotations (the key "
                      "'r710', or open_variants or resolved_variants), themselves or in a local module they name: "
                      "none (recorded, not a guard)", text)
        self.assertIn("the column moves by R714's marks alone in: ", text)
        self.assertIn("R525     R714's mark, checked on the new layer", text)
        self.assertIn("RESIDUE  R735's translated_words_residue knows no step G8 or G9 and is not called here", text)
        d, lines = self.data, text.splitlines()
        self.assertIn(f"LAYER    step G9 adopted (the user's decisions of 2026-11-25, and what the lead added; "
                      f"{len(d['decisions'])} entries of DECISIONS): "
                      f"G9 {d['corrections_G9']} rows in {len(d['changed_records'])} records "
                      f"({', '.join(d['kinds']['the tokens'])}: the tokens); H {d['corrections_H_before']} -> "
                      f"{d['corrections_H']} ({d['withheld_h_marks'][1]} marks withheld, {d['withheld_h_marks'][0]} "
                      f"before; edge marks {d['edge_marks'][0]} -> {d['edge_marks'][1]})", lines)
        inv, log = d["invariants"], d["invariants"]["changelog"]
        self.assertIn(f"         text moves in {len(inv['changed_records'])} records (step G9's); annotations move in "
                      f"{len(inv['annotated_records'])}; records that lose their 'r710' key: "
                      f"{len(inv['r710_key_dropped'])}", lines)
        self.assertIn(f"         change log: {log['gained']} rows gained ({log['gained_by_class']}), {log['lost']} "
                      f"lost ({log['lost_by_class']}); only G9 and H rows move, the H rows as R740's census found "
                      f"them: {log['holds']}", lines)
        self.assertIn("         step H rows gone: " + (", ".join(f"{r} {x}" for r, x in log["h_rows_lost"]) or "none")
                      + "; added: " + (", ".join(f"{r} {x}" for r, x in log["h_rows_gained"]) or "none"), lines)
        for name, label in (("standard", "standard damage filter (R687/R692/R698)"), ("r705", "R705's lexicon")):
            c = d["word_census"][name]
            self.assertIn(f"WORDS    {label}: {c['types'][0]} types / {c['tokens'][0]} tokens -> {c['types'][1]} / "
                          f"{c['tokens'][1]}; types lost: {', '.join(c['types_lost']) or 'none'}; gained: "
                          f"{', '.join(c['types_gained']) or 'none'}", lines)
        self.assertIn("  corpora handed to the sandbox (sha256): "
                      + " | ".join(f"{v[:16]}..." for v in d["kuro_kiro_corpora_sha256"].values()), lines)
        self.assertIn("R711     verdict {} -> {}; rounds whose current-corpus labels move: ".format(*d["r711"]["verdict"])
                      + str(d["r711"]["labels_moved"] or "none"), lines)
        self.assertIn("         values of R711's seed-0 lists of p-values and powers that move: "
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
                      "in: {} (refreshed by r740)".format(*rec["important_results_that_hold"], *rec["downgraded"],
                                                          rec["column_moved"] or "none"), lines)
        self.assertIn(f"         the column moves by R714's marks alone in: "
                      f"{rec['column_moved_by_marks_alone'] or 'none'}; with R712 / R713's values on the new layer in: "
                      f"{rec['column_moved_with_values'] or 'none'}", lines)
        self.assertIn(f"         the premise of R714's mark holds on the new layer (C22 holds under L): "
                      f"{d['r525_parser_l']['mark_premise_holds']}", lines)
        self.assertIn("         R525's inputs that move (parser: test: tablets): " + ("; ".join(
            f"{p}: " + ", ".join(f"{t} {' / '.join(ts) or '(order only)'}" for t, ts in v.items())
            for p, v in d["r525_moved"].items()) or "none"), lines)
        resc = d["rescore"]
        self.assertIn("RESCORE  held-out documents whose gold moves with R740: "
                      + str(sorted(resc["gold_changed"]) or "none"), lines)
        self.assertIn(f"CONSUMERS of the current corpus (tracked scripts in analysis/ and tools/): "
                      f"{len(d['consumers']['found'])}; unclassified: {d['consumers']['unclassified'] or 'none'}", lines)
        s = d["sources_of_moves"]
        if not s["r711"]:
            self.assertIn("  R711: no current-corpus label or seed-0 value moves, so no round runs on the test layer",
                          lines)
        for cid, keys in s["r712_claims"].items():
            for key, v in keys.items():
                self.assertIn(f"  R712 {cid} {key}: " + " | ".join(self.mod._v(x) for x in v["values"])
                              + f" -> {v['steps']}", lines)
        self.assertEqual(sum(x.startswith("  R712 C") and " -> " in x and " | " in x and ": " in x
                             and not x.split(": ")[0].endswith(" run") and not x.split(": ")[0].endswith(" status")
                             for x in lines), sum(len(v) for v in s["r712_claims"].values()))
        for p, v in (s["r711_r703_diagnostic"] or {"values": {}})["values"].items():
            self.assertIn(f"           {p}: " + " | ".join("= committed" if x is None else f"{x:.4g}"
                                                    for x in v["values"]) + f" -> {v['steps']}", lines)
        for key, label, fields in (
                ("r712_D5", "  R712 D5 lexical tokens / types / numerals / damaged tokens dropped: ",
                 ("lexical_tokens", "types", "numerals", "damaged_lexical_dropped")),
                ("r712_D2", "  R712 D2 types that R572's ceiling is claimed on / the type universe / valid: ",
                 ("ceiling_types_claimed", "current_type_universe", "valid"))):
            if s[key] is not None:
                self.assertTrue(any(x.startswith(label + " | ".join(" / ".join(str(y[f]) for f in fields)
                                                                   for y in s[key]) + " -> ") for x in lines), key)
        for t, v in s["words"].get("standard", {}).items():
            self.assertTrue(any(x.startswith(f"         {t}: ") and x.endswith(
                ", ".join(f"{r} ({n})" for r, n in v["records"].items()) or "none alone") for x in lines), t)
        pairs = d["r727"]["repo_pairs_vs_r738_layer"] if d["r727"] else None
        if pairs is not None and not pairs["lost"] and not pairs["gained"]:
            self.assertIn("  R727 repository benchmark pairs lost / gained against R738's layer: none", lines)

    def test_kuro_outcomes(self):
        """Every tracked KU-RO / KI-RO value parses on the new layer; R716's finding stands (HT 127b MISMATCH); the runs on
        the baseline and on the layer before R740 are those R738's adoption recorded on the baseline and on its new layer
        (the same scripts on the same corpora); the report records the sha256 of the three corpora the sandbox runs were
        handed; where a results file differs between the layer before R740 and the new layer, the test layer's file is
        the new layer's."""
        self.need_report()
        runs = self.data["kuro_kiro_runs"]
        self.assertEqual(sorted(runs), sorted(self.mod.SCRIPTS))
        self.assertEqual(runs["r459"]["current"]["HT127b"][3], "MISMATCH")   # R716's finding stands
        for rnd, v in runs.items():
            self.assertNotIn(None, v["current"].values(), rnd)                 # every tracked value is parsed
            self.assertEqual((v["baseline"], v["pre_r740"]),                   # the layer before R740 is R738's
                             (self.r738["kuro_kiro_runs"][rnd]["baseline"], self.r738["kuro_kiro_runs"][rnd]["current"]),
                             rnd)
        self.assertEqual(self.data["kuro_kiro_corpora_sha256"],              # the files the sandbox runs were handed
                         {"baseline": self.mod.sha(self.mod.BASELINE), "pre_r740": self.mod.PRE_R740_SHA,
                          "current": self.mod.POST_R740_SHA})                 # R740's layer (R741 came later)
        self.assertEqual(len(set(self.data["kuro_kiro_corpora_sha256"].values())), 3)
        same = self.data["kuro_kiro_results_identical_pre_vs_current"]
        self.assertEqual(sorted(self.data["kuro_kiro_results_diff"]), sorted(r for r, v in same.items() if not v))
        s = self.data["sources_of_moves"]
        self.assertEqual(sorted(s["kuro_test_equals_new"]), sorted(r for r, v in same.items() if not v))
        self.assertTrue(all(s["kuro_test_equals_new"].values()))
        for rnd, v in runs.items():
            if same[rnd]:
                self.assertEqual(v["pre_r740"], v["current"], rnd)
        # the run's values (pins)
        self.assertEqual(same, self.pin(PIN_KURO_IDENTICAL, "PIN_KURO_IDENTICAL"))
        self.assertEqual({rnd: v["current"] for rnd, v in runs.items()}, self.pin(PIN_KURO_CURRENT, "PIN_KURO_CURRENT"))
        self.assertEqual(len({tuple(v["verdict_e"]) for v in runs["r558"].values()}), 1)     # verdict (e) unchanged
        # what the two differing results files change (the runs are not committed: the report is their record)
        diff = self.data["kuro_kiro_results_diff"]
        self.assertEqual({r: (v["removed"], v["added"], len(v["blocks"])) for r, v in diff.items()},
                         {"r533": (34, 36, 31), "r558": (1, 1, 1)})
        was = [x for b in diff["r533"]["blocks"] for x in b["before"]]
        now = [x for b in diff["r533"]["blocks"] for x in b["after"]]
        self.assertIn("Doc-level flags at HT: A-DU docs=7, SA-RA2 docs=19, KI-RO docs=10,", was)
        self.assertIn("Doc-level flags at HT: A-DU docs=7, SA-RA2 docs=18, KI-RO docs=10,", now)
        self.assertFalse(any(x.startswith("*21F[ obj") for x in was))
        self.assertTrue(any(x.startswith("*21F[ obj") for x in now))        # HT 154's sign, read as an object
        self.assertEqual([x.split()[:3] for x in now if x.startswith("*21F[ obj")],       # with the three
                         [["*21F[", "obj", "147(n3,d3)"]] * 2)                           # numerals that
        self.assertEqual(([x.split()[2] for x in was if x.startswith("*516 obj")],        # *516 loses
                          [x.split()[2] for x in now if x.startswith("*516 obj")]),
                         (["237+3/4(n11,d3)", "252+3/4(n12,d4)"], ["90+3/4(n8)", "105+3/4(n9,d1)"]))
        # the document totals move with HT 97b, which leaves the set (n, median, z and p)
        self.assertIn("SA-RA2 doc totals (plain+SA-RA2 mass per doc): n=19 median=49.2", was)
        self.assertIn("SA-RA2 doc totals (plain+SA-RA2 mass per doc): n=18 median=79.0", now)
        self.assertIn("vs KU-RO totals: n=28 median=90.2   z=+0.68  p_perm=0.5054", was)
        self.assertIn("vs KU-RO totals: n=28 median=90.2   z=+1.02  p_perm=0.3074", now)
        # the entries' comparison keeps its samples (n, medians, z) and moves in its permutation p alone: R533 draws
        # every shuffle from one generator, and the list that its heterogeneity tests shuffle before these tests is
        # one document longer on the new layer
        head = "SA-RA2 vs KU-RO              n=15 vs 28  med 10.0 vs 90.2  z=-3.02  p_perm="
        self.assertEqual(([x for x in was if x.startswith(head)], [x for x in now if x.startswith(head)]),
                         ([head + "0.0030"], [head + "0.0017"]))
        self.assertIn("PLAIN  n=876  median=4.00     mean=20.2      max=3000", was)
        self.assertIn("PLAIN  n=877  median=4.00     mean=20.1      max=3000", now)
        for head, a, b in (("clean-only: n=13 vs 25  z=-2.53  p_perm=", "0.0125", "0.0115"),     # the two others
                           ("GRA SA-RA2 vs GRA plain entries: n=7 vs 95  z=+1.13  p_perm=", "0.2724", "0.2617")):
            self.assertEqual(([x for x in was if x.startswith(head)], [x for x in now if x.startswith(head)]),
                             ([head + a], [head + b]))
        # the list that the two heterogeneity tests shuffle is one document longer, and their p-values move
        self.assertIn("HT quantity-bearing docs=188, of which KI-RO docs=10 (rate 0.053)", was)
        self.assertIn("HT quantity-bearing docs=189, of which KI-RO docs=10 (rate 0.053)", now)
        self.assertIn("chi-square-like heterogeneity stat = 1.08 ; permutation p = 0.9915", was)
        self.assertIn("chi-square-like heterogeneity stat = 1.08 ; permutation p = 0.9950", now)
        self.assertIn("two-sided permutation p = 0.9815", was)
        self.assertIn("two-sided permutation p = 0.9735", now)
        self.assertEqual(self.data["sources_of_moves"]["r558_exclusions"],
                         [{"damaged or not clean": 436, "not PN-shape": 390, "ligature": 233, "function words": 86,
                           "glyph lacuna": 56}]
                         + [{"damaged or not clean": 437, "not PN-shape": 392, "ligature": 233, "function words": 85,
                             "glyph lacuna": 56}] * 2)

    def test_r711_to_r714_values_are_the_committed_ones(self):
        """R711-R714's values after the round are those the reports held until R741 regenerated them on its own layer
        (before_r741.json; regenerated on R740's layer, R714 by --refresh-corrections r740), and before it the
        snapshot's; the moved sets are recomputed from those reports against the snapshot; R714 keeps its one mark,
        R525's, where R712's C22 row is the one R733 examined."""
        self.need_report()
        d, prev = self.data, self.prev
        r711, r712, r713, r714 = (self.prev741[x] for x in ("r711", "r712", "r713", "r714"))   # R740's, before R741
        self.assertEqual(d["r711"]["verdict"], [prev["r711"]["verdict"], r711["verdict"]])
        self.assertEqual(d["r712"]["verdict"], [prev["r712"]["verdict"], r712["verdict"]])
        for rep in (r711, r712, r713):
            self.assertEqual(rep["input_hashes"]["current"], d["layer_sha256"]["current"])
        self.assertEqual(self.prev741["layer"]["sha256"], d["layer_sha256"]["current"])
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
        # the 58 values of R711's lists that move: 45 are p-values or powers, in ten rounds; thirteen are counts,
        # rates and percentiles, which the lists hold because their keys begin with p (a value that a list does
        # not hold equals the baseline's)
        steps711 = []
        for rnd, now in r711["moved_p_or_power"].items():
            o = {p: (a, b) for p, a, b in prev["r711"]["moved_p_or_power"].get(rnd, [])}
            n = {p: (a, b) for p, a, b in now}
            for p in sorted(set(o) | set(n)):
                base = (o.get(p) or n.get(p))[0]
                v0, v1 = (o[p][1] if p in o else base), (n[p][1] if p in n else base)
                if v0 != v1:
                    steps711.append((rnd, p.rsplit(".", 1)[-1], abs(v1 - v0)))
        no_p = ("predicted", "positional_initial", "P", "p_freq_null", "p95", "p99")
        pv = [m for m in steps711 if m[1] not in no_p]
        self.assertEqual((len(steps711), len(pv), len({m[0] for m in steps711}), len({m[0] for m in pv})),
                         (58, 45, 13, 10))
        self.assertEqual(sorted({m[0] for m in steps711} - {m[0] for m in pv}), ["r689", "r701", "r704"])
        self.assertEqual(collections.Counter(m[1] for m in steps711 if m[1] in no_p),
                         {"predicted": 1, "positional_initial": 2, "P": 2, "p_freq_null": 2, "p95": 3, "p99": 3})
        self.assertEqual((sum(m[2] >= 0.01 for m in pv), round(max(m[2] for m in pv), 4)), (12, 0.0333))
        rows = r712["claims"]
        self.assertEqual(sorted(c for c in rows if rows[c] != prev["r712"]["claims"].get(c)),
                         sorted(d["r712"]["claims_moved"]))
        for cid, m in d["r712"]["claims_moved"].items():
            self.assertEqual([m["status"][1], m["current"][1]], [rows[cid]["status"], rows[cid]["current"]], cid)
        self.assertEqual(d["r712"]["post_hoc_moved"],
                         sorted(x for x, v in r712["post_hoc"].items() if prev["r712"]["post_hoc"].get(x) != v))
        # the diagnostics' numbers, which README, ABSTRACT, STATE, FINDINGS and the paper quote
        d1 = [x["D1_coverage_actual_denominators"] for x in (prev["r712"]["post_hoc"], r712["post_hoc"])]
        self.assertEqual([[x["types"][k] for k in ("read", "function", "opaque", "total")] for x in d1],
                         [[84, 627, 242, 953], [84, 626, 241, 951]])
        self.assertEqual([x["types"]["shares_pct"] for x in d1], [[8.8, 65.8, 25.4], [8.8, 65.8, 25.3]])
        self.assertEqual([[x["tokens"][k] for k in ("read", "function", "opaque", "total")] for x in d1],
                         [[563, 2026, 399, 2988], [563, 2025, 399, 2987]])
        self.assertEqual([x["tokens"]["shares_pct"] for x in d1], [[18.8, 67.8, 13.4]] * 2)
        d5 = [x["D5_lexical_universe"]["current"] for x in (prev["r712"]["post_hoc"], r712["post_hoc"])]
        self.assertEqual([[x[k] for k in ("lexical_tokens", "types", "numerals", "damaged_lexical_dropped")]
                          for x in d5], [[2988, 953, 1664, 625], [2987, 951, 1666, 627]])
        d2 = [x["D2_ceiling"] for x in (prev["r712"]["post_hoc"], r712["post_hoc"])]
        self.assertEqual([(x["ceiling_types_claimed"], x["current_type_universe"], x["valid"]) for x in d2],
                         [(1017, 953, False), (1018, 951, False)])
        # R711's post-hoc R703 diagnostic: the p-values that move, recomputed from the two reports
        was = {p: b for p, _, b in prev["r711"]["post_hoc_r703"]["moved_p_or_power"]}
        now = {p: b for p, _, b in r711["post_hoc_r703"]["moved_p_or_power"]}
        self.assertEqual(d["r711"]["r703_diagnostic_values"],
                         {p: [was.get(p), now.get(p)] for p in sorted(set(was) | set(now)) if was.get(p) != now.get(p)})
        self.assertEqual(d["r711"]["r703_diagnostic_moved"],
                         sorted(x for x, v in prev["r711"]["post_hoc_r703"].items()
                                if r711["post_hoc_r703"].get(x) != v))
        self.assertEqual(d["r711"]["r703_diagnostic_labels_equal"],
                         [prev["r711"]["post_hoc_r703"]["labels_equal"], r711["post_hoc_r703"]["labels_equal"]])
        now713 = {x: r713[x] for x in ("X1_w_findspot_0", "X2_current", "X3_current")}
        self.assertEqual(d["r713"]["moved"], {x: [prev["r713"][x], v] for x, v in now713.items() if prev["r713"][x] != v})
        self.assertEqual(prev["r713"]["X1_w_findspot_0"], now713["X1_w_findspot_0"])      # X1 runs on the baseline
        self.assertTrue(r713["X1_retract_1_87x"])
        self.assertEqual(r714["corrections_refreshed_by"], "r740")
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
        self.assertTrue(rec["marks_as_before"])
        # the run's values (pins)
        self.assertEqual(d["r711"]["labels_moved"], self.pin(PIN_R711_LABELS_MOVED, "PIN_R711_LABELS_MOVED"))
        self.assertEqual(sorted(d["r711"]["numbers_moved"]), self.pin(PIN_R711_NUMBERS_MOVED, "PIN_R711_NUMBERS_MOVED"))
        self.assertEqual(d["r712"]["claims_moved"], self.pin(PIN_R712_CLAIMS_MOVED, "PIN_R712_CLAIMS_MOVED"))
        self.assertEqual(d["r712"]["post_hoc_moved"], self.pin(PIN_R712_POST_HOC_MOVED, "PIN_R712_POST_HOC_MOVED"))
        self.assertEqual(d["r713"]["moved"], self.pin(PIN_R713_MOVED, "PIN_R713_MOVED"))
        self.assertEqual((rec["column_moved"], rec["column_moved_by_marks_alone"], rec["column_moved_with_values"]),
                         tuple(self.pin(PIN_R714_COLUMN, "PIN_R714_COLUMN")))
        self.assertEqual((rec["important_results_that_hold"][1], rec["downgraded"][1]),
                         tuple(self.pin(PIN_R714_HOLD_AND_DOWNGRADED, "PIN_R714_HOLD_AND_DOWNGRADED")))
        self.assertEqual([(m["round"], m["claim"], m["marked_by"], m["verdict"], m["decision"], m["source"])
                          for m in marks], [("R525", "C22", "R733", "NOTATION_ARTEFACT",
                                             "the user's decision of 2026-10-26", "reports/r733/notation_retest.json")])
        self.assertEqual(sorted(r for r, x in column.items() if marks[0]["note"] in x), ["R525"])     # R525's row alone
        # what the three moved rows change: R538's quotes C17, R547's C25, and R572's C10, C14, D1 and D2
        was714 = prev["r714"]["corrected_by_r712_r713"]
        self.assertEqual(column["R538"], was714["R538"].replace("cert_p 0.9064 -> 0.2919", "cert_p 0.9064 -> 0.2949"))
        self.assertEqual(column["R547"], was714["R547"].replace("expected 32.4 -> 20.4", "expected 32.4 -> 20.3"))
        r572 = was714["R572"]
        for a, b, n in (("func 74.8 -> 50.7", "func 74.8 -> 50.6", 1),
                        ("opaque 18.7 -> 19.6", "opaque 18.7 -> 19.5", 1),
                        ("8.8/65.8/25.4% of 953 types", "8.8/65.8/25.3% of 951 types", 2),
                        ("18.8/67.8/13.4% of 2988 tokens", "18.8/67.8/13.4% of 2987 tokens", 2),
                        ("ceiling_types_pct 84.5 -> 82.2", "ceiling_types_pct 84.5 -> 82.3", 1),
                        ("computed on 1017 types", "computed on 1018 types", 1),
                        ("the current type universe (953)", "the current type universe (951)", 1)):
            self.assertEqual(r572.count(a), n, a)
            r572 = r572.replace(a, b)
        self.assertEqual(column["R572"], r572)

    def test_r714_was_refreshed_from_r712_and_r713_as_r740_left_them(self):
        """R714's refresh by r740 read R712's and R713's reports as they were committed until R741 regenerated them:
        the hashes that its snapshot records are those of the files at the commit before R741 (git history; skipped
        where the history is not available)."""
        r714 = self.prev741["r714"]
        for rel in ("reports/r712/synopsis_recheck.json", "reports/r713/inventory_corrections.json"):
            try:
                blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{R741_SNAPSHOT_REV}:{rel}"],
                                      capture_output=True, check=True).stdout
            except (OSError, subprocess.CalledProcessError):
                self.skipTest("git history not available")
            self.assertEqual(r714["input_hashes"][rel], hashlib.sha256(blob.replace(b"\r\n", b"\n")).hexdigest(), rel)

    def test_sources_of_moves(self):
        """Each value that moves and is followed on the test layer moves there (step G9's tokens): no value moves at
        'the rest' (R740's annotations), the run recorded none, and every recorded step is 'the tokens' or 'unchanged'
        and is the one that its recorded values give. Each R711 round whose labels or values move was run on the test
        layer, and its row there is the new layer's; so were R711's post-hoc R703 diagnostic, whose three moved
        p-values are pinned, and R712's diagnostics D1, D2 and D5: nothing that R711's or R712's report shows as
        moved is left unfollowed. R699's values are recorded along the path, and on R738's layer they are R738's
        run's."""
        self.need_report()
        s = self.data["sources_of_moves"]
        self.assertEqual(s["moves_at_the_rest"], [])
        steps = []
        for rnd, v in s["r711"].items():
            self.assertTrue(v["test_row_equals_new_layer"], rnd)
            steps += [v["labels"]["steps"], v["n_moved"]["steps"]] + [x["steps"] for x in v["values"].values()]
            for p, x in v["values"].items():                     # the recorded step is the one the values give
                self.assertEqual(x["steps"], self.mod.steps_of_move(*x["values"]), (rnd, p))
        diag = s["r711_r703_diagnostic"]                         # R711's post-hoc R703 diagnostic, on the test layer
        self.assertEqual(self.data["r711"]["r703_diagnostic_labels_equal"], [True, True])
        self.assertEqual(self.data["r711"]["r703_diagnostic_moved"], ["moved_p_or_power"])
        self.assertTrue(diag["test_layer_equals_new_layer"])
        self.assertEqual((diag["labels"]["steps"], diag["pk_pairs_steps"]), ("unchanged", "unchanged"))
        self.assertEqual(sorted(diag["values"]), sorted(self.data["r711"]["r703_diagnostic_values"]))
        for p, x in diag["values"].items():
            self.assertEqual(x["steps"], self.mod.steps_of_move(*x["values"]), p)
            self.assertEqual([x["values"][0], x["values"][2]], self.data["r711"]["r703_diagnostic_values"][p], p)
        steps += [x["steps"] for x in diag["values"].values()]
        self.assertEqual({p: [f"{y:.4g}" for y in x["values"]] for p, x in diag["values"].items()},
                         self.pin(PIN_R703_DIAGNOSTIC, "PIN_R703_DIAGNOSTIC"))
        self.assertEqual(sorted(s["r711"]), sorted(set(self.data["r711"]["labels_moved"])
                                                   | set(self.data["r711"]["numbers_moved"])))
        steps += [x["steps"] for c in s["r712_claims"].values() for x in c.values()]
        steps += [x["steps"] for x in s["r712_runs"].values()] + [x["steps"] for x in s["r712_status"].values()]
        steps += [x["steps"] for v in s["words"].values() for x in v.values()]
        steps += [x["steps"] for x in s["r727_pairs"].values()]
        steps.append(self.mod.steps_of_move(*s["r699"].values()))
        self.assertTrue(all(x in ("the tokens", "unchanged") for x in steps), steps)
        self.assertEqual(list(s["r699"]), list(self.mod.PATH))
        self.assertEqual(s["r699"]["pre_r740"], self.r738["sources_of_moves"]["r699"]["current"])  # R738's run, same layer
        for key in ("r713_X2", "r713_X3", "r712_D1", "r712_D2", "r712_D5", "r558_exclusions"):
            if s[key] is not None:
                self.assertEqual(s[key][1], s[key][2], key)              # the test layer's values are the new layer's
        followed = {"D1_coverage_actual_denominators": "r712_D1", "D2_ceiling": "r712_D2",
                    "D5_lexical_universe": "r712_D5"}
        self.assertEqual(sorted(followed), self.data["r712"]["post_hoc_moved"])    # every moved diagnostic is followed
        for key in followed.values():
            self.assertNotEqual(s[key][0], s[key][2], key)             # it moves, and (above) at the test layer
        self.assertEqual([[x[k] for k in ("ceiling_types_claimed", "current_type_universe", "valid")]
                          for x in s["r712_D2"]], [[1017, 953, False], [1018, 951, False], [1018, 951, False]])
        marks = self.data["r714"]["marks"]
        self.assertEqual(s["r714_marks"],
                         [{"round": m["round"], "claim": m["claim"], "marked_by": m["marked_by"], "verdict": m["verdict"],
                           "decision": m["decision"], "source": m["source"], "steps": "none"} for m in marks])
        # the run's values (pins)
        self.assertEqual(s["r712_claims"], self.pin(PIN_SOURCES_R712_CLAIMS, "PIN_SOURCES_R712_CLAIMS"))
        self.assertEqual(sorted(s["r711"]), self.pin(PIN_SOURCES_R711, "PIN_SOURCES_R711"))
        cur = s["r699"]["current"]
        self.assertEqual((cur["label"], cur["elements"], *(round(cur[k], 3) for k in self.mod.R699_KEYS[1:])),
                         tuple(self.pin(PIN_R699, "PIN_R699")))

    def test_r727_rerun(self):
        """R727, run again on the new layer, is compared with its registered report and R738's re-run (both comparisons
        recomputed from the committed reports); the arms that do not read the Linear A corpus reproduce in both; its
        report pins the new layer and the registered Linear A pin, and holds no Linear B glyph, transliteration or AB
        code (R727's licensing boundary); where it moves against R738's re-run, its run on the test layer moves nothing
        against the new layer."""
        self.need_report()
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        old = json.loads(self.mod.R727_REPORT.read_text(encoding="utf-8"))
        r738 = json.loads(self.mod.R738_R727.read_text(encoding="utf-8"))
        for name, ref in (("vs_registered", old), ("vs_r738_rerun", r738)):
            c = cmp[name]
            self.assertEqual(c, self.mod.r727_compare(ref, rep), name)        # recomputed from the committed reports
            self.assertTrue(c["linear_a_free_arms_reproduce"], name)
            self.assertEqual(c["verdict_A"], [ref["verdict_A"], rep["verdict_A"]], name)
            self.assertEqual(c["verdict_B"], [ref["verdict_B"], rep["verdict_B"]], name)
        if self.mod.r727_moves(cmp["vs_r738_rerun"]):
            self.assertIsNotNone(cmp["test_layer_vs_new_layer"])
            self.assertFalse(self.mod.r727_moves(cmp["test_layer_vs_new_layer"]))
        else:
            self.assertIsNone(cmp["test_layer_vs_new_layer"])
        self.assertEqual(cmp["repo_pairs_vs_r738_layer"]["lost"] + cmp["repo_pairs_vs_r738_layer"]["gained"],
                         sorted(self.data["sources_of_moves"]["r727_pairs"]))
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.POST_R740_SHA)  # R740's layer
        self.assertEqual(rep["local_inputs"]["registered_linear_a_pin"],
                         old["local_inputs"]["repository_lf"][self.mod.LA_PIN])
        text = (REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8")   # R727's licensing boundary
        self.assertIsNone(re.search("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]", text))
        self.assertIsNone(re.search(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])", text))
        self.assertIsNone(re.search(r"\bAB\d\d\b", text))
        # the run's values (pins)
        reg = cmp["vs_registered"]
        rates, words, pairs = self.pin(PIN_R727_REGISTERED, "PIN_R727_REGISTERED")
        self.assertEqual((reg["rates_moved"], [x["words"] for x in reg["census_linear_a"]], reg["repo_LA_pairs"]),
                         (rates, words, pairs))
        self.assertEqual(self.mod.r727_moves(cmp["vs_r738_rerun"]), self.pin(PIN_R727_MOVES_VS_R738,
                                                                            "PIN_R727_MOVES_VS_R738"))
        self.assertEqual(cmp["repo_pairs_vs_r738_layer"], self.pin(PIN_R727_PAIRS, "PIN_R727_PAIRS"))
        vs = cmp["vs_r738_rerun"]                                  # what moves against R738's re-run
        self.assertEqual(vs["rates_moved"], {"C1_deg_fire": [0.0375, 0.0175], "C2_deg_fire": [0.05, 0.0375]})
        self.assertEqual(([x["words"] for x in vs["census_linear_a"]], vs["repo_LA_pairs"]),
                         ([1337, 1335], [139, 139]))
        self.assertEqual({k: [[v[x][f] for f in ("fire_present", "fire_21", "deg_fire")]
                              for x in ("before", "after")] for k, v in vs["stage_c_moved"].items()},
                         {"C1_LA_LA": [[0.8625, 0.9825, 0.0375], [0.83, 0.9775, 0.0175]],
                          "C2_LB_LA": [[0.0625, 0.42, 0.05], [0.0625, 0.395, 0.0375]]})
        self.assertEqual(sorted(vs["arms_moved"]), ["REV_LA_to_LB"])    # in the fourteenth decimal of one quantile:
        arm = vs["arms_moved"]["REV_LA_to_LB"]
        self.assertEqual({k: [arm[x][k] for x in ("before", "after")] for k in arm["before"]
                          if arm["before"][k] != arm["after"][k]},
                         {"zp": [arm["before"]["zp"], arm["after"]["zp"]]})
        self.assertEqual([k for k in arm["before"]["zp"] if arm["before"]["zp"][k] != arm["after"]["zp"][k]], ["p25"])
        self.assertAlmostEqual(arm["before"]["zp"]["p25"], arm["after"]["zp"]["p25"], places=12)

    def test_rescore_recorded(self):
        """The rescoring on the four corpora: every reader scores on the baseline and on the layer before R740 as R738's
        adoption recorded on the baseline and on its new layer (the same readings on the same corpora), and the test
        layer scores as the new layer."""
        self.need_report()
        resc = self.data["rescore"]
        self.assertIsNotNone(resc)
        for tag in self.mod.TAGS:
            self.assertEqual(sorted(resc["readers"][tag]), ["baseline", "current", "pre_r740", "tokens"], tag)
            self.assertEqual(resc["readers"][tag]["tokens"], resc["readers"][tag]["current"], tag)
            r738 = self.r738["rescore"]["readers"][tag]                # the same readings on the same corpora
            self.assertEqual((resc["readers"][tag]["baseline"], resc["readers"][tag]["pre_r740"]),
                             (r738["baseline"], r738["current"]), tag)
        self.assertEqual(resc["default_reader"]["pre_r740"], self.r738["rescore"]["default_reader"]["current"])
        self.assertEqual(resc["default_reader"]["tokens"], resc["default_reader"]["current"])
        self.assertTrue(resc["test_layer_equals_new_layer"])
        moves = any(resc["readers"][tag]["pre_r740"] != resc["readers"][tag]["current"] for tag in self.mod.TAGS) or (
            resc["default_reader"]["pre_r740"] != resc["default_reader"]["current"])
        self.assertEqual(moves, self.pin(PIN_RESCORE_MOVES, "PIN_RESCORE_MOVES"))
        cells = {k: resc["default_reader"]["current"]["detected+lm+wb"][k]["reader"] for k in ("photo", "drawing")}
        self.assertEqual({k: (v["sign_matches"], v["gold_signs"], round(v["sign_recall"], 3)) for k, v in cells.items()},
                         {k: tuple(v) for k, v in self.pin(PIN_DEFAULT_CELLS, "PIN_DEFAULT_CELLS").items()})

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

    def test_r525_moved_tablets(self):
        """r525_moved_tablets keeps the parsers and tests whose pool moves, with the tablets that move (synthetic)."""
        same = {"units": [1, 1], "pool_equal": True, "moved": {}}
        mv = {t: dict(same) for t in self.mod.R525_TESTS}
        self.assertEqual(self.mod.r525_moved_tablets({"original": mv, "L": mv}), {})
        mv2 = dict(mv, H1={"units": [2, 2], "pool_equal": False, "moved": {"HT97b": [[1], [2]]}},
                   H3={"units": [1, 1], "pool_equal": False, "moved": {}})
        self.assertEqual(self.mod.r525_moved_tablets({"original": mv, "L": mv2}), {"L": {"H1": ["HT97b"], "H3": []}})

    def test_recorded_inputs(self):
        """The report's three input hashes (the snapshot before R740, the manifest and R740's module) are the committed
        files'."""
        self.need_report()
        self.assertEqual(sorted(self.data["input_hashes"]), ["before_r740.json", "manifest", "r740_module"])
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R740 left it, before R741 regenerated it
                self.assertEqual(self.prev741["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r740.json": REPORT / "before_r740.json",
                    "r740_module": ROOT / "analysis" / "r740_younger_later_text_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
