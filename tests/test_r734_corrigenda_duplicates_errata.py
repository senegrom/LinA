"""R734: GORILA V's corrigenda, duplicate records and R732's mechanical leads, as data. build(with_r734=False) is R732's
layer byte for byte; the baseline-anchored records name the tokens they expect and a broken record raises; a G5 record
whose earlier steps differ from the declared ones stops the build; step G5 does what its evidence says (MA 6a's 45, HT
128a's ]GRA 1 on a token line of its own, HT 9b's WA-JA-PI-[?], KN Zc 6's line breaks, KAM Zb 1's parsedInscription, MY
Zf 2's label AI, KN Wa 51's unread sign) and empties the eleven duplicates' token lists, keeping their records, flags and
the site's glyph strings, and moves exactly its records, with every record's three token lists in step; R732's step H
runs unchanged (613 rows, 111 withheld marks, R732's edge marks and inner losses); the open variants, the resolution of
R732's MA 6a variant and the flags are where the tables put them, every other inherited annotation is R732's unchanged,
and the annotation guards raise; the censuses (duplicates, lost signs and uncounted gaps, glyph strings, words,
translatedWords) are the report's; the recorded checks explain every difference from PR #14's build and are repeated
where the local inputs are present; the report records the module it was made from. Since R735 added step G6, R734's
own layer is R710's build without R735 (it rebuilds byte for byte), and R734's numbers that the manifest held before
R735 come from R734's own report."""
import collections
import copy
import csv
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r734"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
NL, DIV, LAC = "\n", "\U00010101", "\U0001076B"
R732_LAYER = "1300f4e619e7641e101a1ccbb578af4feb2131905d723e78b095a5b9b29b5232"
R732_LOG = "3dd683554a388cb24d57eb57488f97ce1541a90a1c90fc28454a0f509d8c096b"
R734_LAYER = "9dfbc914ce0b50066af0bafc632fa6a460efdd43529872b961e8969ed7dd6f3c"     # committed at fc75ce4
R734_LOG = "9c58e14d1e4008fe4befcd9b768a149d5315b25449653b9d6f343261b883090f"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def log_text(rows):
    return "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
        "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in rows)


def content(rec):
    return {k: v for k, v in rec.items() if k != "r710"}


class R734CorrigendaDuplicatesErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r734_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r734
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r735=False)         # R734's layer (R735 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r734=False)[1:3]                # R732's layer
        cls.data = json.loads((REPORT / "corrigenda_duplicates_errata.json").read_text(encoding="utf-8"))
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.undo = cls.mod.h_undo(cls.log.rows)

    def tw(self, rid):
        return self.layer[rid]["transliteratedWords"]

    def tr(self, rid):
        return self.layer[rid]["translatedWords"]

    def test_r732_layer_rebuilds_byte_for_byte(self):
        text = json.dumps(self.pre, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), R732_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R732_LOG)
        self.assertEqual(len(self.pre_log.held), 110)
        with self.assertRaises(ValueError):                     # R734 is defined on top of R732
            self.r710.build(with_r732=False, with_r734=True)
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"      # R734's own layer, rebuilt
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), R734_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest(), R734_LOG)

    def test_every_baseline_anchored_edit_names_the_tokens_it_expects(self):
        self.assertEqual(self.mod.guards(self.base), [])
        anchored = [r for r in self.mod.TEXT if not self.mod.TEXT[r]["after_steps"]]
        self.assertEqual(len(anchored), 13)
        broken = json.loads(json.dumps(self.base["MA6a"]))
        broken["transliteratedWords"][4] = "36"
        with self.assertRaises(AssertionError):
            self.mod.apply_record("MA6a", broken)
        broken = json.loads(json.dumps(self.base["KNWa51"]))
        broken["transcription"] = LAC
        with self.assertRaises(AssertionError):                   # a glyph-string fragment that no longer occurs
            self.mod.apply_record("KNWa51", broken)
        broken = json.loads(json.dumps(self.base["FOZc1"]))
        broken["words"].append(DIV)
        with self.assertRaises(AssertionError):                   # an emptied record names every token it removes
            self.mod.apply_record("FOZc1", broken)
        broken = json.loads(json.dumps(self.base["FOZc1"]))
        for f in ("words", "transliteratedWords", "translatedWords"):
            broken[f].append(DIV)                                 # one more token, in step in all three lists
        with self.assertRaises(AssertionError) as cm:             # an emptied record ends with its three lists empty
            self.mod.apply_record("FOZc1", broken)
        self.assertIn("keeps tokens", str(cm.exception))
        for rid in ("HT128a", "KNZc6", "KH79", "PEWy5"):          # their edits expect earlier steps' tokens
            with self.assertRaises(AssertionError):
                self.mod.apply_record(rid, json.loads(json.dumps(self.base[rid])))
        self.assertEqual(self.mod.record_guards("KAMZb1", self.base["KAMZb1"]), [])   # the build's comparison with the
        self.assertEqual(self.mod.TEXT["KAMZb1"]["after_steps"], ["G4"])               # logged steps guards it

    def test_a_wrong_after_steps_stops_the_build(self):
        """The comparison with the logged steps stops the build, also where the edits would still find their tokens."""
        r710 = _load("r710_for_r734_after_steps_test", "analysis/r710_current_corpus.py")
        for rid, wrong in (("MA6a", ["A"]), ("KAMZb1", []), ("KH79", ["G3"]), ("HT128a", ["G4"]), ("MYZf1", ["G4"])):
            spec = r710.r734.TEXT[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_step_g5_moves_exactly_its_records(self):
        """The text moves in exactly step G5's records (R732's step H is unchanged); G5's rows are R734's report's;
        every record's three token lists are in step."""
        changed = {r for r in self.layer if content(self.layer[r]) != content(self.pre[r])}
        self.assertEqual(changed, set(self.mod.TEXT))
        self.assertEqual(len(changed), 18)
        rows = [r for r in self.log.rows if r[1] == "G5"]
        self.assertEqual(len(rows), 24)
        self.assertEqual([list(r) for r in rows], self.data["g5_rows"])
        self.assertEqual([r for r, rec in self.layer.items() if not self.mod.in_step(rec)], [])
        for rid, rec in self.data["g5_records"].items():
            self.assertEqual(rec, {f: self.layer[rid].get(f) for f in self.mod.TEXT_FIELDS}, rid)
        for rid in self.mod.TEXT:
            self.assertIn("G5", self.layer[rid]["r710"]["corrections"], rid)
        self.assertEqual(sum(len(s["edits"]) for s in self.mod.TEXT.values()), 17)
        self.assertEqual(sum(len(v) for s in self.mod.TEXT.values() for v in s["strings"].values()), 9)
        by_change = collections.Counter(c for s in self.mod.TEXT.values() for c in s["changes"])
        self.assertEqual(dict(by_change), {"R734-01": 2, "R734-02": 1, "R734-03": 1, "R734-04": 1, "R734-05": 5,
                                           "R734-06": 6, "R734-07": 1, "R734-10": 1})

    def test_string_rows_take_their_kind(self):
        kinds = collections.defaultdict(set)
        for r in self.log.rows:
            if r[1] == "G5" and r[3] in ("parsedInscription", "transcription", "parsedInscription, transcription"):
                kinds[(r[0], r[3])].add(r[2])
        self.assertEqual(kinds[("MA6a", "parsedInscription, transcription")], {"numeral_as_editions"})
        self.assertEqual(kinds[("KNWa51", "parsedInscription, transcription")], {"unread_sign_as_editions"})
        self.assertEqual(kinds[("HT128a", "parsedInscription")], {"entry_both_editions_print"})
        self.assertEqual(kinds[("HT128a", "transcription")], {"entry_both_editions_print"})
        self.assertEqual(kinds[("KNZc6", "parsedInscription")], {"line_break_as_editions"})
        self.assertEqual(kinds[("KAMZb1", "parsedInscription")], {"unread_signs_not_dividers"})
        self.assertEqual(len([r for r in self.log.rows if r[1] == "G5" and r[0] == "KNZc6"]), 3)

    def test_step_h_rows(self):
        """613 rows by R732's unchanged rule: G5 removes the rows on KH 79 and HT 9b and moves HT 128a's MA-RI[ row three
        tokens on; 111 withheld marks (HT 128a's new GRA); R732's edge marks and inner losses."""
        r732 = self.r710.r732
        rows = [r for r in self.log.rows if r[1] == "H"]
        self.assertEqual(len(rows), 613)
        self.assertEqual(len(rows), self.data["step_h"]["r734_rows"])      # R734's report (the manifest moved on)
        self.assertEqual(len(self.log.held), 111)
        hr = self.mod.step_h_rows(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held, r732.EDGE_REF)
        self.assertEqual((hr["r732_rows"], hr["r734_rows"]), (615, 613))
        self.assertEqual(hr["gone"], [["HT9b", "WA-JA-PI", "WA-JA-PI["], ["KH79", "PA-DA", "]PA-DA["]])
        self.assertEqual(hr["added"], [])
        self.assertEqual(hr["moved"], [["HT128a", "MA-RI", "MA-RI[", "token 26", "token 29"]])
        self.assertEqual((hr["withheld"], hr["withheld_labels_moved"]), ([110, 111], {"GRA": [15, 16]}))
        self.assertTrue(hr["edge_unchanged"])
        self.assertEqual(sorted(map(tuple, hr["edge"])), sorted(r732.EDGE_ROWS))
        inner = self.mod.inner_losses(self.log.rows, r732.EDGE_REF)
        self.assertEqual(sorted(inner), sorted(r732.INNER_LOSSES))
        self.assertEqual(json.loads(json.dumps({**hr, "inner_losses": inner})), self.data["step_h"])

    def test_corrections(self):
        self.assertEqual((self.tw("MA6a")[4], self.tr("MA6a")[4], self.layer["MA6a"]["words"][4]),
                         ("45", "45", "\U00010113\U0001010B"))      # GORILA V 75's corrigendum and Younger
        for f in ("parsedInscription", "transcription"):
            self.assertIn("\U00010705\U00010113\U0001010B", self.layer["MA6a"][f], f)
            self.assertNotIn("\U00010112\U0001010B", self.layer["MA6a"][f], f)
        self.assertEqual(self.tw("HT128a")[23:27], ["GRA", "1", NL, "GRA+KU"])        # ]GRA 1 on a token line of its own
        self.assertEqual(self.layer["HT128a"]["words"][23], LAC + "\U00010649" + LAC)
        self.assertEqual(self.tr("HT128a")[23:25], ["grain", "1"])
        self.assertEqual(self.tw("HT128a")[29], "MA-RI[")
        self.assertEqual(self.layer["HT128a"]["parsedInscription"], "".join(self.layer["HT128a"]["words"]))
        self.assertEqual(self.tw("KNZc6")[:4], ["*34-TI-RI", NL, "A-DI-DA-KI-TI-PA-KU", DIV])   # GORILA IV 121's lines
        self.assertEqual(self.layer["KNZc6"]["parsedInscription"], "".join(self.layer["KNZc6"]["words"]))
        self.assertEqual(self.layer["KNZc6"]["parsedInscription"], self.layer["KNZc6"]["transcription"])
        self.assertEqual(self.tw("KAMZb1"), ["NU-RO", "[?]-[?]-[?]"])
        self.assertEqual(self.layer["KAMZb1"]["parsedInscription"], "".join(self.layer["KAMZb1"]["words"]))
        self.assertEqual(self.layer["KAMZb1"]["transcription"], self.base["KAMZb1"]["transcription"])  # the site's text
        self.assertEqual((self.tw("HT9b")[3], self.tr("HT9b")[3]), ("WA-JA-PI-[?]", "WA-JA-PI"))      # the gloss stays
        self.assertEqual(self.layer["HT9b"]["words"][3], self.base["HT9b"]["words"][3])          # the site's glyph
        self.assertEqual((self.tw("MYZf2"), self.tr("MYZf2"), self.layer["MYZf2"]["words"]), (["AI"], ["AI"], ["\U00010041"]))
        self.assertEqual((self.tw("KNWa51"), self.tr("KNWa51"), self.layer["KNWa51"]["words"]), (["[?]"], ["[?]"], [LAC]))
        for f in ("parsedInscription", "transcription"):
            self.assertEqual(self.layer["KNWa51"][f], LAC, f)

    def test_emptied_records(self):
        """The KH 79 rule (the user's decision of 2026-10-23; decision Q1 A for the others): the three token lists are
        empty, the record, its flags and the site's glyph strings stay, and its legible signs are in the record that keeps
        the text (MY Zf 1's A 529 aside: MY Zf 2 reads AI, with A 529 as its open variant)."""
        self.assertEqual(len(self.mod.DUPLICATES), 11)
        for rid, keeper in self.mod.DUPLICATES.items():
            rec = self.layer[rid]
            self.assertEqual([rec.get(f) for f in ("words", "transliteratedWords", "translatedWords")], [[], [], []], rid)
            for f in ("parsedInscription", "transcription"):
                self.assertEqual(rec.get(f), self.base[rid].get(f), (rid, f))
            self.assertTrue(rec["r710"]["flags"][-1].startswith("duplicate_record"), rid)
            self.assertTrue(self.layer[keeper].get("words"), keeper)
        self.assertEqual(self.layer["KH79"]["r710"]["flags"],
                         self.r710.r732.FLAGS["KH79"] + self.mod.FLAGS["KH79"])      # R734's flag after R732's (P10)
        dup = self.mod.duplicate_census(self.pre, self.layer)
        self.assertEqual(dup["unexplained"], [])
        self.assertEqual(sorted(r for r, x in dup["records"].items() if x["signs_missing_in_keeper"]), ["MYZf1"])
        self.assertEqual((dup["records_with_tokens"], dup["empty_records"]), ([1707, 1696], [14, 25]))
        self.assertEqual(dup["now_empty"], sorted(self.mod.DUPLICATES))
        self.assertEqual(json.loads(json.dumps(dup)), self.data["duplicate_census"])

    def test_open_variants_resolution_and_flags(self):
        ann = {rid: rec["r710"] for rid, rec in self.layer.items() if "r710" in rec}
        n = 0
        for rid, vs in self.mod.OPEN_VARIANTS.items():
            for v in vs:
                hit = [x for x in ann[rid]["open_variants"] if {k: x.get(k) for k in v if k != "layer"} ==
                       {k: v[k] for k in v if k != "layer"}]
                self.assertEqual(len(hit), 1, rid)
                if "layer" in v:
                    self.assertEqual((hit[0]["layer"]["round"], hit[0]["layer"]["reading"]),
                                     ("R734", " ".join(v["layer"]["reading"])))
                n += 1
        self.assertEqual((n, len(self.mod.OPEN_VARIANTS)), (89, 71))
        self.assertTrue(all(v["source"].startswith("R734:") for vs in self.mod.OPEN_VARIANTS.values() for v in vs))
        self.assertFalse([x for x in ann["MA6a"].get("open_variants", []) if x["source"].startswith("R732:")])
        res = [x for x in ann["MA6a"]["resolved_variants"] if x["resolution"]["round"] == "R734"]
        self.assertEqual(len(res), 1)
        self.assertEqual((res[0]["resolution"]["decision"], res[0]["resolution"]["step"], res[0]["resolution"]["reads"],
                          res[0]["resolution"]["translatedWords"], res[0]["alternative"]),
                         ("R732-MA6a", "G5", "alternative", "in step since R734's step G5: '45' for 45", "45 (Younger)"))
        counts = self.data["layer"]                       # R734's report: the manifest's values before R735
        self.assertEqual((counts["open_variant_records"], counts["open_variants"], counts["resolved_variant_records"]),
                         (146, 196, 10))
        self.assertEqual(counts["open_variants"], sum(len(a.get("open_variants", [])) for a in ann.values()))
        old_flags = {rid for rid, rec in self.pre.items() if (rec.get("r710") or {}).get("flags")}
        self.assertEqual(sorted(rid for rid, a in ann.items() if a.get("flags")), sorted(old_flags | set(self.mod.FLAGS)))
        self.assertEqual(sum(len(f) for f in self.mod.FLAGS.values()), 17)
        for rid, _ in self.mod.UNCOUNTED_GAPS:
            self.assertTrue(any(f.startswith("uncounted_gap: ") for f in ann[rid]["flags"]), rid)
        self.assertEqual([r for r in self.pre if "r710" in self.pre[r] and "r710" not in self.layer[r]], [])

    def test_inherited_annotations_carry_over_unchanged(self):
        """R734's own variants and flags come last in each record; with them set aside, every record's open variants,
        resolutions and flags are R732's (build(with_r734=False)), except the R732 variant RESOLVED_VARIANTS settle, which
        moves to the resolutions."""
        own_v = {rid: len(vs) for rid, vs in self.mod.OPEN_VARIANTS.items()}
        own_f = {rid: len(fl) for rid, fl in self.mod.FLAGS.items()}
        own_r = {rid: len(es) for rid, es in self.mod.RESOLVED_VARIANTS.items()}
        for rid in sorted(self.layer):
            new, old = self.layer[rid].get("r710") or {}, self.pre[rid].get("r710") or {}
            ov, fl, rv = list(new.get("open_variants", [])), list(new.get("flags", [])), list(new.get("resolved_variants", []))
            k, kf, kr = len(ov) - own_v.get(rid, 0), len(fl) - own_f.get(rid, 0), len(rv) - own_r.get(rid, 0)
            want = copy.deepcopy(old.get("open_variants", []))
            for e in self.mod.RESOLVED_VARIANTS.get(rid, []):
                m = e["match"]
                want = [x for x in want if not (x.get("locus") == m["locus"] and x.get("source", "").startswith(
                    m["source_prefix"]))]
            self.assertEqual(ov[:k], want, rid)
            self.assertEqual(ov[k:], [json.loads(json.dumps({**v, **({"layer": {"round": "R734", "step": v["layer"]["step"],
                                                                                "reading": " ".join(v["layer"]["reading"]),
                                                                                "note": v["layer"]["note"]}}
                                                                    if "layer" in v else {})}))
                                      for v in self.mod.OPEN_VARIANTS.get(rid, [])], rid)
            self.assertEqual(rv[:kr], old.get("resolved_variants", []), rid)
            self.assertEqual(fl[:kf], old.get("flags", []), rid)
            self.assertEqual(fl[kf:], self.mod.FLAGS.get(rid, []), rid)

    def test_annotation_guards_raise(self):
        """R734's pass re-checks the inherited annotations: a broken one, a resolution R732 made that no longer holds, or
        a variant to resolve that is not open raises."""
        snap = copy.deepcopy(self.pre)
        inherited_v = {rid: [dict(x) for x in rec["r710"].get("open_variants", [])]
                       for rid, rec in snap.items() if rec.get("r710", {}).get("open_variants")}
        inherited_r = {rid: copy.deepcopy(rec["r710"]["resolved_variants"]) for rid, rec in snap.items()
                       if rec.get("r710", {}).get("resolved_variants")}
        inherited_f = {rid: rec["r710"]["flags"] for rid, rec in snap.items() if rec.get("r710", {}).get("flags")}
        dec = self.r710.r654d.DECISIONS
        kw = dict(r729=self.r710.r729, r730=self.r710.r730, r731=self.r710.r731, r732=self.r710.r732)
        out = self.mod.annotate(self.layer, inherited_v, inherited_r, inherited_f, self.log.rows, self.log.held, dec, **kw)
        self.assertEqual(out[0], {rid: rec["r710"]["open_variants"] for rid, rec in self.layer.items()
                                  if "open_variants" in rec.get("r710", {})})
        broken = copy.deepcopy(inherited_v)
        [x for x in broken["PE2"] if "layer" in x][0]["layer"]["reading"] = "RU-PI-[?]-*305"
        with self.assertRaises(AssertionError):                   # an inherited reading the layer lacks
            self.mod.annotate(self.layer, broken, inherited_r, inherited_f, self.log.rows, self.log.held, dec, **kw)
        rows = [r for r in self.log.rows if not (r[0] == "HT17" and r[1] == "G4" and r[3] == "token 5")]
        with self.assertRaises(AssertionError):                   # R732's HT 17 resolution: its G4 row is gone
            self.mod.annotate(self.layer, inherited_v, inherited_r, inherited_f, rows, self.log.held, dec, **kw)
        gone = copy.deepcopy(inherited_v)
        gone["MA6a"] = [x for x in gone["MA6a"] if not x["source"].startswith("R732:")]
        with self.assertRaises(AssertionError):                   # the R732 variant to resolve is not open
            self.mod.annotate(self.layer, gone, inherited_r, inherited_f, self.log.rows, self.log.held, dec, **kw)

    def test_lost_signs_and_uncounted_gaps(self):
        ls_pre, ls = self.mod.lost_sign_census(self.pre), self.mod.lost_sign_census(self.layer)
        self.assertEqual((ls_pre["tokens"], ls_pre["records"]), (86, 68))
        self.assertEqual(ls_pre["by_position"], {"alone": 13, "inner": 28, "leading": 23, "trailing": 22})
        self.assertEqual((ls["tokens"], ls["records"]), (88, 70))           # HT 9b's WA-JA-PI-[?], KN Wa 51's [?]
        self.assertTrue(ls["uncounted_gaps_hold"])
        self.assertEqual(json.loads(json.dumps({"r732": ls_pre, "r734": ls})), self.data["lost_signs"])

    def test_glyph_strings(self):
        gs_pre, gs = self.mod.glyph_string_census(self.pre), self.mod.glyph_string_census(self.layer)
        self.assertEqual((gs_pre["equal"], gs_pre["differs"], gs_pre["empty"]), (1605, 101, 15))
        self.assertEqual((gs["equal"], gs["differs"], gs["empty"]), (1595, 111, 15))
        moves = self.mod.glyph_string_moves(gs_pre, gs)
        self.assertEqual(moves, {"now_equal": ["KAMZb1"], "now_empty": [], "now_differing": sorted(self.mod.DUPLICATES)})
        self.assertEqual(self.data["glyph_strings"]["emptied_records_differ"], sorted(self.mod.DUPLICATES))
        self.assertEqual(json.loads(json.dumps(gs)), self.data["glyph_strings"]["r734"])

    def test_words(self):
        wc = self.mod.word_census(self.pre, self.layer)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"]), ([594, 594], [854, 853]), name)
            self.assertEqual(wc[name]["tokens_moved"], {"*306-TA-JE": [2, 1]}, name)      # FO Zc 1 emptied
        self.assertEqual(self.data["word_census"], wc)

    def test_translated_words(self):
        res = self.mod.translated_words_residue(self.base, self.layer, self.undo, self.r710.r731)
        self.assertEqual((res["n_out_of_step"], res["n_stale_in_place"]), (0, 0))
        self.assertEqual(res["kept_by_design"]["G5"], ["HT9b"])
        self.assertEqual(res["kept_by_design"]["G4"], ["HT115b", "SYZb7"])
        self.assertEqual(json.loads(json.dumps(res)), self.data["translated_words"])

    def test_labels_contradict_no_stored_glyph(self):
        self.assertEqual(self.r710.r709.label_glyph_errata(self.layer), [])
        stripped = {rid: {**rec, "transliteratedWords": self.mod.without_h(rid, rec, self.undo)["transliteratedWords"]}
                    for rid, rec in self.layer.items()}
        self.assertEqual(self.r710.r709.label_glyph_errata(stripped), [])

    def test_recorded_build_check_and_census(self):
        chk = self.data["build_check"]
        self.assertIsNotNone(chk)
        self.assertEqual(self.data["build_sha256"], self.mod.BUILD_SHA256)
        self.assertEqual(sorted(chk["text"]), sorted(self.mod.TEXT))
        self.assertEqual(chk["unexplained"], [])
        self.assertEqual(chk["equal_to_build"], self.mod.G5_EQUAL_TO_BUILD)
        self.assertTrue(chk["other_fields_as_recorded"])
        self.assertEqual(chk["other_fields_moved_by_the_build"], self.mod.OUTSIDE)
        cen = self.data["census"]
        self.assertEqual(cen["unexplained"], [])
        self.assertEqual(len(cen["differs"]) + cen["equal_to_build"], len(self.base))
        for rid in self.mod.NOTES["R734 vs PR #14"]["records"]:          # each listed record differs from the build
            self.assertIn(rid, cen["differs"], rid)
            self.assertIn("R734 vs PR #14", cen["differs"][rid]["explained_by"], rid)

    def test_against_the_build_where_present(self):
        if not self.mod.BUILD.exists() or hashlib.sha256(self.mod.BUILD.read_bytes()).hexdigest() != self.mod.BUILD_SHA256:
            self.skipTest("the PR build is a local copy (set LINA_PR14_BUILD to R728's build)")
        build = self.mod.read_build(self.mod.BUILD)
        notes = {**{f"R729 {k}": v for k, v in self.r710.r729.NOTES.items()},
                 **{f"R730 {k}": v for k, v in self.r710.r730.NOTES.items()},
                 **{f"R731 {k}": v for k, v in self.r710.r731.NOTES.items()},
                 **{f"R732 {k}": v for k, v in self.r710.r732.NOTES.items()}, **self.mod.NOTES}
        self.assertEqual(self.mod.build_check(self.layer, build, self.undo, notes), self.data["build_check"])
        self.assertEqual(self.mod.census(self.base, build, self.layer, self.undo, notes), self.data["census"])

    def test_corrigenda_census(self):
        """GORILA V's corrigenda census: recorded in the report, and repeated where the investigation's table is present."""
        cg = self.data["corrigenda_census"]
        self.assertTrue(cg["as_recorded"])
        self.assertEqual(cg["classes"], dict(sorted(self.mod.CENSUS_SUMMARY["corrigenda"]["classes"].items())))
        self.assertEqual(cg["correction_rows"], ["HT128a", "MA6a"])
        if self.mod.CORRIGENDA_TSV.exists():
            with self.mod.CORRIGENDA_TSV.open(encoding="utf-8", newline="") as fh:
                rows = list(csv.DictReader(fh, delimiter="\t"))
            got = self.mod.corrigenda_census(rows)
            got["input_sha256"] = self.mod.text_sha(self.mod.CORRIGENDA_TSV)
            self.assertEqual(got, cg)

    def test_tables(self):
        """The tables' own invariants: every emptied record has its flag and its keeper, every uncounted gap its flag,
        the notes' PR #14 list names every G5 record, and a malformed entry stops the tables' check."""
        self.mod._check_tables()
        self.assertEqual(self.mod.NOTES["R734 vs PR #14"]["records"], sorted(self.mod.TEXT))
        self.assertIn("GORILA I-IV's apparatus, a later census (R734)", self.mod.NOTES)
        self.assertNotIn("editions' alternatives (R734 I1)", self.mod.NOTES)        # decision Q5 B replaces it
        self.assertFalse(any("̤" in v["source"] + v["alternative"] for vs in self.mod.OPEN_VARIANTS.values()
                             for v in vs))                                       # GORILA's underdot is U+0323
        spec = self.mod.FLAGS["PRZa1"]
        saved = list(spec)
        try:
            spec[0] = spec[0].replace("uncounted_gap: ", "uncounted gap ")
            with self.assertRaises(AssertionError):
                self.mod._check_tables()
        finally:
            spec[:] = saved
        self.mod._check_tables()

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["input_hashes"]["r734_module"],          # the report is the module's current output
                         self.mod.text_sha(ROOT / "analysis" / "r734_corrigenda_duplicates_errata.py"))
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"            # R734's layer, rebuilt
        self.assertEqual(self.data["layer"]["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual(self.data["layer"]["sha256"], R734_LAYER)                     # committed until R735
        self.assertTrue(self.data["layer"]["committed"])
        self.assertEqual(json.loads(json.dumps(self.mod.TEXT, ensure_ascii=False)), self.data["text"])
        self.assertEqual(self.manifest["inputs"]["r734_module"],
                         self.r710.text_sha256(ROOT / "analysis" / "r734_corrigenda_duplicates_errata.py"))


if __name__ == "__main__":
    unittest.main()
