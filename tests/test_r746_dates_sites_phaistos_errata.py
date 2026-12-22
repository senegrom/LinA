"""R746: the periods of R744's dating table in the field context, the sites of the records named ARKH and of ARG Zg 1,
and the text of a few records of Phaistos: step G13 as data. The module's rows are the rows of the pinned dating
table that have a period where the field is empty, read here from the table itself, and each is written or held
back; build(with_r746=False) is R743's layer and change log byte for byte, and R746 without R743 raises; each text
edit asserts the tokens it replaces and each glyph-string fragment occurs once, each row of a field outside the text
asserts the field's old value, a broken record raises and no row runs twice; a wrong list of earlier steps stops the
build; step G13 moves exactly the records of its table, each field as the table gives it, and writes one row for
each; in the records whose signs are set apart no sign is added, lost or moved; step H changes the one row and
withholds the one mark that the module names; the flags are one for each changed field and for each row that is held
back, of its kind, at the end of the record's flags, the site's before the context's, each ending with whose
decision it is, and each stands on the field as the layer has it (a written period is the pinned table's) and quotes
the head or the statement that the table read; the heads so quoted are the heads that the pinned table quotes and,
where the last state of the page is at hand, the page's own words; the field context has the same values before and
after the step (a period that is none of them is held back; the module's main() stops where its tuple of the values is
not the layer's, run here to that stop with its outputs in a temporary folder); the ten records of the Arkhanes
tablets, the six
that are written and the four whose field the site had filled, carry one open variant each, on the period; the two
inherited flags that the round replaces keep their words and gain theirs in place; the inherited open variant that
the round notes keeps its fields and gains the note once; the round's own variants are where the table puts them;
the annotation pass reproduces the layer and its guards raise; the tables' own checks raise on a planted fault; the
counts that the texts state are the layers'; the report records the module, the dating table and the layer (where
the errata module has run: after the lead's build).

The numbers and names that the round's documents state are typed in ONE table, PINS, and nowhere else in this file:
if the module's tables change (a strike of the user's), the lead refills PINS from the build. Every list of records is
taken from the module or from the pinned dating table."""
import collections
import contextlib
import copy
import csv
import hashlib
import importlib.util
import io
import json
import re
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r746" / "dates_sites_phaistos_errata.json"
RESULTS = ROOT / "analysis" / "r746_dates_sites_phaistos_errata_results.txt"
MODULE = ROOT / "analysis" / "r746_dates_sites_phaistos_errata.py"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
DATING = ROOT / "reports" / "r744" / "dating.tsv"
R743_REPORT = ROOT / "reports" / "r743" / "petras_first_edition_errata.json"
R743_LAYER = "2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208"
R743_LOG = "3bb7e176f113028cc72f43adcb7aba86976ed8433e06d5da455ae1e7d2e729b2"
DATING_SHA256 = "8963da64c1f853dcef9539c88201f9e048d6ce65e416877f448a4ce0c386c29f"      # the table's text (LF)
NL, DIV, LAC, ALT = "\n", "\U00010101", "\U0001076B", "≈"
LL, EE, JJ = "\U00010748\U00010748", "\U00010743\U00010743", "\U00010746\U00010746"    # fraction signs, as labels
THE_USERS_WORDS = "'Lina: you decide.'"       # the user's own words of 2026-12-20, and nothing else is the user's

# ============================================================= PINS: WHAT THE ROUND'S DOCUMENTS STATE, TYPED ONCE
# Refilled by the lead from the build when the module's tables change (a strike of the user's): the
# counts of the dating table's rows, the sites, the tokens of the text records before and after, the change log's
# and the annotations' totals, step H, the word census. The two hashes are filled after the build; until then the
# tests that need them are skipped.
PINS = {
    "table": {"rows": 460, "doubted": 14, "both_name_a_period": 310},
    "context_rows": 119, "context_written": 102, "context_held": 17,
    "context_written_by_value": {"LMIA": 3, "LMIB": 53, "MMII": 26, "MMIII": 18, "MMIIIB": 2},
    "context_written_by_source": {"head": 81, "section statement": 21},
    "context_held_by_ground": {"doubted_head": 3, "doubted_statement": 11, "not_a_value_of_the_field": 1,
                               "out_of_context": 2},
    # the values of the field context on R743's layer, which are its values on the new layer too: the step adds none
    "context_field_values": ["Geometric", "LBI", "LMI", "LMIA", "LMIB", "LMIIIA", "MMIA", "MMII", "MMIII", "MMIIIA",
                             "MMIIIB"],
    # the rows whose period is none of them, with the period and the ground on which the row is held back
    "periods_that_are_no_value": {"KH94": ["LMIIIC", "out_of_context"], "KH99": ["LMII", "out_of_context"],
                                  "KN49": ["MMIIA", "not_a_value_of_the_field"]},
    "context_vocabulary": {"": [328, 226], "LMIA": [20, 23], "LMIB": [1311, 1364], "MMII": [27, 53],
                           "MMIII": [10, 28], "MMIIIB": [7, 9]},
    "site_vocabulary": {"Argos": [0, 1], "Arkhalkhori": [15, 2], "Arkhanes": [0, 12]},
    "crete": 4,
    # the records of the Arkhanes tablets (the pinned table's rows of the records named ARKH): how many, how many
    # of them are written and how many the site had filled, their period, their new site, their variant's locus
    "arkhanes_tablets": {"records": 10, "written": 6, "filled_by_the_site": 4, "period": "LMIB", "site": "Arkhanes",
                         "variant_locus": "period metadata"},
    # the heads that the flags quote, and the texts held against the page (the heads, two statements, one note)
    "heads": {"entries": 44, "texts_on_the_page": 47},
    "text_records": ["PH12a", "PH13a", "PH13c", "PH9b", "PHWc46"],
    "tokens": {     # transliteratedWords on R743's layer and on the new one
        "PH12a": [["VIR+[?]-*339-HIDE+[?]", "10", LL], ["VIR+[?]", "*339", "HIDE+[?]", "10", LL]],
        "PH13a": [["HIDE+[?]-*328", LAC + EE], ["HIDE+[?]", "*328", LAC + EE]],
        "PH13c": [["]TE-ZU", EE + LAC], ["]TE", "ZU", EE + LAC]],
        "PH9b": [["*412-VS-VIN", "1", JJ], ["*412-VS", "VIN", "1", JJ]],
        "PHWc46": [["*328-E", ALT, "TI"], ["*328", "¹⁄₄"]]},
    "glosses": {"PH12a": ["VIR+[?]", "*339", "hide?", "10", LL], "PH13a": ["hide?", "*328", LAC + EE],
                "PH9b": ["*412-VS", "wine", "1", JJ]},
    "same_glyphs_in_another_division": ["PH12a", "PH13a", "PH13c", "PH9b"],   # words: the glyphs stay, the tokens move
    "rule_of_the_joins": "a_join_that_the_sources_do_not_carry",              # the module's rule for those records
    "parsed_inscription_moves": ["PH13a", "PHWc46"], "transcription_moves": ["PHWc46"],
    "g13": {"rows": 122, "records": 110,
            "by_kind": {"context_metadata": 102, "site_metadata": 13, "sign_and_fraction_set_apart": 2,
                        "signs_set_apart": 3, "signs_set_apart_break_mark_moved": 2}},
    "corrections": {"r743": [1312, 474], "r746": [1434, 502]},
    "corrections_of": {"PH13c": ["G13", "H"], "ARKH4a": ["A", "T", "G4", "G6", "G13", "H"],
                       "MA6a": ["G5", "G8", "G13"], "ARGZg1": ["G13"]},
    "annotations": {"r743": {"open_variants": 213, "open_variant_records": 161, "resolved_variants": 18,
                             "resolved_variant_records": 18, "flags": 102, "flag_records": 80},
                    "r746": {"open_variants": 228, "open_variant_records": 172, "resolved_variants": 18,
                             "resolved_variant_records": 18, "flags": 234, "flag_records": 199}},
    "annotated_records": 128,
    "flags": {"site_changed": 13, "context_changed": 102, "context_kept_empty": 17},
    "flags_replaced": {"ANZb1": "site_changed", "PH9b": "younger_later_text"},
    "variant_notes": {"PH12a": ["token 0 (the logogram group)"]},
    # the round's own open variants on the text records, by locus (those on the period of the Arkhanes tablets are
    # derived from the pinned table), and the round's total: variants, records
    "open_variants": {"PH12a": ["tokens 0-2 (the three signs: Younger's division and order)",
                                "tokens 0-1 and 4 (the tabular copy's spacing)"],
                      "PH13a": ["tokens 0-1 (the two signs)"], "PH13c": ["tokens 0-1 (the two signs)"],
                      "PH9b": ["tokens 0-1 (the vase sign and the wine sign)"]},
    "open_variants_total": [15, 14],
    "step_h": {"rows": [606, 606], "gone": [], "added": [],
               "changed": [["PH13c", 0, "TE-ZU", "]TE-ZU", "TE", "]TE"]],
               "withheld": [111, 112], "withheld_gone": [], "withheld_added": [["PH13a", 1, "*328", "*328["]]},
    "words": {"types": [593, 592], "tokens": [850, 849], "types_lost": ["*328-E"], "types_gained": []},
    "lost_signs": [[96, 76], [96, 76]],
    "glyph_strings": [[1597, 109, 15], [1598, 108, 15]], "glyph_strings_now_equal": ["PHWc46"],
    "approx_own_token": [5, 4], "approx_in_a_label": [17, 17],
    "layer_sha256": "67fd117cac23382e04a9eeb3ae0105598a2d462c541c3cf32c729d037d388d17",          # the new layer
    "changelog_sha256": "0c492ef741cd6d59420f4debe07c4afaed5aa0e572881bcc8463c9a3533663ef",      # its change log
}


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def log_text(rows):
    return "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
        "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in rows)


def layer_sha(layer):
    return hashlib.sha256((json.dumps(layer, ensure_ascii=False, indent=0) + "\n").encode("utf-8")).hexdigest()


def content(rec):
    return {k: v for k, v in rec.items() if k != "r710"}


def ann(layer, rid, key):
    return (layer[rid].get("r710") or {}).get(key, [])


def table_rows():
    """The rows of the pinned dating table, read here (not through the module)."""
    with DATING.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


class R746DatesSitesPhaistos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r746_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r746
        cls.base, cls.layer, cls.log, *_ = cls.r710.build()
        cls.pre, cls.pre_log = cls.r710.build(with_r746=False)[1:3]                # R743's layer
        cls.data = json.loads(REPORT.read_text(encoding="utf-8")) if REPORT.exists() else None
        cls.table = table_rows()
        cls.kw = dict(r729=cls.r710.r729, r730=cls.r710.r730, r731=cls.r710.r731, r732=cls.r710.r732,
                      r734=cls.r710.r734, r735=cls.r710.r735, r737=cls.r710.r737, r738=cls.r710.r738,
                      r740=cls.r710.r740, r741=cls.r710.r741, r742=cls.r710.r742, r743=cls.r710.r743)
        cls.text_records = sorted(r for r, s in cls.mod.TEXT.items() if s.get("edits"))

    def need_report(self):
        if self.data is None:
            self.skipTest("the errata module has not run yet (reports/r746/dates_sites_phaistos_errata.json is "
                          "absent: it is written in the chain, after the layer is built)")

    def whose_decision(self):
        """The three endings by which a row's ref, a flag and a variant's source say whose decision the change is:
        each tells the decision as taken on the user's side, on the lead's recommendation, and quotes the user's own
        words, which are the one sentence; the lead's own decisions say so and name the round that was so decided."""
        m = self.mod
        self.assertEqual(m._WORDS, THE_USERS_WORDS)
        for text in (m._SIDE, m._STRIKE, m._STRIKE_LEAD):
            self.assertIn("on the user's side on 2026-12-20", text)
            self.assertIn("the lead's recommendation", text)
            self.assertEqual(re.findall(r"(?<![A-Za-z])'[^']*'", text), [THE_USERS_WORDS])   # no other quotation
        self.assertTrue(m._SIDE.endswith(THE_USERS_WORDS))
        self.assertTrue(m._STRIKE.endswith("it can be struck") and m._STRIKE_LEAD.endswith("it can be struck"))
        self.assertIn(m._SIDE, m._STRIKE)
        self.assertIn(m._SIDE, m._STRIKE_LEAD)
        self.assertIn("the lead's decision of 2026-12-20", m._STRIKE_LEAD)
        self.assertNotIn("the lead's decision", m._STRIKE)

    # ------------------------------------------------------------------------------------- the dating table's rows
    def test_the_rows_are_the_pinned_tables(self):
        """CONTEXT_ROWS are the rows of R744's pinned dating table that have a period where its column of the
        layer's field is empty, read here from the table itself; on R743's layer the field of each is empty, and
        where the table and the field both name a period they agree. A row is written or held back, never both;
        every row that the table marks as doubted is held back; the counts are those the texts state."""
        m, rows = self.mod, self.table
        self.assertEqual(hashlib.sha256(DATING.read_bytes().replace(b"\r\n", b"\n")).hexdigest(), DATING_SHA256)
        self.assertEqual(m.DATING_TEXT_SHA256, DATING_SHA256)
        mix = _load("r744_mix_for_r746_errata_test", "analysis/r744_commodity_mix_by_date.py")
        self.assertEqual(mix.PINS["dating"], DATING_SHA256)                 # the table that R744's script pins
        want = [(r["record"], r["period"], r["source"], r["doubted"] == "1", r["entry"], r["find_spot"])
                for r in sorted(rows, key=lambda r: r["record"]) if r["period"] and not r["layer_context"]]
        self.assertEqual(list(m.CONTEXT_ROWS), want)
        self.assertEqual((len(rows), sum(r["doubted"] == "1" for r in rows), len(want)),
                         (PINS["table"]["rows"], PINS["table"]["doubted"], PINS["context_rows"]))
        for r in rows:                                   # the table's column is the field as R743's layer has it
            self.assertEqual(r["layer_context"], (self.pre[r["record"]].get("context") or "").strip(), r["record"])
        both = [r for r in rows if r["period"] and r["layer_context"]]
        self.assertEqual((len(both), sum(r["period"] == r["layer_context"] for r in both)),
                         (PINS["table"]["both_name_a_period"],) * 2)
        self.assertEqual(sorted(set(m.CONTEXT_WRITTEN) | set(m.CONTEXT_HELD)), sorted(r[0] for r in want))
        self.assertEqual(set(m.CONTEXT_WRITTEN) & set(m.CONTEXT_HELD), set())
        self.assertEqual((len(m.CONTEXT_WRITTEN), len(m.CONTEXT_HELD)),
                         (PINS["context_written"], PINS["context_held"]))
        doubted = {r[0] for r in want if r[3]}
        self.assertEqual(len(doubted), PINS["table"]["doubted"])           # every doubted row is among them ...
        self.assertLessEqual(doubted, set(m.CONTEXT_HELD))                 # ... and none is written
        self.assertEqual({rid: g for rid, g in m.CONTEXT_HELD.items() if g.startswith("doubted")},
                         {r[0]: "doubted_statement" if r[2] == "section statement" else "doubted_head"
                          for r in want if r[3]})
        count = collections.Counter
        self.assertEqual(dict(count(r[1] for r in m.CONTEXT_WRITTEN.values())), PINS["context_written_by_value"])
        self.assertEqual(dict(count(r[2] for r in m.CONTEXT_WRITTEN.values())), PINS["context_written_by_source"])
        self.assertEqual(dict(count(m.CONTEXT_HELD.values())), PINS["context_held_by_ground"])
        at = m.contexts_against_the_table()
        self.assertTrue(at["pinned"] and at["rows"])
        self.assertEqual(at["doubted_rows_with_a_value_in_the_field"], [])
        # a control of the module's own check: a row of another period is not the table's
        saved = m.CONTEXT_ROWS
        first = saved[0]
        m.CONTEXT_ROWS = ((first[0], "LMIIIA") + first[2:],) + saved[1:]
        try:
            self.assertFalse(m.contexts_against_the_table()["rows"])
        finally:
            m.CONTEXT_ROWS = saved
        self.assertTrue(m.contexts_against_the_table()["rows"])

    def test_r743_layer_rebuilds_byte_for_byte(self):
        self.assertEqual(layer_sha(self.pre), R743_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R743_LOG)
        self.assertEqual((self.mod.PRE_R746_SHA256, self.mod.PRE_R746_LOG_SHA256), (R743_LAYER, R743_LOG))
        r743_report = json.loads(R743_REPORT.read_text(encoding="utf-8"))
        self.assertEqual((r743_report["layer"]["sha256"], r743_report["layer"]["changelog_sha256"]),
                         (R743_LAYER, R743_LOG))                                     # R743's own report
        self.assertNotEqual(layer_sha(self.layer), R743_LAYER)
        with self.assertRaises(ValueError):                     # R746 is defined on top of R743
            self.r710.build(with_r743=False, with_r746=True)

    def test_the_layer_and_its_headline_numbers(self):
        """The change log's and the annotations' totals on both layers, as the texts state them; after the build,
        the new layer and change log by their pinned hashes."""
        self.assertEqual([len(self.pre_log.rows), len(self.pre_log.by_rec)], PINS["corrections"]["r743"])
        self.assertEqual([len(self.log.rows), len(self.log.by_rec)], PINS["corrections"]["r746"])
        counts = self.r710.r735.annotation_counts
        self.assertEqual(counts(self.pre), PINS["annotations"]["r743"])
        self.assertEqual(counts(self.layer), PINS["annotations"]["r746"])
        if PINS["layer_sha256"] is None or PINS["changelog_sha256"] is None:
            self.skipTest("PINS holds the new layer's hash and its change log's only after the lead's build")
        self.assertEqual(layer_sha(self.layer), PINS["layer_sha256"])
        self.assertEqual(hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest(),
                         PINS["changelog_sha256"])

    # ------------------------------------------------------------------------------------------------ the guards
    def test_the_guards(self):
        """A row of a field outside the text asserts the field's old value; a text edit asserts the tokens that it
        replaces, in each of the three lists; a glyph-string fragment must occur once; no row runs twice; the three
        token lists end in step, with their dividers and line breaks at the same indices."""
        m = self.mod
        for rid, spec in m.TEXT.items():
            before = self.base[rid] if spec.get("edits") else self.pre[rid]       # a text record: before step H
            self.assertEqual(m.record_guards(rid, before), [], rid)
            self.assertTrue(m.record_guards(rid, self.layer[rid]), rid)            # the step does not run twice
            done = copy.deepcopy(self.layer[rid])
            with self.assertRaises(AssertionError):
                m.apply_record(rid, done)
            for _kind, field, old, new, _ref in spec.get("metadata", []):        # a wrong old value of the field
                broken = copy.deepcopy(before)
                broken[field] = "planted"
                self.assertEqual(m.record_guards(rid, broken), [f"{rid}.{field} is not {old!r} ('planted')"], rid)
                self.assertEqual((self.pre[rid].get(field) or "", self.layer[rid][field]), (old, new), rid)
        self.assertEqual(self.text_records, PINS["text_records"])
        for rid in self.text_records:
            spec = m.TEXT[rid]
            self.assertEqual(spec["after_steps"], [], rid)        # no earlier step: edited at the baseline's indices
            for _kind, fields, i, old, _new in spec["edits"]:
                for col, f in enumerate(fields):                  # a wrong token, in each list
                    broken = copy.deepcopy(self.base[rid])
                    broken[f][i] = broken[f][i] + "x"
                    with self.assertRaises(AssertionError) as cm:
                        m.apply_record(rid, broken)
                    self.assertIn(f"{rid}.{f}[{i}:{i + len(old)}] expected", str(cm.exception), (rid, f))
            for f, reps in spec.get("strings", {}).items():       # a fragment that is not there once
                for frag, _to in reps:
                    self.assertEqual(self.base[rid][f].count(frag), 1, (rid, f))
                    for text, n in ((self.base[rid][f].replace(frag, "~"), 0), (self.base[rid][f] + frag, 2)):
                        broken = copy.deepcopy(self.base[rid])
                        broken[f] = text
                        with self.assertRaises(AssertionError) as cm:
                            m.apply_record(rid, broken)
                        self.assertIn(f"{rid}.{f}: the fragment", str(cm.exception), (rid, f))
                        self.assertIn(f"occurs {n} times", str(cm.exception), (rid, f))
            # the end of a record's edits (planted: no record of the round ends so)
            broken = copy.deepcopy(self.base[rid])
            broken["translatedWords"] = broken["translatedWords"] + ["x"]
            self.assertEqual(m.record_guards(rid, broken), [f"{rid}: the three token lists end out of step"])
            for mark, name in ((m.DIVIDER, "dividers"), (NL, "line breaks")):
                broken = copy.deepcopy(self.base[rid])
                broken["words"] = broken["words"] + [mark]
                for f in ("transliteratedWords", "translatedWords"):
                    broken[f] = broken[f] + ["x"]
                self.assertEqual(m.record_guards(rid, broken),
                                 [f"{rid}: {name} at different indices in the three token lists"])
        self.assertEqual(m.DIVIDER, DIV)

    def test_step_g13s_guards_on_the_state_before_it(self):
        """apply_r746()'s two guards for a record that no earlier step touched: it must not have been re-indexed, and
        its five text fields must still be the baseline's. Planted on the first such record of the step; the build
        of setUpClass is the run in which neither raises."""
        m = self.mod
        first = next(rid for rid in sorted(m.TEXT) if not m.TEXT[rid]["after_steps"])
        log = types.SimpleNamespace(by_rec={rid: list(s["after_steps"]) for rid, s in m.TEXT.items()},
                                    add=lambda *a: None)

        def corpus():
            return {rid: copy.deepcopy(self.pre[rid] if m.TEXT[rid]["after_steps"] else self.base[rid])
                    for rid in m.TEXT}
        self.assertEqual(self.r710.apply_r746(corpus(), self.base, log, set()), PINS["g13"]["rows"])
        with self.assertRaises(AssertionError) as cm:
            self.r710.apply_r746(corpus(), self.base, log, {first})
        self.assertEqual(str(cm.exception), f"G13 {first}: re-indexed by an earlier step")
        broken = corpus()
        broken[first]["words"] = list(broken[first]["words"]) + ["x"]
        with self.assertRaises(AssertionError) as cm:
            self.r710.apply_r746(broken, self.base, log, set())
        self.assertEqual(str(cm.exception), f"G13 {first}: ['words'] differ from the baseline before step G13")

    def test_a_wrong_after_steps_stops_the_build(self):
        r710 = _load("r710_for_r746_after_steps_test", "analysis/r710_current_corpus.py")
        text = r710.r746.TEXT
        with_steps = next(rid for rid in sorted(text) if text[rid]["after_steps"])
        without = next(rid for rid in sorted(text) if not text[rid]["after_steps"] and not text[rid].get("edits"))
        for rid, wrong in ((self.text_records[0], ["G12"]), (with_steps, []), (without, ["A"])):
            spec = text[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn(f"G13 {rid}: earlier steps", str(cm.exception), (rid, wrong))

    # --------------------------------------------------------------------------------------------------- the step
    def test_step_g13_moves_exactly_its_records(self):
        m = self.mod
        changed = sorted(r for r in self.layer if content(self.layer[r]) != content(self.pre[r]))
        self.assertEqual(changed, sorted(m.TEXT))
        self.assertEqual(len(changed), PINS["g13"]["records"])
        for rid, spec in m.TEXT.items():                       # the fields that move are those that the rows name
            moved = sorted(k for k in set(self.layer[rid]) | set(self.pre[rid]) if k != "r710"
                           and self.layer[rid].get(k) != self.pre[rid].get(k))
            fields = {x[1] for x in spec.get("metadata", [])}
            self.assertEqual(set(moved) - set(m.TEXT_FIELDS), fields, rid)
            self.assertEqual(bool(set(moved) & set(m.TEXT_FIELDS)), bool(spec.get("edits")), rid)
        rows = [r for r in self.log.rows if r[1] == "G13"]
        self.assertEqual(len(rows), PINS["g13"]["rows"])
        self.assertEqual(dict(collections.Counter(r[2] for r in rows)), PINS["g13"]["by_kind"])
        self.assertEqual(len({r[0] for r in rows}), PINS["g13"]["records"])
        declared = collections.Counter((rid, x[0], x[1]) for rid, s in m.TEXT.items() for x in s.get("metadata", []))
        self.assertEqual(collections.Counter((r[0], r[2], r[3]) for r in rows if r[2].endswith("_metadata")),
                         declared)                             # one row for each changed field, with its kind
        for r in rows:                                         # every row's ref ends with whose decision it is
            self.assertTrue(r[6].endswith(m._SIDE) or r[6].endswith(m._STRIKE_LEAD + ")"), r[0])
        self.whose_decision()
        undo, pre_undo = self.r710.r735.h_undo(self.log.rows), self.r710.r735.h_undo(self.pre_log.rows)
        edit = m.g13_edit(self.pre, self.layer, pre_undo, undo)
        self.assertTrue(edit["holds"])
        self.assertEqual(edit["records_whose_text_moves"], PINS["text_records"])
        self.assertEqual(edit["other_fields"], {r: {x[1]: [x[2], x[3]] for x in s["metadata"]}
                                                for r, s in m.TEXT.items() if s.get("metadata")})
        self.assertEqual([r for r, rec in self.layer.items() if not m.in_step(rec)], [])
        for rid, want in PINS["corrections_of"].items():
            self.assertEqual(self.layer[rid]["r710"]["corrections"], want, rid)
        # the rows of every step before G13 are R743's, in their order
        early = [r for r in self.log.rows if r[1] not in ("G13", "H")]
        self.assertEqual(early, [r for r in self.pre_log.rows if r[1] != "H"])
        self.need_report()
        self.assertEqual([list(r) for r in rows], self.data["g13_rows"])
        self.assertEqual(json.loads(json.dumps(edit)), self.data["g13_edit"])

    def test_the_text_records(self):
        """The tokens of the records whose text the step edits, on R743's layer and on the new one, typed; the
        glyphs of all but one are the same glyphs in another division; where the step sets apart signs that no
        source joins, no sign is added, lost or moved among the signs of the record (a break mark aside), and the
        labels are the old labels' signs, one for one; parsedInscription moves where a glyph or a break mark moves
        and is then the tokens' glyphs in their order, and transcription moves in one record alone; a new token's
        gloss is the gloss that R743's layer gives the label, or the label where it has none."""
        m = self.mod
        self.assertEqual(sorted(PINS["tokens"]), PINS["text_records"])
        self.assertIn(PINS["rule_of_the_joins"], m.RULES)
        apart = sorted(rid for rid in self.text_records if PINS["rule_of_the_joins"] in m.TEXT[rid]["rules"])
        self.assertEqual(apart, PINS["same_glyphs_in_another_division"])
        for rid, (before, after) in PINS["tokens"].items():
            self.assertEqual((self.pre[rid]["transliteratedWords"], self.layer[rid]["transliteratedWords"]),
                             (before, after), rid)
            self.assertEqual(len(self.layer[rid]["words"]), len(after), rid)
            same = sorted("".join(self.pre[rid]["words"])) == sorted("".join(self.layer[rid]["words"]))
            self.assertEqual(same, rid in PINS["same_glyphs_in_another_division"], rid)
            signs = [[c for c in "".join(lay[rid]["words"]) if c != LAC] for lay in (self.pre, self.layer)]
            self.assertEqual(signs[0] == signs[1], rid in apart, rid)        # the signs in their order, marks aside
            if rid in apart:                # the join goes and nothing else: the new labels, joined, are the old one
                for _kind, fields, _i, old, new in m.TEXT[rid]["edits"]:
                    col = fields.index("transliteratedWords")
                    self.assertEqual(len(old), 1, rid)
                    self.assertGreater(len(new), 1, rid)
                    self.assertEqual("-".join(t[col] for t in new), old[0][col], rid)
            moves ={f: self.pre[rid][f] != self.layer[rid][f] for f in ("parsedInscription", "transcription")}
            self.assertEqual(moves, {"parsedInscription": rid in PINS["parsed_inscription_moves"],
                                     "transcription": rid in PINS["transcription_moves"]}, rid)
            if moves["parsedInscription"]:                      # ... and then it is the tokens' glyphs, in their order
                self.assertEqual(self.layer[rid]["parsedInscription"].replace(" ", ""),
                                 "".join(self.layer[rid]["words"]), rid)
        for rid, glosses in PINS["glosses"].items():
            self.assertEqual(self.layer[rid]["translatedWords"], glosses, rid)
        got = m.new_token_glosses(self.pre)
        self.assertTrue(got["holds"])
        self.assertEqual(sorted({x["record"] for x in got["tokens"]}), PINS["text_records"])
        spec = m.TEXT[PINS["text_records"][0]]                  # a planted gloss that R743's layer does not give
        saved = spec["edits"]
        kind, fields, i, old, new = saved[0]
        spec["edits"] = [(kind, fields, i, old, [(new[0][0], new[0][1], "planted")] + list(new[1:]))] + saved[1:]
        try:
            self.assertFalse(m.new_token_glosses(self.pre)["holds"])
        finally:
            spec["edits"] = saved

    def test_step_h(self):
        m, pin = self.mod, PINS["step_h"]
        hr = m.step_h(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held, self.r710.r732.EDGE_REF)
        self.assertEqual([hr["r743_rows"], hr["r746_rows"]], pin["rows"])
        self.assertEqual((hr["gone"], hr["added"], hr["changed"]), (pin["gone"], pin["added"], pin["changed"]))
        self.assertEqual((hr["withheld"], hr["withheld_gone"], hr["withheld_added"]),
                         (pin["withheld"], pin["withheld_gone"], pin["withheld_added"]))
        self.assertTrue(hr["as_recorded"] and hr["withheld_as_recorded"] and hr["edge_as_recorded"]
                        and hr["inner_losses_as_recorded"])
        self.assertEqual(hr["class_gone"], [])
        for rid, i, _label, marked in pin["withheld_added"]:        # the mark is withheld: the label stands unmarked
            self.assertEqual(self.layer[rid]["transliteratedWords"][i], _label, rid)
            self.assertEqual(tuple(self.log.held[(rid, i)]), (_label, marked), rid)
            self.assertNotEqual(marked, _label, rid)
            glyphs = self.layer[rid]["words"][i]                  # ... on the side where the glyph token has the break
            self.assertEqual((glyphs.startswith(LAC), glyphs.endswith(LAC)),
                             (marked.startswith("]"), marked.endswith("[")), rid)
        for rid, i, *_rest, marked in pin["changed"]:
            self.assertEqual(self.layer[rid]["transliteratedWords"][i], marked, rid)
        # a control: a row that the tables do not name is not 'as recorded'
        planted = list(self.log.rows) + [("HT1", "H", "hidden_damage", "token 0", "A", "]A", "planted")]
        self.assertFalse(m.step_h(self.pre_log.rows, planted, self.pre_log.held, self.log.held,
                                  self.r710.r732.EDGE_REF)["as_recorded"])
        held = dict(self.log.held)
        held[("HT1", 0)] = ("A", "]A")
        self.assertFalse(m.step_h(self.pre_log.rows, self.log.rows, self.pre_log.held, held,
                                  self.r710.r732.EDGE_REF)["withheld_as_recorded"])
        self.need_report()
        self.assertEqual(json.loads(json.dumps(hr)), self.data["step_h"])

    # ------------------------------------------------------------------------------------------- the annotations
    def test_the_flags(self):
        """One flag for each changed field and for each row of the dating table that is held back; each of its kind,
        at the end of the record's flags, the site's before the context's, ending with whose decision it is; and
        each stands on the field as the layer has it: a flag context_changed names the period that the pinned table
        gives the record, which is the layer's, and quotes the words from which the table read it (the head of the
        record's entry, or the statement over its section); a flag context_kept_empty names the period that is not
        written and quotes the same words."""
        m = self.mod
        row = {r["record"]: r for r in self.table}
        period = {rid: r["period"] for rid, r in row.items()}
        want = collections.Counter((rid, m.FLAG_KIND_OF[x[1]]) for rid, s in m.TEXT.items()
                                   for x in s.get("metadata", []))
        want.update((rid, "context_kept_empty") for rid in m.CONTEXT_HELD)
        got = collections.Counter((rid, m._kind(f)) for rid, fl in m.FLAGS.items() for f in fl)
        self.assertEqual(got, want)
        self.assertEqual(dict(collections.Counter(k for _, k in got.elements())), PINS["flags"])
        self.assertEqual(sorted(PINS["flags"]), sorted(m.FLAG_KINDS))
        statement = {"Khania": m.KHANIA_STATEMENT, "Zakros": m.ZAKROS_STATEMENT}
        for rid, fl in m.FLAGS.items():
            self.assertEqual(ann(self.layer, rid, "flags")[-len(fl):], fl, rid)          # at the end, in this order
            kinds = [m._kind(f) for f in fl]
            self.assertEqual(kinds, sorted(kinds, key=m.FLAG_KINDS.index), rid)     # the site's before the context's
            self.assertEqual(len(set(kinds)), len(kinds), rid)
            rec = self.layer[rid]
            for f in fl:
                kind = m._kind(f)
                self.assertTrue(f.startswith(kind + ": "), rid)
                self.assertTrue(f.endswith(m._STRIKE) or f.endswith(m._STRIKE_LEAD), rid)   # whose decision it is
                if kind.startswith("context_"):                # the words that the table read, as the flag quotes them
                    words = (m.HEAD_WORDS[row[rid]["entry"]] if row[rid]["source"] == "head"
                             else statement[row[rid]["site"]])
                    self.assertIn(words, f, rid)
                    self.assertIn(row[rid]["source"], ("head", "section statement"), rid)
                if kind == "context_changed":
                    self.assertEqual((rec["context"], self.pre[rid].get("context") or ""), (period[rid], ""), rid)
                    self.assertIn(period[rid], f, rid)
                    self.assertFalse(row[rid]["doubted"] == "1", rid)          # no doubted row is written
                elif kind == "context_kept_empty":
                    self.assertEqual((rec.get("context") or "", self.base[rid].get("context") or ""), ("", ""), rid)
                    self.assertIn(period[rid], f, rid)
                else:
                    self.assertEqual(kind, "site_changed", rid)
                    self.assertIn(f"'{rec['site']}'", f, rid)
                    self.assertIn(f"'{self.pre[rid]['site']}'", f, rid)
                    self.assertNotEqual(rec["site"], self.pre[rid]["site"], rid)
        self.whose_decision()
        # the records with a new site, counted on the layers
        sites = lambda lay: collections.Counter(rec.get("site") or "" for rec in lay.values())  # noqa: E731
        for site, (before, after) in PINS["site_vocabulary"].items():
            self.assertEqual((sites(self.pre)[site], sites(self.layer)[site]), (before, after), site)
        self.assertEqual(sites(self.layer)["Crete"], PINS["crete"])
        self.assertEqual(sites(self.pre)["Crete"], PINS["crete"])

    def test_the_step_adds_no_value_to_the_field_context(self):
        """The field context has the same values before and after the step: the eleven of R743's layer, typed here
        and counted on both layers, which are the module's tuple. A written period is one of them. The rows whose
        period is none are held back, each on its ground (typed: a find out of its context in a deposit of a period
        that the field does not have, and a phase that the field does not have). The tables' own check raises
        where a written period is no value of the field, and where a period held back as none is one. main() stops
        where the tuple is not the values of R743's layer, before it writes (run here with its outputs pointed at a
        temporary folder, on a tuple that lacks one value)."""
        m = self.mod

        def values(layer):
            return {rec.get("context") or "" for rec in layer.values()}
        before, after = values(self.pre), values(self.layer)
        self.assertEqual(sorted(before - {""}), PINS["context_field_values"])
        self.assertEqual(sorted(m.CONTEXT_FIELD_VALUES), PINS["context_field_values"])
        self.assertEqual(after, before)                              # the step adds no value, and uses none up
        voc_pre, voc = m.vocabulary(self.pre), m.vocabulary(self.layer)
        self.assertEqual((set(voc_pre["context"]), set(voc["context"])), (before, after))
        self.assertTrue(all(row[1] in before for row in m.CONTEXT_WRITTEN.values()))
        outside = {r[0]: [r[1], m.CONTEXT_HELD.get(r[0])] for r in m.CONTEXT_ROWS if r[1] not in before}
        self.assertEqual(outside, PINS["periods_that_are_no_value"])
        self.assertEqual(sorted(rid for rid, g in m.CONTEXT_HELD.items() if not g.startswith("doubted")),
                         sorted(outside))                            # every row held back without a doubt is of them
        self.assertEqual(sum(1 for g in m.CONTEXT_HELD.values() if g == "not_a_value_of_the_field"),
                         PINS["context_held_by_ground"]["not_a_value_of_the_field"])
        kept = m.CONTEXT_FIELD_VALUES
        written = next(iter(m.CONTEXT_WRITTEN.values()))[1]
        not_written = next(p for p, g in outside.values() if g == "not_a_value_of_the_field")
        for planted in (tuple(v for v in kept if v != written), kept + (not_written,)):
            m.CONTEXT_FIELD_VALUES = planted
            try:
                with self.assertRaises(AssertionError) as cm:
                    m._check_tables()
            finally:
                m.CONTEXT_FIELD_VALUES = kept
            self.assertIn("a written period is a value of the field", str(cm.exception))
        m._check_tables()
        saved = (m.OUT_DIR, m.OUT_JSON, m.OUT_RESULTS, list(m._out))
        with tempfile.TemporaryDirectory() as tmp:                   # main(), stopped before it writes
            m.OUT_DIR, m.OUT_JSON, m.OUT_RESULTS = Path(tmp), Path(tmp) / "report.json", Path(tmp) / "results.txt"
            m.CONTEXT_FIELD_VALUES = kept[1:]
            try:
                with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as cm:
                    m.main()
                left = sorted(p.name for p in Path(tmp).iterdir())
            finally:
                m.CONTEXT_FIELD_VALUES = kept
                m.OUT_DIR, m.OUT_JSON, m.OUT_RESULTS = saved[:3]
                m._out[:] = saved[3]
        self.assertEqual(str(cm.exception),
                         "the values of the field context are not CONTEXT_FIELD_VALUES, or step G13 adds one")
        self.assertEqual(left, [])
        src = MODULE.read_text(encoding="utf-8")                     # the stop's two conditions, as main() has them
        self.assertIn('if set(voc_pre["context"]) - {""} != set(CONTEXT_FIELD_VALUES) or set(voc["context"]) != '
                      'set(voc_pre["context"]):', src)

    def test_the_records_of_the_arkhanes_tablets(self):
        """The records of the Arkhanes tablets, taken here from the pinned table (its rows of the records named
        ARKH: the table dates documents of account, and the two other records so named are none). The table gives
        each the same period. Those whose field was empty are written with it and change their site in the same
        entry, with two change ids, two rules, two rows (the context's first) and two flags (the site's first);
        those whose field the site had filled change their site alone. Each carries one open variant of the round,
        on the period, which says which of the two the record is; the two other records named ARKH carry none."""
        m, pin = self.mod, PINS["arkhanes_tablets"]
        rows = [r for r in self.table if r["record"].startswith("ARKH")]
        tablets = [r["record"] for r in rows]
        written = [r["record"] for r in rows if not r["layer_context"]]
        filled = [r["record"] for r in rows if r["layer_context"]]
        self.assertEqual((len(tablets), len(written), len(filled)),
                         (pin["records"], pin["written"], pin["filled_by_the_site"]))
        self.assertEqual((tuple(tablets), tuple(written), tuple(filled)),
                         (m.ARKH_TABLETS, m.ARKH_WRITTEN, m.ARKH_FILLED_BY_THE_SITE))
        self.assertEqual({r["period"] for r in rows}, {pin["period"]})
        self.assertEqual({r["layer_context"] for r in rows}, {"", pin["period"]})   # the site's own value, where filled
        self.assertEqual({r["source"] for r in rows}, {"head"})                     # each period is read from a head
        (old_site,) = {r["site"] for r in rows}        # the table's column: the value that R743's layer has
        self.assertNotEqual(old_site, pin["site"])
        named = sorted(r for r in self.layer if r.startswith("ARKH"))
        self.assertEqual(named, sorted(m.ARKH_RECORDS))
        self.assertEqual(sorted(r for r in named if self.layer[r]["support"] == "Tablet"), sorted(tablets))
        for rid in named:
            spec = m.TEXT[rid]
            fields = [x[1] for x in spec["metadata"]]
            self.assertEqual(fields, ["context", "site"] if rid in written else ["site"], rid)
            self.assertEqual((len(spec["changes"]), len(spec["rules"])), (len(fields),) * 2, rid)
            self.assertEqual([m._kind(f) for f in m.FLAGS[rid]],
                             ["site_changed", "context_changed"] if rid in written else ["site_changed"], rid)
            logged = [tuple(r[2:6]) for r in self.log.rows if r[0] == rid and r[1] == "G13"]
            self.assertEqual(logged, [tuple(x[:4]) for x in spec["metadata"]], rid)
            self.assertEqual((self.pre[rid]["site"], self.layer[rid]["site"]), (old_site, pin["site"]), rid)
        for rid in tablets:
            self.assertEqual((self.pre[rid].get("context") or "", self.layer[rid]["context"]),
                             ("" if rid in written else pin["period"], pin["period"]), rid)
            (variant,) = [v for v in ann(self.layer, rid, "open_variants") if v["source"].startswith("R746:")]
            self.assertEqual(variant, m._arkh_period(rid), rid)
            self.assertEqual(variant["locus"], pin["variant_locus"], rid)
            self.assertEqual("the site filled the field of this record" in variant["source"], rid in filled, rid)
            self.assertEqual("the field of this record was empty" in variant["source"], rid in written, rid)
            self.assertTrue(variant["source"].endswith(m._STRIKE_LEAD), rid)        # the lead's decision, and struck
            self.assertIn("of R641's four variants at the same locus three have OPEN_EDITION_ADJUDICATION (KH 100, KH "
                          "Wc 2117 and KH 102) and one OPEN_OBJECT_CLASS_DISPUTE (KN Zf 13). ", variant["source"], rid)
        # that sentence of the ten sources, against the layer, counted here: R641's variants at the locus, by status
        # (R743's layer has the same four), and no variant at the locus but those four and the ten
        for layer, more in ((self.layer, tablets), (self.pre, [])):
            at_locus = {(rid, v["status"], v["source"][:4]) for rid in layer for v in ann(layer, rid, "open_variants")
                        if v["locus"] == pin["variant_locus"]}
            r641 = {rid: status for rid, status, src in at_locus if src == "r641"}
            self.assertEqual(r641, {"KH100": "OPEN_EDITION_ADJUDICATION", "KHWc2117": "OPEN_EDITION_ADJUDICATION",
                                    "KH102": "OPEN_EDITION_ADJUDICATION", "KNZf13": "OPEN_OBJECT_CLASS_DISPUTE"})
            self.assertEqual(sorted(rid for rid, _, _ in at_locus), sorted(list(r641) + list(more)))
            self.assertEqual({s: sorted(r for r in r641 if r641[r] == s) for s in sorted(set(r641.values()))},
                             m.NEW_FACTS["r641_period_variants"])
        for rid in sorted(set(named) - set(tablets)):
            self.assertNotIn(rid, m.OPEN_VARIANTS, rid)
            self.assertEqual(self.layer[rid].get("context"), self.pre[rid].get("context"), rid)
        # the tables' own check of the ten: a tablet without its variant, and one with a variant at another locus
        rid = tablets[0]
        saved = m.OPEN_VARIANTS[rid]
        for planted in ([], [{**saved[0], "locus": "token 0"}], saved + saved):
            m.OPEN_VARIANTS[rid] = planted
            try:
                with self.assertRaises(AssertionError) as cm:
                    m._check_tables()
            finally:
                m.OPEN_VARIANTS[rid] = saved
            self.assertIn("the ten records of the Arkhanes tablets", str(cm.exception))
        m._check_tables()

    def test_the_heads_are_the_pinned_tables(self):
        """HEAD_WORDS, the words of a head that the flags quote: one head for each entry from whose head the pinned
        table reads a period for a record with an empty field, read here from the table itself, and each head holds
        the table's own quote of it (the characters of the head that end with the period). A head with its period
        changed, a head too few and a head too many are found, and the tables' own check raises on each."""
        m = self.mod
        rows = [r for r in self.table if r["period"] and not r["layer_context"] and r["source"] == "head"]
        self.assertEqual({r["entry"] for r in rows}, set(m.HEAD_WORDS))
        self.assertEqual(len(m.HEAD_WORDS), PINS["heads"]["entries"])
        for r in rows:
            head = m.HEAD_WORDS[r["entry"]]
            self.assertTrue(r["quote"], r["record"])
            self.assertTrue(r["quote"] in head or any(head.startswith(r["quote"][i:])
                                                      for i, c in enumerate(r["quote"]) if c in "(["), r["record"])
        got = m.heads_against_the_table()
        self.assertEqual(got, {"entries": PINS["heads"]["entries"], "heads": PINS["heads"]["entries"],
                               "not_held": [], "holds": True})
        saved = dict(m.HEAD_WORDS)
        entry = sorted(saved)[0]
        quote = next(r["quote"] for r in rows if r["entry"] == entry)

        def planted(change, not_held):
            change()
            try:
                got = m.heads_against_the_table()
                with self.assertRaises(AssertionError) as cm:
                    m._check_tables()
            finally:
                m.HEAD_WORDS.clear()
                m.HEAD_WORDS.update(saved)                       # ... in the table's own order again
            self.assertEqual((got["holds"], got["not_held"]), (False, not_held))
            self.assertIn("HEAD_WORDS are not the heads that the dating table quotes", str(cm.exception))
        planted(lambda: m.HEAD_WORDS.update({entry: saved[entry].replace(quote[-4:], "~~~~")}), [entry])
        planted(lambda: m.HEAD_WORDS.pop(entry), [entry])
        planted(lambda: m.HEAD_WORDS.update({"XX 1": "(planted, LM IB context)"}), [])
        self.assertEqual(list(m.HEAD_WORDS), list(saved))
        self.assertTrue(m.heads_against_the_table()["holds"])
        m._check_tables()

    def test_the_heads_are_the_pages(self):
        """Where the last state of Younger's page is at hand (a local input that is never committed: R736's folder
        of pages, which R744's dating table was read from; the file must be the one that R736 pins by its hash),
        every head of HEAD_WORDS, the two statements over the sections of Khania and of Zakros and the line of the
        note under Khania's stand in the page's text; a head with a word changed is missed there. Without the page
        the test is skipped: the heads are then held to the pinned table's quotes alone."""
        m = self.mod
        r736 = _load("r736_for_r746_errata_test", "analysis/r736_younger_bullets_census.py")
        name = "misctexts_wayback_2023_last.html"
        page = r736.PAGES / name
        if not page.is_file():
            self.skipTest("the last state of Younger's page is not at hand (a local input, env LINA_R736_INPUTS)")
        self.assertEqual(hashlib.sha256(page.read_bytes()).hexdigest(), r736.YOUNGER_PAGES[name][1])
        got = m.heads_against_the_page(page)
        self.assertEqual(got, {"texts": PINS["heads"]["texts_on_the_page"], "missing": [], "holds": True})
        self.assertEqual(got["texts"], len(m.HEAD_WORDS) + 3)        # the heads, the two statements, the note's line
        saved = dict(m.HEAD_WORDS)
        entry = sorted(saved)[0]
        m.HEAD_WORDS[entry] = saved[entry].replace("context", "contexts")
        try:
            self.assertNotEqual(m.HEAD_WORDS[entry], saved[entry])
            missed = m.heads_against_the_page(page)
        finally:
            m.HEAD_WORDS.clear()
            m.HEAD_WORDS.update(saved)
        self.assertEqual((missed["holds"], missed["missing"]), (False, [f"the head of {entry}"]))
        for attr, key in (("KHANIA_STATEMENT", "the statement of Khania"), ("KHANIA_NOTE", "the note under Khania's")):
            kept = getattr(m, attr)
            setattr(m, attr, kept + " planted")
            try:
                missed = m.heads_against_the_page(page)
            finally:
                setattr(m, attr, kept)
            self.assertEqual((missed["holds"], missed["missing"]), (False, [key]), attr)
        self.assertTrue(m.heads_against_the_page(page)["holds"])

    def test_the_replaced_flags_the_note_and_the_new_variants(self):
        m = self.mod
        moves = m.annotation_moves(self.pre, self.layer)
        self.assertTrue(moves["holds"])
        self.assertEqual(sorted(moves["records"]), sorted(m._named()))
        self.assertEqual(len(moves["records"]), PINS["annotated_records"])
        # the inherited flags whose text the round replaces: in place, the old words kept, one passage more
        self.assertEqual({rid: m._kind(reps[0][0]) for rid, reps in m.FLAGS_REPLACED.items()}, PINS["flags_replaced"])
        for rid, ((old, new),) in m.FLAGS_REPLACED.items():
            self.assertEqual(ann(self.pre, rid, "flags").count(old), 1, rid)
            at = ann(self.pre, rid, "flags").index(old)
            self.assertEqual(ann(self.layer, rid, "flags")[at], new, rid)
            self.assertEqual(m._kind(old), m._kind(new), rid)
            self.assertNotIn(old, ann(self.layer, rid, "flags"), rid)
            # the old words stay, in their order, and one passage that begins with the round's name is put in
            cut = next(i for i, (a, b) in enumerate(zip(old + "\0", new)) if a != b)
            passage = new[cut:len(new) - (len(old) - cut)]
            self.assertEqual(new[:cut] + new[cut + len(passage):], old, rid)
            self.assertTrue(passage.strip().lstrip("(").startswith("R746:"), rid)
            self.assertNotIn("R746:", old, rid)
        an_old, an_new = m.FLAGS_REPLACED["ANZb1"][0]
        self.assertEqual(an_old, self.r710.r743.FLAGS["ANZb1"][0])                     # R743's own flag
        # R743's two sentences on the twelve records named ARKH: that their value 'is not changed in this round', and
        # that whether this record takes a value of theirs 'is to be decided with them'. R746's passage follows the
        # second, says what was decided, and says of the first that its words are R743's
        clause = "and is not changed in this round."
        last = "If the twelve are given a value of their own, whether this record takes it is to be decided with them."
        self.assertEqual((an_old.count(clause), an_old.count(last)), (1, 1))
        self.assertLess(an_old.index(clause), an_old.index(last))
        at = an_old.index(last) + len(last)
        self.assertTrue(an_new.startswith(an_old[:at] + " (R746:"))
        self.assertTrue(an_new.endswith(an_old[at:]))
        passage = an_new[at:len(an_new) - len(an_old[at:])]
        self.assertTrue(passage.endswith(")"))
        for words in ("'Arkhanes'", "'Anemospilia'", "'is not changed in this round'"):
            self.assertIn(words, passage)
        self.assertEqual((self.layer["ANZb1"]["site"], self.pre["ANZb1"]["site"]), ("Anemospilia", "Anemospilia"))
        self.assertEqual(content(self.layer["ANZb1"]), content(self.pre["ANZb1"]))    # no field of the record moves
        twelve = sorted(r for r in self.layer if r.startswith("ARKH"))
        self.assertEqual((len(twelve), {self.layer[r]["site"] for r in twelve}, {self.pre[r]["site"] for r in twelve}),
                         (PINS["site_vocabulary"]["Arkhanes"][1], {"Arkhanes"}, {"Arkhalkhori"}))
        ph_old, ph_new = m.FLAGS_REPLACED["PH9b"][0]
        self.assertEqual(ph_old, self.r710.r740.FLAGS["PH9b"][0])                      # R740's own flag
        self.assertTrue(ph_new.startswith(ph_old + " R746:"))    # the flag names the old token: the passage says so
        self.assertIn(PINS["tokens"]["PH9b"][0][0], ph_old)
        for token in PINS["tokens"]["PH9b"][1][:2]:
            self.assertIn(token, ph_new[len(ph_old):])
        # the note on the inherited open variant: its fields stay, the note is appended once
        self.assertEqual({rid: [locus for locus, _ in notes] for rid, notes in m.VARIANT_NOTES.items()},
                         PINS["variant_notes"])
        for rid, notes in m.VARIANT_NOTES.items():
            for locus, text in notes:
                (old,) = [v for v in ann(self.pre, rid, "open_variants") if v["locus"] == locus]
                (new,) = [v for v in ann(self.layer, rid, "open_variants") if v["locus"] == locus]
                self.assertEqual({k: v for k, v in new.items() if k != "note"},
                                 {k: v for k, v in old.items() if k != "note"}, rid)
                self.assertTrue(text.startswith("R746: "), rid)
                self.assertTrue(new["note"].endswith(text), rid)
                self.assertEqual(new["note"].count(text), 1, rid)
                self.assertNotIn("R746:", old.get("note", ""), rid)
            with self.assertRaises(AssertionError):                   # the note is appended once
                m._noted(rid, ann(self.layer, rid, "open_variants"))
        # the round's own variants, after the inherited ones: those on the text records by their typed loci, and one
        # on the period of each record of the Arkhanes tablets (the pinned table's rows of the records named ARKH)
        tablets = [r["record"] for r in self.table if r["record"].startswith("ARKH")]
        want = {**PINS["open_variants"], **{rid: [PINS["arkhanes_tablets"]["variant_locus"]] for rid in tablets}}
        self.assertEqual({rid: [v["locus"] for v in vs] for rid, vs in m.OPEN_VARIANTS.items()}, want)
        self.assertEqual([sum(len(vs) for vs in m.OPEN_VARIANTS.values()), len(m.OPEN_VARIANTS)],
                         PINS["open_variants_total"])
        self.assertLessEqual(set(PINS["open_variants"]), set(PINS["text_records"]))
        for rid, vs in m.OPEN_VARIANTS.items():
            self.assertEqual(ann(self.layer, rid, "open_variants")[-len(vs):], vs, rid)
            self.assertEqual(len(ann(self.layer, rid, "open_variants")),
                             len(ann(self.pre, rid, "open_variants")) + len(vs), rid)
            for v in vs:
                self.assertTrue(v["source"].startswith("R746:"), rid)
                self.assertIn(v["status"], m.VARIANT_STATUSES, rid)
                self.assertTrue(v["source"].endswith(m._STRIKE) or v["source"].endswith(m._STRIKE_LEAD), rid)
        for rid in self.layer:                                         # no resolution moves in this round
            self.assertEqual(ann(self.layer, rid, "resolved_variants"), ann(self.pre, rid, "resolved_variants"), rid)
        self.need_report()
        self.assertEqual(json.loads(json.dumps(moves)), self.data["annotations"]["moves"])

    def test_every_layer_entry_of_the_new_layer_holds(self):
        """After the pass no open or resolved variant carries a 'layer' entry whose reading is no run of the tokens
        (R746's pass re-checks every inherited one)."""
        n = 0
        for rid in self.layer:
            for x in ann(self.layer, rid, "open_variants") + ann(self.layer, rid, "resolved_variants"):
                if "layer" in x:
                    n += 1
                    self.assertTrue(self.r710.r731._layer_holds(rid, x["layer"], self.layer, self.log.rows), rid)
        self.assertGreater(n, 30)

    def _inherited(self):
        v = {rid: copy.deepcopy(rec["r710"]["open_variants"]) for rid, rec in self.pre.items()
             if rec.get("r710", {}).get("open_variants")}
        r = {rid: copy.deepcopy(rec["r710"]["resolved_variants"]) for rid, rec in self.pre.items()
             if rec.get("r710", {}).get("resolved_variants")}
        f = {rid: list(rec["r710"]["flags"]) for rid, rec in self.pre.items() if rec.get("r710", {}).get("flags")}
        return v, r, f

    def test_the_pass_reproduces_and_its_guards_raise(self):
        m, dec = self.mod, self.r710.r654d.DECISIONS
        v, r, f = self._inherited()
        out = m.annotate(self.layer, v, r, f, self.log.rows, self.log.held, dec, **self.kw)
        for i, key in enumerate(("open_variants", "resolved_variants", "flags")):
            self.assertEqual(out[i], {rid: rec["r710"][key] for rid, rec in self.layer.items()
                                      if key in rec.get("r710", {})}, key)
        self.assertEqual((v, r, f), self._inherited())                 # the pass does not change what it is given

        def raises(text, layer=None, variants=None, flags=None):
            with self.assertRaises(AssertionError) as cm:
                m.annotate(layer or self.layer, variants or v, r, flags or f, self.log.rows, self.log.held, dec,
                           **self.kw)
            self.assertIn(text, str(cm.exception))
        for rid in m.FLAGS_REPLACED:                                  # the flag to replace: there once
            for n, change in ((0, lambda fl: fl[rid].clear()), (2, lambda fl: fl[rid].append(fl[rid][0]))):
                flags = copy.deepcopy(f)
                flags[rid] = [x for x in flags[rid] if x == m.FLAGS_REPLACED[rid][0][0]]
                change(flags)
                raises(f"R746 {rid}: the flag to replace occurs {n} times among the inherited flags", flags=flags)
        for rid, notes in m.VARIANT_NOTES.items():                    # the variant to note: there once, unnoted
            locus = notes[0][0]
            noted = copy.deepcopy(v)
            next(x for x in noted[rid] if x["locus"] == locus)["note"] = "R746: x"
            raises(f"R746 {rid}: the open variant at {locus} to note is not there once, unnoted", variants=noted)
            gone = copy.deepcopy(v)
            gone[rid] = [x for x in gone[rid] if x["locus"] != locus]
            raises(f"R746 {rid}: the open variant at {locus} to note is not there once, unnoted", variants=gone)
        # a flag that does not stand on the field as the layer has it, one of each kind
        first = {}
        for rid, fl in sorted(m.FLAGS.items()):
            for flag in fl:
                first.setdefault(m._kind(flag), rid)
        self.assertEqual(sorted(first), sorted(PINS["flags"]))
        for kind, field, value in (("context_changed", "context", ""), ("context_kept_empty", "context", "LMIB"),
                                   ("site_changed", "site", "Arkhalkhori")):
            moved = copy.deepcopy(self.layer)
            moved[first[kind]][field] = value
            raises(f"R746 {first[kind]}: the flag {kind} does not stand on the field as the layer has it",
                   layer=moved)
        # an inherited 'layer' entry that no longer holds
        rid = next(rid for rid in sorted(self.pre) if rid not in m.TEXT
                   and any("layer" in x for x in ann(self.pre, rid, "open_variants")))
        moved = copy.deepcopy(self.layer)
        moved[rid]["transliteratedWords"] = ["planted"]
        raises("R746: inherited 'layer' entries fail on the new layer", layer=moved)

    def test_the_tables(self):
        m = self.mod
        m._check_tables()
        self.assertEqual(m.G13_CHANGES, tuple(f"R746-{i:02d}" for i in range(1, len(m.G13_CHANGES) + 1)))
        self.assertEqual({c for s in m.TEXT.values() for c in s["changes"]}, set(m.G13_CHANGES))
        self.assertEqual(sorted(m.TEXT_KINDS), self.text_records)             # every text record has its kind
        for rid in sorted({r for n in m.NOTES.values() for r in n["records"]}):
            self.assertIn(rid, self.layer, rid)                  # every record a note names is a record
        self.assertTrue(any(THE_USERS_WORDS in text for text in m.DECISIONS.values()))   # the user's words are told

        def raises(change, undo, text=None):
            change()
            try:
                with self.assertRaises(AssertionError) as cm:
                    m._check_tables()
            finally:
                undo()
            if text is not None:                                 # the guard that is meant, by its message
                self.assertIn(text, str(cm.exception))
        site_rid = next(rid for rid, s in sorted(m.TEXT.items()) if any(x[1] == "site" for x in s.get("metadata", [])))
        saved = list(m.FLAGS[site_rid])
        raises(lambda: m.FLAGS.update({site_rid: ["context_changed: " + saved[0].split(": ", 1)[1]] + saved[1:]}),
               lambda: m.FLAGS.update({site_rid: saved}), "one flag per changed field")
        raises(lambda: m.FLAGS.update({site_rid: saved[:1] + saved}), lambda: m.FLAGS.update({site_rid: saved}),
               "one flag per changed field")                             # two flags for one field
        raises(lambda: m.FLAGS.update({site_rid: [saved[0] + " and more"] + saved[1:]}),
               lambda: m.FLAGS.update({site_rid: saved}), "each ending with whose decision it is")
        spec = m.TEXT[site_rid]
        saved_meta = spec["metadata"]
        raises(lambda: spec.update(metadata=[("context_metadata",) + saved_meta[0][1:]] + saved_meta[1:]),
               lambda: spec.update(metadata=saved_meta), "names its kind, field, old and new value and ref")
        saved_rows = m.CONTEXT_ROWS
        raises(lambda: setattr(m, "CONTEXT_ROWS", saved_rows[1:]), lambda: setattr(m, "CONTEXT_ROWS", saved_rows),
               "CONTEXT_ROWS are not the rows of R744's pinned dating table")
        saved_kinds = dict(m.TEXT_KINDS)
        raises(lambda: m.TEXT_KINDS.pop(self.text_records[0]), lambda: m.TEXT_KINDS.update(saved_kinds),
               "the records whose text step G13 changes are TEXT_RECORDS, each of a kind")
        m.TEXT_KINDS.clear()
        m.TEXT_KINDS.update(saved_kinds)                                 # ... in the table's own order again
        saved_rules = list(spec["rules"])                                # one rule for each change id
        raises(lambda: spec.update(rules=saved_rules + saved_rules), lambda: spec.update(rules=saved_rules),
               "not one known rule per change")
        raises(lambda: spec.update(rules=["planted_rule"]), lambda: spec.update(rules=saved_rules),
               "not one known rule per change")
        saved_noted = m.KHANIA_NOTED                                     # the rows that the note under Khania's names
        raises(lambda: setattr(m, "KHANIA_NOTED", saved_noted[1:]), lambda: setattr(m, "KHANIA_NOTED", saved_noted),
               "KHANIA_NOTED are the rows of the entries that the note under the statement names")
        held = next(rid for rid, g in sorted(m.CONTEXT_HELD.items()) if g.startswith("doubted"))
        saved_held = dict(m.CONTEXT_HELD)                                # a doubted row that would be written
        saved_written = dict(m.CONTEXT_WRITTEN)

        def write_a_doubted_row():
            m.CONTEXT_HELD.pop(held)
            m.CONTEXT_WRITTEN[held] = next(r for r in m.CONTEXT_ROWS if r[0] == held)

        def put_back():
            for table, kept in ((m.CONTEXT_HELD, saved_held), (m.CONTEXT_WRITTEN, saved_written)):
                table.clear()
                table.update(kept)
        raises(write_a_doubted_row, put_back, "the dating table's rows: 119, of which 102 written and 17 held")
        self.assertEqual((m.CONTEXT_HELD, m.CONTEXT_WRITTEN), (saved_held, saved_written))
        # what the counts cannot see, and the guard after them must: a doubted row written in the place of a plain
        # one of the same period and source, and a row that is both written and held
        doubted = next(r for r in m.CONTEXT_ROWS if r[3] and r[0] in m.CONTEXT_HELD)
        plain = next(r for r in m.CONTEXT_ROWS if not r[3] and r[0] in m.CONTEXT_WRITTEN and r[1:3] == doubted[1:3])

        def swap_a_doubted_row_in():
            m.CONTEXT_HELD[plain[0]] = m.CONTEXT_HELD.pop(doubted[0])
            m.CONTEXT_WRITTEN.pop(plain[0])
            m.CONTEXT_WRITTEN[doubted[0]] = doubted

        def hold_a_written_row_too():
            m.CONTEXT_HELD[plain[0]] = m.CONTEXT_HELD.pop(doubted[0])

        for plant in (swap_a_doubted_row_in, hold_a_written_row_too):
            raises(plant, put_back, "no doubted row is written, and no row is both written and held")
            self.assertEqual((m.CONTEXT_HELD, m.CONTEXT_WRITTEN), (saved_held, saved_written))
        note = m.NOTES["step G13 (R746)"]
        saved_rec = list(note["records"])
        raises(lambda: note.update(records=saved_rec[::-1]), lambda: note.update(records=saved_rec),
               "each note names its records, sorted and once each")
        rid = sorted(m.OPEN_VARIANTS)[0]
        saved_src = m.OPEN_VARIANTS[rid][0]["source"]
        raises(lambda: m.OPEN_VARIANTS[rid][0].update(source=saved_src[len("R746: "):]),
               lambda: m.OPEN_VARIANTS[rid][0].update(source=saved_src), "an 'R746:' source")
        rid = sorted(m.FLAGS_REPLACED)[0]
        saved_rep = list(m.FLAGS_REPLACED[rid])
        old, new = saved_rep[0]
        raises(lambda: m.FLAGS_REPLACED.update({rid: [(old, "planted_kind: " + new.split(": ", 1)[1])]}),
               lambda: m.FLAGS_REPLACED.update({rid: saved_rep}), "a replaced flag changes its text and keeps its kind")
        m._check_tables()

    def test_who_carries_which_ending(self):
        """Which party each string of the layer names, by its ending (whose_decision() holds the wording of the
        endings; this test holds who carries which). The refs of the change log: those of R746-01 to R746-05 and of
        R746-07 end with the words for what was decided on the user's side, those of R746-06 (PH 13 c, the lead's
        addition) and of R746-08 (PH 9 b, the independent reviewer's find, which the lead took) with the lead's.
        The flags: a changed context and a changed site with the user's side, a context that is kept empty with the
        lead's. The open variants: those of PH 12 a and PH 13 a, the two records that were decided, with the user's
        side; those of PH 13 c, of PH 9 b and of the ten records of the Arkhanes tablets with the lead's. The counts
        are typed here: 120 and 2 refs, 115 and 17 flags, 3 and 12 variants."""
        m = self.mod
        self.whose_decision()
        self.assertFalse(m._STRIKE_LEAD.endswith(m._STRIKE))          # the two endings cannot be taken for each other
        lead_changes, refs = {"R746-06", "R746-08"}, collections.Counter()
        for r in self.log.rows:
            if r[1] == "G13":
                change, lead = r[6][:7], r[6].endswith(m._STRIKE_LEAD + ")")
                self.assertIn(change, m.G13_CHANGES, r[0])
                self.assertEqual(lead, change in lead_changes, (r[0], change))
                self.assertEqual(r[6].endswith(m._SIDE), change not in lead_changes, (r[0], change))
                refs[lead] += 1
        self.assertEqual(dict(refs), {False: 120, True: 2})
        self.assertEqual(sorted({r[0] for r in self.log.rows if r[1] == "G13" and r[6][:7] in lead_changes}),
                         ["PH13c", "PH9b"])
        flags = collections.Counter()
        for rid, fl in m.FLAGS.items():
            for f in fl:
                kind = m._kind(f)
                self.assertEqual(f.endswith(m._STRIKE_LEAD), kind == "context_kept_empty", (rid, kind))
                self.assertEqual(f.endswith(m._STRIKE), kind != "context_kept_empty", (rid, kind))
                self.assertIn(f, ann(self.layer, rid, "flags"), rid)
                flags[kind] += 1
        self.assertEqual(dict(flags), {"context_changed": 102, "site_changed": 13, "context_kept_empty": 17})
        decided, variants = {"PH12a", "PH13a"}, collections.Counter()
        for rid, vs in m.OPEN_VARIANTS.items():
            for v in vs:
                self.assertEqual(v["source"].endswith(m._STRIKE_LEAD), rid not in decided, (rid, v["locus"]))
                self.assertEqual(v["source"].endswith(m._STRIKE), rid in decided, (rid, v["locus"]))
                self.assertIn(v, ann(self.layer, rid, "open_variants"), rid)
                variants[rid in decided] += 1
        self.assertEqual(dict(variants), {True: 3, False: 12})
        self.assertEqual(sorted(m.OPEN_VARIANTS), sorted(decided | {"PH13c", "PH9b"} | set(m.ARKH_TABLETS)))

    # ------------------------------------------------------------------------------- the counts that the texts state
    def test_the_new_values_and_the_counts(self):
        m = self.mod
        facts, before = m.new_facts(self.layer), m.new_facts(self.pre)
        self.assertEqual({k: m.NEW_FACTS[k] for k in facts}, facts)
        self.assertEqual({k: before[k] for k in m.PRE_FACTS}, m.PRE_FACTS)
        self.assertEqual((len(before["arkhalkhori"]), len(facts["arkhalkhori"])),
                         tuple(PINS["site_vocabulary"]["Arkhalkhori"]))
        self.assertEqual((len(facts["arkhanes"]), len(facts["argos"]), len(facts["crete"])),
                         (PINS["site_vocabulary"]["Arkhanes"][1], PINS["site_vocabulary"]["Argos"][1],
                          PINS["crete"]))
        self.assertEqual((len(before["approx_own_token"]), len(facts["approx_own_token"])),
                         tuple(PINS["approx_own_token"]))
        for key in ("context_written", "context_held", "context_written_by_value", "context_written_by_source",
                    "context_held_by_ground"):
            self.assertEqual(m.NEW_FACTS[key], PINS[key], key)
        voc, voc_pre = m.vocabulary(self.layer), m.vocabulary(self.pre)
        for field, pin in (("context", PINS["context_vocabulary"]), ("site", PINS["site_vocabulary"])):
            moved = {k: [voc_pre[field].get(k, 0), voc[field].get(k, 0)]
                     for k in sorted(set(voc_pre[field]) | set(voc[field]))
                     if voc_pre[field].get(k, 0) != voc[field].get(k, 0)}
            self.assertEqual(moved, pin, field)
        # the field's values move by the rows that are written, value by value
        self.assertEqual({k: b - a for k, (a, b) in PINS["context_vocabulary"].items() if k},
                         PINS["context_written_by_value"])
        self.assertEqual(-(PINS["context_vocabulary"][""][1] - PINS["context_vocabulary"][""][0]),
                         PINS["context_written"])
        r735 = self.r710.r735
        wc = r735.word_census(self.pre, self.layer)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"], wc[name]["types_lost"],
                              wc[name]["types_gained"]),
                             (PINS["words"]["types"], PINS["words"]["tokens"], PINS["words"]["types_lost"],
                              PINS["words"]["types_gained"]), name)
        ls_pre, ls = r735.lost_sign_census(self.pre), r735.lost_sign_census(self.layer)
        self.assertEqual([[ls_pre["tokens"], ls_pre["records"]], [ls["tokens"], ls["records"]]], PINS["lost_signs"])
        self.assertTrue(ls["uncounted_gaps_hold"])
        gs_pre, gs = r735.glyph_string_census(self.pre), r735.glyph_string_census(self.layer)
        self.assertEqual([[x["equal"], x["differs"], x["empty"]] for x in (gs_pre, gs)], PINS["glyph_strings"])
        self.assertEqual(r735.glyph_string_moves(gs_pre, gs),
                         {"now_equal": PINS["glyph_strings_now_equal"], "now_empty": [], "now_differing": []})
        ac_pre, ac = m.approx_census(self.pre), m.approx_census(self.layer)
        self.assertEqual([ac_pre["in_a_label_records"], ac["in_a_label_records"]], PINS["approx_in_a_label"])
        self.assertEqual((sorted(ac_pre["own_token"]), sorted(ac["own_token"])), (m.APPROX_PRE, m.APPROX_NEW))
        twelve = sorted(r for rs in m.PHAISTOS_TWELVE.values() for r in rs)
        labels_pre, labels = m.phaistos_twelve(self.pre), m.phaistos_twelve(self.layer)
        moved = sorted(rid for doc in labels for rid in labels[doc] if labels_pre[doc][rid] != labels[doc][rid])
        self.assertEqual(moved, PINS["text_records"])            # of the twelve documents, the text records move
        self.assertLessEqual(set(PINS["text_records"]), set(twelve))
        # the one glyph that the round adds, PH Wc 46's fraction: it is the glyph of every token that R743's layer
        # labels as the round labels it (break marks set aside), counted here
        fr_e = collections.Counter(g.replace(m.LACUNA, "") for rec in self.pre.values() for g, lab in zip(
            rec.get("words") or [], rec.get("transliteratedWords") or []) if lab == m.FR_E_LABEL)
        self.assertEqual((set(fr_e), sum(fr_e.values())), ({m.FR_E}, 57))
        self.assertEqual((self.layer["PHWc46"]["words"], self.layer["PHWc46"]["transliteratedWords"]),
                         ([m.S328, m.FR_E], ["*328", m.FR_E_LABEL]))
        self.assertFalse(any(m.FR_E in g for g in self.pre["PHWc46"]["words"]))
        # R735's census of the glosses that are stale in place names each record by the steps of its record: the
        # records are the same on both layers, and step G13 is one more step of two of them (their contexts)
        res = {name: r735.translated_words_residue(self.base, lay, r735.h_undo(log.rows), self.r710.r731)
               for name, lay, log in (("r743", self.pre, self.pre_log), ("r746", self.layer, self.log))}
        stale = {name: sorted(r for rs in x["stale_in_place"].values() for r in rs) for name, x in res.items()}
        self.assertEqual(stale["r743"], stale["r746"])
        self.assertNotEqual(res["r743"]["stale_in_place"], res["r746"]["stale_in_place"])
        self.assertEqual({k: v for k, v in res["r746"]["stale_in_place"].items() if "G13" in k},
                         {"G5+G8+G13": ["MA6a"], "G8+G13": ["MA6c"]})
        self.need_report()
        d = self.data
        self.assertEqual(d["facts"], {"r743": json.loads(json.dumps(before)), "r746": json.loads(json.dumps(facts))})
        self.assertEqual(json.loads(json.dumps(wc)), d["word_census"])
        self.assertEqual(d["corrections"], PINS["corrections"])
        self.assertEqual(d["annotations"]["r746"], PINS["annotations"]["r746"])
        self.assertEqual(d["translated_words_residue"], json.loads(json.dumps(res)))
        text = RESULTS.read_text(encoding="utf-8")
        self.assertIn("GLYPH    the one glyph that step G13 adds, the fraction sign of PH Wc 46 "
                      f"(U+{ord(m.FR_E):04X}): it is the glyph of 57 of the 57 tokens that R743's layer labels "
                      f"'{m.FR_E_LABEL}', break marks set aside\n", text)
        self.assertIn(f"TRANSLATEDWORDS R735's residue, stale in place: the same records on both layers "
                      f"({', '.join(stale['r746'])}): True; ", text)

    # ---------------------------------------------------------------------------------- the report (after the build)
    def test_recorded_inputs(self):
        """The report records the module, the baseline, the dating table and the layer that it was made from; the
        layer on disk is R710's build with R746 and is no longer R743's; the manifest pins the module and the
        dating table, and R743's module as R743 left it."""
        self.need_report()
        d, m = self.data, self.mod
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertTrue(d["post_hoc"])
        self.assertEqual(d["round"], "r746")
        self.assertEqual(d["input_hashes"]["r746_module"], m.text_sha(MODULE))
        self.assertEqual(d["input_hashes"]["baseline"], m.text_sha(m.BASELINE))
        self.assertEqual(d["input_hashes"]["dating_table"], DATING_SHA256)
        new = hashlib.sha256(CURRENT.read_bytes()).hexdigest()
        self.assertEqual((d["layer"]["sha256"], layer_sha(self.layer)), (new, new))
        self.assertNotEqual(new, R743_LAYER)
        self.assertEqual((d["layer"]["r743_sha256"], d["layer"]["r743_changelog_sha256"]), (R743_LAYER, R743_LOG))
        log = hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest()
        self.assertEqual((d["layer"]["changelog_sha256"], manifest["outputs"]["changelog.tsv"]), (log, log))
        self.assertEqual(manifest["outputs"]["linear_a_current.json"], new)
        self.assertTrue(d["layer"]["committed"])
        self.assertEqual((sum(manifest["corrections"].values()), manifest["changed_records"]),
                         tuple(PINS["corrections"]["r746"]))
        self.assertEqual((manifest["corrections"]["G13"], manifest["corrections"]["H"]),
                         (PINS["g13"]["rows"], PINS["step_h"]["rows"][1]))
        for key in ("decisions", "rules", "text", "open_variants", "variant_notes", "flags_replaced", "flags",
                    "h_gone", "h_added", "h_changed", "held_gone", "held_added", "context_rows", "context_held",
                    "new_facts", "pre_facts", "phaistos_twelve", "notes", "text_kinds"):
            self.assertEqual(json.loads(json.dumps(getattr(m, key.upper()), ensure_ascii=False)), d[key], key)
        self.assertEqual(d["layer_strings"], json.loads(json.dumps(
            m.layer_strings(self.layer, self.log.rows), ensure_ascii=False)))
        self.assertEqual(manifest["inputs"]["r746_module"], self.r710.text_sha256(MODULE))
        self.assertEqual(manifest["inputs"]["r744_dating_table"], DATING_SHA256)
        r743_report = json.loads(R743_REPORT.read_text(encoding="utf-8"))
        self.assertEqual(manifest["inputs"]["r743_module"],      # R743's module stays as R743 left it
                         r743_report["input_hashes"]["r743_module"])
        text = RESULTS.read_text(encoding="utf-8")
        self.assertIn(f"STEP G13  {len(m.TEXT)} records, {PINS['g13']['rows']} rows: ", text)
        self.assertIn(THE_USERS_WORDS, text)


if __name__ == "__main__":
    unittest.main()
