"""R737: R736's finds and the current corpus, step G7 as data. Since R738 the layer has moved on: the tests rebuild
R737's layer with build(with_r738=False) and read the manifest's values as R737 left them from R737_MANIFEST (the
manifest committed with R737, unchanged up to 8ad9119). build(with_r737=False) is R735's layer byte for byte; the
record's edit names the tokens and the fragments it expects, and a broken record raises; a wrong list of earlier steps
stops the build; step G7 moves exactly IO Za 2 (the token's glyph and transliteration, DA before the site's mark of the
illegible sign in both glyph strings, the gloss kept) and no row of step H; the two open variants, the note on SY Za
3's variant, the eight flags and the resolution of R731's IO Za 2 variant are where the tables put them, and every other
inherited annotation is R735's unchanged; the annotation guards raise (a failing inherited entry, a note check that no
table covers, a superseded check that still holds, a resolution whose row is gone); the censuses (lost signs, glyph
strings, words, translatedWords) are the report's and do not move; R736's census, run again, is recorded (its rows on
R735's layer are R736's committed ones, six rows move, no candidate is left), every reason's check holds on the new
layer and fails on R735's, and the whole is repeated where LINA_YOUNGER_COMMENTARY holds the site's copy; the layer
differs from PR #14's final build in the records in which R735's layer does (repeated where LINA_PR14_FINAL_BUILD
holds the pinned copy); the report records the module it was made from."""
import copy
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r737" / "younger_census_errata.json"
R735_REPORT = ROOT / "reports" / "r735" / "pr14_final_errata.json"
R736_REPORT = ROOT / "reports" / "r736" / "younger_bullets_census.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
NL, DIV, LAC = "\n", "\U00010101", "\U0001076B"
I, DA = "\U0001061A", "\U00010600"
R735_LAYER = "34cde29883b2af4f063eb5d15bcbbc86d068b679118332a19df74c5057e72d5c"
R735_LOG = "e393dc34bfa64ae488fa2d10c7e9f1d1a86b3425eccb208adb4c2a0bf971dc14"
NAMED = ["CRZg3", "IOZa2", "KH8", "KN49", "MA6a", "MA6c", "PEZb7", "PSIZa2", "SYZa11", "SYZa12", "SYZa3"]
R737_LAYER = "8c6ee7ec29b3e0336342a5506b1b731bf1486d80a04279d399ca1ad81c423385"
R737_LOG = "93a2f6f0f287515455efb3bc32d13367a4aced6880a14ca82f9cb5508c5e9769"
R737_MANIFEST = {                       # the manifest's values as R737 left them (R738 moved the layer on)
    "outputs": {"linear_a_current.json": R737_LAYER, "changelog.tsv": R737_LOG},
    "changed_records": 458,
    "corrections": {"A": 69, "B": 6, "B2": 4, "C": 10, "D": 1, "E": 13, "F": 17, "G": 21, "G2": 95, "G3": 46,
                    "G4": 200, "G5": 24, "G6": 18, "G7": 2, "H": 607, "M": 53, "T": 72},
    "open_variant_records": 147, "open_variants": 198, "resolved_variant_records": 11}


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


class R737YoungerCensusErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r737_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r737
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r738=False)         # R737's layer (R738 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r737=False)[1:3]                # R735's layer
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.r735_data = json.loads(R735_REPORT.read_text(encoding="utf-8"))
        cls.manifest = R737_MANIFEST                                               # as R737 left it
        cls.manifest_now = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.kw = dict(r729=cls.r710.r729, r730=cls.r710.r730, r731=cls.r710.r731, r732=cls.r710.r732,
                      r734=cls.r710.r734, r735=cls.r710.r735)

    def test_r735_layer_rebuilds_byte_for_byte(self):
        text = json.dumps(self.pre, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), R735_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R735_LOG)
        self.assertEqual(self.r735_data["layer"]["sha256"], R735_LAYER)            # R735's own report
        self.assertEqual((self.data["layer"]["r735_sha256"], self.mod.PRE_R737_SHA256), (R735_LAYER, R735_LAYER))
        self.assertEqual(len(self.pre_log.held), 111)
        with self.assertRaises(ValueError):                     # R737 is defined on top of R735
            self.r710.build(with_r735=False, with_r737=True)

    def test_the_edit_names_the_tokens_and_fragments_it_expects(self):
        self.assertEqual(sorted(self.mod.TEXT), ["IOZa2"])
        self.assertEqual(self.mod.TEXT["IOZa2"]["after_steps"], ["A", "G2", "G6"])
        self.assertEqual(self.mod.record_guards("IOZa2", self.pre["IOZa2"]), [])   # R735's record, as step H left it
        self.assertTrue(self.mod.record_guards("IOZa2", self.base["IOZa2"]))        # not the baseline's tokens
        with self.assertRaises(AssertionError):
            self.mod.apply_record("IOZa2", json.loads(json.dumps(self.base["IOZa2"])))
        broken = json.loads(json.dumps(self.pre["IOZa2"]))
        broken["transliteratedWords"][15] = "I-[?]"
        with self.assertRaises(AssertionError):
            self.mod.apply_record("IOZa2", broken)
        broken = json.loads(json.dumps(self.pre["IOZa2"]))
        broken["transcription"] = broken["transcription"].replace(I + LAC + DIV + LAC, I + LAC)
        with self.assertRaises(AssertionError) as cm:             # a glyph-string fragment that no longer occurs
            self.mod.apply_record("IOZa2", broken)
        self.assertIn("occurs 0 times", str(cm.exception))
        broken = json.loads(json.dumps(self.pre["IOZa2"]))
        broken["words"].append(DIV)                               # one more glyph token, in one list only
        with self.assertRaises(AssertionError) as cm:
            self.mod.apply_record("IOZa2", broken)
        self.assertIn("out of step", str(cm.exception))
        for f in self.mod.STRINGS:                                # the fragment is the end of each string, once
            self.assertEqual(self.pre["IOZa2"][f].count(I + LAC + DIV + LAC), 1, f)
            self.assertTrue(self.pre["IOZa2"][f].endswith(DIV + I + LAC + DIV + LAC), f)

    def test_a_wrong_after_steps_stops_the_build(self):
        r710 = _load("r710_for_r737_after_steps_test", "analysis/r710_current_corpus.py")
        spec = r710.r737.TEXT["IOZa2"]
        for wrong in ([], ["A", "G2"], ["A", "G2", "G6", "T"]):
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), wrong)

    def test_step_g7_moves_exactly_its_record(self):
        changed = {r for r in self.layer if content(self.layer[r]) != content(self.pre[r])}
        self.assertEqual(changed, {"IOZa2"})
        rows = [r for r in self.log.rows if r[1] == "G7"]
        self.assertEqual((len(rows), self.manifest["corrections"]["G7"]), (2, 2))
        self.assertEqual([list(r) for r in rows], self.data["g7_rows"])
        self.assertEqual([r[3] for r in rows], ["words, transliteratedWords token 15",
                                                "parsedInscription, transcription"])
        self.assertEqual({r[2] for r in rows}, {"sign_as_both_editions"})
        self.assertEqual([r for r, rec in self.layer.items() if not self.mod.in_step(rec)], [])
        self.assertEqual(self.data["g7_records"], {"IOZa2": {f: self.layer["IOZa2"].get(f)
                                                             for f in self.mod.TEXT_FIELDS}})
        self.assertEqual(self.layer["IOZa2"]["r710"]["corrections"], ["A", "G2", "G6", "G7", "H"])
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)), (1258, 458))
        self.assertEqual((sum(self.manifest["corrections"].values()), self.manifest["changed_records"]), (1258, 458))
        edit = self.mod.g7_edit(self.pre, self.layer)
        self.assertTrue(edit["holds"])
        self.assertEqual(json.loads(json.dumps(edit)), self.data["g7_edit"])

    def test_the_correction(self):
        """IO Za 2 .2's last word: I-DA-[?], glyph I DA LACUNA, the site's gloss 'I'; both glyph strings take DA before
        the site's mark of one illegible sign (LACUNA DIVIDER LACUNA); nothing else in the record moves."""
        a, b = self.pre["IOZa2"], self.layer["IOZa2"]
        self.assertEqual((a["transliteratedWords"][15], a["words"][15], a["translatedWords"][15]),
                         ("I-[?]-[?]", I + LAC, "I"))
        self.assertEqual((b["transliteratedWords"][15], b["words"][15], b["translatedWords"][15]),
                         ("I-DA-[?]", I + DA + LAC, "I"))
        self.assertEqual(len(b["transliteratedWords"]), 16)                       # the last token
        for f in ("words", "transliteratedWords", "translatedWords"):
            self.assertEqual(a[f][:15], b[f][:15], f)
        for f in self.mod.STRINGS:
            self.assertEqual(b[f], a[f][:-4] + I + DA + LAC + DIV + LAC, f)
            self.assertEqual(a[f][-4:], I + LAC + DIV + LAC, f)
        self.assertEqual(a["parsedInscription"], a["transcription"])              # and they stay the same string
        self.assertEqual(b["parsedInscription"], b["transcription"])
        da = {g.replace(LAC, "")[1] for rec in self.base.values()
              for t, g in zip(rec.get("transliteratedWords") or [], rec.get("words") or [])
              if t.split("-")[:2] == ["I", "DA"] and len(g.replace(LAC, "")) >= 2}
        self.assertEqual(da, {DA})                                                # DA's glyph in the baseline's I-DA...
        self.assertEqual(self.r710.r732.edge_marks("IOZa2", "I-DA-[?]", I + DA + LAC), None)   # no step H mark

    def test_step_h_does_not_move(self):
        r732 = self.r710.r732
        hr = self.mod.step_h(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held, r732.EDGE_REF)
        self.assertEqual((hr["r735_rows"], hr["r737_rows"], hr["gone"], hr["added"], hr["changed"]),
                         (607, 607, [], [], []))
        self.assertEqual(hr["r737_rows"], self.manifest["corrections"]["H"])
        self.assertEqual((self.mod.H_ROWS, self.mod.H_WITHHELD), (607, 111))
        self.assertTrue(hr["edge_as_recorded"] and hr["inner_losses_as_recorded"] and hr["withheld_equal"])
        self.assertEqual(hr["withheld"], [111, 111])
        self.assertEqual(sorted(self.mod.EDGE_ROWS_R737), sorted(self.r710.r735.EDGE_ROWS_R735))
        self.assertEqual(sorted(self.mod.INNER_LOSSES), sorted(r732.INNER_LOSSES))
        self.assertEqual(json.loads(json.dumps(hr)), self.data["step_h"])
        self.assertEqual(self.r735_data["step_h"]["r735_rows"], hr["r735_rows"])    # R735's own report

    def test_variants_notes_flags_and_the_resolution(self):
        for rid, vs in self.mod.OPEN_VARIANTS.items():
            self.assertEqual(ann(self.layer, rid, "open_variants")[-len(vs):], vs, rid)
            self.assertEqual(ann(self.layer, rid, "open_variants")[:-len(vs)], ann(self.pre, rid, "open_variants"), rid)
        self.assertEqual(sorted(self.mod.OPEN_VARIANTS), ["CRZg3", "PEZb7"])
        self.assertEqual([v["status"] for vs in self.mod.OPEN_VARIANTS.values() for v in vs], ["OPEN_EDITION"] * 2)
        self.assertEqual(self.layer["PEZb7"]["transliteratedWords"], ["]A", NL, "JA-WA-PI", "1"])   # the text stays
        self.assertEqual(self.layer["CRZg3"]["transliteratedWords"], ["VIN", "≈", "NI", "≈", "VIN+RA"])
        self.assertEqual(self.layer["CRZg3"]["words"][0], "\U0001064D" + LAC)     # the lacuna is in the glyph only
        (u,) = self.mod.LAYER_UPDATES
        sy = [v for v in ann(self.layer, "SYZa3", "open_variants") if v["source"].startswith("R732:")]
        self.assertEqual((len(sy), sy[0]["note"]), (1, u["note"]))
        self.assertEqual({k: v for k, v in sy[0].items() if k != "note"}, ann(self.pre, "SYZa3", "open_variants")[0])
        self.assertEqual(self.layer["SYZa3"]["transliteratedWords"], self.pre["SYZa3"]["transliteratedWords"])
        for i, tok in u["check"].items():
            self.assertEqual(self.layer["SYZa3"]["transliteratedWords"][i], tok, i)
        io = self.layer["IOZa2"]["r710"]
        self.assertNotIn("open_variants", io)
        (res,) = io["resolved_variants"]
        (old,) = ann(self.pre, "IOZa2", "open_variants")                          # R731's variant, with R735's note
        self.assertEqual({k: v for k, v in res.items() if k != "resolution"}, old)
        self.assertTrue(old["source"].startswith("R731:") and old["note"].startswith("R735:"))
        (e,) = self.mod.RESOLVED_VARIANTS["IOZa2"]
        self.assertEqual(res["resolution"], {
            "round": "R737", "decision": "R731-IOZa2", "step": "G7", "reading": "I-DA-[?]", "reads": "alternative",
            "ref": e["ref"], "translatedWords": "in step since R737's step G7: 'I' for I-DA-[?]"})
        for rid, fl in self.mod.FLAGS.items():
            self.assertEqual(ann(self.layer, rid, "flags"), ann(self.pre, rid, "flags") + fl, rid)
        self.assertEqual({rid: fl[0].split(":")[0] for rid, fl in self.mod.FLAGS.items()},
                         {"KH8": "lost_element_not_in_label", "MA6a": "lost_element_not_in_label",
                          "MA6c": "lost_element_not_in_label", "CRZg3": "attribution_disputed",
                          "PSIZa2": "divider_or_unread_sign", "KN49": "divider_or_unread_sign",
                          "SYZa11": "divider_or_unread_sign", "SYZa12": "divider_or_unread_sign"})
        for rid, i in (("KH8", 19), ("MA6a", 0), ("MA6c", 3), ("MA6c", 6)):      # the tokens the flags name
            self.assertIn(self.layer[rid]["transliteratedWords"][i], ("VIR+[?]", "HIDE+[?]"), (rid, i))
            self.assertTrue(self.layer[rid]["words"][i].endswith(LAC), (rid, i))
        for rid in ("PSIZa2", "KN49", "SYZa11", "SYZa12"):
            self.assertEqual(self.layer[rid]["transliteratedWords"][0], DIV, rid)
        lay = self.data["layer"]
        self.assertEqual((lay["open_variants"], lay["open_variant_records"], lay["resolved_variants"],
                          lay["resolved_variant_records"], lay["flags"], lay["flag_records"]), (198, 147, 11, 11, 44, 38))
        self.assertEqual((self.manifest["open_variant_records"], self.manifest["open_variants"],
                          self.manifest["resolved_variant_records"]), (147, 198, 11))
        counts = self.r710.r735.annotation_counts
        self.assertEqual(counts(self.layer), self.data["annotations"]["r737"])
        self.assertEqual(counts(self.pre), self.data["annotations"]["r735"])
        before = self.r735_data["layer"]                                       # R735's own report
        self.assertEqual(self.data["annotations"]["r735"], {k: before[k] for k in self.data["annotations"]["r735"]})
        self.assertEqual([r for r in self.pre if "r710" in self.pre[r] and "r710" not in self.layer[r]], [])
        moves = self.mod.annotation_moves(self.pre, self.layer)
        self.assertTrue(moves["holds"])
        self.assertEqual(moves["not_as_the_tables_say"], {})
        self.assertEqual(moves["records"], {
            "CRZg3": ["open_variants", "flags"], "IOZa2": ["corrections", "open_variants", "resolved_variants"],
            "KH8": ["flags"], "KN49": ["flags"], "MA6a": ["flags"], "MA6c": ["flags"], "PEZb7": ["open_variants"],
            "PSIZa2": ["flags"], "SYZa11": ["flags"], "SYZa12": ["flags"], "SYZa3": ["open_variants"]})
        self.assertEqual(sorted(moves["records"]), NAMED)
        self.assertEqual(json.loads(json.dumps(moves)), self.data["annotations"]["moves"])

    def test_annotation_moves_sees_what_the_tables_do_not_say(self):
        """The check derives every record's annotation again from R735's and the tables: an inherited flag or variant
        that goes, a flag in the wrong place, a resolution that changes its variant, or a move in a record that no
        table names fails it."""
        def broken(rid, change):
            lay = dict(self.layer)
            lay[rid] = copy.deepcopy(self.layer[rid])
            change(lay[rid].setdefault("r710", {}))
            return self.mod.annotation_moves(self.pre, lay)
        got = broken("MI2", lambda a: a["flags"].pop(0))                        # an inherited flag goes
        self.assertEqual((got["holds"], got["not_as_the_tables_say"]), (False, {"MI2": ["flags"]}))
        got = broken("SYZa12", lambda a: a.update(flags=a["flags"][::-1] + ["x: y"]))
        self.assertEqual(got["not_as_the_tables_say"], {"SYZa12": ["flags"]})
        got = broken("CRZg3", lambda a: a["open_variants"].insert(0, {"locus": "x", "source": "R000: y"}))
        self.assertEqual(got["not_as_the_tables_say"], {"CRZg3": ["open_variants"]})
        got = broken("IOZa2", lambda a: a["resolved_variants"][0].update(baseline="I"))
        self.assertEqual(got["not_as_the_tables_say"], {"IOZa2": ["resolved_variants"]})
        for key, value in (("reading", "I-DA"), ("ref", "R737-01"), ("reads", "baseline")):   # the resolution itself
            got = broken("IOZa2", lambda a, k=key, x=value: a["resolved_variants"][0]["resolution"].update({k: x}))
            self.assertEqual(got["not_as_the_tables_say"], {"IOZa2": ["resolved_variants"]}, key)
        (e,) = self.mod.RESOLVED_VARIANTS["IOZa2"]
        self.assertEqual(self.mod.resolution_of(e), self.layer["IOZa2"]["r710"]["resolved_variants"][0]["resolution"])
        got = broken("IOZa2", lambda a: a.update(corrections=["A", "G2", "G6", "H", "G7"]))
        self.assertEqual(got["not_as_the_tables_say"], {"IOZa2": ["corrections"]})
        got = broken("HT1", lambda a: a.update(flags=["x: y"]))                # a record no table names
        self.assertEqual((got["as_named"], got["not_as_the_tables_say"]), (False, {"HT1": ["flags"]}))

    def test_inherited_annotations_carry_over_unchanged(self):
        """R737's own variants and flags come last in each record; with them set aside, every record's open variants,
        resolutions and flags are R735's (build(with_r737=False)), except SY Za 3's variant, which gains R737's note,
        and R731's IO Za 2 variant, which moves to the resolutions."""
        own_v = {rid: len(vs) for rid, vs in self.mod.OPEN_VARIANTS.items()}
        own_f = {rid: len(fl) for rid, fl in self.mod.FLAGS.items()}
        gone = {(rid, e["match"]["locus"]) for rid, es in self.mod.RESOLVED_VARIANTS.items() for e in es}
        for rid in sorted(self.layer):
            ov, fl = list(ann(self.layer, rid, "open_variants")), list(ann(self.layer, rid, "flags"))
            k, kf = len(ov) - own_v.get(rid, 0), len(fl) - own_f.get(rid, 0)
            want = [x for x in copy.deepcopy(ann(self.pre, rid, "open_variants")) if (rid, x["locus"]) not in gone]
            for u in self.mod.LAYER_UPDATES:
                for x in want:
                    if u["record"] == rid and x["locus"] == u["match"]["locus"]:
                        x["note"] = u["note"]
            self.assertEqual(ov[:k], want, rid)
            self.assertEqual(fl[:kf], ann(self.pre, rid, "flags"), rid)
            res, old = ann(self.layer, rid, "resolved_variants"), ann(self.pre, rid, "resolved_variants")
            self.assertEqual(res[:len(old)], old, rid)
            self.assertEqual([x["resolution"]["round"] for x in res[len(old):]],
                             ["R737"] * len(self.mod.RESOLVED_VARIANTS.get(rid, [])), rid)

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
        with self.assertRaises(AssertionError) as cm:              # the row that settles R731's variant is gone
            self.mod.annotate(self.layer, v, r, f, rows, self.log.held, dec, **self.kw)
        self.assertIn("is not in the change log", str(cm.exception))
        saved = list(self.mod.NOTE_CHECKS_SUPERSEDED)
        try:
            self.mod.NOTE_CHECKS_SUPERSEDED[:] = []
            with self.assertRaises(AssertionError) as cm:          # R735's note checks I-[?]-[?], and nothing covers it
                self.mod.annotate(self.layer, v, r, f, self.log.rows, self.log.held, dec, **self.kw)
            self.assertIn("no longer points at its tokens", str(cm.exception))
        finally:
            self.mod.NOTE_CHECKS_SUPERSEDED[:] = saved
        with self.assertRaises(AssertionError) as cm:              # on R735's layer the superseded check still holds
            self.mod.annotate(self.pre, v, r, f, self.log.rows, self.log.held, dec, **self.kw)
        self.assertIn("a superseded note check still holds", str(cm.exception))
        entry = self.mod.NOTE_CHECKS_SUPERSEDED[0]
        self.assertEqual(entry, {"record": "IOZa2", "locus": "line .2 (token 15)", "round": "R735",
                                 "check": {15: "I-[?]-[?]"}, "now": {15: "I-DA-[?]"}})
        (note,) = [u for u in self.r710.r735.LAYER_UPDATES if u["record"] == "IOZa2"]
        self.assertEqual(note["check"], entry["check"])              # the check as R735 wrote it
        saved = dict(entry["now"])
        try:
            entry["now"] = {15: "I-DA"}                              # the check gives way only to the recorded token
            with self.assertRaises(AssertionError) as cm:
                self.mod.annotate(self.layer, v, r, f, self.log.rows, self.log.held, dec, **self.kw)
            self.assertIn("no longer points at its tokens", str(cm.exception))
        finally:
            entry["now"] = saved
        saved = dict(self.mod.RESOLVED_VARIANTS)
        try:
            self.mod.RESOLVED_VARIANTS.clear()                       # the check gives way only if the pass resolves
            with self.assertRaises(AssertionError) as cm:            # the variant (not only when the tables load)
                self.mod.annotate(self.layer, v, r, f, self.log.rows, self.log.held, dec, **self.kw)
            self.assertIn("no longer points at its tokens", str(cm.exception))
        finally:
            self.mod.RESOLVED_VARIANTS.update(saved)
        moved = copy.deepcopy(self.layer)
        moved["SYZa3"]["transliteratedWords"][2] = "SI-RU"
        with self.assertRaises(AssertionError) as cm:              # R737's note no longer points at its tokens
            self.mod.annotate(moved, v, r, f, self.log.rows, self.log.held, dec, **self.kw)
        self.assertIn("R737 SYZa3: token 2 is not 'SI-RU-TE'", str(cm.exception))
        noted = copy.deepcopy(v)
        noted["SYZa3"][0]["note"] = "a note of another round"
        with self.assertRaises(AssertionError) as cm:              # a variant takes one note
            self.mod.annotate(self.layer, noted, r, f, self.log.rows, self.log.held, dec, **self.kw)
        self.assertIn("not open exactly once without a note", str(cm.exception))

    def test_censuses_do_not_move(self):
        r735 = self.r710.r735
        ls_pre, ls = r735.lost_sign_census(self.pre), r735.lost_sign_census(self.layer)
        self.assertEqual(((ls_pre["tokens"], ls_pre["records"]), (ls["tokens"], ls["records"])), ((94, 74), (94, 74)))
        self.assertEqual(ls["by_position"], {"alone": 13, "inner": 28, "leading": 24, "trailing": 29})
        self.assertTrue(ls["uncounted_gaps_hold"])
        self.assertEqual(json.loads(json.dumps({"r735": ls_pre, "r737": ls})), self.data["lost_signs"])
        gs_pre, gs = r735.glyph_string_census(self.pre), r735.glyph_string_census(self.layer)
        self.assertEqual((gs["equal"], gs["differs"], gs["empty"]), (1596, 110, 15))
        self.assertEqual(gs_pre, gs)
        self.assertIn("IOZa2", gs["differing_records"])              # the strings hold the site's mark beyond the token
        self.assertEqual(self.data["glyph_strings"], json.loads(json.dumps(
            {"r735": gs_pre, "r737": gs, "moves": {"now_equal": [], "now_empty": [], "now_differing": []}})))
        wc = r735.word_census(self.pre, self.layer)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"], wc[name]["tokens_moved"]),
                             ([593, 593], [852, 852], {}), name)
        self.assertEqual(self.data["word_census"], wc)
        undo = r735.h_undo(self.log.rows)
        res = r735.translated_words_residue(self.base, self.layer, undo, self.r710.r731)
        self.assertEqual((res["n_out_of_step"], res["n_stale_in_place"]), (0, 0))
        self.assertEqual(json.loads(json.dumps(res)), self.data["translated_words"])
        self.assertEqual(res, r735.translated_words_residue(self.base, self.pre, r735.h_undo(self.pre_log.rows),
                                                            self.r710.r731))

    def test_labels_contradict_no_stored_glyph(self):
        self.assertEqual(self.r710.r709.label_glyph_errata(self.layer), [])

    def test_r736_census_recorded(self):
        """R736's census, run again by R737: on R735's layer it gives R736's committed rows and dividers; on the new
        layer the five candidates and IO Za 2's group take R737's reasons, no candidate is left, and no divider's
        answer moves."""
        cen = self.data["r736_census"]
        self.assertIsNotNone(cen)
        self.assertTrue(cen["reproduces_r736_on_r735_layer"] and cen["rows_moved_as_recorded"] and cen["dividers_equal"])
        self.assertEqual(cen["candidates_on_the_new_layer"], [])
        self.assertEqual((cen["groups"], cen["dividers_checked"]), ([135, 135], 93))
        r736 = json.loads(R736_REPORT.read_text(encoding="utf-8"))
        self.assertEqual(cen["by_outcome"]["r735"], r736["current"]["by_outcome"])       # R736's own report
        self.assertEqual(cen["by_outcome"]["r737"], {
            "COMMENTARY": 12, "LATER_READING": 1, "LEAD_NOTED": 3, "LINA_NOTATION": 17, "LINA_RULE": 3,
            "NOTE_ON_RECORD": 4, "NOT_A_RECORD": 3, "VARIANT": 10, "WRITTEN": 80, "WRITTEN_SPLIT": 2})
        self.assertEqual(sorted((m["page"], m["label"], m["r735"], m["r737"]) for m in cen["rows_moved"]),
                         sorted(tuple(x) for x in self.data["census_moves"]))
        self.assertEqual(sorted(tuple(x) for x in self.data["census_moves"]), sorted(self.mod.CENSUS_MOVES))
        self.assertEqual({m["page"] for m in cen["rows_moved"] if m["r735"] == "CANDIDATE"},     # R736's candidates
                         {c["page"] for c in r736["current"]["candidates"]})
        self.assertEqual(len([m for m in cen["rows_moved"] if m["r735"] == "CANDIDATE"]),
                         len(r736["current"]["candidates"]))
        io = next(m for m in cen["rows_moved"] if m["page"] == "IOZa2")
        self.assertEqual((io["r735"], io["layer_token"]), ("WRITTEN", ["I-[?]-[?]", ""]))
        later = cen["later_reading"]                                 # Younger's later reading, matched directly
        self.assertEqual((later["unit"], later["r735"][0], later["r737"]),
                         ("I-DA-•[", "OTHER", ["WRITTEN", "IOZa2", "I-DA-[?]"]))
        self.assertTrue(later["written_on_the_new_layer_only"])
        self.assertEqual(cen["commentary"], {"files": 1694, "sha256": r736["inputs"]["commentary"]["sha256"]})

    def test_every_census_reason_tells_the_two_layers_apart(self):
        """Each of R737's reasons has a check (R736's check_holds) that holds on the new layer and fails on R735's."""
        r736 = _load("r736_for_r737_test", "analysis/r736_younger_bullets_census.py")
        self.assertEqual(len(self.mod.CENSUS_REASONS), 5)
        for e in self.mod.CENSUS_REASONS:
            self.assertTrue(r736.check_holds(e["check"], self.layer, []), e["page"])
            self.assertFalse(r736.check_holds(e["check"], self.pre, []), e["page"])
            self.assertIn(e["code"], ("VARIANT", "NOTE_ON_RECORD", "LATER_READING"), e["page"])

    def test_r736_census_where_the_copy_is_present(self):
        r736 = _load("r736_probe_for_r737_test", "analysis/r736_younger_bullets_census.py")
        if not r736.COMMENTARY.is_dir():
            self.skipTest("needs the site's copy of Younger's commentary (LINA_YOUNGER_COMMENTARY)")
        self.assertEqual(self.mod.r736_census(self.pre, self.layer), self.data["r736_census"])
        used = sys.modules["r736_for_r737"]                      # the instance of R736's module that the census used:
        self.assertEqual(used.EXPLAINED, r736.EXPLAINED)          # R737's reasons do not stay in its table
        self.assertFalse([e for e in used.EXPLAINED if e in self.mod.CENSUS_REASONS])

    def test_final_build_recorded(self):
        fb = self.data["final_build"]
        self.assertIsNotNone(fb)
        r735 = self.r710.r735
        self.assertEqual((fb["head"], fb["sha256"]), ("a527928", r735.FINAL_BUILD_SHA256))
        self.assertEqual((fb["differs"], fb["equal"]), ([154, 154], [1567, 1567]))
        self.assertTrue(fb["same_records_differ"])
        self.assertEqual(fb["unexplained"], [])
        self.assertEqual(fb["differs"][0], len(self.r735_data["census"]["differs"]))        # R735's own report
        io = fb["g7_records"]["IOZa2"]
        self.assertEqual(sorted(set(io["r737"]) - set(io["r735"])), ["transliteratedWords"])   # the second sign
        self.assertEqual(self.mod.FINAL_BUILD_DIFFERS, 154)

    def test_against_the_final_build_where_present(self):
        r735 = self.r710.r735
        if not r735.final_build_present():
            self.skipTest("the final build is a local copy (set LINA_PR14_FINAL_BUILD to PR #14's build at a527928)")
        got = self.mod.final_build(self.base, self.pre, self.layer, r735.h_undo(self.pre_log.rows),
                                   r735.h_undo(self.log.rows), self.r710)
        self.assertEqual(json.loads(json.dumps(got)), self.data["final_build"])

    def test_tables(self):
        """The tables' own invariants, and a malformed entry stops the tables' check."""
        m = self.mod
        m._check_tables()
        self.assertEqual(sorted(set(m.TEXT) | set(m.OPEN_VARIANTS) | set(m.RESOLVED_VARIANTS) | set(m.FLAGS)
                                | {u["record"] for u in m.LAYER_UPDATES}), NAMED)
        self.assertEqual(m.NOTES["R736's finds (R737)"]["records"], NAMED)
        self.assertEqual(len(m.DECISIONS), 6)
        for rid in sorted({r for n in m.NOTES.values() for r in n["records"]}):
            self.assertIn(rid, self.layer, rid)                      # every record a note names is a record
        note = m.NOTES["leads (R737)"]
        saved = list(note["records"])
        try:
            note["records"] = saved[::-1]                            # a note's records are sorted
            with self.assertRaises(AssertionError):
                m._check_tables()
        finally:
            note["records"] = saved
        saved = list(m.FLAGS["KH8"])
        try:
            m.FLAGS["KH8"] = ["a flag without its kind"]
            with self.assertRaises(AssertionError):
                m._check_tables()
        finally:
            m.FLAGS["KH8"] = saved
        saved = list(m.NOTE_CHECKS_SUPERSEDED)
        try:
            m.NOTE_CHECKS_SUPERSEDED[:] = [{"record": "SYZa3", "locus": m.LAYER_UPDATES[0]["match"]["locus"],
                                            "round": "R732", "check": {1: "x"}, "now": {1: "y"}}]   # a variant kept open
            with self.assertRaises(AssertionError):
                m._check_tables()
        finally:
            m.NOTE_CHECKS_SUPERSEDED[:] = saved
        try:
            m.RESOLUTION_UPDATES["MA6a"] = {"decision": "R732-MA6a"}     # no code rewrites an inherited resolution
            with self.assertRaises(AssertionError):
                m._check_tables()
        finally:
            m.RESOLUTION_UPDATES.clear()
        variant = m.OPEN_VARIANTS["PEZb7"][0]
        status = variant.pop("status")
        try:
            with self.assertRaises(AssertionError):                  # an open variant names all five of its fields
                m._check_tables()
        finally:
            variant["status"] = status
        edit = m.TEXT["IOZa2"]["edits"][0]
        try:
            m.TEXT["IOZa2"]["edits"][0] = (edit[0], list(edit[1]), *edit[2:])   # a list of names, not the constant
            with self.assertRaises(AssertionError):
                m._check_tables()
        finally:
            m.TEXT["IOZa2"]["edits"][0] = edit
        m._check_tables()

    def test_the_flags_and_variants_quote_what_the_layer_holds(self):
        """What the annotations say of the layer is true of the layer: the token indices and labels the flags name, the
        17 plain VIR tokens, VIN+RA's other records, MA 6b's and 6d's plain sign, the thirteen tokens with a lost
        element (eleven the site's, two written by step G2 at TY 3a), the unbroken I-DA with its gloss, and the site and
        support of PSI Za 1 and PSI Za 2 (the lead)."""
        tw = lambda rid: self.layer[rid]["transliteratedWords"]  # noqa: E731
        plain = [(rid, i) for rid, rec in self.layer.items() for i, (t, g) in
                 enumerate(zip(rec.get("transliteratedWords") or [], rec.get("words") or []))
                 if t == "VIR+[?]" and g == "\U00010647"]
        self.assertEqual(len(plain), 17)
        self.assertIn("17 tokens VIR+[?] standing alone whose glyph has no lacuna", self.mod.FLAGS["KH8"][0])
        lost = [(rid, t, t in self.base[rid]["transliteratedWords"]) for rid, rec in self.layer.items()
                for t in rec.get("transliteratedWords") or [] if "+[ ]" in t]
        self.assertEqual((len(lost), sorted(x[:2] for x in lost if not x[2])),                 # the note's count
                         (13, [("TY3a", "KI+[ ]"), ("TY3a", "NE+KI+[ ]")]))
        self.assertEqual([(t, g) for rid in ("PKZa18", "ZA24a") for t, g in
                          zip(tw(rid), self.layer[rid]["translatedWords"]) if t == "I-DA"], [("I-DA", "Mt Ida")] * 2)
        self.assertNotIn("AB 100/102", json.dumps([self.mod.FLAGS, self.mod.OPEN_VARIANTS, self.mod.NOTES],
                                                  ensure_ascii=False))             # the sign is A 100/102
        self.assertEqual(self.layer["HT68"]["words"][tw("HT68").index("VIR+[?]")], "\U00010647" + LAC)
        self.assertEqual(sorted(rid for rid, rec in self.layer.items() if "\U000106FF" in "".join(rec.get("words") or [])),
                         ["CRZg3", "ZA15b", "ZA6b"])
        for rid in ("MA6b", "MA6d"):
            self.assertEqual((tw(rid)[0], self.layer[rid]["words"][0]), ("HIDE+[?]", LAC + "\U00010652"), rid)
        for rid, later in (("PSIZa1", "PSEZb1"), ("PSIZa2", "PSEZb2")):
            self.assertEqual((self.layer[rid]["site"], self.layer[rid]["support"], self.layer[rid]["names"]),
                             ("Psykhro", "Stone vessel", [rid, later]), rid)
        self.assertEqual((tw("PSIZa2"), tw("KN49"), tw("SYZa11"), tw("SYZa12")),
                         ([DIV, LAC], [DIV, "L"], [DIV, "RO-QA["], [DIV, "A-[?]"]))
        for rid in ("PEZg6", "PKZa27"):                               # the leads' records hold no divider
            self.assertNotIn(DIV, tw(rid), rid)

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["decisions"], self.mod.DECISIONS)
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["input_hashes"]["r737_module"],          # the report is the module's current output
                         self.mod.text_sha(ROOT / "analysis" / "r737_younger_census_errata.py"))
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(self.data["layer"]["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual((self.data["layer"]["sha256"], self.manifest["outputs"]["linear_a_current.json"]),
                         (R737_LAYER, R737_LAYER))
        self.assertEqual(hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest(), R737_LOG)
        self.assertNotEqual(hashlib.sha256(CURRENT.read_bytes()).hexdigest(), R737_LAYER)     # R738 moved the layer on
        self.assertTrue(self.data["layer"]["committed"])
        self.assertEqual(json.loads(json.dumps(self.mod.TEXT, ensure_ascii=False)), self.data["text"])
        for key in ("open_variants", "resolved_variants", "layer_updates", "note_checks_superseded", "flags", "notes",
                    "census_reasons"):
            self.assertEqual(json.loads(json.dumps(getattr(self.mod, key.upper()), ensure_ascii=False)),
                             self.data[key], key)
        self.assertEqual(self.manifest_now["inputs"]["r737_module"],
                         self.r710.text_sha256(ROOT / "analysis" / "r737_younger_census_errata.py"))
        self.assertEqual(self.manifest["outputs"]["linear_a_current.json"], self.data["layer"]["sha256"])


if __name__ == "__main__":
    unittest.main()
