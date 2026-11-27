"""R738: lost elements of complex signs and SKO Zc 1, step G8 as data. build(with_r738=False) is R737's layer and change
log byte for byte; each record's edits name the tokens they expect, and a broken record raises; a wrong list of earlier
steps stops the build; step G8 moves exactly KH 8, MA 6a and MA 6c, in four tokens of transliteratedWords (the site's
label with '+[ ]' added; glyphs, glosses and glyph strings kept), and no row of step H; R737's three flags
lost_element_not_in_label are withdrawn and SKO Zc 1's open variant is where the table puts it, and every other
inherited annotation is R737's unchanged; the annotation guards raise (a failing inherited entry or resolution, a
withdrawn flag that is not found exactly once, a note check that no longer holds, R738's own 'layer' entry without its
row); the censuses (lost signs, glyph strings, words, translatedWords) are the report's and do not move, and the tokens
with '+[ ]' go from 13 to 17; R736's census, run again, is recorded (on R737's layer it gives what R737's report
records; four rows move to LINA_NOTATION; no candidate is left), every reason's check holds on the new layer and fails
on R737's, and the whole is repeated where LINA_YOUNGER_COMMENTARY holds the site's copy; the layer differs from PR
#14's final build in R737's records and in MA 6a and MA 6c (repeated where LINA_PR14_FINAL_BUILD holds the pinned copy);
the report records the module it was made from.

Since R740 the layer has moved on: the tests rebuild R738's layer with build(with_r740=False) and read the manifest's
values as R738 left them from R738_MANIFEST (the manifest committed with R738, unchanged up to 96bf2ce)."""
import copy
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r738" / "lost_elements_errata.json"
R737_REPORT = ROOT / "reports" / "r737" / "younger_census_errata.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
NL, DIV, LAC = "\n", "\U00010101", "\U0001076B"
VIR, HIDE = "\U00010647", "\U00010652"
R737_LAYER = "8c6ee7ec29b3e0336342a5506b1b731bf1486d80a04279d399ca1ad81c423385"
R737_LOG = "93a2f6f0f287515455efb3bc32d13367a4aced6880a14ca82f9cb5508c5e9769"
NAMED = ["KH8", "MA6a", "MA6c", "SKOZc1"]
R738_LAYER = "cd5066754f164a09220a809b2c9565cd679479590908a92391f7409f6c1ccec7"
R738_LOG = "49e964153ecb4e4b9e665fbcc33df48c7d556ef856fff4be6880adc73212d824"
R738_MANIFEST = {                       # the manifest's values as R738 left them (R740 moved the layer on)
    "outputs": {"linear_a_current.json": R738_LAYER, "changelog.tsv": R738_LOG},
    "changed_records": 459,
    "corrections": {"A": 69, "B": 6, "B2": 4, "C": 10, "D": 1, "E": 13, "F": 17, "G": 21, "G2": 95, "G3": 46,
                    "G4": 200, "G5": 24, "G6": 18, "G7": 2, "G8": 4, "H": 607, "M": 53, "T": 72},
    "open_variant_records": 148, "open_variants": 199, "resolved_variant_records": 11}
G8 = [("KH8", 19, "VIR+[?]", "VIR+[?]+[ ]"), ("MA6a", 0, "HIDE+[?]", "HIDE+[?]+[ ]"),
      ("MA6c", 3, "HIDE+[?]", "HIDE+[?]+[ ]"), ("MA6c", 6, "HIDE+[?]", "HIDE+[?]+[ ]")]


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


def ann(layer, rid, key):
    return (layer[rid].get("r710") or {}).get(key, [])


class R738LostElementsErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r738_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r738
        cls.r737 = cls.r710.r737
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r740=False)         # R738's layer (R740 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r738=False)[1:3]                # R737's layer
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.r737_data = json.loads(R737_REPORT.read_text(encoding="utf-8"))
        cls.manifest = R738_MANIFEST                                               # as R738 left it
        cls.manifest_now = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.kw = dict(r729=cls.r710.r729, r730=cls.r710.r730, r731=cls.r710.r731, r732=cls.r710.r732,
                      r734=cls.r710.r734, r735=cls.r710.r735, r737=cls.r710.r737)

    def test_r737_layer_rebuilds_byte_for_byte(self):
        text = json.dumps(self.pre, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), R737_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R737_LOG)
        self.assertEqual(self.r737_data["layer"]["sha256"], R737_LAYER)            # R737's own report
        self.assertEqual((self.data["layer"]["r737_sha256"], self.mod.PRE_R738_SHA256), (R737_LAYER, R737_LAYER))
        self.assertEqual((self.data["layer"]["r737_changelog_sha256"], self.mod.PRE_R738_LOG_SHA256),
                         (R737_LOG, R737_LOG))
        self.assertEqual(len(self.pre_log.held), 111)
        with self.assertRaises(ValueError):                     # R738 is defined on top of R737
            self.r710.build(with_r737=False, with_r738=True)

    def test_the_edits_name_the_tokens_they_expect(self):
        self.assertEqual(sorted(self.mod.TEXT), ["KH8", "MA6a", "MA6c"])
        self.assertEqual({rid: s["after_steps"] for rid, s in self.mod.TEXT.items()},
                         {"KH8": ["E", "T", "G4"], "MA6a": ["G5"], "MA6c": []})
        for rid in self.mod.TEXT:                                 # R737's records, as step H left them
            self.assertEqual(self.mod.record_guards(rid, self.pre[rid]), [], rid)
        self.assertTrue(self.mod.record_guards("KH8", self.base["KH8"]))           # step E re-indexed KH 8
        self.assertEqual(self.mod.record_guards("MA6c", self.base["MA6c"]), [])    # no earlier step: the baseline's
        broken = json.loads(json.dumps(self.pre["MA6c"]))
        broken["transliteratedWords"][6] = "HIDE+B"
        with self.assertRaises(AssertionError) as cm:
            self.mod.apply_record("MA6c", broken)
        self.assertIn("expected ['HIDE+[?]']", str(cm.exception))
        done = json.loads(json.dumps(self.layer["MA6a"]))           # the edit does not run twice
        with self.assertRaises(AssertionError):
            self.mod.apply_record("MA6a", done)
        broken = json.loads(json.dumps(self.pre["KH8"]))
        broken["words"].append(DIV)                               # one more glyph token, in one list only
        with self.assertRaises(AssertionError) as cm:
            self.mod.apply_record("KH8", broken)
        self.assertIn("out of step", str(cm.exception))

    def test_a_wrong_after_steps_stops_the_build(self):
        r710 = _load("r710_for_r738_after_steps_test", "analysis/r710_current_corpus.py")
        for rid, wrong in (("KH8", ["E", "T"]), ("KH8", ["E", "T", "G4", "H"]), ("MA6a", []), ("MA6c", ["G5"])):
            spec = r710.r738.TEXT[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_step_g8_moves_exactly_its_records(self):
        changed = {r for r in self.layer if content(self.layer[r]) != content(self.pre[r])}
        self.assertEqual(changed, {"KH8", "MA6a", "MA6c"})
        rows = [r for r in self.log.rows if r[1] == "G8"]
        self.assertEqual((len(rows), self.manifest["corrections"]["G8"]), (4, 4))
        self.assertEqual([list(r) for r in rows], self.data["g8_rows"])
        self.assertEqual([(r[0], r[3], r[4], r[5]) for r in rows],
                         [(rid, f"transliteratedWords token {i}", a, b) for rid, i, a, b in G8])
        self.assertEqual({r[2] for r in rows}, {"lost_element_as_both_editions"})
        self.assertEqual([r for r, rec in self.layer.items() if not self.mod.in_step(rec)], [])
        self.assertEqual(self.data["g8_records"], {rid: {f: self.layer[rid].get(f) for f in self.mod.TEXT_FIELDS}
                                                   for rid in ("KH8", "MA6a", "MA6c")})
        self.assertEqual({rid: self.layer[rid]["r710"]["corrections"] for rid in self.mod.TEXT},
                         {"KH8": ["E", "T", "G4", "G8", "H"], "MA6a": ["G5", "G8"], "MA6c": ["G8"]})
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)), (1262, 459))
        self.assertEqual((sum(self.manifest["corrections"].values()), self.manifest["changed_records"]), (1262, 459))
        self.assertEqual(self.data["corrections"], {"r737": [1258, 458], "r738": [1262, 459]})
        edit = self.mod.g8_edit(self.pre, self.layer)
        self.assertTrue(edit["holds"])
        self.assertEqual(json.loads(json.dumps(edit)), self.data["g8_edit"])

    def test_the_corrections(self):
        """The four tokens: the site's label with '+[ ]' added; the glyph, the gloss and both glyph strings are the
        site's; MA 6b and MA 6d keep the plain HIDE+[?]; step H marks none of the new tokens."""
        glyphs = {("KH8", 19): VIR + LAC, ("MA6a", 0): LAC + HIDE + LAC, ("MA6c", 3): HIDE + LAC,
                  ("MA6c", 6): LAC + HIDE + LAC}
        glosses = {"KH8": "VIR+[?]", "MA6a": "hide?", "MA6c": "hide?"}
        r731, r732 = self.r710.r731, self.r710.r732
        for rid, i, old, new in G8:
            a, b = self.pre[rid], self.layer[rid]
            self.assertEqual((a["transliteratedWords"][i], b["transliteratedWords"][i]), (old, new), (rid, i))
            self.assertEqual((a["words"][i], b["words"][i]), (glyphs[(rid, i)],) * 2, (rid, i))
            self.assertEqual((a["translatedWords"][i], b["translatedWords"][i]), (glosses[rid],) * 2, (rid, i))
            self.assertIsNone(self.r710.mark_damage(new, b["words"][i]))               # no mark by R731's rule
            self.assertIsNone(r732.edge_marks(rid, new, b["words"][i]))                # nor an edge mark
            self.assertFalse(r731.eligible(rid, new))
            for f in ("words", "translatedWords", "parsedInscription", "transcription"):
                self.assertEqual(a[f], b[f], (rid, f))
        for rid in ("MA6b", "MA6d"):
            self.assertEqual(self.layer[rid]["transliteratedWords"][0], "HIDE+[?]", rid)
            self.assertNotIn("r710", self.layer[rid], rid)
        self.assertEqual(self.mod.g8_undo(), {(rid, i): old for rid, i, old, _ in G8})

    def test_step_h_does_not_move(self):
        r732 = self.r710.r732
        hr = self.mod.step_h(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held, r732.EDGE_REF)
        self.assertEqual((hr["r737_rows"], hr["r738_rows"], hr["gone"], hr["added"], hr["changed"]),
                         (607, 607, [], [], []))
        self.assertEqual(hr["r738_rows"], self.manifest["corrections"]["H"])
        self.assertEqual((self.mod.H_ROWS, self.mod.H_WITHHELD), (607, 111))
        self.assertTrue(hr["edge_as_recorded"] and hr["inner_losses_as_recorded"] and hr["withheld_equal"])
        self.assertEqual((hr["withheld"], hr["g8_tokens_marked_or_held"]), ([111, 111], []))
        self.assertEqual(sorted(self.mod.EDGE_ROWS_R738), sorted(self.r737.EDGE_ROWS_R737))
        self.assertEqual(sorted(self.mod.INNER_LOSSES), sorted(r732.INNER_LOSSES))
        self.assertEqual(json.loads(json.dumps(hr)), self.data["step_h"])
        self.assertEqual(self.r737_data["step_h"]["r737_rows"], hr["r737_rows"])    # R737's own report

    def test_the_variant_and_the_withdrawn_flags(self):
        (v,) = self.mod.OPEN_VARIANTS["SKOZc1"]
        self.assertEqual(ann(self.layer, "SKOZc1", "open_variants"), [self.mod.stored_variant(v)])
        self.assertEqual(ann(self.pre, "SKOZc1", "open_variants"), [])
        stored = ann(self.layer, "SKOZc1", "open_variants")[0]
        self.assertEqual(stored["layer"], {"round": "R738", "step": "H", "reading": "]QA-KI-ZU[",
                                           "note": v["layer"]["note"]})
        self.assertEqual((stored["status"], stored["locus"]), ("OPEN_EDITION_VS_YOUNGER", "token 3 (fragment B)"))
        self.assertTrue(stored["source"].startswith("R738: Younger SKO Zc 1"))
        self.assertEqual(self.layer["SKOZc1"]["transliteratedWords"], ["\U00010101", "NA-TU-*301-NE[", NL,
                                                                     "]QA-KI-ZU["])        # the text stays
        self.assertEqual(self.base["SKOZc1"]["transliteratedWords"][3], "QA-KI-TI")          # Younger's reading
        self.assertIn(("SKOZc1", "H", "hidden_damage_explicit", "token 3", "QA-KI-ZU", "]QA-KI-ZU["),
                      {tuple(r[:6]) for r in self.log.rows})
        for rid in ("KH8", "MA6a", "MA6c"):
            self.assertEqual(self.mod.FLAGS_WITHDRAWN[rid], [self.r737.FLAGS[rid][0]], rid)
            self.assertEqual(ann(self.pre, rid, "flags"), self.r737.FLAGS[rid], rid)        # R737's only flag there
            self.assertNotIn("flags", self.layer[rid]["r710"], rid)
            self.assertIn("No token form is changed", self.mod.FLAGS_WITHDRAWN[rid][0])
        self.assertEqual(self.mod.FLAGS, {})
        lay = self.data["layer"]
        self.assertEqual((lay["open_variants"], lay["open_variant_records"], lay["resolved_variants"],
                          lay["resolved_variant_records"], lay["flags"], lay["flag_records"]),
                         (199, 148, 11, 11, 41, 35))
        self.assertEqual((self.manifest["open_variant_records"], self.manifest["open_variants"],
                          self.manifest["resolved_variant_records"]), (148, 199, 11))
        counts = self.r710.r735.annotation_counts
        self.assertEqual(counts(self.layer), self.data["annotations"]["r738"])
        self.assertEqual(counts(self.pre), self.data["annotations"]["r737"])
        before = self.r737_data["layer"]                                       # R737's own report
        self.assertEqual(self.data["annotations"]["r737"], {k: before[k] for k in self.data["annotations"]["r737"]})
        self.assertEqual([r for r in self.pre if "r710" in self.pre[r] and "r710" not in self.layer[r]], [])
        moves = self.mod.annotation_moves(self.pre, self.layer)
        self.assertTrue(moves["holds"])
        self.assertEqual(moves["not_as_the_tables_say"], {})
        self.assertEqual(moves["records"], {"KH8": ["corrections", "flags"], "MA6a": ["corrections", "flags"],
                                            "MA6c": ["corrections", "flags"], "SKOZc1": ["open_variants"]})
        self.assertEqual(sorted(moves["records"]), NAMED)
        self.assertEqual(json.loads(json.dumps(moves)), self.data["annotations"]["moves"])

    def test_annotation_moves_sees_what_the_tables_do_not_say(self):
        """The check derives every record's annotation again from R737's and the tables: a withdrawn flag that stays,
        an inherited flag or variant that goes, a variant that differs from the table, a correction class out of place,
        or a move in a record that no table names fails it."""
        def broken(rid, change):
            lay = dict(self.layer)
            lay[rid] = copy.deepcopy(self.layer[rid])
            change(lay[rid].setdefault("r710", {}))
            return self.mod.annotation_moves(self.pre, lay)
        got = broken("KH8", lambda a: a.update(flags=list(self.r737.FLAGS["KH8"])))     # the withdrawn flag stays
        self.assertEqual((got["holds"], got["not_as_the_tables_say"]), (False, {"KH8": ["flags"]}))
        got = broken("MI2", lambda a: a["flags"].pop(0))                        # an inherited flag goes
        self.assertEqual(got["not_as_the_tables_say"], {"MI2": ["flags"]})
        got = broken("SKOZc1", lambda a: a["open_variants"][0]["layer"].update(step="F"))
        self.assertEqual(got["not_as_the_tables_say"], {"SKOZc1": ["open_variants"]})
        got = broken("CRZg3", lambda a: a["open_variants"].pop())               # R737's variant goes
        self.assertEqual(got["not_as_the_tables_say"], {"CRZg3": ["open_variants"]})
        got = broken("MA6a", lambda a: a.update(corrections=["G8", "G5"]))
        self.assertEqual(got["not_as_the_tables_say"], {"MA6a": ["corrections"]})
        got = broken("IOZa2", lambda a: a["resolved_variants"][0]["resolution"].update(reading="I-DA"))
        self.assertEqual(got["not_as_the_tables_say"], {"IOZa2": ["resolved_variants"]})
        got = broken("HT1", lambda a: a.update(flags=["x: y"]))                # a record no table names
        self.assertEqual((got["as_named"], got["not_as_the_tables_say"]), (False, {"HT1": ["flags"]}))

    def test_inherited_annotations_carry_over_unchanged(self):
        """With R738's own variant set aside and the withdrawn flags put back, every record's open variants,
        resolutions and flags are R737's (build(with_r738=False))."""
        for rid in sorted(self.layer):
            ov = list(ann(self.layer, rid, "open_variants"))
            k = len(ov) - len(self.mod.OPEN_VARIANTS.get(rid, []))
            self.assertEqual(ov[:k], ann(self.pre, rid, "open_variants"), rid)
            self.assertEqual(ann(self.layer, rid, "flags") + self.mod.FLAGS_WITHDRAWN.get(rid, []),
                             ann(self.pre, rid, "flags"), rid)
            self.assertEqual(ann(self.layer, rid, "resolved_variants"), ann(self.pre, rid, "resolved_variants"), rid)

    def _inherited(self):
        v = {rid: copy.deepcopy(rec["r710"]["open_variants"]) for rid, rec in self.pre.items()
             if rec.get("r710", {}).get("open_variants")}
        r = {rid: copy.deepcopy(rec["r710"]["resolved_variants"]) for rid, rec in self.pre.items()
             if rec.get("r710", {}).get("resolved_variants")}
        f = {rid: list(rec["r710"]["flags"]) for rid, rec in self.pre.items() if rec.get("r710", {}).get("flags")}
        return v, r, f

    def test_the_pass_reproduces_and_its_guards_raise(self):
        dec = self.r710.r654d.DECISIONS
        v, r, f = self._inherited()
        out = self.mod.annotate(self.layer, v, r, f, self.log.rows, self.log.held, dec, **self.kw)
        for i, key in enumerate(("open_variants", "resolved_variants", "flags")):
            self.assertEqual(out[i], {rid: rec["r710"][key] for rid, rec in self.layer.items()
                                      if key in rec.get("r710", {})}, key)
        self.assertEqual((v, r, f), self._inherited())               # the inherited objects are not changed
        broken = copy.deepcopy(v)
        [x for x in broken["PE2"] if "layer" in x][0]["layer"]["reading"] = "RU-PI-[?]-*305"
        with self.assertRaises(AssertionError) as cm:              # an inherited reading the layer lacks
            self.mod.annotate(self.layer, broken, r, f, self.log.rows, self.log.held, dec, **self.kw)
        self.assertIn("inherited 'layer' entries fail", str(cm.exception))
        rows = [x for x in self.log.rows if not (x[0] == "MA6a" and x[1] == "G5" and x[3] == "token 4")]
        with self.assertRaises(AssertionError) as cm:              # R734's MA 6a resolution: its G5 row is gone
            self.mod.annotate(self.layer, v, r, f, rows, self.log.held, dec, **self.kw)
        self.assertIn("an inherited resolution fails on the new layer", str(cm.exception))
        rows = [x for x in self.log.rows if not (x[0] == "IOZa2" and x[1] == "G7" and x[3].endswith("token 15"))]
        with self.assertRaises(AssertionError) as cm:              # R737's IO Za 2 resolution: its G7 row is gone
            self.mod.annotate(self.layer, v, r, f, rows, self.log.held, dec, **self.kw)
        self.assertIn("an inherited resolution fails on the new layer", str(cm.exception))
        changed = copy.deepcopy(r)
        changed["IOZa2"][0]["resolution"]["ref"] = "another ref"
        with self.assertRaises(AssertionError) as cm:              # a stored resolution R737's table does not yield
            self.mod.annotate(self.layer, v, changed, f, self.log.rows, self.log.held, dec, **self.kw)
        self.assertIn("the stored resolution is not the one R737's table yields", str(cm.exception))
        for n, change in ((0, lambda fl: fl["KH8"].clear()), (2, lambda fl: fl["MA6c"].append(fl["MA6c"][0]))):
            flags = copy.deepcopy(f)
            change(flags)
            with self.assertRaises(AssertionError) as cm:          # a withdrawn flag is found exactly once
                self.mod.annotate(self.layer, v, r, flags, self.log.rows, self.log.held, dec, **self.kw)
            self.assertIn(f"occurs {n} times among the inherited flags", str(cm.exception))
        moved = copy.deepcopy(self.layer)
        moved["SYZa3"]["transliteratedWords"][2] = "SI-RU"
        with self.assertRaises(AssertionError) as cm:              # R737's note no longer points at its tokens
            self.mod.annotate(moved, v, r, f, self.log.rows, self.log.held, dec, **self.kw)
        self.assertIn("an inherited note (R737) on SYZa3 no longer points at its tokens", str(cm.exception))
        rows = [x for x in self.log.rows if not (x[0] == "SKOZc1" and x[1] == "H" and x[3] == "token 3")]
        with self.assertRaises(AssertionError) as cm:              # R738's own 'layer' entry needs its step H row
            self.mod.annotate(self.layer, v, r, f, rows, self.log.held, dec, **self.kw)
        self.assertIn("R738 SKOZc1: no step H row holds ']QA-KI-ZU['", str(cm.exception))
        self.assertEqual(self.r737.NOTE_CHECKS_SUPERSEDED[0]["record"], "IOZa2")      # R737's superseded check
        saved = list(self.r737.NOTE_CHECKS_SUPERSEDED)
        try:
            self.r737.NOTE_CHECKS_SUPERSEDED[:] = []
            with self.assertRaises(AssertionError) as cm:          # R735's note on IO Za 2 fails, as R737 recorded
                self.mod.annotate(self.layer, v, r, f, self.log.rows, self.log.held, dec, **self.kw)
            self.assertIn("an inherited note (R735) on IOZa2 no longer points at its tokens", str(cm.exception))
        finally:
            self.r737.NOTE_CHECKS_SUPERSEDED[:] = saved

    def test_censuses_do_not_move(self):
        r735 = self.r710.r735
        ls_pre, ls = r735.lost_sign_census(self.pre), r735.lost_sign_census(self.layer)
        self.assertEqual(((ls_pre["tokens"], ls_pre["records"]), (ls["tokens"], ls["records"])), ((94, 74), (94, 74)))
        self.assertEqual(ls, ls_pre)
        self.assertEqual(json.loads(json.dumps({"r737": ls_pre, "r738": ls})), self.data["lost_signs"])
        gs_pre, gs = r735.glyph_string_census(self.pre), r735.glyph_string_census(self.layer)
        self.assertEqual((gs["equal"], gs["differs"], gs["empty"]), (1596, 110, 15))
        self.assertEqual(gs_pre, gs)
        self.assertEqual(self.data["glyph_strings"], json.loads(json.dumps(
            {"r737": gs_pre, "r738": gs, "moves": {"now_equal": [], "now_empty": [], "now_differing": []}})))
        wc = r735.word_census(self.pre, self.layer)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"], wc[name]["tokens_moved"]),
                             ([593, 593], [852, 852], {}), name)
        self.assertEqual(self.data["word_census"], wc)
        undo = r735.h_undo(self.log.rows)
        raw = r735.translated_words_residue(self.base, self.layer, undo, self.r710.r731)
        self.assertEqual(raw["stale_in_place"], {"G5+G8": ["MA6a"], "G8": ["MA6c"]})   # R735's rule knows no G8
        self.assertEqual(raw["stale_in_place"], self.mod.RESIDUE_SEES_G8)
        res = r735.translated_words_residue(self.base, self.layer, {**undo, **self.mod.g8_undo()}, self.r710.r731)
        self.assertEqual((res["n_out_of_step"], res["n_stale_in_place"]), (0, 0))
        self.assertEqual(res, r735.translated_words_residue(self.base, self.pre, r735.h_undo(self.pre_log.rows),
                                                            self.r710.r731))
        recorded = {"residue": res, "residue_without_g8_set_aside": raw["stale_in_place"]}
        self.assertEqual(json.loads(json.dumps(recorded)), self.data["translated_words"])
        plus_pre, plus = self.mod.lost_element_tokens(self.pre), self.mod.lost_element_tokens(self.layer)
        self.assertEqual((len(plus_pre), len(plus)), (13, 17))
        self.assertEqual(sorted(set(plus) - set(plus_pre)), [(rid, i, new) for rid, i, _, new in G8])
        self.assertEqual(json.loads(json.dumps({"r737": plus_pre, "r738": plus,
                                                "added": sorted(set(plus) - set(plus_pre))})),
                         self.data["lost_element_tokens"])

    def test_labels_contradict_no_stored_glyph(self):
        self.assertEqual(self.r710.r709.label_glyph_errata(self.layer), [])

    def test_r736_census_recorded(self):
        """R736's census, run again by R738: on R737's layer, with R737's reasons, it gives what R737's report records;
        on the new layer the four rows of KH 8 and MA 6 move from NOTE_ON_RECORD to LINA_NOTATION, CR Zg 3 and IO Za 2
        keep R737's reasons, no candidate is left, and no divider's answer moves."""
        cen = self.data["r736_census"]
        self.assertIsNotNone(cen)
        self.assertTrue(cen["reproduces_r737_on_r737_layer"] and cen["rows_moved_as_recorded"])
        self.assertTrue(cen["dividers_equal"])
        self.assertEqual(cen["candidates_on_the_new_layer"], [])
        self.assertEqual((cen["groups"], cen["dividers_checked"]), ([135, 135], 93))
        self.assertEqual(cen["by_outcome"]["r737"], self.r737_data["r736_census"]["by_outcome"]["r737"])
        self.assertEqual(cen["by_outcome"]["r738"], {
            "COMMENTARY": 12, "LATER_READING": 1, "LEAD_NOTED": 3, "LINA_NOTATION": 21, "LINA_RULE": 3,
            "NOT_A_RECORD": 3, "VARIANT": 10, "WRITTEN": 80, "WRITTEN_SPLIT": 2})
        self.assertEqual(sorted((m["page"], m["label"], m["r737"], m["r738"]) for m in cen["rows_moved"]),
                         sorted(self.mod.CENSUS_MOVES))
        # the record of the MA 6 rows on the new layer is R736's matcher's (the first record of the tablet whose
        # token holds the bare sign), not a statement about MA 6b: NOTES["R736's census on the new layer (R738)"]
        self.assertEqual([(m["page"], m["label"], m["record"], m["match"]) for m in cen["rows_moved"]], [
            ("KH8", ".3", ["KH8", "KH8"], ["LACKS", "OTHER"]), ("MA6", "a.1", ["MA6a", "MA6b"], ["LACKS", "LACKS"]),
            ("MA6", "c.1", ["MA6c", "MA6b"], ["LACKS", "LACKS"]), ("MA6", "c.2", ["MA6c", "MA6b"], ["LACKS", "LACKS"])])
        self.assertEqual({tuple(m["keys_that_move"]) for m in cen["rows_moved"]},
                         {("match", "outcome", "why"), ("outcome", "record", "why")})
        self.assertEqual(cen["r737_reasons_kept"], [["CRZg3", "", "VARIANT"], ["IOZa2", "", "LATER_READING"]])
        self.assertEqual(cen["r737_reasons_kept"], self.mod.R737_REASONS_KEPT)
        self.assertEqual(cen["commentary"], self.r737_data["r736_census"]["commentary"])

    def test_every_census_reason_tells_the_two_layers_apart(self):
        """Each of R738's reasons has a check (R736's check_holds) that holds on the new layer and fails on R737's;
        R737's three reasons on the flags hold on R737's layer and fail on the new one."""
        r736 = _load("r736_for_r738_test", "analysis/r736_younger_bullets_census.py")
        self.assertEqual(len(self.mod.CENSUS_REASONS), 3)
        for e in self.mod.CENSUS_REASONS:
            self.assertTrue(r736.check_holds(e["check"], self.layer, []), e["page"])
            self.assertFalse(r736.check_holds(e["check"], self.pre, []), e["page"])
            self.assertEqual(e["code"], "LINA_NOTATION", e["page"])
        flagged = [e for e in self.r737.CENSUS_REASONS if e["code"] == "NOTE_ON_RECORD"]
        self.assertEqual(len(flagged), 3)
        for e in flagged:
            self.assertTrue(r736.check_holds(e["check"], self.pre, []), e["page"])
            self.assertFalse(r736.check_holds(e["check"], self.layer, []), e["page"])

    def test_r736_census_where_the_copy_is_present(self):
        r736 = _load("r736_probe_for_r738_test", "analysis/r736_younger_bullets_census.py")
        if not r736.COMMENTARY.is_dir():
            self.skipTest("needs the site's copy of Younger's commentary (LINA_YOUNGER_COMMENTARY)")
        self.assertEqual(self.mod.r736_census(self.pre, self.layer, self.r737), self.data["r736_census"])
        used = sys.modules["r736_for_r738"]                      # the instance of R736's module that the census used:
        self.assertEqual(used.EXPLAINED, r736.EXPLAINED)          # R737's and R738's reasons do not stay in its table
        self.assertFalse([e for e in used.EXPLAINED if e in self.mod.CENSUS_REASONS + self.r737.CENSUS_REASONS])

    def test_final_build_recorded(self):
        fb = self.data["final_build"]
        self.assertIsNotNone(fb)
        r735 = self.r710.r735
        self.assertEqual((fb["head"], fb["sha256"]), ("a527928", r735.FINAL_BUILD_SHA256))
        self.assertEqual((fb["differs"], fb["equal"]), ([154, 156], [1567, 1565]))
        self.assertEqual(fb["differs"][0], self.r737_data["final_build"]["differs"][1])    # R737's own report
        self.assertEqual((fb["differ_on_the_new_layer_only"], fb["differ_on_r737_layer_only"]), (["MA6a", "MA6c"], []))
        self.assertEqual((fb["unexplained"], fb["unexplained_on_r737_layer"]), ([], []))
        self.assertEqual({rid: (v["r737"], v["r738"]) for rid, v in fb["g8_records"].items()}, {
            "KH8": (["words", "transliteratedWords", "translatedWords", "parsedInscription"],) * 2,
            "MA6a": ([], ["transliteratedWords"]), "MA6c": ([], ["transliteratedWords"])})
        for rid in ("KH8", "MA6a", "MA6c"):
            self.assertIn("lost elements of complex signs (R738)", fb["g8_records"][rid]["explained_by"], rid)
        self.assertEqual(tuple(fb["differs"]), self.mod.FINAL_BUILD_DIFFERS)
        self.assertEqual(fb["differ_on_the_new_layer_only"], self.mod.FINAL_BUILD_NEWLY_DIFFERING)

    def test_against_the_final_build_where_present(self):
        r735 = self.r710.r735
        if not r735.final_build_present():
            self.skipTest("the final build is a local copy (set LINA_PR14_FINAL_BUILD to PR #14's build at a527928)")
        got = self.mod.final_build(self.base, self.pre, self.layer, r735.h_undo(self.pre_log.rows),
                                   r735.h_undo(self.log.rows), self.r710, self.r737)
        self.assertEqual(json.loads(json.dumps(got)), self.data["final_build"])

    def test_what_the_field_baseline_of_an_open_variant_holds(self):
        """The layer's open variants use the field 'baseline' in two ways. R729 to R732, R735 and the legacy variants
        put the site's token there, with the layer's reading in the 'layer' entry where a step changed the token; R734
        and R738 put the reading that the layer keeps there. Counted on the layer by the field's lead (the text before
        ' (', '; ' or ': ', compared with every run of one to four adjacent tokens of the record): in 75 variants the
        lead is a token run of the frozen baseline and of the layer, in 25 of the baseline alone, in 43 of the layer
        alone, and in 56 of neither (the field describes the place in words). SKO Zc 1's is of the third kind, and
        says so: the site's token is named in its 'alternative' and in the note of its 'layer' entry."""
        import re

        def runs(tokens):
            toks = [t for t in tokens if t != "\n"]
            out = set()
            for n in (1, 2, 3, 4):
                for i in range(len(toks) - n + 1):
                    out |= {" | ".join(toks[i:i + n]), " ".join(toks[i:i + n])}
            return {norm(x) for x in out}

        def norm(s):
            return s.replace("\U00010101", "DIVIDER").replace("\u2082", "2").replace("\u2083", "3")
        counts, kinds = {"both": 0, "baseline": 0, "layer": 0, "neither": 0}, {}
        for rid, rec in self.layer.items():
            for v in (rec.get("r710") or {}).get("open_variants", []):
                lead = norm(re.split(r" \(|; |: ", v["baseline"], maxsplit=1)[0].strip())
                in_base = lead in runs(self.base[rid]["transliteratedWords"])
                in_layer = lead in runs(rec["transliteratedWords"])
                kind = "both" if in_base and in_layer else "baseline" if in_base else "layer" if in_layer else "neither"
                counts[kind] += 1
                kinds[(rid, v["source"].split(":")[0])] = kind
        self.assertEqual(counts, {"both": 75, "baseline": 25, "layer": 43, "neither": 56})
        self.assertEqual(sum(counts.values()), self.manifest["open_variants"])
        self.assertEqual(kinds[("SKOZc1", "R738")], "layer")
        (stored,) = ann(self.layer, "SKOZc1", "open_variants")
        self.assertTrue(stored["baseline"].startswith("]QA-KI-ZU[ (the layer's reading since step F"))
        self.assertIn("the site's token read QA-KI-TI before step F", stored["alternative"])
        self.assertIn("the baseline's TI", stored["layer"]["note"])
        self.assertEqual(self.base["SKOZc1"]["transliteratedWords"][3], "QA-KI-TI")
        self.assertNotIn("which read the copy", stored["source"])            # R728 names the edition and PR #14
        self.assertIn("R728-C06 cites the edition and PR #14", stored["source"])
        r728 = self.r710.r728.TEXT["SKOZc1"]
        self.assertNotIn("ommentary", r728["ref"] + r728["evidence"])
        self.assertNotIn("Younger", r728["ref"] + r728["evidence"])

    def test_tables(self):
        """The tables' own invariants, and a malformed entry stops the tables' check."""
        m = self.mod
        m._check_tables()
        self.assertEqual(sorted(set(m.TEXT) | set(m.OPEN_VARIANTS) | set(m.FLAGS_WITHDRAWN)), NAMED)
        self.assertEqual(m.NOTES["the user's answers of 2026-11-22 (R738)"]["records"], NAMED)
        self.assertEqual(len(m.DECISIONS), 2)
        self.assertEqual((m.RESOLVED_VARIANTS, m.RESOLUTION_UPDATES, m.LAYER_UPDATES, m.NOTE_CHECKS_SUPERSEDED,
                          m.FLAGS), ({}, {}, [], [], {}))
        for key in ("the lead's decision (R738)", "lost elements of complex signs (R738)", "SKO Zc 1 (R738)",
                    "step H (R738)", "superseded (R738)", "R736's census on the new layer (R738)", "leads (R738)"):
            self.assertIn(key, m.NOTES)
        for rid in sorted({r for n in m.NOTES.values() for r in n["records"]}):
            self.assertIn(rid, self.layer, rid)                      # every record a note names is a record

        def raises(change, undo):
            change()
            try:
                with self.assertRaises(AssertionError):
                    m._check_tables()
            finally:
                undo()
        note = m.NOTES["leads (R738)"]
        saved = list(note["records"])
        raises(lambda: note.update(records=saved[::-1]), lambda: note.update(records=saved))   # sorted
        saved_fl = list(m.FLAGS_WITHDRAWN["KH8"])
        raises(lambda: m.FLAGS_WITHDRAWN.update(KH8=["lost_element_not_in_label: another text"]),
               lambda: m.FLAGS_WITHDRAWN.update(KH8=saved_fl))                     # not R737's text
        raises(lambda: m.FLAGS_WITHDRAWN.update(CRZg3=[self.r737.FLAGS["CRZg3"][0]]),
               lambda: m.FLAGS_WITHDRAWN.pop("CRZg3"))                              # not a G8 record, not its kind
        raises(lambda: m.RESOLVED_VARIANTS.update(MA6a=[{}]), m.RESOLVED_VARIANTS.clear)
        raises(lambda: m.FLAGS.update(KH8=["x: y"]), m.FLAGS.clear)
        edit = m.TEXT["MA6c"]["edits"][1]
        bad = (edit[0], edit[1], edit[2], edit[3], [("HIDE+[ ]",)])                 # not the label with '+[ ]' added
        raises(lambda: m.TEXT["MA6c"]["edits"].__setitem__(1, bad),
               lambda: m.TEXT["MA6c"]["edits"].__setitem__(1, edit))
        bad = (edit[0], m.WT, edit[2], [("x", "HIDE+[?]")], [("x", "HIDE+[?]+[ ]")])   # the glyph too
        raises(lambda: m.TEXT["MA6c"]["edits"].__setitem__(1, bad),
               lambda: m.TEXT["MA6c"]["edits"].__setitem__(1, edit))
        raises(lambda: m.TEXT["KH8"]["strings"].update(transcription=[("a", "b")]), m.TEXT["KH8"]["strings"].clear)
        variant = m.OPEN_VARIANTS["SKOZc1"][0]
        status = variant.pop("status")
        try:
            with self.assertRaises(AssertionError):                  # an open variant names all five of its fields
                m._check_tables()
        finally:
            variant["status"] = status
        m._check_tables()

    def test_the_notes_quote_what_they_supersede_and_the_layer_holds(self):
        """What R738's notes say of earlier rounds and of the layer is so: R737's note and DECISIONS entry hold the
        phrases quoted; R728's evidence holds the superseded sentence; the seventeen tokens with '+[ ]' (thirteen of
        R737's, two of them written by step G2 at TY 3a); the brief's step F for SKO Zc 1's entry would fail."""
        r737_note = self.r737.NOTES["lost elements of complex signs (R737)"]["note"]
        for quote in ("the tokens stay and a flag on each record says so", "a form the layer does not have"):
            self.assertIn(quote, r737_note)
        self.assertIn("a note on the four tokens, not a new token form",
                      self.r737.DECISIONS["KH 8 .3, MA 6 a.1, c.1, c.2"])
        self.assertIn("No other reading of fragment B is published", self.r710.r728.TEXT["SKOZc1"]["evidence"])
        for quote in ("the tokens stay and a flag on each record says so",
                      "No other reading of fragment B is published",
                      "a note on the four tokens, not a new token form", "must not be re-run after R738"):
            self.assertIn(quote, self.mod.NOTES["superseded (R738)"]["note"])
        plus = self.mod.lost_element_tokens(self.layer)
        self.assertEqual(len(plus), 17)
        self.assertEqual(sorted((rid, t) for rid, _, t in plus if t not in self.base[rid]["transliteratedWords"]),
                         [("KH8", "VIR+[?]+[ ]"), ("MA6a", "HIDE+[?]+[ ]"), ("MA6c", "HIDE+[?]+[ ]"),
                          ("MA6c", "HIDE+[?]+[ ]"), ("TY3a", "KI+[ ]"), ("TY3a", "NE+KI+[ ]")])
        self.assertIn("seventeen tokens", self.mod.NOTES["lost elements of complex signs (R738)"]["note"])
        self.assertTrue(self.r710.r731._row_holds(self.log.rows, "SKOZc1", "H", "]QA-KI-ZU[", exact=False))
        self.assertFalse(self.r710.r731._row_holds(self.log.rows, "SKOZc1", "F", "]QA-KI-ZU[", exact=False))
        self.assertNotIn("AB 100/102", json.dumps([self.mod.TEXT, self.mod.OPEN_VARIANTS, self.mod.NOTES],
                                                  ensure_ascii=False))             # the sign is A 100/102

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["decisions"], self.mod.DECISIONS)
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["input_hashes"]["r738_module"],          # the report is the module's current output
                         self.mod.text_sha(ROOT / "analysis" / "r738_lost_elements_errata.py"))
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(self.data["layer"]["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual((self.data["layer"]["sha256"], self.manifest["outputs"]["linear_a_current.json"]),
                         (R738_LAYER, R738_LAYER))
        self.assertEqual(hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest(), R738_LOG)
        self.assertNotEqual(hashlib.sha256(CURRENT.read_bytes()).hexdigest(), R738_LAYER)     # R740 moved the layer on
        self.assertTrue(self.data["layer"]["committed"])
        self.assertEqual(json.loads(json.dumps(self.mod.TEXT, ensure_ascii=False)), self.data["text"])
        for key in ("open_variants", "flags_withdrawn", "resolved_variants", "layer_updates", "note_checks_superseded",
                    "flags", "notes", "census_reasons", "census_moves"):
            self.assertEqual(json.loads(json.dumps(getattr(self.mod, key.upper()), ensure_ascii=False)),
                             self.data[key], key)
        self.assertEqual(self.manifest_now["inputs"]["r738_module"],
                         self.r710.text_sha256(ROOT / "analysis" / "r738_lost_elements_errata.py"))
        self.assertEqual(self.manifest_now["inputs"]["r737_module"],  # R737's module stays as R737 left it
                         "986c22365e7044048d04cccf5769bc882c00654df9811e4b2408617de46856bc")
        self.assertEqual(self.manifest["outputs"]["linear_a_current.json"], self.data["layer"]["sha256"])


if __name__ == "__main__":
    unittest.main()
