"""R735: PR #14's final build, step G6, adopted into the current corpus. The layer before the adoption (R734's) and its
change log rebuild byte for byte; the text moves in exactly step G6's records; the change log moves only by G6 rows and
by the step H rows R735's census names (the six rows where a token now ends with [?] and GO 2r's ]SE[ go, GO 2r's edge
mark [?]-SE[ comes, HT 97a's ]A moves from token 41 to 40); the annotations move only where R735 changes them (step G6's
records and KN Ze 44's flag), and no record loses its 'r710' key; the word census (*903-I-DU-WI and TE-NI leave, I-DU-WI
comes, all with the token structure) and R717's TY 2 check hold; the two post-hoc test layers differ from their
neighbours in exactly the records of their kind; R525's inputs under R525's committed parser and R733's parser L move in
exactly HT 97a, PH 28b and HT 96a, and R733's guard refuses R732's layer; no held-out sign-reader gold moves and PYR Wc
4's *829 is the one gold sign new in a G6 record; every reader of the current corpus is accounted for, R734's adoption
stops with a message, and the snapshot of the values before this round reproduces from git and is R734's state. The
adoption's report (reports/r735/current_corpus_adoption.json) must exist and its results file must be the real
transcript, not a placeholder; the recorded KU-RO / KI-RO outcomes, R711-R714 values, R714's mark and its
check under parser L, R727's re-run, the rescoring and the sources of the moves must agree with the committed reports,
and none of the scripts run on the current corpus may name translatedWords. The sandbox, R699, R727 and parser-L probe
runs are not repeated here. The run's recorded values are asserted (post hoc): R711's verdict holds and no
current-corpus label moves, while seed-0 p-values and powers move in R687, R689, R692, R694, R695, R698, R704, R705
(power 0.7 -> 0.65) and R706 (D3 power 1.0, the baseline's, -> 0.97), R705's lexicon counts 594 / 853 -> 593 / 852 and
R703's diagnostic keeps its labels and L4 pairs; R712's verdict holds, seven claims move and one status, C15's (HOLDS ->
HOLDS_MOVED, with the lost signs), and D1, D2 and D5 move; no R713 re-run moves; R714 keeps its 136 results that hold,
its downgraded list and its one mark, R525's, and R559 joins its corrected rounds through C15; R699 stays INDETERMINATE
(198 elements, p 0.151) on the four layers, as in R711's run; under parser L no call of R525's tests moves (H2 at
1,000,000 shuffles), C22 holds on both layers, and H2 on R734's layer (47 tablets, observed mean 0.6656949433545178) is
R733's registered result; no KU-RO / KI-RO outcome moves (R533's and R558's results files move by 36 and 30 lines);
R727 keeps its verdicts against its registered report and R734's re-run, against which no rate moves and its Linear A
words go 1,335 -> 1,337 on 139 pairs; no held-out gold moves, every reader scores as before, and PYR Wc 4's *829 is a
class of neither reader; 23 consumers, none unclassified.
Since R737 added step G7, R735's own layer is R710's build without R737 (it rebuilds byte for byte), its R711-R714
values and manifest are those R737 found before regenerating them (reports/r737/before_r737.json), and the scripts that
R736 and R737 added are classified by R737's adoption round (R738's by R738's, R739's and R740's by
R740's, R741's by R741's)."""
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
REPORT = ROOT / "reports" / "r735"
ADOPTION = REPORT / "current_corpus_adoption.json"
TOOL = ROOT / "tools" / "signreader"
LOST_SIGNS = ["ARKH4a", "GO2r", "HT72", "IOZa11", "IOZa2", "SYZa1", "SYZa12", "SYZa8", "ZA6a"]
TOKEN_STRUCTURE = ["HT96a", "HT97a", "MA1a", "MI2", "PH28b", "PYRWc4"]
GLYPH_STRINGS = ["APZa2", "MA4b"]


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


class R735CurrentCorpusAdoption(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r735_adoption_test", "analysis/r735_current_corpus_adoption.py")
        cls.r710 = _load("r710_for_r735_adoption_test", "analysis/r710_current_corpus.py")
        cls.prev = json.loads((REPORT / "before_r735.json").read_text(encoding="utf-8"))
        cls.prev737 = json.loads((ROOT / "reports" / "r737" / "before_r737.json").read_text(encoding="utf-8"))
        cls.data = json.loads(ADOPTION.read_text(encoding="utf-8"))     # the adoption has run: its report is committed
        _, cls.before, cls.before_log, *_ = cls.r710.build(with_r735=False)
        _, cls.after, cls.after_log, *_ = cls.r710.build(with_r737=False)          # R735's layer (R737 came later)
        cls.inv = cls.mod.invariants(cls.before, cls.after, cls.before_log, cls.after_log, cls.r710.r735)

    def need_report(self):
        self.assertIsNotNone(self.data)

    def test_pre_r735_layer_and_change_log_rebuild_byte_for_byte(self):
        """R734's layer and change log rebuild byte for byte from R710 without R735 (build(with_r735=False)): the
        sha256s the adoption pins are those of the layer and change log committed at 7e2cebc (before_r735.json), of the
        layer R734's adoption and R734's errata module recorded, and of the report."""
        text = self.mod.layer_text(self.before).encode("utf-8")
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.mod.PRE_R735_SHA)
        log = self.mod.log_text(self.before_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), self.mod.PRE_R735_LOG_SHA)
        self.assertEqual(self.prev["layer"]["sha256"], self.mod.PRE_R735_SHA)
        self.assertEqual(self.prev["layer"]["changelog_sha256"], self.mod.PRE_R735_LOG_SHA)
        r734 = json.loads((ROOT / "reports" / "r734" / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        self.assertEqual(r734["layer_sha256"]["current"], self.mod.PRE_R735_SHA)      # R734's layer, as R734 recorded it
        errata = json.loads((ROOT / "reports" / "r734" / "corrigenda_duplicates_errata.json").read_text(encoding="utf-8"))
        self.assertEqual(errata["layer"]["sha256"], self.mod.PRE_R735_SHA)
        self.assertEqual((self.data["layer_sha256"]["pre_r735"], self.data["changelog_sha256"]["pre_r735"]),
                         (self.mod.PRE_R735_SHA, self.mod.PRE_R735_LOG_SHA))

    def test_text_annotations_and_change_log_move_as_expected(self):
        """The text moves in exactly step G6's 17 records; G6 writes 18 rows; step H loses eight rows (ARKH 4a, GO 2r, IO
        Za 11, SY Za 1, SY Za 12, SY Za 8 and ZA 6a token 33 go, and HT 97a's ]A leaves token 41) and gains two (GO 2r's
        [?]-SE[, HT 97a's ]A at token 40): 613 -> 607 rows; the annotations move in G6's records and KN Ze 44 (its
        attribution_disputed flag), and no record loses its 'r710' key."""
        inv, r735 = self.inv, self.r710.r735
        self.assertTrue(inv["text_moves_as_expected"])
        self.assertEqual(inv["changed_records"], sorted(r735.TEXT))
        self.assertEqual(len(inv["changed_records"]), 17)
        self.assertEqual(inv["h_moved_records"], ["ARKH4a", "GO2r", "HT97a", "IOZa11", "SYZa1", "SYZa12", "SYZa8", "ZA6a"])
        self.assertTrue(inv["annotations_move_as_expected"])
        self.assertEqual(inv["annotated_records"], sorted(set(r735.TEXT) | {"KNZe44"}))
        log = inv["changelog"]
        self.assertTrue(log["holds"])
        self.assertEqual((log["gained_by_class"], log["lost_by_class"]), ({"G6": 18, "H": 2}, {"H": 8}))
        self.assertEqual(log["h_rows_lost"], [list(x) for x in sorted(self.mod.H_ROWS_GONE)])
        self.assertEqual(log["h_rows_gained"], [list(x) for x in sorted(self.mod.H_ROWS_ADDED)])
        self.assertEqual(self.prev["layer"]["corrections"]["H"] - 8 + 2, 607)
        self.assertEqual(inv["r710_key_dropped"], [])
        step_h = json.loads((REPORT / "pr14_final_errata.json").read_text(encoding="utf-8"))["step_h"]
        self.assertEqual(sorted([(r, f"token {i}") for r, i, *_ in step_h["gone"]]          # R735's census agrees
                                + [(r, f"token {i}") for r, _, _, i, _ in step_h["moved"]]),
                         sorted(self.mod.H_ROWS_GONE))
        self.assertEqual(sorted([(r, f"token {i}") for r, i, *_ in step_h["added"]]
                                + [(r, f"token {j}") for r, _, _, _, j in step_h["moved"]]),
                         sorted(self.mod.H_ROWS_ADDED))
        self.assertEqual(self.data["invariants"], json.loads(json.dumps(inv)))

    def test_word_census_and_r717(self):
        """Words 594 / 853 -> 593 / 852 under the standard damage filter and under R705's lexicon (recomputed: MA 1a's
        *903-I-DU-WI becomes I-DU-WI and HT 96a's TE-NI leaves, both with the token structure; R735-13's tokens carry
        [?] or step H's marks before and after); each moved word's records are the ones whose R735 form alone moves its
        count, with that count (recomputed: MA 1a gives *903-I-DU-WI 0 and I-DU-WI 1, HT 96a gives TE-NI 0); R735's
        errata report counts the same, and so do R711's own R705 runs on the layer before R735 (the snapshot) and on
        the new layer (R711's committed report); R717's TY 2 check holds."""
        wc = self.mod.word_census(self.before, self.after)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"]), ([594, 593], [853, 852]), name)
            self.assertEqual((wc[name]["types_lost"], wc[name]["types_gained"]), (["*903-I-DU-WI", "TE-NI"], ["I-DU-WI"]),
                             name)
            self.assertEqual(wc[name]["tokens_moved"], {"*903-I-DU-WI": [1, 0], "I-DU-WI": [0, 1], "TE-NI": [1, 0]}, name)
        errata = json.loads((REPORT / "pr14_final_errata.json").read_text(encoding="utf-8"))
        self.assertEqual(errata["word_census"], wc)
        self.assertTrue(self.mod.r717_ty2(self.after)["holds"])
        texts = self.mod.test_layers(self.before, self.after, self.r710.r735)
        lays = {"pre_r735": self.before, **{t: json.loads(x) for t, x in texts.items()}, "current": self.after}
        steps = {}
        for name in ("standard", "r705"):
            for t in wc[name]["tokens_moved"]:
                vals = [self.mod.word_counts(lays[tag])[name].get(t, 0) for tag in self.mod.PATH]
                steps[(name, t)] = (vals, self.mod.steps_of_move(*vals))
        for name in ("standard", "r705"):
            self.assertEqual(steps[(name, "*903-I-DU-WI")], ([1, 1, 0, 0], "token structure"), name)
            self.assertEqual(steps[(name, "I-DU-WI")], ([0, 0, 1, 1], "token structure"), name)
            self.assertEqual(steps[(name, "TE-NI")], ([1, 1, 0, 0], "token structure"), name)
        self.assertEqual(self.data["word_census"], wc)
        self.assertEqual(self.data["r717_ty2"]["current"], self.mod.r717_ty2(self.after))
        k = self.mod.kinds(self.r710.r735)
        for name in ("standard", "r705"):
            for t, rid, n in (("*903-I-DU-WI", "MA1a", 0), ("I-DU-WI", "MA1a", 1), ("TE-NI", "HT96a", 0)):
                s = self.data["sources_of_moves"]["words"][name][t]
                self.assertEqual((s["values"], s["steps"]), steps[(name, t)], (name, t))
                self.assertEqual(s["records"], {rid: n}, (name, t))   # the count with that record alone in R735's form
                rids = k.get(s["steps"], sorted(self.r710.r735.TEXT))  # the step's records, as the adoption reads them
                got = self.mod.by_record(lambda lay, name=name: self.mod.word_counts(lay)[name], self.before,
                                         self.after, rids, lambda v, t=t: v.get(t, 0))
                self.assertEqual(got, s["records"], (name, t))
        lex = self.data["r711"]["r705_lexicon_current"]              # R711's own R705 runs on the two layers agree
        self.assertEqual([[x["LA_types"], x["LA_tokens"]] for x in lex],
                         [[wc["r705"]["types"][i], wc["r705"]["tokens"][i]] for i in (0, 1)])
        self.assertEqual([self.prev["r711"]["lexicons_r705"]["current"],          # R711 as committed until R737
                          self.prev737["r711"]["lexicons_r705"]["current"]], lex)

    def test_test_layers(self):
        """Post hoc: the first test layer is R734's with step G6's nine lost-sign records, the second adds its six
        token-structure records; each differs from its neighbours in exactly those records (text and annotations), and
        the new layer differs from the second in the two glyph-string records (parsedInscription and transcription
        only) and in the annotations of records outside step G6 (KN Ze 44's flag)."""
        r735 = self.r710.r735
        k = self.mod.kinds(r735)
        self.assertEqual(k, {"lost signs": LOST_SIGNS, "token structure": TOKEN_STRUCTURE, "glyph strings": GLYPH_STRINGS})
        texts = self.mod.test_layers(self.before, self.after, r735)
        lays = [self.before, *(json.loads(texts[t]) for t in self.mod.PATH[1:3]), self.after]
        self.assertEqual(list(texts), list(self.mod.PATH[1:3]))
        differ = [sorted(r for r in a if a[r] != b[r]) for a, b in zip(lays, lays[1:])]
        self.assertEqual(differ[0], k["lost signs"])
        self.assertEqual(differ[1], k["token structure"])
        text_differ = sorted(r for r in lays[2] if self.mod.content(lays[2][r]) != self.mod.content(self.after[r]))
        self.assertEqual(text_differ, k["glyph strings"])
        for rid in text_differ:
            self.assertEqual(sorted(f for f in set(lays[2][rid]) | set(self.after[rid])
                                    if f != "r710" and lays[2][rid].get(f) != self.after[rid].get(f)),
                             ["parsedInscription"] if rid == "APZa2" else ["transcription"], rid)
        rest = set(differ[2]) - set(k["glyph strings"])
        self.assertFalse(rest & set(r735.TEXT))
        self.assertEqual(sorted(rest), ["KNZe44"])
        self.assertTrue(rest <= set(r735.OPEN_VARIANTS) | set(r735.FLAGS))
        s = self.data["sources_of_moves"]
        self.assertEqual((s["path"], s["steps"]), (list(self.mod.PATH), list(self.mod.STEPS)))
        for tag in self.mod.PATH[1:3]:
            self.assertEqual(hashlib.sha256(texts[tag].encode("utf-8")).hexdigest(), s["layers_sha256"][tag], tag)
        self.assertEqual(self.data["kinds"], k)

    def _r733(self):
        return _load("r733_for_r735_adoption_test", self.mod.R733)

    def test_r525_inputs_under_r733s_parsers(self):
        """R714's mark, on the new layer: R525's inputs (R733's load_r525 and pools_of) move in exactly HT 97a and PH 28b
        (H1: with the token lines as the editions' rows HT 97a's .6 gives the entries DE-[?] 3 and ]A 5, and parser L,
        which reads DE-[?]'s line as damaged, keeps the 5 alone; PH 28b's four numerals enter) and HT 96a (H2 and the
        hoisted control: TE apart from NI, the fig sign), under R525's committed parser and under parser L; H4 and H3
        do not move. R733's guard refuses R732's layer, one of its registered targets, under any other name."""
        r733 = self._r733()
        layers = {"pre_r735": self.before, "current": self.after}
        shas = {t: hashlib.sha256(self.mod.layer_text(x).encode("utf-8")).hexdigest() for t, x in layers.items()}
        self.assertEqual(shas["pre_r735"], self.mod.PRE_R735_SHA)
        try:
            mods = {p: r733.load_r525(p) for p in self.mod.R525_PARSERS}
        except (OSError, subprocess.CalledProcessError, r733.GateFailure):
            self.skipTest("R525's pinned blob is not in the git object database")
        moved = {}
        for p in self.mod.R525_PARSERS:
            inp = {t: self.mod.r525_inputs(r733, mods[p], t, x, shas[t]) for t, x in layers.items()}
            moved[p] = self.mod.inputs_moved(inp["pre_r735"], inp["current"])
        units = {"original": {"H1": [196, 197], "H2": [47, 48], "H2_hoisted": [66, 66], "H4": [15, 15], "H3": [7, 7]},
                 "L": {"H1": [192, 193], "H2": [47, 48], "H2_hoisted": [65, 65], "H4": [13, 13], "H3": [7, 7]}}
        for p in self.mod.R525_PARSERS:
            mv = moved[p]
            self.assertEqual({t: mv[t]["units"] for t in self.mod.R525_TESTS}, units[p], p)
            self.assertEqual({t: sorted(mv[t]["moved"]) for t in self.mod.R525_TESTS},
                             {"H1": ["HT97a", "PH28b"], "H2": ["HT96a"], "H2_hoisted": ["HT96a"], "H4": [], "H3": []}, p)
            self.assertEqual([mv[t]["pool_equal"] for t in ("H4", "H3")], [True, True], p)
            self.assertEqual(mv["H1"]["moved"]["PH28b"], [None, [102.0, 2.0, 6.0, 6.0]], p)
            self.assertEqual(mv["H2"]["moved"]["HT96a"], [None, ["GRA", "NI", "NI"]], p)
            self.assertEqual(mv["n_admin"][0], mv["n_admin"][1], p)
        before, after = moved["L"]["H1"]["moved"]["HT97a"]
        self.assertEqual(after, before + [5.0])                          # L: the 3 stands on the damaged DE-[?] line
        before, after = moved["original"]["H1"]["moved"]["HT97a"]
        self.assertEqual(after, before + [3.0, 5.0])
        _, r732_layer, *_ = self.r710.build(with_r734=False)              # R732's layer: one of R733's targets
        r732_sha = hashlib.sha256(self.mod.layer_text(r732_layer).encode("utf-8")).hexdigest()
        self.assertEqual(r732_sha, r733.LAYERS["r732"]["sha256"])
        with self.assertRaises(SystemExit):
            self.mod.r525_inputs(r733, mods["L"], "pre_r735", r732_layer, r732_sha)
        rec = self.data["r525_parser_l"]
        self.assertEqual(rec["inputs_moved"], json.loads(json.dumps(moved)))
        self.assertEqual(rec["layers_sha256"], shas)

    def test_r525_parser_l_recorded(self):
        """The recorded check of R714's mark under parser L: each test's calls, label and branch are R733's rules applied
        to its recorded result; it ran at R525's own count or, where a call was not decided on one of the layers, at
        R733's registered count on both, with R733's fresh seeds; C22's status on each layer is R733's over every
        combination of the calls; R733's registered statuses are its report's; a test at the registered count is
        compared with R733's registered result on R732's layer, and on a layer where its pool has R732's units and
        observed mean (H2's on R734's layer) it reproduces that result exactly (a control of R733's engine and seeds,
        not of R525's tests); and the premise of R714's mark (C22 holds under L) holds on the new layer (otherwise the
        mark's note no longer carries to the layer it marks: the user's call). The run's values: H1, H4 and H3 at
        R525's own counts (20,000, 20,000, 50,000) and H2 escalated to 1,000,000; on both layers the calls are R733's
        registered calls under L on R732's layer (H1 REJECTED, H2 SUPPORTED, H4 and H3 UNDETERMINED) and C22 HOLDS;
        H1's effect is 0.0426 on R734's layer and 0.0415 on the new layer, H2's p 0.0088 and 0.0066, H4's p 0.046 on
        both; H2 on R734's layer (47 tablets, observed mean 0.6656949433545178) is the one such control, and on the new
        layer, where HT 96a enters (48 tablets), it is not R733's result."""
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
        # the control of engine and seeds (not of R525's tests): H2's pool under L on R734's layer is R732's (47
        # tablets, R733's observed mean), and its run at the registered count is R733's registered result; on the new
        # layer HT 96a enters (48 tablets)
        self.assertEqual(controls, [("H2", "pre_r735")])
        h2 = rec["probes"]["H2"]
        self.assertEqual((h2["pre_r735"]["n_units"], h2["pre_r735"]["obs_mean"], h2["current"]["n_units"]),
                         (47, 0.6656949433545178, 48))
        self.assertEqual(rec["equal_to_r733_registered_on_r732"], {"H2": {"pre_r735": True, "current": False}})
        for tag in self.mod.R525_LAYERS:
            self.assertEqual(rec["c22_under_L"][tag], r733.decided(r733.c22_statuses(
                {t: rec["probes"][t][tag]["calls"] for t in r733.COMMITTED_LABELS})), tag)
            self.assertEqual({t: rec["probes"][t][tag]["calls"] for t in r733.LABELLED},     # no call moves: R733's
                             rec["r733_registered"]["calls_L_on_r732"], tag)                 # registered ones, on both
        self.assertEqual((rep["round"], rep["mode"]), ("R733", "registered"))          # R733's registered run
        self.assertEqual(rec["r733_registered"], {"verdict": rep["verdict"], "L": rep["label_statuses"]["L"],
                                                  "calls_L_on_r732": rep["states"]["r732"]["L"]["calls"]})
        self.assertEqual(rec["r733_registered"],
                         {"verdict": "NOTATION_ARTEFACT", "L": {"r731": "HOLDS", "r732": "HOLDS"},
                          "calls_L_on_r732": {"H1": ["REJECTED"], "H2": ["SUPPORTED"], "H4": ["UNDETERMINED"],
                                              "H3": ["UNDETERMINED"]}})
        self.assertEqual(rec["nperm"], {"H1": 20000, "H2": 1000000, "H4": 20000, "H3": 50000})     # H2 escalated
        self.assertEqual({t: [v[tag]["n_units"] for tag in self.mod.R525_LAYERS] for t, v in rec["probes"].items()},
                         {"H1": [192, 193], "H2": [47, 48], "H4": [13, 13], "H3": [7, 7]})
        self.assertEqual(rec["c22_under_L"], {"pre_r735": "HOLDS", "current": "HOLDS"})
        # each test's effect (observed minus null mean) and p on R734's layer and the new layer, as the docs quote them
        self.assertEqual({t: [(round(v[tag]["obs_mean"] - v[tag]["null_mean"], 4), round(v[tag]["p"], 4))
                              for tag in self.mod.R525_LAYERS] for t, v in rec["probes"].items()},
                         {"H1": [(0.0426, 0.0), (0.0415, 0.0001)], "H2": [(0.1246, 0.0088), (0.1289, 0.0066)],
                          "H4": [(0.119, 0.0458), (0.119, 0.0458)], "H3": [(-0.0014, 0.5212), (-0.0014, 0.5212)]})
        self.assertEqual(rec["mark_premise_holds"], rec["c22_under_L"]["current"] == "HOLDS")
        self.assertTrue(rec["mark_premise_holds"], "C22 does not hold under parser L on the new layer: R714's mark "
                                                   "rests on R733's verdict, and whether it stays is the user's call")

    def test_sign_reader_gold(self):
        """No held-out document's gold moves (no step G6 record is held out; recomputed with tools/signreader/scoring.py
        on tools/signreader/config.py's held-out documents); the gold moves in three G6 records: HT 96a's words lose
        TE-NI and MA 1a's *903-I-DU-WI becomes I-DU-WI (their signs and numerals stay), and PYR Wc 4's signs gain *829,
        the one gold sign that is new; the report records the same."""
        sc, cfg = _signreader("scoring"), _signreader("config")
        r735 = self.r710.r735
        self.assertEqual(sorted(set(r735.TEXT) & set(cfg.HELDOUT_DOCS)), [])
        self.assertEqual([d for d in cfg.HELDOUT_DOCS
                          if sc.gold_tokens(d, self.before) != sc.gold_tokens(d, self.after)], [])
        gold = {d: [[list(x) for x in sc.gold_tokens(d, lay)] for lay in (self.before, self.after)]
                for d in sorted(r735.TEXT)}
        new = {d: sorted(set(g[1][0]) - set(g[0][0])) for d, g in gold.items()}
        self.assertEqual({d: s for d, s in new.items() if s}, {"PYRWc4": ["*829"]})
        moved = {d: g for d, g in gold.items() if g[0] != g[1]}
        shape = {d: [[x == y for x, y in zip(a, b)], sorted(set(a[2]) - set(b[2])), sorted(set(b[2]) - set(a[2]))]
                 for d, (a, b) in moved.items()}           # [signs, numerals, words equal?], words lost, words gained
        self.assertEqual(shape, {"HT96a": [[True, True, False], ["TE-NI"], []],
                                 "MA1a": [[True, True, False], ["*903-I-DU-WI"], ["I-DU-WI"]],
                                 "PYRWc4": [[False, True, True], [], []]})
        self.assertEqual(moved["PYRWc4"][1][0], moved["PYRWc4"][0][0] + ["*829"])      # side b's logogram, added
        resc = self.data["rescore"]
        self.assertEqual({d: [g["pre_r735"], g["current"]] for d, g in resc["g6_gold"].items()},
                         {d: g for d, g in gold.items() if g[0] != g[1]})
        self.assertEqual(resc["g6_new_gold_signs"], {"PYRWc4": ["*829"]})
        self.assertFalse(any(g["held_out"] for g in resc["g6_gold"].values()))

    def test_every_reader_of_the_current_corpus_is_accounted_for(self):
        """23 tracked scripts named the current corpus when R735 ran (R734's 21 and R735's two), every one of them
        classified (R733's script among them, which reads no current corpus); R734's two are reclassified (its errata
        module is not re-run after R735, its adoption stops with a message), and the report records the same. The
        scripts that R736 to R741 added are classified by R737's, R738's, R740's and R741's adoption rounds and taken
        out of the scan here."""
        cons = self.mod.consumers()
        r737 = _load("r737_adoption_for_r735_test", "analysis/r737_current_corpus_adoption.py")
        r738 = _load("r738_adoption_for_r735_test", "analysis/r738_current_corpus_adoption.py")
        r740 = _load("r740_adoption_for_r735_test", "analysis/r740_current_corpus_adoption.py")
        r741 = _load("r741_adoption_for_r735_test", "analysis/r741_current_corpus_adoption.py")
        later = ((set(r737.CONSUMERS) | set(r738.CONSUMERS) | set(r740.CONSUMERS) | set(r741.CONSUMERS))
                 - set(self.mod.CONSUMERS))
        self.assertEqual(sorted(later), ["analysis/r736_younger_bullets_census.py",
                                         "analysis/r737_current_corpus_adoption.py",
                                         "analysis/r737_younger_census_errata.py",
                                         "analysis/r738_current_corpus_adoption.py",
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
        self.assertEqual(len(cons["found"]), 23)
        self.assertEqual(cons["found"], sorted(self.mod.CONSUMERS))
        r734 = _load("r734_adoption_for_r735_test", "analysis/r734_current_corpus_adoption.py")
        self.assertEqual(sorted(set(self.mod.CONSUMERS) - set(r734.CONSUMERS)),
                         ["analysis/r735_current_corpus_adoption.py", "analysis/r735_pr14_final_errata.py"])
        self.assertIn("with_r735=False", self.mod.CONSUMERS["analysis/r734_current_corpus_adoption.py"])
        self.assertIn("not re-run after R735", self.mod.CONSUMERS["analysis/r734_corrigenda_duplicates_errata.py"])
        self.assertEqual(self.data["consumers"], cons)

    def test_r734_adoption_stops_with_a_message(self):
        """R734's adoption script stops with a message before it builds anything (its layer is no longer the current
        corpus), and builds R734's layer with build(with_r735=False) where it would run (R734's change to R732's)."""
        r734 = _load("r734_adoption_stop_for_r735_test", "analysis/r734_current_corpus_adoption.py")
        self.assertEqual(r734.POST_R734_SHA, self.mod.PRE_R735_SHA)
        self.assertNotEqual(self.mod.sha(self.mod.CURRENT), r734.POST_R734_SHA)
        src = inspect.getsource(r734.main)
        stop = src.index("if sha(CURRENT) != POST_R734_SHA:")
        self.assertLess(stop, src.index("r710.build("))
        self.assertIn("raise SystemExit(", src[stop:src.index("r710.build(")])
        self.assertIn("_, after, log_after, *_ = r710.build(with_r735=False)", src)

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

    def test_snapshot_before_is_r734s_state(self):
        """The values before this round are those R734's adoption recorded after its own regeneration: R711's and R712's
        verdicts, the R712 claims it moved, R713's X2, R714's 136 results, its downgrades and its mark on R525 (refreshed
        by r734, one MARKED line), and R734's layer, change log and manifest (G5 24, H 613; open variants 196 in 146
        records; 10 resolved)."""
        p = self.prev
        r734 = json.loads((ROOT / "reports" / "r734" / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        self.assertEqual((p["r711"]["verdict"], p["r712"]["verdict"]), (r734["r711"]["verdict"][1],
                                                                        r734["r712"]["verdict"][1]))
        for cid, m in r734["r712"]["claims_moved"].items():
            self.assertEqual(p["r712"]["claims"][cid], {"status": m["status"][1], "current": m["current"][1]}, cid)
        self.assertEqual(p["r713"]["X2_current"], r734["r713"]["moved"]["X2_current"][1])
        self.assertTrue(p["r713"]["X1_retract_1_87x"])
        self.assertEqual((p["r714"]["important_results_that_hold"], p["r714"]["downgraded"]),
                         (r734["r714"]["important_results_that_hold"][1], r734["r714"]["downgraded"][1]))
        self.assertEqual((p["r714"]["corrections_refreshed_by"], p["r714"]["downgrades_marked"]),
                         ("r734", r734["r714"]["marks"]))
        self.assertEqual([x.split(" (")[0] for x in p["r714"]["marked_lines"]], ["MARKED   R525"])
        self.assertEqual((p["layer"]["sha256"], p["layer"]["manifest_text_sha256"]),
                         (r734["layer_sha256"]["current"], r734["input_hashes"]["manifest"]))
        lay = p["layer"]
        self.assertEqual((lay["corrections"]["G5"], lay["corrections"]["H"], lay["open_variants"],
                          lay["open_variant_records"], lay["resolved_variant_records"]), (24, 613, 196, 146, 10))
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
        text = (ROOT / "analysis" / "r735_current_corpus_adoption_results.txt").read_text(encoding="utf-8")
        self.assertFalse(text.lstrip().upper().startswith("PLACEHOLDER"))
        self.assertIn("R735 -- PR #14'S FINAL BUILD, STEP G6, ADOPTED INTO THE CURRENT CORPUS, AND WHAT MOVES", text)
        self.assertIn("SOURCES  (post hoc): where the moves come from.", text)
        self.assertIn("the column moves by R714's marks alone in: ", text)
        self.assertIn("R525     R714's mark, checked on the new layer", text)
        d, k, lines = self.data, self.data["kinds"], text.splitlines()
        self.assertIn(f"LAYER    step G6 adopted (the user's answers Q1 {d['answers']['Q1']}, Q2 {d['answers']['Q2']}): G6 "
                      f"{d['corrections_G6']} rows in {len(d['changed_records'])} records ({len(k['lost signs'])} lost "
                      f"signs, {len(k['token structure'])} token structure, {len(k['glyph strings'])} glyph strings); H "
                      f"{d['corrections_H_before']} -> {d['corrections_H']} ({d['withheld_h_marks'][1]} marks withheld, "
                      f"{d['withheld_h_marks'][0]} before; edge marks {d['edge_marks'][0]} -> {d['edge_marks'][1]})", lines)
        inv, log = d["invariants"], d["invariants"]["changelog"]
        self.assertIn(f"         text moves in {len(inv['changed_records'])} records (step G6's); annotations move in "
                      f"{len(inv['annotated_records'])}; records that lose their 'r710' key: "
                      f"{len(inv['r710_key_dropped'])}", lines)
        self.assertIn(f"         change log: {log['gained']} rows gained ({log['gained_by_class']}), {log['lost']} "
                      f"lost ({log['lost_by_class']}); only G6 and H rows move, the H rows as R735's census found "
                      f"them: {log['holds']}", lines)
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
        self.assertIn("         current-corpus p-values and powers that move (seed 0): "
                      + str(sorted(d["r711"]["numbers_moved"]) or "none"), lines)
        lex = d["r711"]["r705_lexicon_current"]
        self.assertIn(f"         R705 Linear A lexicon on the current corpus: {lex[0]['LA_types']} types / "
                      f"{lex[0]['LA_tokens']} tokens -> {lex[1]['LA_types']} / {lex[1]['LA_tokens']}", lines)
        pairs_same = (self.prev["r711"]["post_hoc_r703"]["pk_pairs"]
                      == self.prev737["r711"]["post_hoc_r703"]["pk_pairs"])        # R711 as committed until R737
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
                      "in: {} (refreshed by r735)".format(*rec["important_results_that_hold"], *rec["downgraded"],
                                                          rec["column_moved"] or "none"), lines)
        for m in rec["marks"]:
            self.assertIn(f"         R714 marks {m['round']}'s downgrade (R712 {m['claim']} {m['r712_status']}) as "
                          f"{m['mark']}, citing {m['marked_by']}'s registered verdict {m['verdict']} "
                          f"({m['decision']}): R714's mark, not a correction of R735's; the same mark before this "
                          f"round: {m in (self.prev['r714'].get('downgrades_marked') or [])}", lines)
        self.assertIn(f"         the column moves by R714's marks alone in: "
                      f"{rec['column_moved_by_marks_alone'] or 'none'}; with R712 / R713's values on the new layer in: "
                      f"{rec['column_moved_with_values'] or 'none'}", lines)
        self.assertIn(f"         the premise of R714's mark holds on the new layer (C22 holds under L): "
                      f"{d['r525_parser_l']['mark_premise_holds']}", lines)
        resc = d["rescore"]
        self.assertIn("RESCORE  held-out documents whose gold moves with R735: "
                      + str(sorted(resc["gold_changed"]) or "none"), lines)
        self.assertIn("         gold signs new in a step G6 record: "
                      + (", ".join(f"{doc} {', '.join(s)}" for doc, s in resc["g6_new_gold_signs"].items()) or "none")
                      + f"; a class of the readers: {resc['new_gold_signs_are_classes'] or 'class lists not present'}",
                      lines)
        self.assertIn(f"CONSUMERS of the current corpus (tracked scripts in analysis/ and tools/): "
                      f"{len(d['consumers']['found'])}; unclassified: {d['consumers']['unclassified'] or 'none'}", lines)

    def test_adoption_records(self):
        """Step G6 writes 18 rows in its 17 records (R710's change log; 9 lost signs, 6 token structure, 2 glyph strings);
        step H writes 613 -> 607 rows, with 111 marks withheld on both layers and edge marks 10 -> 11 (each recomputed
        from R710's change logs); open variants in 146 records on both layers (MI 2 already had one) and resolved
        variants in 10. The new layer and its change log are R710's build, as the manifest pinned them until R737
        (before_r737.json)."""
        self.need_report()
        r735 = self.r710.r735
        manifest = self.prev737["layer"]                       # the manifest as R735 left it, before R737
        self.assertEqual(self.data["changed_records"], self.inv["changed_records"])
        self.assertEqual(self.data["annotated_records"], self.inv["annotated_records"])
        self.assertEqual((self.data["corrections_G6"], self.data["corrections_H"]),
                         (manifest["corrections"]["G6"], manifest["corrections"]["H"]))
        self.assertEqual((self.data["corrections_G6"], self.data["corrections_H"]), (18, 607))
        self.assertEqual(self.data["corrections_H_before"], self.prev["layer"]["corrections"]["H"])      # 613
        self.assertEqual((self.data["withheld_h_marks"], self.data["edge_marks"]), ([111, 111], [10, 11]))
        g6 = [r for r in self.after_log.rows if r[1] == "G6"]                 # recomputed: R710's change log
        self.assertEqual((len(g6), sorted({r[0] for r in g6})), (self.data["corrections_G6"], sorted(r735.TEXT)))
        self.assertEqual(self.data["kinds"], self.mod.kinds(r735))
        self.assertEqual(self.data["answers"], r735.ANSWERS)
        self.assertEqual([sum(1 for r in log.rows if r[1] == "H") for log in (self.before_log, self.after_log)],
                         [self.data["corrections_H_before"], self.data["corrections_H"]])
        self.assertEqual([len(self.before_log.held), len(self.after_log.held)], self.data["withheld_h_marks"])
        self.assertEqual([sum(1 for r in log.rows if r[1] == "H" and r[6] == self.r710.r732.EDGE_REF)   # edge marks
                          for log in (self.before_log, self.after_log)], self.data["edge_marks"])
        self.assertEqual(self.data["layer_sha256"]["current"], self.mod.POST_R735_SHA)
        self.assertEqual(manifest["sha256"], self.mod.POST_R735_SHA)
        text = self.mod.layer_text(self.after).encode("utf-8")                       # R735's layer, rebuilt
        self.assertEqual(hashlib.sha256(text).hexdigest(), self.data["layer_sha256"]["current"])
        log = self.mod.log_text(self.after_log.rows).encode("utf-8")
        self.assertEqual(hashlib.sha256(log).hexdigest(), manifest["changelog_sha256"])
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]),
                         (manifest["open_variant_records"], manifest["resolved_variant_records"]))
        self.assertEqual((self.data["open_variant_records"], self.data["resolved_variant_records"]), (146, 10))
        self.assertEqual((self.prev["layer"]["open_variant_records"], self.prev["layer"]["resolved_variant_records"]),
                         (146, 10))

    def test_kuro_outcomes(self):
        """Every tracked KU-RO / KI-RO value parses on the new layer; R716's finding stands (HT 127b MISMATCH); the runs on
        the baseline and on the layer before R735 are those R734's adoption recorded on the baseline and on its new layer
        (the same scripts on the same corpora); every differing line of a results file is recorded, aligned. No outcome
        R716 tracks moves between the layer before R735 and the new layer: R397's closure 60.9 % = 14/23 (60.0 % =
        15/25 on the baseline), R459's 15/25 closing sections and HT 127b's 278 vs 292 MISMATCH (292 vs 291 NEAR-FRAC on
        the baseline), R533's medians 1.00 vs 90.25, p 0.0002 and mass ratio 0.191, R558's HT 34 KI-RO 30 (37 on the
        baseline) and its verdict (e), the same on all three corpora; R397's and R459's results files are identical,
        R533's moves by 36 lines in 26 places and R558's by 30 in 20, in figures R716 does not track."""
        self.need_report()
        runs = self.data["kuro_kiro_runs"]
        self.assertEqual(sorted(runs), sorted(self.mod.SCRIPTS))
        self.assertEqual(runs["r459"]["current"]["HT127b"][3], "MISMATCH")   # R716's finding stands
        r734 = json.loads((ROOT / "reports" / "r734" / "current_corpus_adoption.json").read_text(encoding="utf-8"))
        for rnd, v in runs.items():
            self.assertNotIn(None, v["current"].values(), rnd)                 # every tracked value is parsed
            self.assertEqual((v["baseline"], v["pre_r735"]),                   # the layer before R735 is R734's
                             (r734["kuro_kiro_runs"][rnd]["baseline"], r734["kuro_kiro_runs"][rnd]["current"]), rnd)
            self.assertEqual(v["pre_r735"], v["current"], rnd)                 # no tracked outcome moves with R735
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
        self.assertEqual(runs["r558"]["current"]["verdict_e"],
                         ["NO cross-document individual tracking. The strict repeat-debtor"])
        self.assertEqual(self.data["kuro_kiro_results_identical_pre_vs_current"],
                         {"r397": True, "r459": True, "r533": False, "r558": False})
        diff = self.data["kuro_kiro_results_diff"]
        self.assertEqual({r: (x["removed"], x["added"]) for r, x in diff.items()}, {"r533": (36, 36), "r558": (30, 30)})
        self.assertEqual({r: len(x["blocks"]) for r, x in diff.items()}, {"r533": 26, "r558": 20})       # the places
        self.assertEqual(sorted(diff), sorted(r for r, same in self.data["kuro_kiro_results_identical_pre_vs_current"]
                                              .items() if not same))
        for rnd, d in diff.items():                           # every differing line is recorded, aligned
            self.assertEqual(d["removed"], sum(len(b["before"]) for b in d["blocks"]), rnd)
            self.assertEqual(d["added"], sum(len(b["after"]) for b in d["blocks"]), rnd)
            self.assertTrue(all(b["op"] in ("replace", "insert", "delete") for b in d["blocks"]), rnd)

    def test_r711_to_r714_values_are_the_committed_ones(self):
        """R711-R714's values after the round are those the reports held until R737 regenerated them on its own layer
        (before_r737.json; regenerated on R735's layer, R714 by --refresh-corrections r735), and before it the
        snapshot's; R714 keeps its one mark, R525's, as it stood before
        this round, and the comparison of its corrections column attributes the marks to R714 and the user's decision
        of 2026-10-26, not to R735's corrections. The run's values, the moved sets recomputed from the committed reports
        against the snapshot: R711's verdict holds (CURRENT_CORPUS_RUN_FAIL) and no current-corpus label moves; seed-0
        p-values and powers move in R687, R689, R692, R694, R695, R698, R704, R705 and R706 (the values that differ
        from the baseline's: R692 19 -> 20, R706 4 -> 5), among them R705's power 0.7 -> 0.65 and R706's D3 power, the
        baseline's 1.0 before, -> 0.97; R703's diagnostic keeps its labels and its L4 pairs while some of its p-values
        move. R712's verdict holds (SYNOPSIS_REVISED: fails C10 and C22, unverified C21 and C28, stale text C04); seven
        claims move (C01 entries 931 -> 932, C07's lower bound 0.989 -> 0.988, C10 opaque 19.0 -> 19.6, C11 opaque 10.9
        -> 11.1, C14's ceilings 82.8 -> 82.2 and 93.3 -> 93.1, C15 94.5 -> 94.4, C16 time chi2 25.68 -> 25.75 with p
        0.0718, FLAT/null), one status (C15 HOLDS -> HOLDS_MOVED), and D1, D2 and D5 move. No R713 re-run moves, and its
        X1 retraction stands. R714 keeps its 136 results that hold and its downgraded list; its column moves in R458,
        R559 and R572, each with R712's values, none by the mark alone; R559 joins its corrected rounds (22 -> 23)
        through C15, R559's claim."""
        self.need_report()
        d, prev = self.data, self.prev
        r711, r712, r713, r714 = (self.prev737[x] for x in ("r711", "r712", "r713", "r714"))   # R735's, before R737
        self.assertEqual(self.data["r711"]["verdict"], [self.prev["r711"]["verdict"], r711["verdict"]])
        self.assertEqual(self.data["r712"]["verdict"], [self.prev["r712"]["verdict"], r712["verdict"]])
        self.assertEqual(self.prev737["layer"]["sha256"], self.data["layer_sha256"]["current"])
        now = r712["claims"]
        for cid, m in self.data["r712"]["claims_moved"].items():
            self.assertEqual(m["status"][1], now[cid]["status"], cid)
            self.assertEqual(m["current"][1], now[cid]["current"], cid)
            self.assertEqual(m["status"][0], self.prev["r712"]["claims"][cid]["status"], cid)
        # R711: no label moves; the moved values, recomputed from the committed report against the snapshot
        self.assertEqual(d["r711"]["verdict"], ["CURRENT_CORPUS_RUN_FAIL"] * 2)
        self.assertEqual(d["r711"]["labels_moved"], [])
        self.assertEqual(r711["labels_current"], prev["r711"]["labels_current"])
        moved711 = d["r711"]["numbers_moved"]
        for rnd, now_moved in r711["moved_p_or_power"].items():
            old = {p: b for p, _, b in prev["r711"]["moved_p_or_power"].get(rnd, [])}
            new = {p: b for p, _, b in now_moved}
            vals = {p: [old.get(p), new.get(p)] for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)}
            n = [prev["r711"]["n_moved"].get(rnd), r711["n_moved"][rnd]]
            self.assertEqual(moved711.get(rnd), {"n_moved": n, "values": vals} if vals or n[0] != n[1] else None, rnd)
        self.assertEqual(sorted(moved711), ["r687", "r689", "r692", "r694", "r695", "r698", "r704", "r705", "r706"])
        self.assertEqual({r: v["n_moved"] for r, v in moved711.items() if v["n_moved"][0] != v["n_moved"][1]},
                         {"r692": [19, 20], "r706": [4, 5]})
        self.assertEqual(moved711["r705"]["values"][".power.power"], [0.7, 0.65])
        self.assertEqual(moved711["r706"]["values"][".d3_power.power"], [None, 0.9666666666666667])         # 0.97
        baseline = {rnd: {p: a for p, a, _ in rows} for rnd, rows in r711["moved_p_or_power"].items()}
        self.assertEqual(baseline["r706"][".d3_power.power"], 1.0)   # None: R711 lists no value equal to the baseline's
        self.assertEqual(d["r711"]["r703_diagnostic_labels_equal"], [True, True])
        diag, diag_before = r711["post_hoc_r703"], prev["r711"]["post_hoc_r703"]
        self.assertEqual((diag["labels_current"], diag["pk_pairs"]),
                         (diag_before["labels_current"], diag_before["pk_pairs"]))               # its labels, L4 pairs
        self.assertNotEqual(diag["moved_p_or_power"], diag_before["moved_p_or_power"])       # some of its p-values move
        # R712: seven claims move, one in status (C15's); D1, D2 and D5 move
        self.assertEqual(d["r712"]["verdict"], ["SYNOPSIS_REVISED"] * 2)
        self.assertEqual({c: v["status"] for c, v in now.items() if not v["status"].startswith("HOLDS")},
                         {"C10": "FAILS", "C22": "FAILS", "C21": "NOT_REPRODUCED", "C28": "RUN_FAIL"})
        moved = d["r712"]["claims_moved"]
        rows = now
        self.assertEqual(sorted(c for c in rows if rows[c] != prev["r712"]["claims"].get(c)), sorted(moved))
        self.assertEqual(sorted(moved), ["C01", "C07", "C10", "C11", "C14", "C15", "C16"])
        self.assertEqual({c: [prev["r712"]["claims"][c]["status"], v["status"]] for c, v in rows.items()
                          if v["status"] != prev["r712"]["claims"][c]["status"]}, {"C15": ["HOLDS", "HOLDS_MOVED"]})
        self.assertEqual({c: m["status"] for c, m in moved.items() if m["status"][0] != m["status"][1]},
                         {"C15": ["HOLDS", "HOLDS_MOVED"]})
        values = {c: {k: [m["current"][0][k], m["current"][1][k]] for k in m["current"][0]
                      if m["current"][0][k] != m["current"][1][k]} for c, m in moved.items()}
        self.assertEqual(values, {"C01": {"entries": [931.0, 932.0]}, "C07": {"lo": [0.989, 0.988]},
                                  "C10": {"opaque": [19.0, 19.6]}, "C11": {"opaque": [10.9, 11.1]},
                                  "C14": {"ceiling_types_pct": [82.8, 82.2], "ceiling_tokens_pct": [93.3, 93.1]},
                                  "C15": {"formula_pct": [94.5, 94.4]}, "C16": {"time_chi2": [25.68, 25.75]}})
        self.assertEqual((rows["C16"]["current"]["time_perm_p"], rows["C16"]["current"]["label"]),
                         (0.0718, "FLAT/null"))
        self.assertEqual(sorted(x for x, v in r712["post_hoc"].items() if prev["r712"]["post_hoc"].get(x) != v),
                         d["r712"]["post_hoc_moved"])
        self.assertEqual(d["r712"]["post_hoc_moved"], ["D1_coverage_actual_denominators", "D2_ceiling",
                                                       "D5_lexical_universe"])
        self.assertEqual([prev["r712"]["post_hoc"]["D2_ceiling"], r712["post_hoc"]["D2_ceiling"]],
                         [{"ceiling_types_claimed": 1024, "current_type_universe": 946, "valid": False},
                          {"ceiling_types_claimed": 1017, "current_type_universe": 953, "valid": False}])
        # R713: no re-run moves, and its X1 retraction stands
        self.assertEqual(d["r713"]["moved"], {})
        self.assertEqual((r713["X1_w_findspot_0"], r713["X2_current"], r713["X3_current"]),
                         (prev["r713"]["X1_w_findspot_0"], prev["r713"]["X2_current"], prev["r713"]["X3_current"]))
        self.assertTrue(r713["X1_retract_1_87x"])
        # R714: its 136 results that hold, its downgraded list and its one mark, R525's; R559 joins the corrected rounds
        self.assertEqual(self.data["r714"]["important_results_that_hold"][1], r714["important_results_that_hold"])
        self.assertEqual(r714["corrections_refreshed_by"], "r735")
        column = r714["corrected_by_r712_r713"]
        marks = r714["downgrades_marked"]
        col = self.mod.r714_column_moves(self.prev["r714"]["corrected_by_r712_r713"], column, marks)
        rec = self.data["r714"]
        self.assertEqual((rec["column_moved"], rec["column_moved_by_marks_alone"], rec["column_moved_with_values"]),
                         (col["moved"], col["by_marks_alone"], col["with_values"]))
        self.assertEqual((rec["column_moved"], rec["column_moved_by_marks_alone"], rec["column_moved_with_values"]),
                         (["R458", "R559", "R572"], [], ["R458", "R559", "R572"]))
        self.assertEqual(rec["marks"], marks)
        self.assertEqual(marks, self.prev["r714"]["downgrades_marked"])            # the mark as R734's refresh wrote it
        self.assertTrue(rec["marks_as_before"])
        self.assertEqual([(m["round"], m["claim"], m["marked_by"], m["verdict"], m["decision"], m["source"])
                          for m in marks], [("R525", "C22", "R733", "NOTATION_ARTEFACT",
                                             "the user's decision of 2026-10-26", "reports/r733/notation_retest.json")])
        self.assertEqual([(m["r712_status"], m["mark"]) for m in marks], [("FAILS", "a notation artefact")])
        self.assertEqual(sorted(r for r, t in column.items() if marks[0]["note"] in t), ["R525"])     # R525's row alone
        self.assertEqual(self.data["sources_of_moves"]["r714_marks"],
                         [{"round": m["round"], "claim": m["claim"], "marked_by": m["marked_by"], "verdict": m["verdict"],
                           "decision": m["decision"], "source": m["source"], "steps": "none"} for m in marks])
        self.assertEqual(rec["important_results_that_hold"], [136, 136])
        self.assertEqual((r714["important_results_that_hold"], len(column)), (136, 136))
        self.assertEqual(rec["downgraded"], [prev["r714"]["downgraded"], r714["downgraded"]])
        self.assertEqual(rec["downgraded"], [["R433", "R450", "R476", "R479", "R480", "R525", "R564", "R572"]] * 2)
        self.assertEqual(sorted(set(r714["corrected_rounds"]) ^ set(prev["r714"]["corrected_rounds"])), ["R559"])
        self.assertEqual((len(prev["r714"]["corrected_rounds"]), len(r714["corrected_rounds"])), (22, 23))
        r712_now = json.loads((ROOT / "reports" / "r712" / "synopsis_recheck.json").read_text(encoding="utf-8"))
        self.assertEqual(next(r for r in r712_now["rows"] if r["id"] == "C15")["source"],     # a claim's source does
                         "r559_formulaicity_index")                                         # not move: R559, through C15
        self.assertEqual([prev["r714"]["corrected_by_r712_r713"]["R559"], column["R559"]],
                         ["", "R712 C15 holds; on the current corpus formula_pct 95.5 -> 94.4"])
        c22 = now["C22"]                         # R714 wrote the mark: R712's row is the one R733 examined
        seen = json.loads(self.mod.R733_REPORT.read_text(encoding="utf-8"))["controls"]["expected_G6_G7"]["r732"]
        self.assertEqual((c22["status"], c22["current"]), (seen["r712_status"], seen["labels"]))
        self.assertEqual(r714["marked_lines"], self.prev["r714"]["marked_lines"])
        self.assertEqual([x.split(" (")[0] for x in r714["marked_lines"]], ["MARKED   R525"])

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

    def test_sources_of_moves(self):
        """Every recorded step of a moved value is what its values give along the four layers. The run's steps: C01's
        entries, C07's lower bound and C16's time chi2 move with the token structure; C11, C14's token ceiling and C15
        (its value and its status, HOLDS -> HOLDS_MOVED) with the lost signs; C10 and C14's type ceiling with both
        (19.0 -> 19.5 -> 19.6 and 82.8 -> 82.3 -> 82.2), each claim's path ending in its values before and after R735;
        D1 and D5 with both, D5's damaged tokens dropped (627 -> 621) with the lost signs; R558's exclusions, the
        damaged ones with the lost signs and the not-PN-shape ones with the token structure; every changed line of
        R533's results file moves with the token structure, and so do 29 of R558's 30 (its exclusions line moves at
        both steps); no R712 source's run, no R713 value and no R727 repository pair moves. R699 is INDETERMINATE on
        the four layers (198 entry-initial elements, Knossos 0.288 vs mainland 0.197, difference 0.091, p 0.151; it
        runs on the layer before R735 and on the new layer, and as the two agree their values are carried to the test
        layers), as R711's committed run reads it on the new layer."""
        self.need_report()
        s = self.data["sources_of_moves"]
        self.assertEqual(sorted(s["r712_claims"]), sorted(self.data["r712"]["claims_moved"]))
        for cid, vals in s["r712_claims"].items():
            claim_ends = self.data["r712"]["claims_moved"][cid]["current"]       # the claim before and after R735
            for key, v in vals.items():
                self.assertEqual(v["steps"], self.mod.steps_of_move(*v["values"]), (cid, key))
                self.assertEqual([v["values"][0], v["values"][-1]], [claim_ends[0][key], claim_ends[1][key]],
                                 (cid, key))
        for cid, v in s["r712_status"].items():
            self.assertEqual([v["states"][0], v["states"][-1]], self.data["r712"]["claims_moved"][cid]["status"], cid)
            self.assertEqual(v["steps"], self.mod.steps_of_move(*v["states"]), cid)
        self.assertEqual(list(s["r699"]), list(self.mod.PATH))
        for pair, v in s["r727_pairs"].items():
            self.assertEqual(v["steps"], self.mod.steps_of_move(*v["present"]), pair)
        self.assertEqual({c: {k: v["steps"] for k, v in vals.items()} for c, vals in s["r712_claims"].items()},
                         {"C01": {"entries": "token structure"}, "C07": {"lo": "token structure"},
                          "C10": {"opaque": "lost signs + token structure"}, "C11": {"opaque": "lost signs"},
                          "C14": {"ceiling_tokens_pct": "lost signs",
                                  "ceiling_types_pct": "lost signs + token structure"},
                          "C15": {"formula_pct": "lost signs"}, "C16": {"time_chi2": "token structure"}})
        self.assertEqual({c: {k: v["values"] for k, v in vals.items()} for c, vals in s["r712_claims"].items()},
                         {"C01": {"entries": [931.0, 931.0, 932.0, 932.0]}, "C07": {"lo": [0.989, 0.989, 0.988, 0.988]},
                          "C10": {"opaque": [19.0, 19.5, 19.6, 19.6]}, "C11": {"opaque": [10.9, 11.1, 11.1, 11.1]},
                          "C14": {"ceiling_tokens_pct": [93.3, 93.1, 93.1, 93.1],
                                  "ceiling_types_pct": [82.8, 82.3, 82.2, 82.2]},
                          "C15": {"formula_pct": [94.5, 94.4, 94.4, 94.4]},
                          "C16": {"time_chi2": [25.68, 25.68, 25.75, 25.75]}})        # along the four layers
        self.assertEqual((s["r712_status"], s["r712_runs"], s["r713_X2"], s["r727_pairs"]),
                         ({"C15": {"states": ["HOLDS", "HOLDS_MOVED", "HOLDS_MOVED", "HOLDS_MOVED"],
                                   "steps": "lost signs"}}, {}, None, {}))
        ends = (self.prev["r712"]["post_hoc"], self.prev737["r712"]["post_hoc"])    # before R735 and as R735 left it
        self.assertEqual([s["r712_D1"][0], s["r712_D1"][-1]], [p["D1_coverage_actual_denominators"] for p in ends])
        self.assertEqual([s["r712_D5"][0], s["r712_D5"][-1]], [p["D5_lexical_universe"]["current"] for p in ends])
        d1 = ("read", "function", "opaque", "total")
        self.assertEqual([[tuple(x[k][f] for f in d1) for k in ("types", "tokens")] for x in s["r712_D1"]],
                         [[(84, 627, 235, 946), (567, 2024, 393, 2984)], [(84, 627, 241, 952), (567, 2024, 398, 2989)],
                          [(84, 627, 242, 953), (567, 2026, 399, 2992)], [(84, 627, 242, 953), (567, 2026, 399, 2992)]])
        self.assertEqual([self.mod.field_steps(d1, *(x[k] for x in s["r712_D1"])) for k in ("types", "tokens")],
                         ["opaque lost signs + token structure, total lost signs + token structure",
                          "function token structure, opaque lost signs + token structure, total lost signs + token "
                          "structure"])
        d5 = ("lexical_tokens", "types", "damaged_lexical_dropped")
        self.assertEqual([tuple(x[f] for f in d5) for x in s["r712_D5"]],
                         [(2984, 946, 627), (2989, 952, 621), (2992, 953, 621), (2992, 953, 621)])
        self.assertEqual(self.mod.field_steps(d5, *s["r712_D5"]),
                         "lexical_tokens lost signs + token structure, types lost signs + token structure, "
                         "damaged_lexical_dropped lost signs")
        self.assertEqual([[x[f] for f in self.mod.R558_FIELDS] for x in s["r558_exclusions"]],
                         [[437, 388, 233, 86, 56], [436, 388, 233, 86, 56], [436, 390, 233, 86, 56],
                          [436, 390, 233, 86, 56]])
        self.assertEqual(self.mod.field_steps(self.mod.R558_FIELDS, *s["r558_exclusions"]),
                         "damaged or not clean lost signs, not PN-shape token structure")
        # the changed lines of R533's and R558's results files, on each test layer: lines only in the file before R735
        # (and of those, still on the test layer), lines only in the new layer's file (and of those, already there)
        fields = ("only_before", "only_before_on_test", "only_after", "only_after_on_test")
        lines_on = {r: [[v[t][f] for f in fields] for t in self.mod.PATH[1:3]] for r, v in s["kuro_lines"].items()}
        self.assertEqual(lines_on, {"r533": [[36, 36, 36, 0], [36, 0, 36, 36]],
                                    "r558": [[30, 29, 30, 0], [30, 0, 30, 30]]})
        r699 = s["r699"]                  # R699 along the path, and as R711's committed run reads it on the new layer
        self.assertEqual(len({json.dumps(v, sort_keys=True) for v in r699.values()}), 1)
        cur = r699["current"]
        self.assertEqual((cur["label"], cur["elements"], *(round(cur[k], 3) for k in self.mod.R699_KEYS[1:])),
                         ("INDETERMINATE", 198, 0.288, 0.197, 0.091, 0.151))
        self.assertEqual(self.mod.steps_of_move(*r699.values()), "unchanged")
        r711 = self.prev737["r711"]                               # R711 as R735 left it, before R737
        self.assertEqual(r711["labels_current"]["r699"], [{"verdict": cur["label"]}])
        self.assertEqual([c for p, _, c in r711["moved_p_or_power"]["r699"] if p == ".results.entry_initial.p"],
                         [cur["p"]])
        self.assertEqual(self.prev["r711"]["labels_current"]["r699"], [{"verdict": "INDETERMINATE"}])

    def test_r727_rerun(self):
        """R727, run again on the new layer, keeps its verdicts against its registered report and R734's re-run; the arms
        that do not read the Linear A corpus reproduce in both comparisons; the recorded pairs lost and gained are the
        attributed ones; its report pins the new layer and the registered Linear A pin, and holds no Linear B glyph,
        transliteration or AB code (R727's licensing boundary). The run's values, both comparisons recomputed from the
        committed reports: the verdicts hold (A UNRELIABLE, B DEGREE_NULL_UNPOWERED, qualifier CH_LA_INTERMEDIATE);
        against the registered report three rates move and the Linear A words go 1,381 -> 1,337 on 144 -> 139
        repository pairs; against R734's re-run no rate, arm or stage C value moves, the words go 1,335 -> 1,337 and the
        pairs stay 139, none lost or gained against R734's layer."""
        self.need_report()
        cmp = self.data["r727"]
        self.assertIsNotNone(cmp)
        rep = json.loads((REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8"))
        old = json.loads(self.mod.R727_REPORT.read_text(encoding="utf-8"))
        r734 = json.loads(self.mod.R734_R727.read_text(encoding="utf-8"))
        for name, ref in (("vs_registered", old), ("vs_r734_rerun", r734)):
            c = cmp[name]
            self.assertEqual(c, self.mod.r727_compare(ref, rep), name)        # recomputed from the committed reports
            self.assertTrue(c["linear_a_free_arms_reproduce"], name)
            self.assertEqual(c["verdict_A"], [ref["verdict_A"], rep["verdict_A"]], name)
            self.assertEqual(c["verdict_B"], [ref["verdict_B"], rep["verdict_B"]], name)
            self.assertEqual(c["repo_LA_pairs"], [ref["sizes"]["benchmarks"]["repo_LA"],
                                                  rep["sizes"]["benchmarks"]["repo_LA"]], name)
            self.assertEqual((c["verdict_A"], c["verdict_B"], c["qualifiers"]),                  # R727's verdicts hold
                             (["UNRELIABLE"] * 2, ["DEGREE_NULL_UNPOWERED"] * 2, [["CH_LA_INTERMEDIATE"]] * 2), name)
        reg, last = cmp["vs_registered"], cmp["vs_r734_rerun"]
        self.assertEqual(reg["rates_moved"], {"C1_deg_fire": [0.025, 0.0375], "C2_deg_fire": [0.015, 0.05],
                                              "C2_fire_present": [0.045, 0.0625]})
        self.assertEqual(([x["words"] for x in reg["census_linear_a"]], reg["repo_LA_pairs"]),
                         ([1381, 1337], [144, 139]))
        self.assertEqual((last["rates_moved"], last["arms_moved"], last["stage_c_moved"]), ({}, {}, {}))
        self.assertEqual(([x["words"] for x in last["census_linear_a"]], last["repo_LA_pairs"]),
                         ([1335, 1337], [139, 139]))
        self.assertEqual(cmp["repo_pairs_vs_r734_layer"], {"lost": [], "gained": []})
        self.assertEqual(cmp["repo_pairs_vs_r734_layer"]["lost"] + cmp["repo_pairs_vs_r734_layer"]["gained"],
                         sorted(self.data["sources_of_moves"]["r727_pairs"]))
        self.assertEqual(rep["local_inputs"]["repository_lf"][self.mod.LA_PIN], self.mod.POST_R735_SHA)  # R735's layer
        self.assertEqual(rep["local_inputs"]["registered_linear_a_pin"],
                         old["local_inputs"]["repository_lf"][self.mod.LA_PIN])
        text = (REPORT / "r727_on_corrected_layer.json").read_text(encoding="utf-8")   # R727's licensing boundary
        self.assertIsNone(re.search("[\U00010000-\U000100FF\U00010600-\U0001077F\U00010800-\U0001083F]", text))
        self.assertIsNone(re.search(r"(?<![\w-])[a-z]{1,3}[23]?(?:-[a-z]{1,3}[23]?)+(?![\w-])", text))
        self.assertIsNone(re.search(r"\bAB\d\d\b", text))

    def test_rescore_recorded(self):
        """The held-out documents whose gold moves are recorded (none: no step G6 record is held out), every reader scores
        on the new layer as on the layer before R735 (the default reader's signs 63.5 % of 510 in photos and 83.7 % of
        528 in drawings), and the gold of every G6 record whose gold moves is recorded (HT 96a, MA 1a and PYR Wc 4),
        with whether it is held out; PYR Wc 4's *829 is a class of neither reader."""
        self.need_report()
        resc = self.data["rescore"]
        self.assertIsNotNone(resc)
        self.assertEqual(resc["gold_changed"], {})
        for d, g in resc["g6_gold"].items():
            self.assertIn(d, self.r710.r735.TEXT, d)
            self.assertNotEqual(g["pre_r735"], g["current"], d)
        for tag in self.mod.TAGS:
            self.assertEqual(resc["readers"][tag]["baseline"].keys(), resc["readers"][tag]["current"].keys(), tag)
            self.assertEqual(resc["readers"][tag]["pre_r735"], resc["readers"][tag]["current"], tag)
        self.assertEqual(resc["default_reader"]["pre_r735"], resc["default_reader"]["current"])
        self.assertEqual(sorted(resc["g6_gold"]), ["HT96a", "MA1a", "PYRWc4"])
        self.assertEqual(resc["new_gold_signs_are_classes"], {"previous": {"*829": False}, "default": {"*829": False}})
        cells = {k: resc["default_reader"]["current"]["detected+lm+wb"][k]["reader"] for k in ("photo", "drawing")}
        self.assertEqual({k: (v["sign_matches"], v["gold_signs"], round(v["sign_recall"], 3))
                          for k, v in cells.items()}, {"photo": (324, 510, 0.635), "drawing": (442, 528, 0.837)})

    def test_recorded_inputs(self):
        """The report's three input hashes (the snapshot before R735, the manifest and R735's module) are the committed
        files'."""
        self.need_report()
        self.assertEqual(sorted(self.data["input_hashes"]), ["before_r735.json", "manifest", "r735_module"])
        for name, digest in self.data["input_hashes"].items():
            if name == "manifest":                     # the manifest as R735 left it, before R737 regenerated it
                self.assertEqual(self.prev737["layer"]["manifest_text_sha256"], digest)
                continue
            path = {"before_r735.json": REPORT / "before_r735.json",
                    "r735_module": ROOT / "analysis" / "r735_pr14_final_errata.py"}[name]
            self.assertEqual(self.mod.text_sha(path), digest, name)


if __name__ == "__main__":
    unittest.main()
