"""R742: the examination of R712's claims (analysis/r742_claims_examined.py). The checks read the committed report and
the module; the captures themselves are not repeated here. They check the notation rule with positive and negative
controls, that the damage rule is R572's verbatim, the report's hard controls, the baseline's numbers, the internal
identities (residue == core - oo_moved; R712's D6 == the capture; R552's label UNCHANGED iff the corrected order is
the observed one; the difference of the cores balances), the table of claim quantities not computed on the corpus
read against the source files, the recorded history of R552's label with the ends of its order, the sign names read
anew, and R458's permutation loop against R458's own function on planted pools. The numbers of the current layer that
the chain yields are copied from the report into PINS_AFTER_CHAIN (such a pin holds the report still and cannot find
an error of the run that wrote it); a few more stand in the tests' own lines (the rows of part (h), the new and gone
sign names and the pieces '[?]', the names read anew and set aside, R552's observed order and its line on a leading
commodity).
Since R743 added step G12 the layer examined is no longer the current corpus: the report names R742's layer by its
hash, and the script stops with a message before it writes or runs anything."""
import ast
import importlib.util
import inspect
import json
import random
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r742" / "claims_examined.json"
RESULTS = ROOT / "analysis" / "r742_claims_examined_results.txt"

# Every pin of the current layer, filled after the chain (keys as in the report, e.g. "cores.current.residue": 242,
# "c16.corpora.current.label_changes_without": [...]).
PINS_AFTER_CHAIN: dict = {
    # the current layer dbfa13cdd7c0... (the chain of 2026-12-01), from the report
    "cores.current.core_tokens": 250,
    "cores.current.core_types": 222,
    "cores.current.everything_written": 4654,
    "cores.current.oo_moved": 8,
    "cores.current.residue": 242,
    "cores.current.residue_pct": 5.2,
    "cores.current.criterion_met": False,
    "cores.current.printed_residue": 220,
    "cores.current.printed_pct": 4.73,
    "cores.current.notation_words": 71,
    "cores.current.without_notation_numerator.residue": 171,
    "cores.current.without_notation_numerator.residue_pct": 3.67,
    "cores.current.without_notation_numerator.criterion_met": True,
    "cores.current.without_notation_both.everything_written": 4583,
    "cores.current.without_notation_both.residue_pct": 3.73,
    "difference.kept": 138,
    "difference.out": 90,
    "difference.in": 112,
    "difference.by_cause":
        {"+ new_token": 3, "+ notation_word": 71, "+ reread_or_resegmented": 15, "+ type_no_longer_repeats": 23,
        "- left_universe_damage_mark": 43, "- now_in_repeated_ngram": 1, "- now_not_lexical": 1,
        "- record_emptied": 1, "- record_emptied_as_duplicate": 1, "- reread_or_resegmented": 14,
        "- reread_replacement_in_core": 21, "- token_removed": 5, "- type_now_repeats": 3},
    "signs.current.signs": 306,
    "signs.current.occurrences": 4919,
    "signs.current.read_share_pct": 82.7,
    "signs.signs_by_tier.current": {"FUNCTION": 108, "OPAQUE": 72, "READ": 126},
    "signs.current_without_notation_signs.signs": 282,
    "signs.current_without_notation_signs.occurrences": 4885,
    "signs.current_without_notation_signs.read_share_pct": 83.2,
    "r552.runs.current.corrected_order": "HT > MA > KH > REST > ZA > PH",
    "r552.runs.current.label": "ORDER MOVES",
    "r552.runs.current.margin": -60.8,
    "r552.runs.current.leader_moves": ["REST: *309B obj -> (untagged)"],
    "c16.status.current": "FAILS",
    "c16.corpora.current.base.label": "weak",
    "c16.corpora.current.base.time_perm_p": 0.0371,
    "c16.corpora.current.base.time_chi2": 29.68,
    "c16.corpora.current.base.place_chi2": 144.4,
    "c16.corpora.current.base.early_tablets": 47,
    "c16.corpora.current.base.early_commodity_signs": 15,
    "c16.corpora.current.label_changes_without": ["PE1", "PH(?)31a", "PH10", "PH13a", "PH15b"],
    "c16.corpora.current.p_moves_label_stays_without": ["PH12a", "PH14a", "PH1a", "PH1b", "PH25", "PH8a"],
    "c16.corpora.current.nothing_moves_without": 36,
    "c16.corpora.current.rows.without site Petras.label": "FLAT/null",
    "c16.corpora.current.rows.without site Petras.time_perm_p": 0.0789,
    "c16.corpora.current.rows.without site Petras.early_commodity_signs": 11,
    "c16.corpora.current.rows.without site Phaistos.label": "FLAT/null",
    "c16.corpora.current.rows.without site Phaistos.time_perm_p": 1.0,
    "c16.corpora.current.rows.without site Phaistos.early_tablets": 2,
    "c16.corpora.current.rows.control without every early tablet.label": "FLAT/null",
    "c16.corpora.current.rows.control without every early tablet.early_commodity_signs": 0,
    "c16.corpora.current.other_rows":
        {"opener": ["FLAT/null", "0.2622"], "closer": ["FLAT/null", "0.4911"], "kuro_presence": ["FLAT/null"],
        "divider": ["DRIFT", "0.769", "3.15e-07"], "kuro_presence_computed": {"early": [1, 47], "late": [26, 353],
        "p": 0.1788}, "divider_ht_vs_kh": {"ks_d": 0.377, "p": 0.0022}},
    "signs.set_aside":
        ["*304+CYP", "*304+PA+CYP+D", "*306+CYP+E", "*306+VIR+*307", "*348+CYP", "*559+ME", "*559+RE", "*805+*351",
        "*805+MI", "*806+VIN", "CYP+D+*304+PA", "GRA+PA3", "GRA+TI+E", "I+GRA+PA", "I+OLIV", "KI+*559", "ME+VIN",
        "OLE+JA", "QA+[?]+PU", "SA+VIN", "SI+CYP", "SI+ME+KI", "TA2+CYP", "VIN+SU"],
    "oo_moved.moved_on_current_and_no_moved_token_of_the_baseline": [{"rid": "HT96a", "type": "*317", "raw": "*317"}],
    "r552.ends":
        {"recomputed_layers": 15, "of": 15, "orders": {"HT > MA > KH > REST > ZA > PH": 8,
        "HT > MA > REST > KH > ZA > PH": 7}, "ht_ma_first_za_ph_last_on_each": True,
        "observed_orders": {"HT > MA > REST > KH > ZA > PH": 15},
        "leader_moves_on": {"R732": ["REST: *309B obj -> (untagged)"], "R734": ["REST: *309B obj -> (untagged)"],
        "R735": ["REST: *309B obj -> (untagged)"], "R737": ["REST: *309B obj -> (untagged)"],
        "R738": ["REST: *309B obj -> (untagged)"], "R740": ["REST: *309B obj -> (untagged)"],
        "R741": ["REST: *309B obj -> (untagged)"]}},
    "c16.corpora.r741.within_two_standard_errors_of_the_line":
        ["only PEWs support Nodule", "only PHWy42 support Nodule", "without PEWs", "without PH14a", "without PH1b",
        "without PH25", "without PHWy42"],
    "c16.corpora.current.within_two_standard_errors_of_the_line": [],
    "c16.corpora.baseline.precision.base.exceed": 63473,
    "c16.corpora.baseline.precision.base.label": "FLAT/null",
    "c16.corpora.r741.precision.base.exceed": 25780,
    "c16.corpora.r741.precision.base.label": "FLAT/null",
    "c16.corpora.r741.precision.base.on_the_line": False,
    "c16.corpora.r741.precision.only PEWs support Nodule.exceed": 19133,
    "c16.corpora.r741.precision.only PEWs support Nodule.label": "weak",
    "c16.corpora.r741.precision.only PEWs support Nodule.on_the_line": False,
    "c16.corpora.r741.precision.only PHWy42 support Nodule.exceed": 20057,
    "c16.corpora.r741.precision.only PHWy42 support Nodule.label": "FLAT/null",
    "c16.corpora.r741.precision.only PHWy42 support Nodule.on_the_line": True,
    "c16.corpora.r741.precision.without PH25.exceed": 20015,
    "c16.corpora.r741.precision.without PH25.on_the_line": True,
    "c16.corpora.r741.precision.without PH14a.label": "weak",
    "c16.corpora.r741.precision.without PH1b.label": "weak",
    "c16.corpora.current.precision.base.exceed": 14397,
    "c16.corpora.current.precision.base.label": "weak",
    "c16.corpora.current.precision.base.on_the_line": False,
    "c16.corpora.r741.precision.without PEWs.exceed": 19133,
    "c16.corpora.r741.precision.without PH1b.exceed": 18641,
    "c16.corpora.r741.precision.without PH14a.exceed": 18421,
    "c16.corpora.r741.precision.without PHWy42.exceed": 20057,
    "c16.corpora.current.base.late_tablets": 353,
    "c16.runs": {"rows": 162, "on_the_corpora_themselves": 3, "repetitions": 10},
}
# Part (h) on R741's layer (c0fa041d...; it does not change any more), as the round's run printed it
PINS_R741 = {
    "c16.status.r741": "HOLDS_MOVED",
    "c16.corpora.r741.base.label": "FLAT/null", "c16.corpora.r741.base.time_perm_p": 0.0718,
    "c16.corpora.r741.base.time_chi2": 25.75, "c16.corpora.r741.base.place_chi2": 144.4,
    "c16.corpora.r741.base.early_tablets": 49, "c16.corpora.r741.base.early_commodity_signs": 17,
    "c16.corpora.r741.label_changes_without": ["PE1", "PEWs", "PH14a", "PH1a", "PH1b"],
    "c16.corpora.r741.p_moves_label_stays_without": ["PH(?)31a", "PH10", "PH12a", "PH13a", "PH15b", "PH25", "PH8a",
                                                     "PHWy42"],
    "c16.corpora.r741.nothing_moves_without": 36,
    "c16.corpora.r741.rows.without site Petras.label": "weak",
    "c16.corpora.r741.rows.without site Petras.time_perm_p": 0.023,
    "c16.corpora.r741.rows.without site Phaistos.label": "FLAT/null",
    "c16.corpora.r741.rows.only PEWs support Nodule.label": "weak",
    "c16.corpora.r741.rows.only PEWs support Nodule.time_perm_p": 0.0491,
    "c16.corpora.r741.rows.only PHWy42 support Nodule.label": "FLAT/null",
    "c16.corpora.r741.rows.only PHWy42 support Nodule.time_perm_p": 0.0516,
}


def _module():
    spec = importlib.util.spec_from_file_location("r742_test", ROOT / "analysis" / "r742_claims_examined.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r742_test"] = mod
    spec.loader.exec_module(mod)
    return mod


def _get(data, dotted: str):
    for k in dotted.split("."):
        data = data[k]
    return data


class R742ClaimsExamined(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _module()
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))

    def test_notation_rule_controls(self):
        """Positive: a syllabic word with '[?]' for a sign. Negative: the same word without it, a complex logogram's
        name with '+[?]', a word with '[?]' that also bears a break mark, and a word with '[ ]'."""
        for t in ("A-[?]-JU", "[?]-KI-PU", "DA-DU-*301-[?]-[?]", "[?]-[?]"):
            self.assertTrue(self.mod.is_notation_word(t), t)
        for t in ("A-JU", "VIR+[?]", "QA2+[?]+PU", "A-[?]-JU[", "]A-[?]", "A-[ ]-JU", "A-\U0001076b-JU"):
            self.assertFalse(self.mod.is_notation_word(t), t)
        self.assertEqual(self.mod.notation_sign("QA+[?]+PU"), "sign name with [?]")
        self.assertEqual(self.mod.notation_sign("*805+MI"), "complex sign written with '+'")
        self.assertIsNone(self.mod.notation_sign("*805"))

    def test_damage_rule_is_r572s_verbatim(self):
        src = (ROOT / "analysis" / "r572_coverage_v3.py").read_text(encoding="utf-8")
        mine = (ROOT / "analysis" / "r742_claims_examined.py").read_text(encoding="utf-8")

        def fn(text, name):
            node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
            return ast.dump(node)
        for name in ("_strip_uncert", "dmg_cats_tw"):
            self.assertEqual(fn(mine, name), fn(src, name), name)

    def test_controls_hold(self):
        c = self.data["controls"]
        for corpus in ("baseline", "current"):
            for k, v in c[corpus].items():
                self.assertIn(v, (True, None) if k.endswith("identical_to_r712_run") else (True,), (corpus, k))
            self.assertTrue(c[corpus]["gate_sizes"] and c[corpus]["r572_core_equals_r559_core"], corpus)
        self.assertIs(c["baseline"]["r572_identical_to_r712_run"] in (True, None), True)
        for k in ("difference_balances", "d6_equals_capture", "d7_equals_r552_runs", "d8_equals_capture",
                  "constants_lines_match"):
            self.assertIs(c[k], True, k)

    def test_baseline_numbers(self):
        b = self.data["cores"]["baseline"]
        self.assertEqual((b["core_tokens"], b["core_types"], b["core_by_register"]),
                         (228, 204, {"ADMIN": 160, "LIBATION": 8, "OTHER": 28, "SEALING": 32}))
        self.assertEqual((b["oo_moved"], b["residue"], b["everything_written"], b["residue_pct"], b["criterion_met"]),
                         (18, 210, 5266, 3.99, True))
        self.assertEqual((b["printed_residue"], b["printed_pct"], b["notation_words"]), (210, 3.99, 0))
        r = self.data["r552"]["runs"]["baseline"]
        self.assertEqual((r["label"], r["KH"], r["REST"], r["margin"], r["corrected_order"]),
                         ("UNCHANGED", 3936.5, 4044.1, 107.6, "HT > MA > REST > KH > ZA > PH"))
        s = self.data["signs"]["baseline"]
        self.assertEqual((s["signs"], s["occurrences"], s["read_share_pct"]), (291, 6239, 85.8))
        self.assertEqual(self.data["signs"]["signs_by_tier"]["baseline"], {"FUNCTION": 91, "OPAQUE": 80, "READ": 120})
        self.assertEqual(self.data["oo_moved"]["moved_a"], 18)

    def test_identities(self):
        d = self.data
        ph = d["post_hoc_r712"]
        for t in ("baseline", "current"):
            c = d["cores"][t]
            self.assertEqual(c["residue"], c["core_tokens"] - c["oo_moved"], t)
            self.assertEqual(c["residue_pct"], round(100.0 * c["residue"] / c["everything_written"], 2), t)
            self.assertEqual(c["everything_written"], c["lexical_tokens"] + c["numerals"], t)
            d6 = ph["D6_residue_own_core"][t]
            self.assertEqual((d6["core_tokens"], d6["oo_moved"], d6["residue"], d6["everything_written"]),
                             (c["core_tokens"], c["oo_moved"], c["residue"], c["everything_written"]), t)
            self.assertEqual(d6["core_tokens_r559"], c["core_tokens"], t)
            x = c["without_notation_both"]
            self.assertEqual(x["everything_written"], c["everything_written"] - c["notation_words"], t)
            r = d["r552"]["runs"][t]
            self.assertEqual(r["label"] == "UNCHANGED", r["corrected_order"] == r["observed_order"], t)
            self.assertEqual(r["margin"], round(r["REST"] - r["KH"], 1), t)
            d8 = ph["D8_c12_computed"][t]
            self.assertEqual((d8["share"], d8["signs"]), (d["signs"][t]["read_share_pct"], d["signs"][t]["signs"]), t)
        diff = d["difference"]
        self.assertEqual(d["cores"]["baseline"]["core_tokens"] - diff["out"] + diff["in"],
                         d["cores"]["current"]["core_tokens"])
        self.assertEqual(sum(v for k, v in diff["by_cause"].items() if k.startswith("-")), diff["out"])
        self.assertEqual(sum(v for k, v in diff["by_cause"].items() if k.startswith("+")), diff["in"])
        self.assertEqual(len(d["notation_words"]), d["cores"]["current"]["notation_words"])
        self.assertEqual(diff["by_cause"].get("+ notation_word", 0), len(d["notation_words"]))
        self.assertTrue(all(self.mod.is_notation_word(x["token"]) for x in d["notation_words"]))
        sg = d["signs"]
        self.assertTrue(all(self.mod.notation_sign(n) for n in sg["set_aside"]))
        self.assertEqual(sg["current_without_notation_signs"]["signs"], sg["current"]["signs"] - len(sg["set_aside"]))
        plus = {r["sign"] for r in sg["new_signs"] if r["notation"]}
        self.assertEqual(plus, set(sg["written_with_plus_or_lost_sign"]))
        self.assertEqual(plus, set(sg["set_aside"]) | set(sg["read_anew"]))     # the names read anew are not set aside
        self.assertFalse(set(sg["set_aside"]) & set(sg["read_anew"]))

    def test_constants_table_reads_the_source_lines(self):
        """Every listed source line is the recorded text in the script file now, and the claims are partitioned:
        each of C01-C30 is listed once, as not computed on the corpus read, as computed, or as not read."""
        check = self.mod.check_constants()
        self.assertTrue(check and all(c["matches"] for c in check), [c for c in check if not c["matches"]])
        listed = [c for x in self.mod.CONSTANTS for c in x["claims"]] + self.mod.CLAIMS_COMPUTED + \
            self.mod.CLAIMS_NOT_READ
        self.assertEqual(sorted(listed), [f"C{i:02d}" for i in range(1, 31)])
        claims = {c["id"]: c for c in self.mod.r712.CLAIMS}
        for x in self.mod.CONSTANTS:
            for cid in x["claims"]:
                self.assertTrue(set(x["quantities"]) <= set(claims[cid]["q"]), cid)
                self.assertEqual(f"analysis/{claims[cid]['source']}.py", x["file"], cid)

    def test_r552_history_is_consistent(self):
        """The label is UNCHANGED exactly where REST - KH > 0 (the observed order has REST before KH: the next test
        reads it on every recomputed layer); five changes of side; every row recomputed from a cache agrees, or is
        said to be recorded only."""
        h = self.data["r552"]["history"]
        self.assertEqual([x[0] for x in self.mod.R552_HISTORY], [r["layer"] for r in h])
        for r in h:
            self.assertEqual(r["label"] == "UNCHANGED", r["margin"] > 0, r["layer"])
            self.assertEqual(r["margin"], round(r["REST"] - r["KH"], 1), r["layer"])
            self.assertIn(r["status"], ("recomputed, agrees", "recorded, not recomputed"), r["layer"])
        sides = [r["label"] for r in h]
        self.assertEqual(sum(a != b for a, b in zip(sides, sides[1:])), 5)
        self.assertEqual(len(self.mod.R552_CHANGES), 5)

    def test_r552_ends_of_the_order(self):
        """The sentence 'HT and Malia stay first and second and Zakros and Phaistos last on every layer' is borne by
        the report: every layer of the history is recomputed from a cached run in the committed report, the full
        corrected order of each has those ends, and so has the working tree's layer; r552_ends() on planted rows."""
        f = self.mod.r552_ends
        good = {"recomputed": {"corrected_order": "HT > MA > KH > REST > ZA > PH"}}
        bad = {"recomputed": {"corrected_order": "HT > KH > MA > REST > ZA > PH"}}
        self.assertIs(f([good, {"status": "recorded, not recomputed"}])["ht_ma_first_za_ph_last_on_each"], True)
        self.assertEqual(f([good, {"status": "recorded, not recomputed"}])["recomputed_layers"], 1)
        self.assertIs(f([good, bad])["ht_ma_first_za_ph_last_on_each"], False)
        self.assertIs(f([{"status": "recorded, not recomputed"}])["ht_ma_first_za_ph_last_on_each"], False)
        h, ends = self.data["r552"]["history"], self.data["r552"]["ends"]
        self.assertEqual(ends, f(h))
        self.assertEqual((ends["recomputed_layers"], ends["of"]), (15, 15))
        self.assertIs(ends["ht_ma_first_za_ph_last_on_each"], True)
        self.assertEqual(ends["orders"], {"HT > MA > KH > REST > ZA > PH": 8, "HT > MA > REST > KH > ZA > PH": 7})
        for r in h:                                     # the side of KH and REST in the order is the label's
            self.assertEqual(r["recomputed"]["corrected_order"] == "HT > MA > REST > KH > ZA > PH",
                             r["label"] == "UNCHANGED", r["layer"])
        cur = self.data["r552"]["runs"]["current"]["corrected_order"].split(" > ")
        self.assertEqual((cur[:2], cur[-2:]), (["HT", "MA"], ["ZA", "PH"]))
        # the observed order never moves, on the fifteen layers and on the working tree's
        self.assertEqual(ends["observed_orders"], {"HT > MA > REST > KH > ZA > PH": 15})
        self.assertEqual(self.data["r552"]["runs"]["current"]["observed_order"], "HT > MA > REST > KH > ZA > PH")
        # R552 prints a leading commodity as moved from R732's layer on, and on no layer before it
        self.assertEqual(list(ends["leader_moves_on"]), ["R732", "R734", "R735", "R737", "R738", "R740", "R741"])
        self.assertEqual({tuple(v) for v in ends["leader_moves_on"].values()}, {("REST: *309B obj -> (untagged)",)})
        self.assertEqual(self.data["r552"]["runs"]["current"]["leader_moves"], ["REST: *309B obj -> (untagged)"])
        # its closing statement 3 ('... are all correction-stable') is a literal of its script
        lit = self.mod.check_lines(self.mod.R552_LITERALS)
        self.assertEqual((len(lit), all(x["matches"] for x in lit)), (3, True))
        self.assertIn("correction-stable", self.mod.R552_LITERALS["lines"][1765])
        self.assertIs(self.data["controls"]["r552_literal_lines_match"], True)

    def test_report_describes_the_committed_inputs(self):
        hashes = self.data["input_hashes"]
        self.assertEqual(hashes["data/lineara.xyz/inscriptions.json"], self.mod.r712.sha256(self.mod.BASELINE))
        self.assertEqual(hashes["data/corpus_current/linear_a_current.json"], self.mod.POST_R742_SHA)   # R742's layer
        self.assertIn("(c) R572'S RECIPE ON EACH CORPUS'S OWN CORE", RESULTS.read_text(encoding="utf-8"))

    def test_the_script_stops_with_a_message_since_r743(self):
        """The layer examined is R742's (f6ee3ad), by its hash; since R743 the current corpus is another layer, and
        the script stops with a message before it writes or runs anything (its committed outputs stand)."""
        self.assertEqual(self.mod.POST_R742_SHA, "dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e")
        self.assertNotEqual(self.mod.r712.sha256(self.mod.CURRENT), self.mod.POST_R742_SHA)
        src = inspect.getsource(self.mod.main)
        stop = src.index("if r712.sha256(CURRENT) != POST_R742_SHA:")
        for later in ('w("=" * 78)', ".mkdir(", ".write_text("):
            if later in src:
                self.assertLess(stop, src.index(later), later)
        with self.assertRaises(SystemExit) as cm:
            self.mod.main()
        self.assertIn("the current corpus has moved on since R742", str(cm.exception))

    def test_no_machine_path_in_the_script(self):
        """The repository audit's own patterns find no machine path in the script (a control: they find one in
        a drive path put together here)."""
        spec = importlib.util.spec_from_file_location("repo_audit_for_r742_examined_test",
                                                      ROOT / "tools" / "repo_audit.py")
        audit = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = audit                              # its dataclasses look the module up
        spec.loader.exec_module(audit)
        text = (ROOT / "analysis" / "r742_claims_examined.py").read_text(encoding="utf-8")
        for rx in audit.MACHINE_PATH_PATTERNS:
            self.assertIsNone(rx.search(text), rx.pattern)
        self.assertIsNotNone(audit.WINDOWS_ABS_RE.search("x = 'Q:" + "/runs/r742'"))
        self.assertIsNotNone(audit.POSIX_HOME_RE.search("/" + "home/someone/runs"))

    # ------------------------------------------------------------- part (h): R712's C16 and single documents

    def test_r458_rules_are_verbatim(self):
        """The register rule, the keys and the strata that part (h) uses are R458's own (compared by syntax tree)."""
        src = ast.parse((ROOT / "analysis" / "r458_diachronic_axis.py").read_text(encoding="utf-8"))
        mine = ast.parse((ROOT / "analysis" / "r742_claims_examined.py").read_text(encoding="utf-8"))

        def node(tree, name):
            for n in tree.body:
                if isinstance(n, ast.FunctionDef) and n.name == name:
                    return ast.dump(n)
                if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets):
                    return ast.dump(n.value)
            return None
        for name in ("register_of", "ADMIN_KEYS", "SEAL_KEYS", "CULT_KEYS", "EARLY_SITES", "LATE_SITES"):
            self.assertIsNotNone(node(src, name), name)
            self.assertEqual(node(mine, name), node(src, name), name)
        for p, want in ((0.009, "DRIFT"), (0.0371, "weak"), (0.05, "FLAT/null"), (0.0718, "FLAT/null")):
            self.assertEqual(self.mod.r458_label(p), want, p)

    def test_r458_facts_and_reading_read_the_source_lines(self):
        check = (self.mod.check_lines(self.mod.R458_FACTS) + self.mod.check_lines(self.mod.R458_READING)
                 + self.mod.check_lines(self.mod.R458_TABLE_LITERALS))
        self.assertEqual(len(check), 13)
        self.assertTrue(check and all(c["matches"] for c in check), [c for c in check if not c["matches"]])
        self.assertEqual(self.data["c16"]["lines_check"], check)

    def test_r458_other_rows(self):
        """The other rows of R458's table on the three base runs: the reader finds each line and gives None for a
        line that is not there; the baseline's and R741's rows are pinned (the current layer's with the other pins);
        the labels do not differ between the three corpora; and the detail that the table prints for the KU-RO
        presence row is the baseline's rates, a literal that R458 prints on every corpus."""
        f = self.mod.r458_other_rows
        self.assertTrue(all(v is None for v in f("no such table").values()))
        text = ("  EARLY-tablet   tablets=  47  with-KU-RO=  1 (  2.1%)  KU-RO occ=   1\n"
                "  LATE-tablet    tablets= 353  with-KU-RO= 26 (  7.4%)  KU-RO occ=  29\n"
                "  EARLY-LATE KU-RO-presence rate diff = -5.2 pp  z=-1.34  p=0.1788  Cohen-h=-0.26\n"
                "  B. opener vocab (tablet)      | FLAT/null     | chi2=2.7 dof=2 p=0.2622\n"
                "  B. KU-RO presence rate (tab)  | FLAT/null     | rate 2.0% E vs 10.3% L, perm p~0.10 (NS)\n"
                "  B. divider density (tablet)   | DRIFT         | KS D=0.769 p=3.15e-07\n"
                "     -> survives place test?    | PARTLY        | HT-vs-KH KS D=0.377 p=0.0022 (late sites)\n")
        got = f(text)
        self.assertEqual((got["opener"], got["closer"], got["kuro_presence"], got["divider"]),
                         (["FLAT/null", "0.2622"], None, ["FLAT/null"], ["DRIFT", "0.769", "3.15e-07"]))
        self.assertEqual(got["kuro_presence_computed"], {"early": [1, 47], "late": [26, 353], "p": 0.1788})
        self.assertEqual(got["divider_ht_vs_kh"], {"ks_d": 0.377, "p": 0.0022})
        rows = {k: x["other_rows"] for k, x in self.data["c16"]["corpora"].items()}
        self.assertEqual(rows["baseline"], {
            "opener": ["FLAT/null", "0.2041"], "closer": ["FLAT/null", "0.2639"], "kuro_presence": ["FLAT/null"],
            "divider": ["DRIFT", "0.808", "<1e-12"],
            "kuro_presence_computed": {"early": [1, 49], "late": [32, 311], "p": 0.0629},
            "divider_ht_vs_kh": {"ks_d": 0.393, "p": 6.29e-07}})
        self.assertEqual(rows["r741"], {
            "opener": ["FLAT/null", "0.2457"], "closer": ["FLAT/null", "0.4471"], "kuro_presence": ["FLAT/null"],
            "divider": ["DRIFT", "0.769", "3.15e-07"],
            "kuro_presence_computed": {"early": [1, 49], "late": [26, 353], "p": 0.1629},
            "divider_ht_vs_kh": {"ks_d": 0.377, "p": 0.0022}})
        for k, o in rows.items():                                     # no label of these rows moves
            self.assertEqual([o[r][0] for r in ("opener", "closer", "kuro_presence", "divider")],
                             ["FLAT/null", "FLAT/null", "FLAT/null", "DRIFT"], k)
            ku = o["kuro_presence_computed"]                          # the label is the rule on the computed p
            self.assertEqual(self.mod.r458_label(ku["p"]), o["kuro_presence"][0], k)
        ku = rows["baseline"]["kuro_presence_computed"]               # the literal detail is the baseline's rates
        self.assertEqual((round(100 * ku["early"][0] / ku["early"][1], 1),
                          round(100 * ku["late"][0] / ku["late"][1], 1)), (2.0, 10.3))
        self.assertIn("rate 2.0% E vs 10.3% L", self.mod.R458_TABLE_LITERALS["lines"][1030])
        ku = rows["current"]["kuro_presence_computed"]
        self.assertNotEqual(round(100 * ku["late"][0] / ku["late"][1], 1), 10.3)
        self.assertIs(self.data["controls"]["r458_other_rows_read"], True)

    def test_read_anew_and_the_names_set_aside(self):
        """Part (g): a new name written with '+' that stands where the baseline had another name written with '+'
        (a shared record, as many parts, a part in the same place) is a complex sign read anew and is not set aside
        as new by notation; positive and negative controls, then the report."""
        f = self.mod.read_anew
        cb = {"*307+*387": {"HT36 x": 1, "HT85a y": 1}, "GRA+K+L": {"HT1 a": 1}, "OLE+KI": {"HT2 b": 1}}
        cc = {"*307+*307": {"HT36 x": 1}, "I+GRA+PA": {"HT1 c": 1}, "VIR+[?]": {"HT36 z": 1}, "*400+A": {"ZA1 q": 1},
              "OLE+MI": {"HT9 b": 1}}
        self.assertEqual(f(sorted(cc), sorted(cb), cb, cc), {"*307+*307": "*307+*387"})
        s = self.data["signs"]
        self.assertEqual(s["read_anew"], {
            "*307+*307": "*307+*387", "*317+KI": "*316+KI", "*401+RA": "*401+RO", "*404+A": "*402+A",
            "*407+A": "*414+A", "*417+L2": "*416+L2", "GRA+*22M": "GRA+BOSm", "GRA+K+L2": "GRA+K+L",
            "GRA+L3+L3": "GRA+L4+L4"})
        plus = s["written_with_plus_or_lost_sign"]
        self.assertEqual(sorted(s["set_aside"]), sorted(set(plus) - set(s["read_anew"])))
        self.assertEqual((len(plus), len(s["read_anew"]), len(s["set_aside"])), (33, 9, 24))
        gone = {r["sign"] for r in s["gone_signs"]}
        self.assertLessEqual(set(s["read_anew"].values()), gone)            # each baseline name is one that is gone

    def test_perm_count_is_r458s_loop(self):
        """perm_count() against R458's own perm_test, imported from R458's script, on four planted pools and at
        three seeds each: the same p everywhere. On R458's real pools none of the shuffles counted ties with the
        observed statistic (five pools, 10,000 shuffles each, in a work run; a tie can occur there, where an early
        and a late tablet with the same commodity signs change places), so the comparison of R458's loop, '>=' the
        observed value less 1e-12, is held by the planted pools alone: (1) a moderate difference between the
        groups and (2) none, both of continuous values, without ties; (3) small whole numbers, where shuffles tie
        exactly; (4) the values 0.1, 0.2 and 0.3 under a statistic that adds them one by one, where the same values
        in another order give a float that differs in its last places. Three controls that are not R458's loop:
        one that shuffles a fresh copy each time (another order of shuffles) differs on every pool; one that does
        not count a tie ('>') agrees on the two pools without ties and differs on the two with them; one without
        the 1e-12 agrees wherever ties are exact and differs on the fourth pool."""
        spec = importlib.util.spec_from_file_location("r458_for_r742_test",
                                                      ROOT / "analysis" / "r458_diachronic_axis.py")
        r458 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(r458)                              # defines functions; its main() is not called

        def stat(labelled):
            e = [r.x for lab, r in labelled if lab == "EARLY"]
            late = [r.x for lab, r in labelled if lab != "EARLY"]
            return sum(e) / len(e) - sum(late) / len(late)

        def stat_one_by_one(labelled):                             # sum() of floats is compensated; this is not
            se = sl = 0.0
            ne = nl = 0
            for lab, r in labelled:
                if lab == "EARLY":
                    se, ne = se + r.x, ne + 1
                else:
                    sl, nl = sl + r.x, nl + 1
            return se / ne - sl / nl

        def pool(value):
            return [types.SimpleNamespace(period="EARLY" if i < 8 else "LATE", x=value(i)) for i in range(60)]
        rnd, rnd4 = random.Random(1), random.Random(4)
        pools = [(pool(lambda i: (0.2 if i < 8 else 0.0) + rnd.random()), stat)]
        pools.append((pool(lambda i: rnd.random()), stat))
        pools.append((pool(lambda i: float(rnd.randrange(3))), stat))                         # ties, exact
        pools.append((pool(lambda i: (0.1, 0.2, 0.3)[rnd4.randrange(3)]), stat_one_by_one))   # ties within 1e-12
        own, fresh_same, no_tie_same, no_margin_same = [], [], [], []
        for members, st in pools:
            labelled = [(r.period, r) for r in members]
            recs = [r for _, r in labelled]
            for seed in (458, 742, 7):
                obs, _mean, _sd, p = r458.perm_test(members, st, n_perm=400, seed=seed)
                ge = self.mod.perm_count(labelled, st, obs, 400, seed)
                self.assertEqual((ge + 1) / 401, p, seed)
                own.append(ge)
                rng, n = random.Random(seed), 0                      # NOT R458's loop: every shuffle from the start
                for _ in range(400):
                    labels = [lab for lab, _ in labelled]
                    rng.shuffle(labels)
                    n += abs(st(list(zip(labels, recs)))) >= abs(obs) - 1e-12
                fresh_same.append(n == ge)
                rng, gt, ge0 = random.Random(seed), 0, 0             # NOT R458's comparison: '>', and '>=' alone
                labels = [lab for lab, _ in labelled]
                for _ in range(400):
                    rng.shuffle(labels)
                    s = abs(st(list(zip(labels, recs))))
                    gt, ge0 = gt + (s > abs(obs)), ge0 + (s >= abs(obs))
                no_tie_same.append(gt == ge)
                no_margin_same.append(ge0 == ge)
        self.assertGreater(len(set(own)), 2)                        # the counts differ by pool and seed
        self.assertTrue(all(0 < c < 400 for c in own))              # no p at either end
        self.assertEqual(fresh_same, [False] * 12)                  # another order of shuffles: other counts
        self.assertEqual(no_tie_same, [True] * 6 + [False] * 6)     # '>' differs where shuffles tie
        self.assertEqual(no_margin_same, [True] * 9 + [False] * 3)  # the 1e-12 matters on the fourth pool alone

    def test_runs_and_sign_counts(self):
        """Part (h) counts its runs (three corpora, each with every early tablet left out, two sites, two controls,
        and on R741's layer the two supports); part (g)'s 37 new sign names and the 104 pieces '[?]' of the walk."""
        c16 = self.data["c16"]
        rows = {k: len(x["rows"]) for k, x in c16["corpora"].items()}
        self.assertEqual(rows, {"baseline": 54, "r741": 56, "current": 52})
        for k, x in c16["corpora"].items():
            n = x["early_tablets_by_r458s_predicates"]
            self.assertEqual(len(x["rows"]), 1 + n + 2 + 2 + (2 if k == "r741" else 0), k)
        self.assertEqual(c16["runs"], {"rows": 162, "on_the_corpora_themselves": 3, "repetitions": 10})
        sg = self.data["signs"]
        self.assertEqual((len(sg["new_signs"]), len(sg["gone_signs"])), (37, 22))
        self.assertEqual(sg["walk"]["current"]["lost_sign_piece"]["[?]"]["occ"], 104)

    def test_precision_of_r458s_p(self):
        """Part (h): R458's p comes from 10,000 permutations at one seed. The rows repeated with 400,000 are each
        corpus's own row, the two supports alone and every row within two standard errors of the line at R458's
        seed; in each run the loop at R458's seed gives R458's p (the control), which is the row's; the label is
        R458's rule on the new p, and 'on the line' is computed."""
        m = self.mod
        self.assertEqual((m.R458_SEED, m.R458_N_PERM, m.MC_LINE, m.MC_N, m.MC_SEED), (458, 10000, 0.05, 400000, 742))
        self.assertAlmostEqual(m.mc_standard_error(), 0.0021794, places=6)
        self.assertAlmostEqual(m.mc_standard_error(0.05, 400000), 0.0003446, places=6)
        c16 = self.data["c16"]
        self.assertEqual(c16["monte_carlo"], {
            "r458": {"n_perm": 10000, "seed": 458}, "line": 0.05, "standard_error_at_the_line": 0.00218,
            "precision": {"n_perm": 400000, "seed": 742, "standard_error_at_the_line": 0.00034}})
        for k, x in c16["corpora"].items():
            near = sorted(v for v, r in x["rows"].items() if r["time_perm_p"] is not None
                          and not v.startswith("control ") and abs(r["time_perm_p"] - 0.05) < 2 * m.mc_standard_error())
            self.assertEqual(x["within_two_standard_errors_of_the_line"], near, k)
            want = {v for v in x["rows"] if v == "base" or v.startswith("only ") or v in near}
            self.assertEqual(set(x["precision"]), want, k)
            for v, g in x["precision"].items():
                self.assertIs(g["loop_gives_r458s_p"], True, (k, v))
                self.assertIs(g["agrees_with_the_row"], True, (k, v))
                self.assertEqual(round(g["p_r458"], 4), x["rows"][v]["time_perm_p"], (k, v))
                self.assertEqual((g["n_perm"], g["seed"], g["n_perm_r458"], g["seed_r458"]), (400000, 742, 10000, 458))
                self.assertEqual(g["p"], (g["exceed"] + 1) / 400001, (k, v))
                self.assertEqual(g["label"], m.r458_label(g["p"]), (k, v))
                self.assertEqual(g["on_the_line"], abs(g["p"] - 0.05) < 2 * m.mc_standard_error(g["p"], 400000), (k, v))
        self.assertEqual(c16["corpora"]["baseline"]["within_two_standard_errors_of_the_line"], [])
        self.assertEqual(set(c16["corpora"]["baseline"]["precision"]), {"base"})
        self.assertIs(self.data["controls"]["c16_precision"], True)

    def test_the_eighth_moved_token(self):
        """Part (d): the count of moved tokens balances, with the token that is moved on the current layer and was
        no moved token of the baseline."""
        fate = self.data["oo_moved"]
        self.assertIs(fate["balances"], True)
        self.assertEqual(fate["moved_b"], fate["moved_a"] - fate["not_moved_on_current"]
                         + len(fate["moved_on_current_and_no_moved_token_of_the_baseline"]))
        self.assertIs(self.data["controls"]["oo_moved_balances"], True)

    def test_petras_dates_are_the_errata_modules(self):
        """Part (h) cites the first edition's dates of the Petras inscriptions from the errata module's PETRAS_DATES
        (pp. 7 and 42), not retyped; the report carries them once it has been regenerated with the citation."""
        dates = self.mod.petras_dates()
        self.assertEqual(sorted(d["page"] for d in dates), ["42", "7"])
        self.assertTrue(all("LM IB" in d["quotation"] for d in dates))
        self.assertEqual(dates, [{"source": s, "page": p, "quotation": q}
                                 for s, p, q in self.mod._errata().PETRAS_DATES])
        if "petras_dates" not in self.data["c16"]:
            self.skipTest("the report predates the citation of PETRAS_DATES; the chain regenerates it")
        self.assertEqual(self.data["c16"]["petras_dates"], dates)
        self.assertIs(self.data["controls"]["petras_dates_table"], True)

    def test_c16_controls_and_identities(self):
        """Per corpus: the controls hold; every row's label is R458's rule applied to its p; the three lists are
        computed from the rows (label differs from the base's; p differs and the label does not; nothing differs)
        and partition the early tablets left out."""
        q = ("place_chi2", "time_chi2", "time_perm_p", "label")
        for k, x in self.data["c16"]["corpora"].items():
            cx = x["controls"]
            for c in ("early_count_is_r458s", "neutral_record_moves_nothing",
                      "every_early_tablet_out_empties_the_stratum"):
                self.assertIs(cx[c], True, (k, c))
            self.assertIn(cx["base_identical_to_r712_run"], (True, None), k)
            base = x["base"]
            for v, r in x["rows"].items():
                if r["time_perm_p"] is not None:
                    self.assertEqual(r["label"], self.mod.r458_label(r["time_perm_p"]), (k, v))
            left = {v[len("without "):]: r for v, r in x["rows"].items()
                    if v.startswith("without ") and not v.startswith("without site ")}
            self.assertEqual(len(left), x["early_tablets_by_r458s_predicates"], k)
            self.assertEqual(x["early_tablets_by_r458s_predicates"], base["early_tablets"], k)
            self.assertEqual(x["label_changes_without"],
                             sorted(r for r, y in left.items() if y["label"] != base["label"]))
            self.assertEqual(x["p_moves_label_stays_without"],
                             sorted(r for r, y in left.items() if y["label"] == base["label"]
                                    and y["time_perm_p"] != base["time_perm_p"]))
            self.assertEqual(x["nothing_moves_without"], sum(all(y[c] == base[c] for c in q) for y in left.values()))
            self.assertLessEqual(len(x["label_changes_without"]) + len(x["p_moves_label_stays_without"])
                                 + x["nothing_moves_without"], len(left))
        for k in ("baseline", "r741", "current"):
            self.assertIs(self.data["controls"][f"c16_{k}"]["neutral_record_moves_nothing"], True, k)
        self.assertIs(self.data["controls"]["r458_lines_match"], True)

    def test_c16_baseline(self):
        """The baseline: the committed C16 values, and no single early tablet turns the label."""
        x = self.data["c16"]["corpora"]["baseline"]
        b = x["base"]
        self.assertEqual((b["label"], b["time_perm_p"], b["time_chi2"], b["place_chi2"]), ("FLAT/null", 0.1587, 19.78,
                                                                                         147.9))
        self.assertEqual((b["early_tablets"], b["late_tablets"], b["early_commodity_signs"]), (49, 311, 16))
        self.assertEqual(x["label_changes_without"], [])
        self.assertEqual(x["p_moves_label_stays_without"], ["PE1", "PEWs", "PEWy5", "PH(?)31a", "PH12a", "PH13a",
                                                            "PH14a", "PH15b", "PH1a", "PH1b", "PH8a", "PHWy42"])
        self.assertEqual(x["nothing_moves_without"], 37)
        self.assertEqual({v: (r["label"], r["time_perm_p"]) for v, r in x["rows"].items() if "site" in v},
                         {"without site Petras": ("FLAT/null", 0.2424), "without site Phaistos": ("FLAT/null", 0.529)})
        self.assertEqual(x["controls"]["every_early_tablet_out"],
                         {"early_tablets": 0, "early_commodity_signs": 0, "time_perm_p": 1.0, "label": "FLAT/null",
                          "error": None})

    def test_c16_r741_pins(self):
        self.assertEqual(self.data["c16"]["corpora"]["r741"]["sha256"][:8], self.mod.R741_SHA)
        for key, want in PINS_R741.items():
            self.assertEqual(_get(self.data, key), want, key)

    def test_pins_after_chain(self):
        if not PINS_AFTER_CHAIN:
            self.skipTest("the current layer's pins are filled after the chain (PINS_AFTER_CHAIN is empty)")
        for key, want in PINS_AFTER_CHAIN.items():
            self.assertEqual(_get(self.data, key), want, key)


if __name__ == "__main__":
    unittest.main()
