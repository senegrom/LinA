"""R741: step G10 and R741's annotations adopted into the current corpus. The layer before the adoption (R740's) and its
change log rebuild byte for byte; the text moves in exactly step G10's records (DRA Zg 1, LACH Za 1, PE Wy 5, PE Zb 7,
PE Zg 5, PE Zg 6, THE Zb 15, THE Zb 5, taken from the errata module's TEXT table; PE Zg 5's text moves to PE Wy 5); the
change log moves only by G10 rows and by the step H rows that the module's H_GONE and H_ADDED name; the annotations move
in the records that R741's tables name, and no record loses its 'r710' key; the word census moves only in words that a
G10 record holds, as R741's errata report counts it, and R717's TY 2 check holds; the post-hoc test layer differs from
R740's layer in the eight records' text and PEWy5's support alone, and the new layer differs from it only in
annotations; R525's inputs (pools and counts) under R525's committed parser and R733's parser L are computed on both
layers, and where they move the test layer's inputs are the new layer's; R733's guard refuses R732's layer; the sign
reader's gold is recomputed for the eight records and the held-out documents; every reader of the current corpus is
accounted for (R740's 31 and R741's two), R740's adoption stops with a message, and the snapshot of the values before
this round reproduces from git, is R740's state and agrees with the manifest values that R740's errata test pins
(R740_MANIFEST).
Everything above is computed from build() and build(with_r741=False) and from the module's tables, not pinned: the
lead's revision of the tables after the independent review changes the counts. What only the chain yields (R711-R714
regenerated on the new layer, then the adoption) is in the block of pins below, each None until the lead fills it from
the adoption's report; the tests that need the report skip until it exists, and fail on a pin that is still None once it
does. The sandbox, R699, R711-round, R727 and parser-L probe runs are not repeated here: the pins of the test
layer's values (PIN_SOURCES_R712_CLAIMS, PIN_SOURCES_R712_D2, PIN_SOURCES_R711, PIN_R699, PIN_R525_MOVED,
PIN_R727_PAIRS and the middle values of PIN_R703_DIAGNOSTIC) are copies of the report, which show that the report
has not been regenerated, not that those runs were right. Two things about single records are computed here and not
taken from the report: R559's lexical universe walked record by record on both layers, and R478's test of an
administrative document on the eight records. The first chain of the round (on the build that left PEWy5 under
the site's 'Tablet') is the errata module's FIRST_CHAIN: its outer columns are compared with the snapshot and the
committed reports here, its middle column with the kept files where they are present.
Since R742 added step G11, R741's own layer is R710's build without R742 (it rebuilds byte for byte), its R711-R714
values and manifest are those R742 found before regenerating them (reports/r742/before_r742.json), and the scripts that
R742 added are classified by R742's adoption round (as those that R743 added are by R743's)."""
import ast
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
REPORT = ROOT / "reports" / "r741"
ADOPTION = REPORT / "current_corpus_adoption.json"
R714_CURRENT = ROOT / "reports" / "r714" / "current_results.tsv"
TOOL = ROOT / "tools" / "signreader"
R740_LAYER = "48ddd0cb1e95c6ab01281137d58d7b84521dcad5812358c1643b2d7b7de90f0e"
R740_LOG = "77b8aa796f5002fb979aa039084bf37d54843857bd0eeeac082cce014ebf0846"
NEW_SCRIPTS = ["analysis/r741_current_corpus_adoption.py", "analysis/r741_first_editions_errata.py"]
# the reports as R741 left them, before R742 regenerated them (before_r742.json): 8202301, by its full hash
R742_SNAPSHOT_REV = "820230160d042826d09e0790de5b91c79c04409f"

# ==================================================================================== PINS THAT ONLY THE CHAIN FILLS
# Each is None until the lead fills it from reports/r741/current_corpus_adoption.json (and the regenerated R711-R714
# reports) after the chain. A test that needs one skips while the report is absent and fails while the pin is None.
# Filled from the report and R711-R714 as regenerated by chain r741adopt2 (2026-11-29), by a script that reads
# them (implementer B's lina_r741b_pins.py), not by hand.
# report r711.labels_moved: the rounds whose current-corpus labels move (a list)
PIN_R711_LABELS_MOVED = []
# sorted(report r711.numbers_moved): rounds in which a value of R711's seed-0 lists moves
PIN_R711_NUMBERS_MOVED = ['r687',
                          'r689',
                          'r690',
                          'r692',
                          'r693',
                          'r694',
                          'r696',
                          'r698',
                          'r699',
                          'r701',
                          'r704',
                          'r705',
                          'r706']
# the values of R711's seed-0 lists that move, recomputed from the regenerated R711 report against the snapshot (test
# test_r711_to_r714_values_are_the_committed_ones): (values, of them p-values or powers, rounds, rounds with a p-value
# or power), the rounds whose moved values are all counts, rates or percentiles, the Counter of those values by key,
# and (p-values or powers that move by >= 0.01, the largest move rounded to 4 places, or None where none moves);
# R740's: (58, 45, 13, 10), ["r689", "r701", "r704"], {"predicted": 1, ...}, (12, 0.0333)
PIN_R711_SPLIT = ((64, 50, 13, 11),
                  ['r689', 'r704'],
                  {'P': 3, 'p_freq_null': 3, 'p95': 3, 'p99': 3, 'positional_initial': 2},
                  (21, 0.0869))
# report r712.claims_moved: {claim: {"status": [a, b], "current": [a, b]}}
PIN_R712_CLAIMS_MOVED = {'C01': {'status': ['HOLDS', 'HOLDS'],
                                 'current': [{'C_hoisted': 0.9941, 'C_raw': 0.9936, 'entries': 933.0, 'p': 5e-05},
                                             {'C_hoisted': 0.9932, 'C_raw': 0.9927, 'entries': 934.0, 'p': 5e-05}]},
                         'C07': {'status': ['HOLDS', 'HOLDS'],
                                 'current': [{'C': 0.994, 'lo': 0.988, 'label': 'ROBUST'},
                                             {'C': 0.993, 'lo': 0.987, 'label': 'ROBUST'}]},
                         'C10': {'status': ['FAILS', 'FAILS'],
                                 'current': [{'types': 1237.0, 'read': 6.8, 'func': 50.6, 'opaque': 19.5},
                                             {'types': 1237.0, 'read': 6.8, 'func': 50.5, 'opaque': 19.6}]},
                         'C11': {'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
                                 'current': [{'tokens': 3591.0, 'read': 15.7, 'func': 56.4, 'opaque': 11.1},
                                             {'tokens': 3591.0, 'read': 15.7, 'func': 56.4, 'opaque': 11.2}]},
                         'C14': {'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
                                 'current': [{'ceiling_types_pct': 82.3, 'ceiling_tokens_pct': 93.1},
                                             {'ceiling_types_pct': 82.1, 'ceiling_tokens_pct': 93.1}]},
                         'C15': {'status': ['HOLDS_MOVED', 'HOLDS_MOVED'],
                                 'current': [{'formula_pct': 94.4}, {'formula_pct': 94.3}]}}
# report r712.post_hoc_moved: the post-hoc diagnostics that move (a list)
PIN_R712_POST_HOC_MOVED = ['D1_coverage_actual_denominators', 'D2_ceiling', 'D5_lexical_universe']
# R712's diagnostics on the new layer (the regenerated R712 report's post_hoc; before R741 they are R740's, asserted
# below): D1 types and tokens [read, function, opaque, total] and their shares_pct; D5 [lexical_tokens, types, numerals,
# damaged_lexical_dropped]; D2 (ceiling_types_claimed, current_type_universe, valid)
# D1: {"types": [...], "types_pct": [...], "tokens": [...], "tokens_pct": [...]}
PIN_R712_D1 = {'types': [84, 625, 243, 952],
               'types_pct': [8.8, 65.7, 25.5],
               'tokens': [563, 2024, 402, 2989],
               'tokens_pct': [18.8, 67.7, 13.4]}
PIN_R712_D5 = [2989, 952, 1665, 626]      # [lexical_tokens, types, numerals, damaged_lexical_dropped]
PIN_R712_D2 = (1016, 952, False)      # (ceiling_types_claimed, current_type_universe, valid)
# report r713.moved: {} or {X: [before, after]}
PIN_R713_MOVED = {'X2_current': [{'zakros': '53    LEDGER=22, UNCLASSIFIABLE=19, NAMED_ALLOC=4, LIBATION=3, '
                                            'SEAL_TAG=2, SEAL_OTHER=1',
                                  'libation_total': 195.0,
                                  'ledger_total': 200.0},
                                 {'zakros': '53    LEDGER=22, UNCLASSIFIABLE=19, NAMED_ALLOC=4, LIBATION=3, '
                                            'SEAL_TAG=2, SEAL_OTHER=1',
                                  'libation_total': 194.0,
                                  'ledger_total': 200.0}]}
# (column_moved, column_moved_by_marks_alone, column_moved_with_values), lists
PIN_R714_COLUMN = (['R476', 'R559', 'R572'], [], ['R476', 'R559', 'R572'])
# what each moved row of R714's corrections column changes: {round: [(old text, new text, times old occurs)]}, applied
# to the row as R740 left it (before_r741.json) must give the regenerated row; {} where no row moves
PIN_R714_COLUMN_EDITS = {'R476': [('195;', '194;', 1)],
                         'R559': [('94.4', '94.3', 1)],
                         'R572': [('50.6,', '50.5,', 1),
                                  ('19.5);', '19.6);', 1),
                                  ('8.8/65.8/25.3%', '8.8/65.7/25.5%', 2),
                                  ('951', '952', 3),
                                  ('18.8/67.8/13.4%', '18.8/67.7/13.4%', 2),
                                  ('2987', '2989', 2),
                                  ('11.1;', '11.2;', 1),
                                  ('82.3;', '82.1;', 1),
                                  ('1018', '1016', 1)]}
# (important_results_that_hold after, downgraded after), e.g. (136, [...])
PIN_R714_HOLD_AND_DOWNGRADED = (136, ['R433', 'R450', 'R476', 'R479', 'R480', 'R525', 'R564', 'R572'])
# report r525_moved: {parser: {test: [tablets]}}, {} where no input moves
PIN_R525_MOVED = {}
# report r525_parser_l.nperm: {test: shuffles}
PIN_R525_NPERM = {'H1': 20000, 'H2': 20000, 'H4': 20000, 'H3': 50000}
# {test: [n_units on pre_r741, n_units on current]} from r525_parser_l.probes
PIN_R525_UNITS = {'H1': [193, 193], 'H2': [48, 48], 'H4': [13, 13], 'H3': [7, 7]}
# {test: [(round(obs - null, 4), round(p, 4)) per layer]} from the probes
PIN_R525_EFFECT_P = {'H1': [(0.0415, 0.0001), (0.0415, 0.0001)],
                     'H2': [(0.1286, 0.0068), (0.1286, 0.0068)],
                     'H4': [(0.119, 0.0458), (0.119, 0.0458)],
                     'H3': [(-0.0014, 0.5212), (-0.0014, 0.5212)]}
# report r525_parser_l.c22_under_L, e.g. {"pre_r741": "HOLDS", "current": "HOLDS"}
PIN_C22_UNDER_L = {'pre_r741': 'HOLDS', 'current': 'HOLDS'}
# report kuro_kiro_results_identical_pre_vs_current: {round: bool}
PIN_KURO_IDENTICAL = {'r397': True, 'r459': True, 'r533': True, 'r558': True}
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
# report kuro_kiro_results_diff: {round: (removed, added, number of blocks)}, {} where no results file differs
PIN_KURO_DIFF = {}
# lines that the differing results files lose and gain: {round: {"was": [lines before], "now": [lines after]}}, each
# line as the report's blocks hold it (stripped); {} where no results file differs
PIN_KURO_DIFF_LINES = {}
# report sources_of_moves.r558_exclusions: None where R558's results file does not differ, else its three dicts
PIN_R558_EXCLUSIONS = None
# report sources_of_moves.r712_claims
PIN_SOURCES_R712_CLAIMS = {'C01': {'C_hoisted': {'values': [0.9941, 0.9932, 0.9932], 'steps': 'the tokens'},
                                   'C_raw': {'values': [0.9936, 0.9927, 0.9927], 'steps': 'the tokens'},
                                   'entries': {'values': [933.0, 934.0, 934.0], 'steps': 'the tokens'}},
                           'C07': {'C': {'values': [0.994, 0.993, 0.993], 'steps': 'the tokens'},
                                   'lo': {'values': [0.988, 0.987, 0.987], 'steps': 'the tokens'}},
                           'C10': {'func': {'values': [50.6, 50.5, 50.5], 'steps': 'the tokens'},
                                   'opaque': {'values': [19.5, 19.6, 19.6], 'steps': 'the tokens'}},
                           'C11': {'opaque': {'values': [11.1, 11.2, 11.2], 'steps': 'the tokens'}},
                           'C14': {'ceiling_types_pct': {'values': [82.3, 82.1, 82.1], 'steps': 'the tokens'}},
                           'C15': {'formula_pct': {'values': [94.4, 94.3, 94.3], 'steps': 'the tokens'}}}
# sorted(report sources_of_moves.r711): the R711 rounds run on the test layer
PIN_SOURCES_R711 = ['r687',
                    'r689',
                    'r690',
                    'r692',
                    'r693',
                    'r694',
                    'r696',
                    'r698',
                    'r699',
                    'r701',
                    'r704',
                    'r705',
                    'r706']
# report sources_of_moves.r699["current"]: (label, elements, share_kn, share_mainland, difference, p), the shares
# rounded to 3 places
PIN_R699 = ('INDETERMINATE', 198, 0.288, 0.197, 0.091, 0.151)
# report r711.r703_diagnostic_moved (a list; [] where the diagnostic does not move)
PIN_R703_DIAGNOSTIC_MOVED = ['moved_p_or_power']
# R711's post-hoc R703 diagnostic: the p-values that move, before R741 | on the test layer | on the new layer (%.4g);
# {} where it does not move
PIN_R703_DIAGNOSTIC = {'.L2_architecture.p_corrected': ['0.001646', '0.001653', '0.001653'],
                       '.L2_architecture.p_raw': ['9.8e-08', '9.85e-08', '9.85e-08']}
# report sources_of_moves.r712_D2: the three layers' (ceiling_types_claimed, current_type_universe, valid), or None
# where R712's sources do not run on the test layer
PIN_SOURCES_R712_D2 = [[1018, 951, False], [1016, 952, False], [1016, 952, False]]
# (rates_moved, [words, words], [pairs, pairs]) of report r727.vs_registered
PIN_R727_REGISTERED = ({'C2_deg_fire': [0.015, 0.0275], 'C2_fire_present': [0.045, 0.0425]}, [1381, 1335], [144, 139])
# whether R727 moves against R740's re-run (r727_moves(report r727.vs_r740_rerun))
PIN_R727_MOVES_VS_R740 = True
# what moves against R740's re-run: (rates_moved, [words, words], [pairs, pairs], {stage C key: [[fire_present,
# fire_21, deg_fire] before, after]}, sorted(arms_moved)) of report r727.vs_r740_rerun
PIN_R727_VS_R740 = ({'C1_deg_fire': [0.0175, 0.025],
                     'C2_deg_fire': [0.0375, 0.0275],
                     'C2_fire_present': [0.0625, 0.0425]},
                    [1335, 1335],
                    [139, 139],
                    {'C1_LA_LA': [[0.83, 0.9775, 0.0175], [0.8225, 0.975, 0.025]],
                     'C2_LB_LA': [[0.0625, 0.395, 0.0375], [0.0425, 0.375, 0.0275]]},
                    ['PC_LA_halves', 'REV_LA_to_LB', 'REV_LA_to_LB_xyz'])
# report r727.repo_pairs_vs_r740_layer: {"lost": [...], "gained": [...]}
PIN_R727_PAIRS = {'lost': [], 'gained': []}
# {kind: (sign_matches, gold_signs, round(sign_recall, 3))} of the default reader on the new layer (detected+lm+wb),
# kind photo and drawing
PIN_DEFAULT_CELLS = {'photo': (324, 510, 0.635), 'drawing': (442, 528, 0.837)}
# whether any reader's score moves between pre_r741 and current
PIN_RESCORE_MOVES = False
# ======================================================================================================================


def _r714_column() -> dict:
    """R714's committed corrections column: round -> text."""
    import csv
    with R714_CURRENT.open(encoding="utf-8", newline="") as fh:
        return {r["round"]: r["corrected_by_r712_r713"] for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)}


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _legacy(rel, functions, constants):
    """Functions and top-level constants of a frozen legacy script, compiled from its text and not imported: the
    legacy scripts put a machine path on sys.path, and R559 reads the baseline from one at import."""
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    keep = [n for n in tree.body
            if (isinstance(n, ast.FunctionDef) and n.name in functions)
            or (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id in constants)]
    found = {n.name if isinstance(n, ast.FunctionDef) else n.targets[0].id for n in keep}
    if found != set(functions) | set(constants):
        raise AssertionError(f"{rel}: not found: {sorted((set(functions) | set(constants)) - found)}")
    ns = {"re": re}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(ROOT / rel), "exec"), ns)  # noqa: S102 -- repository code
    return ns


def _signreader(name):
    """A module of tools/signreader, imported by name as the sign reader's own tests import it (its modules import each
    other by name)."""
    if str(TOOL) not in sys.path:
        sys.path.insert(0, str(TOOL))
    return importlib.import_module(name)


class R741CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r741_adoption_test", "analysis/r741_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r741_adoption_test", "analysis/r710_current_corpus.py")
        cls.r741 = cls.r710.r741
        cls.g10 = sorted(cls.r741.TEXT)
        cls.prev = json.loads((REPORT / "before_r741.json").read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8")) if ADOPTION.exists() else None
        cls.r740 = json.loads((ROOT / "reports" / "r740" / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        cls.errata = json.loads((REPORT / "first_editions_errata.json").read_text(encoding="utf-8"))
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r741=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build(with_r742=False)          # R741's layer (R742 came later)
        cls.prev742 = json.loads((ROOT / "reports" / "r742" / "before_r742.json").read_text(encoding="utf-8"))
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r741)
        m = cls.r741
        cls.named = sorted(set(m.TEXT) | set(m.OPEN_VARIANTS) | set(m.RESOLVED_VARIANTS) | set(m.RESOLUTION_UPDATES)
                           | {u["record"] for u in m.LAYER_UPDATES} | set(m.FLAGS_REPLACED) | set(m.FLAGS)
                           | set(m.VARIANTS_REPLACED) | set(m.FLAGS_WITHDRAWN) | set(m.KIND_CHANGES)
                           | {v[x] for v in m.VARIANTS_MOVED for x in ("from", "to")})

    def need_report(self):
        if self.data is None:
            self.skipTest("the adoption has not run yet (reports/r741/current_corpus_adoption.json is absent)")

    def pin(self, value, name):
        """A pin that only the chain fills: the test fails while it is None (the report exists by then)."""
        if value is None:
            self.fail(f"{name} is not filled: take it from the adoption's report (the block of pins at the top)")
        return value

    def test_pre_r741_layer_and_change_log_rebuild_byte_for_byte(self):
        """R740's layer and change log rebuild byte for byte from R710 without R741 (build(with_r741=False)): the
        sha256s the adoption pins are those of the layer and change log committed at 8effb49 (before_r741.json), of the
        layer R740's adoption recorded, and of the layer R741's errata module checked."""
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R741_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R741_LOG_SHA)
        self.assertEqual((self.mod.PRE_R741_SHA, self.mod.PRE_R741_LOG_SHA), (R740_LAYER, R740_LOG))
        self.assertEqual(self.prev["layer"]["sha256"], self.mod.PRE_R741_SHA)
        self.assertEqual(self.prev["layer"]["changelog_sha256"], self.mod.PRE_R741_LOG_SHA)
        self.assertEqual(self.r740["layer_sha256"]["current"], self.mod.PRE_R741_SHA)     # as R740 recorded it
        self.assertEqual((self.r741.PRE_R741_SHA256, self.r741.PRE_R741_LOG_SHA256),
                         (self.mod.PRE_R741_SHA, self.mod.PRE_R741_LOG_SHA))              # the errata module's pins
        self.assertEqual((self.errata["layer"]["r740_sha256"], self.errata["layer"]["r740_changelog_sha256"]),
                         (self.mod.PRE_R741_SHA, self.mod.PRE_R741_LOG_SHA))
        new = hashlib.sha256(self.mod.layer_text(self.after).encode("utf-8")).hexdigest()
        self.assertEqual(self.mod.POST_R741_SHA, new)                               # R741's layer, rebuilt
        self.assertEqual(self.prev742["layer"]["sha256"], new)                      # ... as committed at 8202301
        self.assertEqual(self.errata["layer"]["sha256"], new)                       # ... and the errata report's
        if self.data is not None:
            self.assertEqual((self.data["layer_sha256"]["pre_r741"], self.data["changelog_sha256"]["pre_r741"]),
                             (self.mod.PRE_R741_SHA, self.mod.PRE_R741_LOG_SHA))

    def test_text_annotations_and_change_log_move_as_expected(self):
        """The text moves in exactly step G10's records, and outside the five text fields only the fields that TEXT's
        'metadata' declares move, with the declared values (PEWy5's support); the change log gains every G10 row of the
        new layer's log (the support row among them) and moves otherwise only by the step H rows that the module's
        H_GONE and H_ADDED name (the adoption's H_ROWS_GONE and H_ROWS_ADDED are the same rows, by record and locus);
        the annotations move in exactly the records that R741's tables name, and no record loses its 'r710' key."""
        inv, m = self.inv, self.r741
        self.assertTrue(inv["text_moves_as_expected"])
        declared = {r: {x[1]: [x[2], x[3]] for x in s["metadata"]} for r, s in m.TEXT.items() if s.get("metadata")}
        self.assertTrue(inv["fields_move_as_expected"])
        self.assertEqual(inv["fields_outside_the_text"], declared)
        self.assertEqual(sorted(declared), ["PEWy5"])                         # R741-07 only (the module's guard)
        meta_rows = [r for r in self.after_log.rows if r[1] == "G10" and r[3] in m.METADATA_FIELDS]
        self.assertEqual([(r[0], r[3], r[4], r[5]) for r in meta_rows],
                         [(rid, f, a, b) for rid, fs in declared.items() for f, (a, b) in fs.items()])
        self.assertEqual(inv["changed_records"], self.g10)
        self.assertEqual(self.g10, ["DRAZg1", "LACHZa1", "PEWy5", "PEZb7", "PEZg5", "PEZg6", "THEZb15",
                                    "THEZb5"])                                  # the eight places of G10
        self.assertTrue(set(inv["h_moved_records"]) <= set(self.g10))
        self.assertTrue(inv["annotations_move_as_expected"])
        self.assertEqual(inv["annotated_records"], self.named)
        log = inv["changelog"]
        self.assertTrue(log["holds"])
        g10_rows = [r for r in self.after_log.rows if r[1] == "G10"]
        self.assertEqual(log["gained_by_class"].get("G10"), len(g10_rows))
        self.assertEqual(sorted({r[0] for r in g10_rows}), self.g10)
        self.assertTrue(set(log["gained_by_class"]) | set(log["lost_by_class"]) <= {"G10", "H"})
        self.assertEqual(log["rows_of_other_classes"], [])
        gone = sorted((rid, f"token {i}") for rid, i, *_ in m.H_GONE)
        added = sorted((rid, f"token {i}") for rid, i, *_ in m.H_ADDED)
        self.assertEqual((sorted(map(tuple, log["h_rows_lost"])), sorted(map(tuple, log["h_rows_gained"]))),
                         (gone, added))
        self.assertEqual((sorted(self.mod.H_ROWS_GONE), sorted(self.mod.H_ROWS_ADDED)), (gone, added))
        self.assertEqual(self.prev["layer"]["corrections"]["H"], sum(1 for r in self.before_log.rows if r[1] == "H"))
        self.assertEqual(inv["r710_key_dropped"], [])
        step_h = self.errata["step_h"]                                    # R741's census agrees (its report)
        self.assertEqual((step_h["gone"], step_h["added"]),
                         (json.loads(json.dumps(m.H_GONE)), json.loads(json.dumps(m.H_ADDED))))
        if self.data is not None:
            self.assertEqual(self.data["invariants"], json.loads(json.dumps(inv)))

    def test_word_census_and_r717(self):
        """The word census under the standard damage filter and R705's lexicon is R741's errata report's (recomputed),
        and every type whose tokens move is one that a step G10 record holds on one of the two layers; R717's TY 2 check
        holds. After the chain: the report records the same, each moved word is attributed to the tokens and to the
        records that move it alone, and R711's own R705 runs agree."""
        wc = self.mod.word_census(self.before, self.after)
        self.assertEqual(self.errata["word_census"], json.loads(json.dumps(wc)))
        held = {t for rid in self.g10 for lay in (self.before, self.after) for t in lay[rid]["transliteratedWords"]}
        for name in ("standard", "r705"):
            self.assertTrue(set(wc[name]["tokens_moved"]) <= held, name)
            self.assertEqual((wc[name]["types"], wc[name]["tokens"], wc[name]["types_lost"],
                              wc[name]["types_gained"]), ([592, 591], [849, 848], ["JA-WA-PI", "RE-SA"], ["SE-*332"]),
                             name)
        self.assertTrue(self.mod.r717_ty2(self.after)["holds"])
        self.need_report()
        self.assertEqual(self.data["word_census"], json.loads(json.dumps(wc)))
        self.assertEqual(self.data["r717_ty2"]["current"], self.mod.r717_ty2(self.after))
        test_layer = json.loads(self.mod.test_layers(self.before, self.after, self.r741)["tokens"])
        layers = {"pre_r741": self.before, "tokens": test_layer, "current": self.after}
        counts = {tag: self.mod.word_counts(x) for tag, x in layers.items()}
        expected = {}
        for name in ("standard", "r705"):
            for t in wc[name]["tokens_moved"]:
                vals = [counts[tag][name].get(t, 0) for tag in self.mod.PATH]
                recs = self.mod.by_record(lambda lay, n=name: self.mod.word_counts(lay)[n], self.before, self.after,
                                          self.g10, lambda v, t=t: v.get(t, 0))
                expected.setdefault(name, {})[t] = {"values": vals, "steps": self.mod.steps_of_move(*vals),
                                                    "records": recs}
        self.assertEqual(self.data["sources_of_moves"]["words"], json.loads(json.dumps(expected)))
        lex = self.data["r711"]["r705_lexicon_current"]              # R711's own R705 runs on the two layers agree
        self.assertEqual([[x["LA_types"], x["LA_tokens"]] for x in lex],
                         [[wc["r705"]["types"][i], wc["r705"]["tokens"][i]] for i in (0, 1)])
        self.assertEqual([self.prev["r711"]["lexicons_r705"]["current"],          # R711 as committed until R742
                          self.prev742["r711"]["lexicons_r705"]["current"]], lex)

    def test_test_layer(self):
        """Post hoc: the test layer is R740's with step G10's records carrying the new layer's text, PEWy5's support and
        R740's annotations; it differs from R740's layer in those records' text and declared metadata alone (the fields
        that move are those in which the two builds differ), and the new layer differs from it in the records R741's
        tables name, in their 'r710' key only: outside 'r710' the two layers are equal in every record. A record whose
        fields differ between the two layers cannot be swapped."""
        k = self.mod.kinds(self.r741)
        self.assertEqual(k, {"the tokens": self.g10})
        texts = self.mod.test_layers(self.before, self.after, self.r741)
        self.assertEqual((list(texts), list(self.mod.PATH), list(self.mod.STEPS), self.mod.REST),
                         (["tokens"], ["pre_r741", "tokens", "current"], ["the tokens", "the rest"], "the rest"))
        lay = json.loads(texts["tokens"])
        self.assertEqual(list(lay), list(self.before))
        self.assertEqual(sorted(r for r in lay if lay[r] != self.before[r]), self.g10)
        for rid in self.g10:
            self.assertEqual(lay[rid].get("r710"), self.before[rid].get("r710"), rid)        # R740's annotations
            self.assertEqual(self.mod.content(lay[rid]), self.mod.content(self.after[rid]), rid)   # the new text
            self.assertEqual(list(lay[rid]), list(self.before[rid]), rid)
            moved = sorted(f for f in self.before[rid] if f != "r710" and lay[rid][f] != self.before[rid][f])
            self.assertEqual(moved, sorted(f for f in self.before[rid] if f != "r710"
                                           and self.after[rid][f] != self.before[rid][f]), rid)
            meta = {x[1] for x in self.r741.TEXT[rid].get("metadata", [])}
            self.assertTrue(moved and set(moved) <= set(self.r741.TEXT_FIELDS) | meta, rid)
            self.assertTrue(meta <= set(moved), rid)                     # the declared metadata is carried
        self.assertEqual(lay["PEWy5"]["support"], self.after["PEWy5"]["support"])
        self.assertNotEqual(lay["PEWy5"]["support"], self.before["PEWy5"]["support"])
        rest = sorted(r for r in lay if lay[r] != self.after[r])
        self.assertEqual(rest, self.named)
        self.assertEqual([r for r in lay if self.mod.content(lay[r]) != self.mod.content(self.after[r])], [])
        broken = json.loads(json.dumps(self.after))
        broken["THEZb15"]["extra"] = 1
        with self.assertRaises(AssertionError):
            self.mod.token_swapped(self.before, broken, ["THEZb15"])
        self.need_report()
        s = self.data["sources_of_moves"]
        self.assertEqual((s["path"], s["steps"]), (list(self.mod.PATH), list(self.mod.STEPS)))
        self.assertEqual(hashlib.sha256(texts["tokens"].encode("utf-8")).hexdigest(), s["layers_sha256"]["tokens"])
        self.assertEqual(self.data["kinds"], k)

    def test_steps_of_move_names_the_rest(self):
        """steps_of_move names the step at which a value moves along the three layers; a value that differs between the
        test layer and the new layer is one that moves at 'the rest', which stops the adoption. The stop itself is
        checked in the source text of main() (the message, and that it stands before the report is written), not by a
        run: the adoption takes an hour and a half."""
        self.assertEqual(self.mod.steps_of_move(1, 2, 2), "the tokens")
        self.assertEqual(self.mod.steps_of_move(1, 1, 2), "the rest")
        self.assertEqual(self.mod.steps_of_move(1, 2, 3), "the tokens + the rest")
        self.assertEqual(self.mod.steps_of_move(1, 1, 1), "unchanged")
        src = inspect.getsource(self.mod.main)
        self.assertIn("raise SystemExit(\"R741's adoption stops: a value moves between the test layer", src)
        self.assertLess(src.index("if rest_moves:"), src.index("OUT_JSON.write_text("))    # it stops before writing

    def _r733(self):
        return _load("r733_for_r741_adoption_test", self.mod.R733)

    def test_r525_inputs_under_r733s_parsers(self):
        """R714's mark, on the new layer: R525's inputs (R733's load_r525 and pools_of) on R740's layer have the units
        R740's adoption recorded on its new layer; the pools hold tablets of several sites, Petras among them, none of
        step G10's records is in a pool on either layer under either parser, and no pool moves (computed); R741-07
        puts a text under PEWy5 and sets its support to 'Nodule', and the
        counts beside the pools (R525_COUNTS) are compared too; r525_moved_tablets names the tests and tablets that
        move, and where a pool or a count moves, the test layer's inputs are the new layer's under both parsers
        (r525_on_test_layer, computed here whether or not anything moves). R733's guard refuses R732's layer, one of
        its registered targets, under any other name."""
        r733 = self._r733()
        layers = {"pre_r741": self.before, "current": self.after}
        shas = {t: hashlib.sha256(self.mod.layer_text(x).encode("utf-8")).hexdigest() for t, x in layers.items()}
        self.assertEqual(shas["pre_r741"], self.mod.PRE_R741_SHA)
        try:
            mods = {p: r733.load_r525(p) for p in self.mod.R525_PARSERS}
        except (OSError, subprocess.CalledProcessError, r733.GateFailure):
            self.skipTest("R525's pinned blob is not in the git object database")
        moved, pooled = {}, set()
        for p in self.mod.R525_PARSERS:
            inp = {t: self.mod.r525_inputs(r733, mods[p], t, x, shas[t]) for t, x in layers.items()}
            moved[p] = self.mod.inputs_moved(inp["pre_r741"], inp["current"])
            for x in inp.values():                                  # every tablet of every pool (H3: of every pair)
                pooled |= {tid for pool in x["keyed"].values() for key in pool for tid in key.split(" | ")}
        for p in self.mod.R525_PARSERS:
            mv = moved[p]
            units = {t: self.r740["r525_parser_l"]["units"][p]["current"][t] for t in self.mod.R525_TESTS}
            self.assertEqual({t: mv[t]["units"][0] for t in self.mod.R525_TESTS}, units, p)    # R740's new layer
        where = self.mod.r525_moved_tablets(moved)
        for p in self.mod.R525_PARSERS:
            for t in self.mod.R525_TESTS:
                moves = bool(moved[p][t]["moved"]) or not moved[p][t]["pool_equal"]
                self.assertEqual(t in where.get(p, {}), moves, (p, t))
                if moves:
                    self.assertEqual(where[p][t], sorted(moved[p][t]["moved"]), (p, t))
        self.assertFalse(set(self.g10) & pooled)                # no G10 record is in a pool, on either layer
        self.assertLessEqual({"HT", "PE"}, {re.match(r"[A-Z]+", t).group(0) for t in pooled})   # not HT's tablets alone
        self.assertEqual(where, {})                                         # and no pool moves
        # the counts beside the pools: R741-07 puts a text under PEWy5 and sets its support ('Nodule'); whether a count
        # moves or not, a move is followed on the test layer (below, and r525_on_test_layer compares the counts too)
        counts = {p: {x: moved[p][x] for x in self.mod.R525_COUNTS} for p in self.mod.R525_PARSERS}
        counts_move = any(v[0] != v[1] for c in counts.values() for v in c.values())
        test_layer = json.loads(self.mod.test_layers(self.before, self.after, self.r741)["tokens"])
        on_test = self.mod.r525_on_test_layer(test_layer, self.after)
        self.assertTrue(on_test["equal_to_new_layer"])                  # the inputs read no annotation
        _, r732_layer, *_ = self.r710.build(with_r734=False)              # R732's layer: one of R733's targets
        r732_sha = hashlib.sha256(self.mod.layer_text(r732_layer).encode("utf-8")).hexdigest()
        self.assertEqual(r732_sha, r733.LAYERS["r732"]["sha256"])
        with self.assertRaises(SystemExit):
            self.mod.r525_inputs(r733, mods["L"], "pre_r741", r732_layer, r732_sha)
        self.need_report()
        rec = self.data["r525_parser_l"]
        self.assertEqual(rec["inputs_moved"], json.loads(json.dumps(moved)))
        self.assertEqual(rec["layers_sha256"], shas)
        self.assertEqual(self.data["r525_moved"], json.loads(json.dumps(where)))
        self.assertEqual(self.data["r525_moved"], self.pin(PIN_R525_MOVED, "PIN_R525_MOVED"))
        if where or counts_move:                                          # followed on the test layer
            self.assertEqual(self.data["r525_test_layer"]["inputs_moved_test_to_new"],
                             json.loads(json.dumps(on_test["inputs_moved_test_to_new"])))
            self.assertTrue(self.data["r525_test_layer"]["equal_to_new_layer"])
        else:
            self.assertIsNone(self.data["r525_test_layer"])           # nothing moves, so not computed there

    def test_r525_parser_l_recorded(self):
        """The recorded check of R714's mark under parser L: each test's calls, label and branch are R733's rules applied
        to its recorded result; it ran at R525's own count or, where a call was not decided on one of the layers, at
        R733's registered count on both, with R733's fresh seeds; C22's status on each layer is R733's over every
        combination of the calls; R733's registered statuses are its report's; on R740's layer every test gives R740's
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
                self.assertEqual(by_layer["pre_r741"], by_layer["current"], t)             # the same pools
            ref = self.r740["r525_parser_l"]["probes"][t]["current"]          # R740's run: this layer, engine and seed
            if ref["nperm"] == rec["nperm"][t]:
                self.assertEqual(by_layer["pre_r741"], ref, t)                # at the same count, the same result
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
        """The gold of step G10's records and of the held-out documents, recomputed with tools/signreader/scoring.py on
        tools/signreader/config.py's held-out documents (whether a G10 record is held out is computed too); after the
        chain the report records the same, on the three layers, with the gold signs new and gone in each G10 record."""
        sc, cfg = _signreader("scoring"), _signreader("config")
        held = sorted(set(self.g10) & set(cfg.HELDOUT_DOCS))
        moved_held = sorted(d for d in cfg.HELDOUT_DOCS
                            if sc.gold_tokens(d, self.before) != sc.gold_tokens(d, self.after))
        self.assertEqual(moved_held, [])                  # no held-out document's gold moves (the documents say so)
        self.assertEqual(held, [])                        # and no G10 record is a held-out document
        gold = {d: [[list(x) for x in sc.gold_tokens(d, lay)] for lay in (self.before, self.after)] for d in self.g10}
        self.need_report()
        resc = self.data["rescore"]
        self.assertEqual(sorted(resc["g10_gold"]), self.g10)
        self.assertEqual({d: [g["pre_r741"], g["current"]] for d, g in resc["g10_gold"].items()}, gold)
        self.assertEqual({d: g["tokens"] for d, g in resc["g10_gold"].items()}, {d: g[1] for d, g in gold.items()})
        self.assertEqual({d: (g["moves"], g["held_out"]) for d, g in resc["g10_gold"].items()},
                         {d: (g[0] != g[1], d in held) for d, g in gold.items()})
        self.assertEqual(resc["g10_new_gold_signs"], {d: sorted(set(g[1][0]) - set(g[0][0])) for d, g in gold.items()
                                                     if set(g[1][0]) - set(g[0][0])})
        self.assertEqual(resc["g10_gold_signs_gone"], {d: sorted(set(g[0][0]) - set(g[1][0])) for d, g in gold.items()
                                                      if set(g[0][0]) - set(g[1][0])})
        self.assertEqual(resc["gold_changed"], {})
        self.assertTrue(resc["test_layer_equals_new_layer"])

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        """33 tracked scripts name the current corpus (R740's 31 and R741's two), every one of them classified (R733's
        script among them, which reads no current corpus); R740's two are reclassified (its errata module is not re-run
        after R741, its adoption stops with a message), R739's census still rebuilds R738's layer and runs, and the
        report records the same. R742's and R743's scripts are classified by their own adoption rounds and taken out
        of the scan here."""
        later = R742_SCRIPTS | R743_SCRIPTS | R744_SCRIPTS | R745_SCRIPTS | R746_SCRIPTS
        cons = {k: [f for f in v if f not in later] for k, v in self.mod.consumers().items()}
        self.assertEqual(cons["unclassified"], [])
        self.assertEqual(cons["classified_not_found"], [])
        self.assertEqual(len(cons["found"]), 33)
        self.assertEqual(cons["found"], sorted(self.mod.CONSUMERS))
        r740 = _load("r740_adoption_for_r741_test", "analysis/r740_current_corpus_adoption.py")
        self.assertEqual(sorted(set(self.mod.CONSUMERS) - set(r740.CONSUMERS)), NEW_SCRIPTS)
        self.assertEqual(set(r740.CONSUMERS) - set(self.mod.CONSUMERS), set())
        self.assertIn("with_r741=False", self.mod.CONSUMERS["analysis/r740_current_corpus_adoption.py"])
        self.assertIn("not re-run after R741", self.mod.CONSUMERS["analysis/r740_younger_later_text_errata.py"])
        self.assertIn("with_r740=False", self.mod.CONSUMERS["analysis/r739_younger_later_pages_census.py"])
        self.assertIn("it still runs", self.mod.CONSUMERS["analysis/r739_younger_later_pages_census.py"])
        self.assertIn("it still runs", self.mod.CONSUMERS["analysis/r736_younger_bullets_census.py"])
        self.assertIn("build(with_r741)", self.mod.CONSUMERS["analysis/r710_current_corpus.py"])
        for rel, text in self.mod.CONSUMERS.items():          # R740's entries for the rounds before it stand as written
            if rel in r740.CONSUMERS and rel not in ("analysis/r710_current_corpus.py",
                                                     "analysis/r727_davis_syllabotactic_controls.py",
                                                     "analysis/r733_r525_notation_retest.py",
                                                     "analysis/r739_younger_later_pages_census.py",
                                                     "analysis/r740_current_corpus_adoption.py",
                                                     "analysis/r740_younger_later_text_errata.py"):
                self.assertEqual(text, r740.CONSUMERS[rel], rel)
        self.need_report()
        self.assertEqual(self.data["consumers"], cons)

    def test_r740_adoption_stops_with_a_message(self):
        """R740's adoption script stops with a message before it builds anything (its layer is no longer the current
        corpus), and builds R740's layer with build(with_r741=False) where it would run (R740's change to R738's)."""
        r740 = _load("r740_adoption_stop_for_r741_test", "analysis/r740_current_corpus_adoption.py")
        self.assertEqual(r740.POST_R740_SHA, self.mod.PRE_R741_SHA)
        self.assertNotEqual(self.mod.sha(self.mod.CURRENT), r740.POST_R740_SHA)
        src = inspect.getsource(r740.main)
        stop = src.index("if sha(CURRENT) != POST_R740_SHA:")
        self.assertLess(stop, src.index("r710.build("))
        self.assertLess(stop, src.index(".mkdir("))                # and before it writes anything
        self.assertIn("raise SystemExit(", src[stop:src.index("r710.build(")])
        self.assertIn("_, after, log_after, *_ = r710.build(with_r741=False)", src)
        with self.assertRaises(SystemExit) as cm:                 # and it does stop
            r740.main()
        self.assertIn("the current corpus has moved on since R740", str(cm.exception))

    def test_r714_names_the_refresh(self):
        """R714's docstring names R741's refresh (--refresh-corrections r741), as it names R735's to R740's."""
        r714 = (ROOT / "analysis" / "r714_round_inventory.py").read_text(encoding="utf-8")
        self.assertIn("R741's: r741, on the layer with step G10", r714)
        self.assertIn("reports/r741/, reports/r742/, reports/r743/ and reports/r746/current_corpus_adoption.json",
                      r714)                                                  # R746's wording

    def test_no_script_run_on_the_current_corpus_reads_translated_words(self):
        """None of the scripts run on the current corpus names translatedWords, itself or in a local module it names,
        and R733's script (the parser-L check calls its functions) does not name it itself: 46 distinct scripts (R711's
        17 rounds, R712's 21 sources, R713's 2 re-runs, the 4 KU-RO / KI-RO rounds and 3 other readers). None of them
        names a word that step G10 rewrites (G10_WORDS: the old and new labels of its changed word tokens, which are
        those of the module's TEXT) in its own text (recorded, not a guard); the report records the same."""
        rec = self.mod.translated_words_readers()
        self.assertEqual((rec["read_translatedWords"], rec["missing"]), ({}, []))
        self.assertEqual(rec["harness_names_translatedWords"], {self.mod.R733: False})
        self.assertEqual(rec["n_scripts"], len(rec["scripts"]))
        self.assertEqual((rec["n_scripts"], rec["lists"]), (46, {"r711": 17, "r712": 21, "r713": 2, "kuro_kiro": 4,
                                                                 "other": 3}))
        words = set()                         # the old and new labels of the word tokens that TEXT's edits change
        for spec in self.r741.TEXT.values():
            for _, fields, _, before, after in spec["edits"]:
                if "transliteratedWords" in fields:
                    col = fields.index("transliteratedWords")
                    words |= {t[col] for t in before if "-" in t[col]} ^ {t[col] for t in after if "-" in t[col]}
        self.assertEqual(sorted(self.mod.G10_WORDS), sorted(words))
        self.assertEqual(len(self.mod.G10_WORDS), len(set(self.mod.G10_WORDS)))
        moved = {t for name in ("standard", "r705") for t in self.errata["word_census"][name]["tokens_moved"]}
        self.assertTrue(moved <= words)                       # the word census moves only such words
        for spec in self.r741.TEXT.values():                # a move (R741-07) carries labels, no new form and no word
            self.assertFalse(any("-" in t[1] for t in spec.get("move_expect", [])))
        lab = self.mod.label_readers(rec["scripts"])
        self.assertEqual(lab, [])
        self.need_report()
        self.assertEqual(self.data["translated_words_readers"], rec)
        self.assertEqual(self.data["label_readers"], lab)

    def test_no_script_run_on_the_current_corpus_names_the_annotations(self):
        """None of the 46 scripts run on the current corpus names the records' annotations (the key 'r710' in quotes,
        or its lists open_variants and resolved_variants), itself or in a local module it names: the ground on which
        no re-run value should move between the test layer and the new layer, which differ in annotations alone. The
        needles do find the annotations where they are read (positive controls: R741's errata module and R710's
        build, and, for the recursion, R716's adoption, which reaches R710's build); the report records the same."""
        rec = self.mod.translated_words_readers()
        self.assertEqual(self.mod.annotation_readers(rec["scripts"]), {})
        for rel in ("analysis/r741_first_editions_errata.py", "analysis/r710_current_corpus.py"):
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
        self.assertEqual(self.mod.SNAPSHOT_REV, "8effb491c4bcd3f711f43e7770e7fabf8dd370ee")     # the full hash
        self.assertEqual(snap, self.prev)

    def test_snapshot_before_is_r740s_state(self):
        """The values before this round are those R740's adoption recorded after its own regeneration: R711's and R712's
        verdicts, R712's claims that R740 moved (C01, C08, C10, C14, C17, C25) at R740's values, R712's diagnostics D1,
        D2 and D5 as R740's test pins them, R713's X2 as R740 moved it and its X1 retraction, R714's 136 results, its
        downgrades and its mark on R525 (refreshed by r740, one MARKED line), and R740's layer, change log and manifest
        (G9 9, H 608; open variants 208 in 157 records; 13 resolved; 462 changed records); the reports' input hashes
        name R740's layer."""
        p, r740 = self.prev, self.r740
        self.assertEqual((p["r711"]["verdict"], p["r712"]["verdict"]), (r740["r711"]["verdict"][1],
                                                                        r740["r712"]["verdict"][1]))
        self.assertEqual(sorted(r740["r712"]["claims_moved"]), ["C01", "C08", "C10", "C14", "C17", "C25"])
        for cid, m in r740["r712"]["claims_moved"].items():
            self.assertEqual(p["r712"]["claims"][cid], {"status": m["status"][1], "current": m["current"][1]}, cid)
        d1 = p["r712"]["post_hoc"]["D1_coverage_actual_denominators"]        # R740's values (its test pins them)
        keys = ("read", "function", "opaque", "total")
        self.assertEqual(([d1["types"][k] for k in keys], d1["types"]["shares_pct"],
                          [d1["tokens"][k] for k in keys], d1["tokens"]["shares_pct"]),
                         ([84, 626, 241, 951], [8.8, 65.8, 25.3], [563, 2025, 399, 2987], [18.8, 67.8, 13.4]))
        d5 = p["r712"]["post_hoc"]["D5_lexical_universe"]["current"]
        self.assertEqual([d5[k] for k in ("lexical_tokens", "types", "numerals", "damaged_lexical_dropped")],
                         [2987, 951, 1666, 627])
        d2 = p["r712"]["post_hoc"]["D2_ceiling"]
        self.assertEqual((d2["ceiling_types_claimed"], d2["current_type_universe"], d2["valid"]), (1018, 951, False))
        self.assertEqual(sorted(r740["r713"]["moved"]), ["X2_current"])     # R740 moved R713's X2
        for x, (_, b) in r740["r713"]["moved"].items():
            self.assertEqual(p["r713"][x], b, x)
        self.assertTrue(p["r713"]["X1_retract_1_87x"])
        self.assertEqual((p["r714"]["important_results_that_hold"], p["r714"]["downgraded"]),
                         (r740["r714"]["important_results_that_hold"][1], r740["r714"]["downgraded"][1]))
        self.assertEqual((p["r714"]["corrections_refreshed_by"], p["r714"]["downgrades_marked"]),
                         ("r740", r740["r714"]["marks"]))
        self.assertEqual([x.split(" (")[0] for x in p["r714"]["marked_lines"]], ["MARKED   R525"])
        self.assertEqual((p["layer"]["sha256"], p["layer"]["manifest_text_sha256"]),
                         (r740["layer_sha256"]["current"], r740["input_hashes"]["manifest"]))
        for rep in ("r711", "r712", "r713"):
            self.assertEqual(p[rep]["input_hashes"]["current"], r740["layer_sha256"]["current"], rep)
        lay = p["layer"]
        self.assertEqual((lay["corrections"]["G9"], lay["corrections"]["H"], lay["open_variants"],
                          lay["open_variant_records"], lay["resolved_variant_records"], lay["changed_records"]),
                         (9, 608, 208, 157, 13, 462))
        self.assertNotIn("G10", lay["corrections"])
        c22 = p["r712"]["claims"]["C22"]
        seen = json.loads(self.mod.R733_REPORT.read_text(encoding="utf-8"))["controls"]["expected_G6_G7"]["r732"]
        self.assertEqual((c22["status"], c22["current"]), (seen["r712_status"], seen["labels"]))

    def test_snapshot_agrees_with_r740s_errata_test(self):
        """R740's errata test pins the manifest's values as R740 left them in a constant (R740_MANIFEST); the snapshot
        holds the same values, read from the manifest committed at 8effb49, so the two tests cannot drift apart."""
        t740 = _load("test_r740_errata_for_r741_test", "tests/test_r740_younger_later_text_errata.py")
        m, lay = t740.R740_MANIFEST, self.prev["layer"]
        self.assertEqual((m["outputs"]["linear_a_current.json"], m["outputs"]["changelog.tsv"]),
                         (lay["sha256"], lay["changelog_sha256"]))
        for key in ("changed_records", "corrections", "open_variant_records", "open_variants", "resolved_variant_records"):
            self.assertEqual(m[key], lay[key], key)

    def test_layer_counts(self):
        """The new layer and its change log are R710's build, as the manifest pins them; the manifest's G10 and H counts,
        its changed records and its variant counts are those of R710's change log and layer (recomputed); R740's layer
        has 111 withheld marks and 11 edge marks, and the new layer's are counted from its change log. The manifest is
        the one R741 left, before R742 regenerated it (before_r742.json)."""
        manifest = self.prev742["layer"]                       # the manifest as R741 left it, before R742
        rows = self.after_log.rows
        self.assertEqual((manifest["corrections"]["G10"], manifest["corrections"]["H"]),
                         (sum(1 for r in rows if r[1] == "G10"), sum(1 for r in rows if r[1] == "H")))
        self.assertEqual(sum(manifest["corrections"].values()), len(rows))
        self.assertEqual((manifest["changed_records"], self.prev["layer"]["changed_records"]),
                         (len(self.after_log.by_rec), len(self.before_log.by_rec)))
        self.assertEqual(self.prev["layer"]["changed_records"], 462)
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
        """The report's layer block: step G10's rows in its records and step H's on both layers, the withheld and edge
        marks, the open and resolved variant records and the flags, as the manifest and R710's change logs give them; the
        report pins the regenerated layer."""
        self.need_report()
        manifest = self.prev742["layer"]                       # the manifest as R741 left it, before R742
        self.assertEqual(self.data["changed_records"], self.inv["changed_records"])
        self.assertEqual(self.data["annotated_records"], self.inv["annotated_records"])
        self.assertEqual((self.data["corrections_G10"], self.data["corrections_H"]),
                         (manifest["corrections"]["G10"], manifest["corrections"]["H"]))
        self.assertEqual(self.data["corrections_H_before"], self.prev["layer"]["corrections"]["H"])
        self.assertEqual(self.data["withheld_h_marks"], [len(self.before_log.held), len(self.after_log.held)])
        self.assertEqual(self.data["edge_marks"], [sum(1 for r in lg.rows if r[1] == "H" and r[6] == self.r710.r732.EDGE_REF)
                                                   for lg in (self.before_log, self.after_log)])
        self.assertEqual(self.data["flags"], [sum(len((r.get("r710") or {}).get("flags", [])) for r in lay.values())
                                              for lay in (self.before, self.after)])
        g10 = [r for r in self.after_log.rows if r[1] == "G10"]                 # recomputed: R710's change log
        self.assertEqual((len(g10), sorted({r[0] for r in g10})), (self.data["corrections_G10"], self.g10))
        self.assertEqual(self.data["kinds"], self.mod.kinds(self.r741))
        self.assertEqual(self.data["decisions"], self.r741.DECISIONS)
        self.assertEqual(self.data["adopted"], "r741_first_editions_errata")
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R741_SHA)
        self.assertEqual(manifest["sha256"], self.mod.POST_R741_SHA)
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]),
                         (manifest["open_variant_records"], manifest["resolved_variant_records"]))

    def test_results_file_is_the_transcript_not_a_placeholder(self):
        """The results file is the adoption's transcript, and its summary lines state the report's numbers: the LAYER
        block, both WORDS lines, the R711 block, the R712 block, R713's line, the R714 block, R525's lines, the SOURCES
        lines, the RESCORE line and the CONSUMERS line."""
        self.need_report()
        text = (ROOT / "analysis" / "r741_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        self.assertFalse(text.lstrip().upper().startswith("PLACEHOLDER"))
        self.assertIn("R741 -- STEP G10 AND R741'S ANNOTATIONS ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES", text)
        self.assertIn("SOURCES  (post hoc): where the moves come from.", text)
        self.assertIn("SOURCES  each value that moves and is followed on the test layer moves there (step G10's "
                      "tokens), and none moves between the test layer and the new layer. Followed, each where it "
                      "moves: ", text)
        self.assertIn("ANNOTATIONS scripts run on the current corpus that name the records' annotations (the key "
                      "'r710', or open_variants or resolved_variants), themselves or in a local module they name: "
                      "none (recorded, not a guard)", text)
        self.assertIn("the column moves by R714's marks alone in: ", text)
        self.assertIn("R525     R714's mark, checked on the new layer", text)
        self.assertIn("RESIDUE  R735's translated_words_residue knows no step G8, G9 or G10 and is not called here",
                      text)
        d, lines = self.data, text.splitlines()
        self.assertIn(f"LAYER    step G10 adopted (the user's answers of 2026-11-29, and the lead's decisions on them; "
                      f"{len(d['decisions'])} entries of DECISIONS): "
                      f"G10 {d['corrections_G10']} rows in {len(d['changed_records'])} records "
                      f"({', '.join(d['kinds']['the tokens'])}: the tokens); H {d['corrections_H_before']} -> "
                      f"{d['corrections_H']} ({d['withheld_h_marks'][1]} marks withheld, {d['withheld_h_marks'][0]} "
                      f"before; edge marks {d['edge_marks'][0]} -> {d['edge_marks'][1]})", lines)
        inv, log = d["invariants"], d["invariants"]["changelog"]
        self.assertIn(f"         text moves in {len(inv['changed_records'])} records (step G10's); annotations move in "
                      f"{len(inv['annotated_records'])}; records that lose their 'r710' key: "
                      f"{len(inv['r710_key_dropped'])}", lines)
        self.assertIn(f"         change log: {log['gained']} rows gained ({log['gained_by_class']}), {log['lost']} "
                      f"lost ({log['lost_by_class']}); only G10 and H rows move, the H rows as R741's census found "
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
                      "in: {} (refreshed by r741)".format(*rec["important_results_that_hold"], *rec["downgraded"],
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
        self.assertIn("RESCORE  held-out documents whose gold moves with R741: "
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
        pairs = d["r727"]["repo_pairs_vs_r740_layer"] if d["r727"] else None
        if pairs is not None and not pairs["lost"] and not pairs["gained"]:
            self.assertIn("  R727 repository benchmark pairs lost / gained against R740's layer: none", lines)

    def test_kuro_outcomes(self):
        """Every tracked KU-RO / KI-RO value parses on the new layer; R716's finding stands (HT 127b MISMATCH); the runs on
        the baseline and on the layer before R741 are those R740's adoption recorded on the baseline and on its new layer
        (the same scripts on the same corpora); the report records the sha256 of the three corpora the sandbox runs were
        handed; where a results file differs between the layer before R741 and the new layer, the test layer's file is
        the new layer's."""
        self.need_report()
        runs = self.data["kuro_kiro_runs"]
        self.assertEqual(sorted(runs), sorted(self.mod.SCRIPTS))
        self.assertEqual(runs["r459"]["current"]["HT127b"][3], "MISMATCH")   # R716's finding stands
        for rnd, v in runs.items():
            self.assertNotIn(None, v["current"].values(), rnd)                 # every tracked value is parsed
            self.assertEqual((v["baseline"], v["pre_r741"]),                   # the layer before R741 is R740's
                             (self.r740["kuro_kiro_runs"][rnd]["baseline"], self.r740["kuro_kiro_runs"][rnd]["current"]),
                             rnd)
        self.assertEqual(self.data["kuro_kiro_corpora_sha256"],              # the files the sandbox runs were handed
                         {"baseline": self.mod.sha(self.mod.BASELINE), "pre_r741": self.mod.PRE_R741_SHA,
                          "current": self.mod.POST_R741_SHA})                 # R741's layer (R742 came later)
        self.assertEqual(len(set(self.data["kuro_kiro_corpora_sha256"].values())), 3)
        same = self.data["kuro_kiro_results_identical_pre_vs_current"]
        self.assertEqual(sorted(self.data["kuro_kiro_results_diff"]), sorted(r for r, v in same.items() if not v))
        s = self.data["sources_of_moves"]
        self.assertEqual(sorted(s["kuro_test_equals_new"]), sorted(r for r, v in same.items() if not v))
        self.assertTrue(all(s["kuro_test_equals_new"].values()))
        for rnd, v in runs.items():
            if same[rnd]:
                self.assertEqual(v["pre_r741"], v["current"], rnd)
        # the run's values (pins)
        self.assertEqual(same, self.pin(PIN_KURO_IDENTICAL, "PIN_KURO_IDENTICAL"))
        self.assertEqual({rnd: v["current"] for rnd, v in runs.items()}, self.pin(PIN_KURO_CURRENT, "PIN_KURO_CURRENT"))
        self.assertEqual(len({tuple(v["verdict_e"]) for v in runs["r558"].values()}), 1)     # verdict (e) unchanged
        # what the differing results files change (the runs are not committed: the report is their record).
        # R740's test checks the lines themselves (R533's document totals and permutation p-values, R558's
        # exclusions); here three pins, filled from the report's kuro_kiro_results_diff and sources_of_moves
        diff = self.data["kuro_kiro_results_diff"]
        self.assertEqual({r: (v["removed"], v["added"], len(v["blocks"])) for r, v in diff.items()},
                         {r: tuple(v) for r, v in self.pin(PIN_KURO_DIFF, "PIN_KURO_DIFF").items()})
        lines = self.pin(PIN_KURO_DIFF_LINES, "PIN_KURO_DIFF_LINES")
        self.assertEqual(sorted(lines), sorted(diff))                   # every differing file has its lines pinned
        for rnd, v in lines.items():
            was = [x for b in diff[rnd]["blocks"] for x in b["before"]]
            now = [x for b in diff[rnd]["blocks"] for x in b["after"]]
            for x in v["was"]:
                self.assertIn(x, was, rnd)
            for x in v["now"]:
                self.assertIn(x, now, rnd)
        if same["r558"]:
            self.assertIsNone(self.data["sources_of_moves"]["r558_exclusions"])
        self.assertEqual(self.data["sources_of_moves"]["r558_exclusions"],
                         self.pin(PIN_R558_EXCLUSIONS, "PIN_R558_EXCLUSIONS") if not same["r558"] else None)

    def test_r711_to_r714_values_are_the_committed_ones(self):
        """R711-R714's values after the round are those the reports held until R742 regenerated them on its own layer
        (before_r742.json; regenerated on R741's layer, R714 by --refresh-corrections r741), and before it the
        snapshot's; the moved sets are recomputed from those reports against the snapshot; R714 keeps its one mark,
        R525's, where R712's C22 row is the one R733 examined."""
        self.need_report()
        d, prev = self.data, self.prev
        r711, r712, r713, r714 = (self.prev742[x] for x in ("r711", "r712", "r713", "r714"))   # R741's, before R742
        self.assertEqual(d["r711"]["verdict"], [prev["r711"]["verdict"], r711["verdict"]])
        self.assertEqual(d["r712"]["verdict"], [prev["r712"]["verdict"], r712["verdict"]])
        for rep in (r711, r712, r713):
            self.assertEqual(rep["input_hashes"]["current"], d["layer_sha256"]["current"])
        self.assertEqual(self.prev742["layer"]["sha256"], d["layer_sha256"]["current"])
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
        # the values of R711's lists that move: the p-values or powers among them, and the counts, rates and
        # percentiles, which the lists hold because their keys begin with p (a value that a list does not hold equals
        # the baseline's). R740's were 58, 45, 13 rounds, 10 rounds (PIN_R711_SPLIT)
        steps711, crossed = [], {0.05: [], 0.01: []}
        no_p = ("predicted", "positional_initial", "P", "p_freq_null", "p95", "p99")
        for rnd, now in r711["moved_p_or_power"].items():
            o = {p: (a, b) for p, a, b in prev["r711"]["moved_p_or_power"].get(rnd, [])}
            n = {p: (a, b) for p, a, b in now}
            for p in sorted(set(o) | set(n)):
                base = (o.get(p) or n.get(p))[0]
                v0, v1 = (o[p][1] if p in o else base), (n[p][1] if p in n else base)
                if v0 != v1:
                    steps711.append((rnd, p.rsplit(".", 1)[-1], abs(v1 - v0)))
                    for level in crossed:
                        if p.rsplit(".", 1)[-1] not in no_p and "power" not in p and (v0 < level) != (v1 < level):
                            crossed[level].append((rnd, p, round(v0, 4), round(v1, 4)))
        # one moved p-value crosses 0.05, R699's entry-final p, which R699's rule does not read; none crosses 0.01
        self.assertEqual(crossed, {0.05: [("r699", ".results.entry_final.p", 0.1013, 0.0484)], 0.01: []})
        pv = [m for m in steps711 if m[1] not in no_p]
        split, no_p_rounds, no_p_counts, big = self.pin(PIN_R711_SPLIT, "PIN_R711_SPLIT")
        self.assertEqual((len(steps711), len(pv), len({m[0] for m in steps711}), len({m[0] for m in pv})),
                         tuple(split))
        self.assertEqual(sorted({m[0] for m in steps711} - {m[0] for m in pv}), no_p_rounds)
        self.assertEqual(collections.Counter(m[1] for m in steps711 if m[1] in no_p), no_p_counts)
        self.assertEqual((sum(m[2] >= 0.01 for m in pv), round(max(m[2] for m in pv), 4) if pv else None), tuple(big))
        rows = r712["claims"]
        self.assertEqual(sorted(c for c in rows if rows[c] != prev["r712"]["claims"].get(c)),
                         sorted(d["r712"]["claims_moved"]))
        for cid, m in d["r712"]["claims_moved"].items():
            self.assertEqual([m["status"][1], m["current"][1]], [rows[cid]["status"], rows[cid]["current"]], cid)
        self.assertEqual(d["r712"]["post_hoc_moved"],
                         sorted(x for x, v in r712["post_hoc"].items() if prev["r712"]["post_hoc"].get(x) != v))
        # the diagnostics' numbers, which README, ABSTRACT, STATE, FINDINGS and the paper quote: before R741 they are
        # R740's (test_snapshot_before_is_r740s_state), after it the pins
        d1 = [x["D1_coverage_actual_denominators"] for x in (prev["r712"]["post_hoc"], r712["post_hoc"])]
        pin1 = self.pin(PIN_R712_D1, "PIN_R712_D1")
        self.assertEqual([[x["types"][k] for k in ("read", "function", "opaque", "total")] for x in d1],
                         [[84, 626, 241, 951], pin1["types"]])
        self.assertEqual([x["types"]["shares_pct"] for x in d1], [[8.8, 65.8, 25.3], pin1["types_pct"]])
        self.assertEqual([[x["tokens"][k] for k in ("read", "function", "opaque", "total")] for x in d1],
                         [[563, 2025, 399, 2987], pin1["tokens"]])
        self.assertEqual([x["tokens"]["shares_pct"] for x in d1], [[18.8, 67.8, 13.4], pin1["tokens_pct"]])
        d5 = [x["D5_lexical_universe"]["current"] for x in (prev["r712"]["post_hoc"], r712["post_hoc"])]
        self.assertEqual([[x[k] for k in ("lexical_tokens", "types", "numerals", "damaged_lexical_dropped")]
                          for x in d5], [[2987, 951, 1666, 627], self.pin(PIN_R712_D5, "PIN_R712_D5")])
        d2 = [x["D2_ceiling"] for x in (prev["r712"]["post_hoc"], r712["post_hoc"])]
        self.assertEqual([(x["ceiling_types_claimed"], x["current_type_universe"], x["valid"]) for x in d2],
                         [(1018, 951, False), tuple(self.pin(PIN_R712_D2, "PIN_R712_D2"))])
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
        self.assertEqual(r714["corrections_refreshed_by"], "r741")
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
        # what each moved row changes, applied to the row as R740 left it (R740's: R538's quotes C17, R547's C25, and
        # R572's C10, C14, D1 and D2): PIN_R714_COLUMN_EDITS
        was714 = prev["r714"]["corrected_by_r712_r713"]
        edits = self.pin(PIN_R714_COLUMN_EDITS, "PIN_R714_COLUMN_EDITS")
        self.assertEqual(sorted(edits), sorted(rec["column_moved"]))
        for rnd, subs in edits.items():
            row = was714[rnd]
            for a, b, n in subs:
                self.assertEqual(row.count(a), n, (rnd, a))
                row = row.replace(a, b)
            self.assertEqual(column[rnd], row, rnd)

    def test_r714_was_refreshed_from_r712_and_r713_as_r741_left_them(self):
        """R714's refresh by r741 read R712's and R713's reports as they were committed until R742 regenerated them:
        the hashes that its snapshot records are those of the files at the commit before R742 (git history; skipped
        where the history is not available)."""
        r714 = self.prev742["r714"]
        for rel in ("reports/r712/synopsis_recheck.json", "reports/r713/inventory_corrections.json"):
            try:
                blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{R742_SNAPSHOT_REV}:{rel}"],
                                      capture_output=True, check=True).stdout
            except (OSError, subprocess.CalledProcessError):
                self.skipTest("git history not available")
            self.assertEqual(r714["input_hashes"][rel], hashlib.sha256(blob.replace(b"\r\n", b"\n")).hexdigest(), rel)

    def test_sources_of_moves(self):
        """Each value that moves and is followed on the test layer moves there (step G10's tokens): no value moves at
        'the rest' (R741's annotations), the run recorded none, and every recorded step is 'the tokens' or 'unchanged'
        and is the one that its recorded values give. Each R711 round whose labels or values move was run on the test
        layer, and its row there is the new layer's; so were R711's post-hoc R703 diagnostic, where it moves (its
        moved p-values are pinned), and R712's diagnostics D1, D2 and D5, where one moves; R712's moved claims with
        their moved quantities, and R713's X2 and X3 where they move, are among what was followed: nothing that
        R711's, R712's or R713's report shows as moved is left unfollowed. R699's values are recorded along the path,
        and on R740's layer they are R740's run's."""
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
        self.assertEqual(self.data["r711"]["r703_diagnostic_moved"],
                         self.pin(PIN_R703_DIAGNOSTIC_MOVED, "PIN_R703_DIAGNOSTIC_MOVED"))
        self.assertEqual(diag is None, not self.data["r711"]["r703_diagnostic_moved"])   # run there where it moves
        diag = diag or {"test_layer_equals_new_layer": True, "labels": {"steps": "unchanged"},
                        "pk_pairs_steps": "unchanged", "values": {}}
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
        self.assertEqual(s["r699"]["pre_r741"], self.r740["sources_of_moves"]["r699"]["current"])  # R740's run, same layer
        for key in ("r713_X2", "r713_X3", "r712_D1", "r712_D2", "r712_D5", "r558_exclusions"):
            if s[key] is not None:
                self.assertEqual(s[key][1], s[key][2], key)              # the test layer's values are the new layer's
        followed = {"D1_coverage_actual_denominators": "r712_D1", "D2_ceiling": "r712_D2",
                    "D5_lexical_universe": "r712_D5"}
        self.assertTrue(set(self.data["r712"]["post_hoc_moved"]) <= set(followed))    # every moved one is followed
        for name, key in followed.items():
            if name in self.data["r712"]["post_hoc_moved"]:
                self.assertIsNotNone(s[key], key)
                self.assertNotEqual(s[key][0], s[key][2], key)         # it moves, and (above) at the test layer
        # R712's moved claims, each with its moved quantities, and R713's checks where they move, were followed
        self.assertEqual(sorted(s["r712_claims"]), sorted(self.data["r712"]["claims_moved"]))
        for cid, m in self.data["r712"]["claims_moved"].items():
            self.assertEqual(sorted(s["r712_claims"][cid]),
                             sorted(k for k in m["current"][0] if m["current"][0][k] != m["current"][1].get(k)), cid)
        for x, key in (("X2_current", "r713_X2"), ("X3_current", "r713_X3")):
            self.assertEqual(s[key] is not None, x in self.data["r713"]["moved"], key)
            if s[key] is not None:
                self.assertNotEqual(s[key][0], s[key][2], key)
        d2 = self.pin(PIN_SOURCES_R712_D2, "PIN_SOURCES_R712_D2") if s["r712_D2"] is not None else None
        self.assertEqual(None if s["r712_D2"] is None else
                         [[x[k] for k in ("ceiling_types_claimed", "current_type_universe", "valid")]
                          for x in s["r712_D2"]], d2)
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
        """R727, run again on the new layer, is compared with its registered report and R740's re-run (both comparisons
        recomputed from the committed reports); the arms that do not read the Linear A corpus reproduce in both; its
        report pins the new layer and the registered Linear A pin, and holds no Linear B glyph, transliteration or AB
        code (R727's licensing boundary); where it moves against R740's re-run, its run on the test layer moves nothing
        against the new layer."""
        self.need_report()
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        old = json.loads(self.mod.R727_REPORT.read_text(encoding="utf-8"))
        r740 = json.loads(self.mod.R740_R727.read_text(encoding="utf-8"))
        for name, ref in (("vs_registered", old), ("vs_r740_rerun", r740)):
            c = cmp[name]
            self.assertEqual(c, self.mod.r727_compare(ref, rep), name)        # recomputed from the committed reports
            self.assertTrue(c["linear_a_free_arms_reproduce"], name)
            self.assertEqual(c["verdict_A"], [ref["verdict_A"], rep["verdict_A"]], name)
            self.assertEqual(c["verdict_B"], [ref["verdict_B"], rep["verdict_B"]], name)
        if self.mod.r727_moves(cmp["vs_r740_rerun"]):
            self.assertIsNotNone(cmp["test_layer_vs_new_layer"])
            self.assertFalse(self.mod.r727_moves(cmp["test_layer_vs_new_layer"]))
        else:
            self.assertIsNone(cmp["test_layer_vs_new_layer"])
        self.assertEqual(cmp["repo_pairs_vs_r740_layer"]["lost"] + cmp["repo_pairs_vs_r740_layer"]["gained"],
                         sorted(self.data["sources_of_moves"]["r727_pairs"]))
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.POST_R741_SHA)  # R741's layer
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
        self.assertEqual(self.mod.r727_moves(cmp["vs_r740_rerun"]), self.pin(PIN_R727_MOVES_VS_R740,
                                                                            "PIN_R727_MOVES_VS_R740"))
        self.assertEqual(cmp["repo_pairs_vs_r740_layer"], self.pin(PIN_R727_PAIRS, "PIN_R727_PAIRS"))
        vs = cmp["vs_r740_rerun"]                                  # what moves against R740's re-run
        rates, words, pairs, stage_c, arms = self.pin(PIN_R727_VS_R740, "PIN_R727_VS_R740")
        self.assertEqual(vs["rates_moved"], rates)
        self.assertEqual(([x["words"] for x in vs["census_linear_a"]], vs["repo_LA_pairs"]), (words, pairs))
        self.assertEqual({k: [[v[x][f] for f in ("fire_present", "fire_21", "deg_fire")]
                              for x in ("before", "after")] for k, v in vs["stage_c_moved"].items()}, stage_c)
        self.assertEqual(sorted(vs["arms_moved"]), arms)

    def test_rescore_recorded(self):
        """The rescoring on the four corpora: every reader scores on the baseline and on the layer before R741 as R740's
        adoption recorded on the baseline and on its new layer (the same readings on the same corpora), and the test
        layer scores as the new layer."""
        self.need_report()
        resc = self.data["rescore"]
        self.assertIsNotNone(resc)
        for tag in self.mod.TAGS:
            self.assertEqual(sorted(resc["readers"][tag]), ["baseline", "current", "pre_r741", "tokens"], tag)
            self.assertEqual(resc["readers"][tag]["tokens"], resc["readers"][tag]["current"], tag)
            r740 = self.r740["rescore"]["readers"][tag]                # the same readings on the same corpora
            self.assertEqual((resc["readers"][tag]["baseline"], resc["readers"][tag]["pre_r741"]),
                             (r740["baseline"], r740["current"]), tag)
        self.assertEqual(resc["default_reader"]["pre_r741"], self.r740["rescore"]["default_reader"]["current"])
        self.assertEqual(resc["default_reader"]["tokens"], resc["default_reader"]["current"])
        self.assertTrue(resc["test_layer_equals_new_layer"])
        moves = any(resc["readers"][tag]["pre_r741"] != resc["readers"][tag]["current"] for tag in self.mod.TAGS) or (
            resc["default_reader"]["pre_r741"] != resc["default_reader"]["current"])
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

    def test_lexical_universe_moves_record_by_record(self):
        """R712's D5, the lexical universe that R559 counts, walked record by record on both layers with R559's own
        token tests (R490's structural and numeral tests and its norm, r547's damage rule D1 as R559 carries it),
        compiled from the scripts' text. The walk gives D5's four numbers on R740's layer and on the new one, so it is
        R559's count; and it differs between the layers in five records alone: DRA Zg 1's word is no longer dropped as
        damaged, PE Zb 7 loses a numeral and JA-WA-PI and gains JA-WA-VIR+[?] and a lone [?], THE Zb 15 changes RE-SA
        for SE-*332, and PE Wy 5 gains exactly what PE Zg 5 loses (two lexical tokens, two numerals). R572's coverage
        classes (D1) are not walked here. R478's own test of an administrative document admits one of the eight
        records on either layer, PE Wy 5: a tablet without tokens in R740's layer, a nodule with four in the new
        one."""
        r490 = _legacy("analysis/r490_decipherment_scorecard.py", {"norm", "is_structural", "is_numeral"},
                       {"DAMAGE", "NEWLINE", "DIVIDERS", "SEP", "SUB", "FRAC_CHARS", "NUM_RE", "ALPHA_SUB_RE"})
        r559 = _legacy("analysis/r559_formulaicity_index.py", {"_strip_uncert", "dmg_cats_tw"}, {"DAMAGE"})

        def walk(layer):
            out = {}
            for rid, rec in layer.items():
                lex, num, drop = collections.Counter(), 0, 0
                for t in rec.get("transliteratedWords") or []:
                    if not isinstance(t, str) or r490["is_structural"](t):
                        continue
                    if r559["dmg_cats_tw"](t):                    # r547's rule D1: the token is left out
                        drop += 0 if r490["is_numeral"](t) else 1
                    elif r490["is_numeral"](t):
                        num += 1
                    else:
                        lex[r490["norm"](t)] += 1
                out[rid] = (lex, num, drop)
            return out

        def totals(w):
            types = set().union(*(lex for lex, _, _ in w.values()))
            return [sum(sum(lex.values()) for lex, _, _ in w.values()), len(types),
                    sum(n for _, n, _ in w.values()), sum(x for _, _, x in w.values())]

        a, b = walk(self.before), walk(self.after)
        keys = ("lexical_tokens", "types", "numerals", "damaged_lexical_dropped")
        d5 = self.prev["r712"]["post_hoc"]["D5_lexical_universe"]["current"]
        self.assertEqual(totals(a), [d5[k] for k in keys])                       # R559's own count on R740's layer
        self.assertEqual(totals(a), [2987, 951, 1666, 627])
        now = self.prev742["r712"]                       # R712 as R741 left it (before_r742.json)
        self.assertEqual(totals(b), [now["post_hoc"]["D5_lexical_universe"]["current"][k] for k in keys])
        self.assertEqual(totals(b), self.pin(PIN_R712_D5, "PIN_R712_D5"))
        moved = {rid: (a[rid], b[rid]) for rid in a if a[rid] != b[rid]}
        self.assertEqual(sorted(moved), ["DRAZg1", "PEWy5", "PEZb7", "PEZg5", "THEZb15"])
        self.assertLessEqual(set(moved), set(self.g10))

        def delta(rid):
            (la, na, da), (lb, nb, db) = moved[rid]
            return sorted((la - lb).elements()), sorted((lb - la).elements()), nb - na, db - da

        self.assertEqual(delta("DRAZg1"), ([], ["DA-DU-*301-[?]-[?]"], 0, -1))
        self.assertEqual(delta("PEZb7"), (["JA-WA-PI"], ["JA-WA-VIR+[?]", "[?]"], -1, 0))
        self.assertEqual(delta("THEZb15"), (["RE-SA"], ["SE-*332"], 0, 0))
        self.assertEqual(delta("PEWy5"), ([], ["*307", "OLE"], 2, 0))
        self.assertEqual(delta("PEZg5"), (["*307", "OLE"], [], -2, 0))
        self.assertEqual(a["PEZg5"], b["PEWy5"])                                 # the text under either record
        self.assertEqual(a["PEWy5"], b["PEZg5"])
        self.assertIn("[?]", set().union(*(lex for lex, _, _ in a.values())))    # the lone unread sign's type is old
        r478 = _legacy("analysis/r478_admin_entry_template.py", {"is_admin"}, {"ADMIN_PREFIXES"})
        for layer in (self.before, self.after):
            self.assertEqual([rid for rid in self.g10 if r478["is_admin"](rid, layer[rid])], ["PEWy5"])
        self.assertEqual([len(x["PEWy5"]["transliteratedWords"]) for x in (self.before, self.after)], [0, 4])
        self.assertEqual([x["PEWy5"]["support"] for x in (self.before, self.after)], ["Tablet", "Nodule"])

    def test_first_chain_record(self):
        """FIRST_CHAIN, the errata module's record of the round's first chain (on the build that left PEWy5 under the
        site's support 'Tablet'), is in the errata report; each value's outer columns are the snapshot's (R740's
        layer) and the committed reports' (the new layer) and are equal, and its middle column differs from them: with
        'Tablet' the value moved, and with 'Nodule' it stands where it stood."""
        fc = self.r741.FIRST_CHAIN
        self.assertEqual(self.errata["first_chain"], json.loads(json.dumps(fc)))
        now = {cid: v["current"] for cid, v in self.prev742["r712"]["claims"].items()}   # as R741 left them
        self.assertEqual(len(fc["values"]), 7)
        for key, (before, first, after) in fc["values"].items():
            rnd, cid, q = key.split(" ")
            if rnd == "R712":
                got = (self.prev["r712"]["claims"][cid]["current"][q], now[cid][q])
            else:
                got = (self.prev["r713"][f"{cid}_current"][q], self.prev742["r713"][f"{cid}_current"][q])
            self.assertEqual(got, (before, after), key)
            self.assertEqual(before, after, key)
            self.assertNotEqual(first, before, key)
        self.assertEqual(fc["layer_sha256"], fc["files"]["impl/chain1_state/linear_a_current.json"])
        self.assertNotEqual(fc["layer_sha256"],
                            hashlib.sha256(self.mod.layer_text(self.after).encode("utf-8")).hexdigest())

    def test_first_chain_files_where_present(self):
        """Where the first chain's kept layer and reports are on this machine (a local input, LINA_R741_INPUTS): they
        are the pinned files; the kept layer differs from the new layer in PEWy5's support and flag and in PEZg5's
        flag alone; its R712 and R713 reports hold FIRST_CHAIN's middle column; and no other value of R712's claims
        and diagnostics, of R713 or of R711's rows differs between the first chain's reports and the committed ones
        (the fingerprints and input hashes aside)."""
        fc = self.r741.FIRST_CHAIN
        check = self.r741.first_chain(self.after)
        if check is None:
            self.skipTest("the first chain's kept files are a local input (LINA_R741_INPUTS)")
        self.assertTrue(all(check["pins"].values()), check["pins"])
        self.assertEqual(check["differs"], fc["differs_from_the_committed_layer_in"])
        self.assertEqual(check["values"], {k: v[1] for k, v in fc["values"].items()})
        kept = self.r741.INPUTS / "impl" / "chain1_state"

        def both(rel):                                   # the kept file, and the report as R741 committed it
            try:
                blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{R742_SNAPSHOT_REV}:reports/{rel}"],
                                      capture_output=True, check=True).stdout
            except (OSError, subprocess.CalledProcessError):
                self.skipTest("git history not available")
            return [json.loads((kept / rel).read_text(encoding="utf-8")), json.loads(blob.decode("utf-8"))]

        k712, r712 = both("r712/synopsis_recheck.json")
        now = {r["id"]: r for r in r712["rows"]}
        self.assertEqual([r["id"] for r in k712["rows"]], [r["id"] for r in r712["rows"]])
        self.assertEqual([r["id"] for r in k712["rows"] if r["current"] is None],       # a claim without a current run
                         [c for c, r in now.items() if r["current"] is None])
        diff = sorted(f"R712 {r['id']} {q}" for r in k712["rows"] for q in (r["current"] or {})
                      if r["current"][q] != now[r["id"]]["current"].get(q))
        self.assertEqual({r["id"]: r["status"] for r in k712["rows"]}, {c: r["status"] for c, r in now.items()})
        self.assertEqual(k712["post_hoc"], r712["post_hoc"])
        self.assertEqual(k712["verdict"], r712["verdict"])
        k713, r713 = both("r713/inventory_corrections.json")
        skip = ("input_hashes", "fingerprint")
        la, lb = ({k: v for k, v in self.r741._leaves(x) if not k.startswith(skip)} for x in (k713, r713))
        diff += sorted("R713 " + k.replace(".current.", " ").replace(".", " ") for k in set(la) | set(lb)
                       if la.get(k) != lb.get(k))
        self.assertEqual(diff, sorted(fc["values"]))
        k711, r711 = both("r711/current_corpus_reruns.json")
        for x, y in zip(k711["rows"], r711["rows"], strict=True):
            for key in ("round", "labels_current", "labels_changed_on_seeds", "moved_p_or_power", "n_moved",
                        "run_fail"):
                self.assertEqual(x[key], y[key], (x["round"], key))
        self.assertEqual(k711["verdict"], r711["verdict"])

    def test_recorded_inputs(self):
        """The report's three input hashes (the snapshot before R741, the manifest and R741's module) are the committed
        files'."""
        self.need_report()
        self.assertEqual(sorted(self.data["input_hashes"]), ["before_r741.json", "manifest", "r741_module"])
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R741 left it, before R742 regenerated it
                self.assertEqual(self.prev742["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r741.json": REPORT / "before_r741.json",
                    "r741_module": ROOT / "analysis" / "r741_first_editions_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
