"""R735: PR #14's final build and the current corpus, step G6 as data. Since R737 the layer has moved on: the tests
rebuild R735's layer with build(with_r737=False) and read the manifest's values as R735 left them from
reports/r737/before_r737.json. build(with_r735=False) is R734's layer byte for byte; the baseline-anchored records name the tokens they expect and a broken record raises; a G6 record whose earlier
steps differ from the declared ones stops the build; step G6 does what its evidence says (HT 97a's, MI 2's and PH 28b's
token lines, MA 1a's *903 and HT 96a's TE apart, PYR Wc 4's *829, ZA 6a's I-SE-[?], HT 72's SI-VIR+[?]-[?], Younger's
signs at GO 2r, IO Za 11, SY Za 12 and SY Za 8, AP Za 2's parsedInscription, MA 4b's 137, and under the user's answer Q1
B the [?] at SY Za 1, ARKH 4a and IO Za 2) and moves exactly its records, with every record's three token lists in step;
R732's step H runs unchanged (607 rows, R735's eleven edge marks, 111 withheld marks, R732's inner losses), and step H's
rows are compared by token index; the open variant, the layer updates and the flags are where the tables put them, every
other inherited annotation is R734's unchanged, every inherited variant whose locus names a token G6 moves carries
R735's note, and the annotation guards raise; the censuses (lost signs and uncounted gaps, glyph strings, words,
translatedWords against the baseline and step G6's transliteration edits against R734's layer) are the report's; the
recorded checks explain every difference from PR #14's final build, on R735's layer and on R734's, and are repeated
where LINA_PR14_FINAL_BUILD holds the pinned copy; the report records the module it was made from."""
import collections
import copy
import hashlib
import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r735"
R734_REPORT = ROOT / "reports" / "r734" / "corrigenda_duplicates_errata.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
NL, DIV, LAC = "\n", "\U00010101", "\U0001076B"
R734_LAYER = "9dfbc914ce0b50066af0bafc632fa6a460efdd43529872b961e8969ed7dd6f3c"
R734_LOG = "9c58e14d1e4008fe4befcd9b768a149d5315b25449653b9d6f343261b883090f"
R735_LAYER = "34cde29883b2af4f063eb5d15bcbbc86d068b679118332a19df74c5057e72d5c"
BEFORE_R737 = ROOT / "reports" / "r737" / "before_r737.json"       # the manifest's values as R735 left them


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


class R735PR14FinalErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r735_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r735
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r737=False)         # R735's layer (R737 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r735=False)[1:3]                # R734's layer
        cls.data = json.loads((REPORT / "pr14_final_errata.json").read_text(encoding="utf-8"))
        cls.r734_data = json.loads(R734_REPORT.read_text(encoding="utf-8"))
        cls.manifest = json.loads(BEFORE_R737.read_text(encoding="utf-8"))["layer"]    # as R735 left it
        cls.manifest_now = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.undo = cls.mod.h_undo(cls.log.rows)

    def tw(self, rid):
        return self.layer[rid]["transliteratedWords"]

    def tr(self, rid):
        return self.layer[rid]["translatedWords"]

    def test_r734_layer_rebuilds_byte_for_byte(self):
        text = json.dumps(self.pre, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), R734_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R734_LOG)
        self.assertEqual(self.r734_data["layer"]["sha256"], R734_LAYER)            # R734's own report
        self.assertEqual(self.data["layer"]["r734_sha256"], R734_LAYER)
        self.assertEqual(len(self.pre_log.held), 111)
        with self.assertRaises(ValueError):                     # R735 is defined on top of R734
            self.r710.build(with_r734=False, with_r735=True)

    def test_every_baseline_anchored_edit_names_the_tokens_it_expects(self):
        self.assertEqual(self.mod.guards(self.base), [])
        anchored = sorted(r for r in self.mod.TEXT if not self.mod.TEXT[r]["after_steps"])
        self.assertEqual(anchored, ["GO2r", "SYZa1", "SYZa12", "SYZa8"])
        broken = json.loads(json.dumps(self.base["GO2r"]))
        broken["transliteratedWords"][15] = "SI"
        with self.assertRaises(AssertionError):
            self.mod.apply_record("GO2r", broken)
        broken = json.loads(json.dumps(self.base["SYZa12"]))
        broken["words"].append(DIV)                               # one more glyph token, in one list only
        with self.assertRaises(AssertionError) as cm:             # a G6 record ends with its three lists in step
            self.mod.apply_record("SYZa12", broken)
        self.assertIn("out of step", str(cm.exception))
        broken = json.loads(json.dumps(self.base["MA4b"]))
        broken["transcription"] = LAC
        with self.assertRaises(AssertionError):                   # a glyph-string fragment that no longer occurs
            self.mod.apply_record("MA4b", broken)
        for rid in ("ARKH4a", "HT72", "HT96a", "HT97a", "IOZa11", "IOZa2", "MI2", "PYRWc4", "ZA6a"):
            with self.assertRaises(AssertionError):               # their edits expect earlier steps' tokens
                self.mod.apply_record(rid, json.loads(json.dumps(self.base[rid])))
        for rid in ("APZa2", "MA1a", "MA4b", "PH28b"):            # the build's comparison with the logged steps
            self.assertEqual(self.mod.record_guards(rid, self.base[rid]), [], rid)     # guards these
            self.assertTrue(self.mod.TEXT[rid]["after_steps"], rid)

    def test_a_wrong_after_steps_stops_the_build(self):
        """The comparison with the logged steps stops the build, also where the edits would still find their tokens."""
        r710 = _load("r710_for_r735_after_steps_test", "analysis/r710_current_corpus.py")
        for rid, wrong in (("ZA6a", []), ("HT72", ["A"]), ("GO2r", ["A"]), ("MA4b", ["E", "T"]), ("PH28b", ["G3"])):
            spec = r710.r735.TEXT[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_step_g6_moves_exactly_its_records(self):
        """The text moves in exactly step G6's records (R732's step H is unchanged); G6's rows are the manifest's and
        the report's; every record's three token lists are in step."""
        changed = {r for r in self.layer if content(self.layer[r]) != content(self.pre[r])}
        self.assertEqual(changed, set(self.mod.TEXT))
        self.assertEqual(len(changed), 17)
        rows = [r for r in self.log.rows if r[1] == "G6"]
        self.assertEqual(len(rows), 18)
        self.assertEqual(len(rows), self.manifest["corrections"]["G6"])
        self.assertEqual([list(r) for r in rows], self.data["g6_rows"])
        self.assertEqual([r for r, rec in self.layer.items() if not self.mod.in_step(rec)], [])
        for rid, rec in self.data["g6_records"].items():
            self.assertEqual(rec, {f: self.layer[rid].get(f) for f in self.mod.TEXT_FIELDS}, rid)
        for rid in self.mod.TEXT:
            self.assertIn("G6", self.layer[rid]["r710"]["corrections"], rid)
        self.assertEqual(sum(len(s["edits"]) for s in self.mod.TEXT.values()), 15)
        self.assertEqual(sum(len(v) for s in self.mod.TEXT.values() for v in s["strings"].values()), 3)
        by_change = collections.Counter(c for s in self.mod.TEXT.values() for c in s["changes"])
        self.assertEqual(dict(by_change), {"R735-01": 3, "R735-02": 2, "R735-03": 1, "R735-04": 1, "R735-05": 1,
                                           "R735-06": 4, "R735-07": 1, "R735-08": 1, "R735-13": 3})
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)), (1256, 458))
        self.assertEqual(sum(self.manifest["corrections"].values()), 1256)
        self.assertEqual(self.manifest["changed_records"], 458)

    def test_string_rows_take_their_kind(self):
        kinds = collections.defaultdict(set)
        for r in self.log.rows:
            if r[1] == "G6" and r[3] in ("parsedInscription", "transcription", "parsedInscription, transcription"):
                kinds[(r[0], r[3])].add(r[2])
        self.assertEqual(dict(kinds), {("APZa2", "parsedInscription"): {"divider_the_lists_no_longer_hold"},
                                       ("MA4b", "transcription"): {"numeral_as_editions"}})
        loci = {r[0]: r[3] for r in self.log.rows if r[1] == "G6" and r[0] in ("ZA6a", "MA1a")}
        self.assertEqual(loci, {"ZA6a": "transliteratedWords token 33", "MA1a": "token 0"})   # the fields' constants

    def test_step_h_rows(self):
        """607 rows by R732's unchanged rule, compared by token index: G6 removes six rows where a token now ends with
        [?] and GO 2r's ]SE[, adds GO 2r's edge mark [?]-SE[, and moves HT 97a's ]A row from token 41 to 40; 111
        withheld marks; R735's eleven edge marks and R732's inner losses."""
        r732 = self.r710.r732
        rows = [r for r in self.log.rows if r[1] == "H"]
        self.assertEqual(len(rows), 607)
        self.assertEqual(len(rows), self.manifest["corrections"]["H"])
        self.assertEqual(len(self.log.held), 111)
        hr = self.mod.step_h_rows(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held, r732.EDGE_REF)
        self.assertEqual((hr["r734_rows"], hr["r735_rows"]), (613, 607))
        self.assertEqual(hr["r734_rows"], self.r734_data["step_h"]["r734_rows"])      # R734's own report
        self.assertEqual(hr["gone"], [["ARKH4a", 15, "PI-TI-NE-A", "PI-TI-NE-A["], ["GO2r", 15, "SE", "]SE["],
                                      ["IOZa11", 4, "I-NA-I-DA", "I-NA-I-DA["], ["SYZa1", 4, "JA", "JA["],
                                      ["SYZa12", 1, "A", "A["], ["SYZa8", 2, "JA-JA", "JA-JA["],
                                      ["ZA6a", 33, "I-SE", "I-SE["]])
        self.assertEqual(hr["added"], [["GO2r", 15, "[?]-SE", "[?]-SE["]])
        self.assertEqual(hr["moved"], [["HT97a", "A", "]A", 41, 40]])
        self.assertEqual((hr["withheld"], hr["withheld_labels_moved"]), ([111, 111], {}))
        self.assertTrue(hr["edge_as_recorded"])
        self.assertEqual(sorted(map(tuple, hr["edge"])), sorted(self.mod.EDGE_ROWS_R735))
        self.assertEqual(sorted(map(tuple, hr["edge_r734"])), sorted(r732.EDGE_ROWS))
        self.assertEqual(sorted(set(self.mod.EDGE_ROWS_R735) - set(r732.EDGE_ROWS)), [("GO2r", 15)])
        inner = self.mod.inner_losses(self.log.rows, r732.EDGE_REF)
        self.assertEqual(sorted(inner), sorted(r732.INNER_LOSSES))
        self.assertEqual(sorted(self.mod.INNER_LOSSES), sorted(r732.INNER_LOSSES))
        self.assertEqual(json.loads(json.dumps({**hr, "inner_losses": inner})), self.data["step_h"])
        # R734's comparison by text takes ZA 6a's second I-SE -> I-SE[ row (token 33, gone) for a move of the first
        old = self.r710.r734.step_h_rows(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held,
                                         r732.EDGE_REF)
        self.assertIn(["ZA6a", "I-SE", "I-SE[", "token 33", "token 8"], old["moved"])
        self.assertNotIn("ZA6a", [m[0] for m in hr["moved"]])

    def test_corrections(self):
        self.assertEqual(self.tw("HT97a")[37:43], ["DE-[?]", "3", NL, "]A", "5", NL])     # R735-01: GORILA I 159's rows
        self.assertEqual(self.tw("MI2")[6:13], ["[?]-[?]", "*401+RA", NL, "—", NL, "KA", NL])   # GORILA V 57
        self.assertEqual(self.tw("PH28b"), [LAC, NL, "102", NL, "2", NL, "*304", "6", NL, "6"])     # GORILA I 315
        self.assertEqual(self.tw("MA1a")[:4], ["*903", "I-DU-WI", DIV, "*47"])           # R735-02: X apart
        self.assertEqual(self.layer["MA1a"]["words"][:2], ["\U00010102", "\U0001061A\U0001062C\U00010623"])
        self.assertEqual(self.tw("HT96a")[29:34], [DIV, DIV, "TE", "NI", "20"])           # TE apart from the fig sign
        self.assertEqual(self.tr("HT96a")[31:33], ["TE", "figs"])                         # the site's glosses
        self.assertEqual((self.tw("PYRWc4"), self.tr("PYRWc4"), self.layer["PYRWc4"]["words"][1]),
                         (["TI-[?]-I-SI", "*829"], ["TI-[?]-I-SI", "*829"], "\U0001076F"))   # R735-03
        for rid, i, label in (("ZA6a", 33, "I-SE-[?]"), ("IOZa11", 4, "I-NA-I-DA-[?]"), ("SYZa12", 1, "A-[?]"),
                              ("SYZa8", 2, "JA-JA-[?]-[?]-[?]"), ("SYZa1", 4, "JA-[?]"),
                              ("ARKH4a", 15, "PI-TI-NE-A-[?]"), ("IOZa2", 15, "I-[?]-[?]")):
            self.assertEqual(self.tw(rid)[i], label, rid)                                 # a final [?]: no step H mark
            self.assertEqual(self.layer[rid]["words"][i], self.pre[rid]["words"][i], rid)  # the site's glyph
            self.assertEqual(self.tr(rid)[i], self.pre[rid]["translatedWords"][i], rid)    # the gloss stays
        self.assertEqual((self.tw("GO2r")[15], self.tr("GO2r")[15]), ("[?]-SE[", "SE"))   # R735-06, step H's edge mark
        self.assertEqual(self.tw("HT72"), ["SI-VIR+[?]-[?]", LAC, NL, LAC, NL])          # R735-05: the break stays
        self.assertEqual(self.tr("HT72")[0], "SI-VIR+[?]")
        self.assertEqual(self.layer["APZa2"]["parsedInscription"], "".join(self.layer["APZa2"]["words"]))   # R735-07
        self.assertEqual(self.layer["APZa2"]["transcription"], self.pre["APZa2"]["transcription"])
        mab = self.layer["MA4b"]                                                          # R735-08: 137, not 123
        self.assertIn("\U00010119\U00010112\U0001010D", mab["transcription"])
        self.assertNotIn("\U00010119\U00010111\U00010109", mab["transcription"])
        self.assertEqual((mab["parsedInscription"], mab["transliteratedWords"]), ("", []))
        self.assertEqual(sorted(r for r, s in self.mod.TEXT.items() if "R735-13" in s["changes"]),
                         self.mod.R735_13[self.mod.ANSWERS["Q1"]])
        self.assertEqual(self.mod.ANSWERS, {"Q1": "B", "Q2": "A"})

    def test_open_variant_layer_updates_and_flags(self):
        ann = {rid: rec["r710"] for rid, rec in self.layer.items() if "r710" in rec}
        n = 0
        for rid, vs in self.mod.OPEN_VARIANTS.items():
            for v in vs:
                hit = [x for x in ann[rid]["open_variants"] if {k: x.get(k) for k in v if k != "layer"} ==
                       {k: v[k] for k in v if k != "layer"}]
                self.assertEqual(len(hit), 1, rid)
                self.assertEqual((hit[0]["layer"]["round"], hit[0]["layer"]["reading"]),
                                 ("R735", " ".join(v["layer"]["reading"])))
                n += 1
        self.assertEqual((n, sorted(self.mod.OPEN_VARIANTS)), (1, ["MI2"]))
        self.assertEqual(self.tw("MI2")[0], "PU[")
        for u in self.mod.LAYER_UPDATES:
            m = u["match"]
            hit = [x for x in ann[u["record"]]["open_variants"] if x["locus"] == m["locus"]
                   and x["source"].startswith(m["source_prefix"])]
            self.assertEqual(len(hit), 1, u["record"])
            self.assertEqual(hit[0]["note"], u["note"], u["record"])
            for i, tok in u["check"].items():
                self.assertEqual(self.tw(u["record"])[i], tok, (u["record"], i))
        io = [x for x in ann["IOZa2"]["open_variants"] if x["source"].startswith("R731:")]
        self.assertEqual(len(io), 1)
        self.assertNotIn("layer", io[0])                         # step A's I-[?] gave way to I-[?]-[?]
        self.assertEqual(io[0]["alternative"], "I-DA[ (GORILA I DA -[)")     # GORILA's DA stays open
        self.assertEqual(ann["KNZe44"]["flags"], self.mod.FLAGS["KNZe44"])
        for rid in ("MI2", "PH28b", "PYRWc4"):                                 # R735's flag after R732's
            self.assertEqual(ann[rid]["flags"], self.pre[rid]["r710"]["flags"] + self.mod.FLAGS[rid], rid)
        lay = self.data["layer"]
        self.assertEqual((lay["open_variants"], lay["open_variant_records"], lay["resolved_variants"],
                          lay["flags"], lay["flag_records"]), (197, 146, 10, 36, 30))
        self.assertEqual((self.manifest["open_variant_records"], self.manifest["open_variants"],
                          self.manifest["resolved_variant_records"]), (146, 197, 10))
        self.assertEqual(self.mod.annotation_counts(self.layer), {k: lay[k] for k in self.data["annotations"]["r735"]})
        before = self.r734_data["layer"]                                       # R734's own report
        self.assertEqual(self.data["annotations"]["r734"], {k: before[k] for k in self.data["annotations"]["r734"]})
        self.assertEqual([r for r in self.pre if "r710" in self.pre[r] and "r710" not in self.layer[r]], [])

    def test_inherited_annotations_carry_over_unchanged(self):
        """R735's own variants and flags come last in each record; with them set aside, every record's open variants,
        resolutions and flags are R734's (build(with_r735=False)), except where R735's LAYER_UPDATES add a note (and pop
        IO Za 2's 'layer' entry)."""
        own_v = {rid: len(vs) for rid, vs in self.mod.OPEN_VARIANTS.items()}
        own_f = {rid: len(fl) for rid, fl in self.mod.FLAGS.items()}
        for rid in sorted(self.layer):
            new, old = self.layer[rid].get("r710") or {}, self.pre[rid].get("r710") or {}
            ov, fl = list(new.get("open_variants", [])), list(new.get("flags", []))
            k, kf = len(ov) - own_v.get(rid, 0), len(fl) - own_f.get(rid, 0)
            want = copy.deepcopy(old.get("open_variants", []))
            for u in self.mod.LAYER_UPDATES:
                if u["record"] != rid:
                    continue
                for x in want:
                    if x["locus"] == u["match"]["locus"] and x["source"].startswith(u["match"]["source_prefix"]):
                        if u.get("pop"):
                            x.pop(u["pop"])
                        x["note"] = u["note"]
            self.assertEqual(ov[:k], want, rid)
            self.assertEqual(ov[k:], [json.loads(json.dumps({**v, **({"layer": {"round": "R735", "step": v["layer"]["step"],
                                                                                "reading": " ".join(v["layer"]["reading"]),
                                                                                "note": v["layer"]["note"]}}
                                                                    if "layer" in v else {})}))
                                      for v in self.mod.OPEN_VARIANTS.get(rid, [])], rid)
            self.assertEqual(new.get("resolved_variants", []), old.get("resolved_variants", []), rid)
            self.assertEqual(fl[:kf], old.get("flags", []), rid)
            self.assertEqual(fl[kf:], self.mod.FLAGS.get(rid, []), rid)

    def test_annotation_guards_raise(self):
        """R735's pass re-checks the inherited annotations: a broken one, R734's resolution when its row is gone, an
        inherited 'layer' entry that fails and no update covers, or a note that no longer points at its token raises."""
        snap = copy.deepcopy(self.pre)
        inherited_v = {rid: [dict(x) for x in rec["r710"].get("open_variants", [])]
                       for rid, rec in snap.items() if rec.get("r710", {}).get("open_variants")}
        inherited_r = {rid: copy.deepcopy(rec["r710"]["resolved_variants"]) for rid, rec in snap.items()
                       if rec.get("r710", {}).get("resolved_variants")}
        inherited_f = {rid: rec["r710"]["flags"] for rid, rec in snap.items() if rec.get("r710", {}).get("flags")}
        dec = self.r710.r654d.DECISIONS
        kw = dict(r729=self.r710.r729, r730=self.r710.r730, r731=self.r710.r731, r732=self.r710.r732,
                  r734=self.r710.r734)
        out = self.mod.annotate(self.layer, inherited_v, inherited_r, inherited_f, self.log.rows, self.log.held, dec,
                                **kw)
        self.assertEqual(out[0], {rid: rec["r710"]["open_variants"] for rid, rec in self.layer.items()
                                  if "open_variants" in rec.get("r710", {})})
        self.assertEqual(out[2], {rid: rec["r710"]["flags"] for rid, rec in self.layer.items()
                                  if "flags" in rec.get("r710", {})})
        broken = copy.deepcopy(inherited_v)
        [x for x in broken["PE2"] if "layer" in x][0]["layer"]["reading"] = "RU-PI-[?]-*305"
        with self.assertRaises(AssertionError):                   # an inherited reading the layer lacks
            self.mod.annotate(self.layer, broken, inherited_r, inherited_f, self.log.rows, self.log.held, dec, **kw)
        rows = [r for r in self.log.rows if not (r[0] == "MA6a" and r[1] == "G5" and r[3] == "token 4")]
        with self.assertRaises(AssertionError):                   # R734's MA 6a resolution: its G5 row is gone
            self.mod.annotate(self.layer, inherited_v, inherited_r, inherited_f, rows, self.log.held, dec, **kw)
        saved = list(self.mod.LAYER_UPDATES)
        try:
            self.mod.LAYER_UPDATES[:] = [u for u in saved if u["record"] != "IOZa2"]
            with self.assertRaises(AssertionError) as cm:         # IO Za 2's I-[?] fails and nothing pops it
                self.mod.annotate(self.layer, inherited_v, inherited_r, inherited_f, self.log.rows, self.log.held,
                                  dec, **kw)
            self.assertIn("inherited 'layer' entries fail", str(cm.exception))
        finally:
            self.mod.LAYER_UPDATES[:] = saved
        moved = copy.deepcopy(self.layer)
        moved["MA1a"]["transliteratedWords"][3] = "*48"
        with self.assertRaises(AssertionError):                   # R735's note no longer points at its token
            self.mod.annotate(moved, inherited_v, inherited_r, inherited_f, self.log.rows, self.log.held, dec, **kw)

    def test_lost_signs_and_uncounted_gaps(self):
        ls_pre, ls = self.mod.lost_sign_census(self.pre), self.mod.lost_sign_census(self.layer)
        self.assertEqual((ls_pre["tokens"], ls_pre["records"]), (88, 70))
        self.assertEqual((ls["tokens"], ls["records"]), (94, 74))
        self.assertEqual(ls["by_position"], {"alone": 13, "inner": 28, "leading": 24, "trailing": 29})
        self.assertTrue(ls["uncounted_gaps_hold"])
        self.assertEqual([g[:3] for g in ls["uncounted_gaps"]], [g[:3] for g in ls_pre["uncounted_gaps"]])
        r734_ls = self.r734_data["lost_signs"]["r734"]                         # R734's own report
        self.assertEqual((r734_ls["tokens"], r734_ls["records"]), (ls_pre["tokens"], ls_pre["records"]))
        self.assertEqual(json.loads(json.dumps({"r734": ls_pre, "r735": ls})), self.data["lost_signs"])

    def test_glyph_strings(self):
        gs_pre, gs = self.mod.glyph_string_census(self.pre), self.mod.glyph_string_census(self.layer)
        self.assertEqual((gs_pre["equal"], gs_pre["differs"], gs_pre["empty"]), (1595, 111, 15))
        self.assertEqual((gs["equal"], gs["differs"], gs["empty"]), (1596, 110, 15))
        self.assertEqual(self.mod.glyph_string_moves(gs_pre, gs),
                         {"now_equal": ["APZa2"], "now_empty": [], "now_differing": []})
        self.assertEqual(json.loads(json.dumps(gs)), self.data["glyph_strings"]["r735"])

    def test_words(self):
        wc = self.mod.word_census(self.pre, self.layer)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"]), ([594, 593], [853, 852]), name)
            self.assertEqual(wc[name]["tokens_moved"], {"*903-I-DU-WI": [1, 0], "I-DU-WI": [0, 1], "TE-NI": [1, 0]})
        self.assertEqual(self.data["word_census"], wc)

    def test_translated_words(self):
        """R734's census against the baseline sees four of step G6's eight transliteration-only records; the check
        against R734's layer sees all eight, each token with R734's glyph and gloss, and a gloss that moves fails it."""
        res = self.mod.translated_words_residue(self.base, self.layer, self.undo, self.r710.r731)
        self.assertEqual((res["n_out_of_step"], res["n_stale_in_place"]), (0, 0))
        self.assertEqual(res["kept_by_design"]["G6"], ["GO2r", "SYZa1", "SYZa12", "SYZa8"])
        self.assertEqual(res["kept_by_design"]["G5"], ["HT9b"])
        self.assertEqual(json.loads(json.dumps(res)), self.data["translated_words"])
        pre_undo = self.mod.h_undo(self.pre_log.rows)
        g6 = self.mod.g6_glosses(self.pre, self.layer, pre_undo, self.undo)
        self.assertTrue(g6["all_kept"])
        self.assertEqual(g6["records"], ["ARKH4a", "GO2r", "IOZa11", "IOZa2", "SYZa1", "SYZa12", "SYZa8", "ZA6a"])
        self.assertEqual(sorted(set(g6["records"]) - set(res["kept_by_design"]["G6"])),     # outside the baseline
                         ["ARKH4a", "IOZa11", "IOZa2", "ZA6a"])                           # census: F, G2, A's lengths
        self.assertEqual({rid: [t["gloss"] for t in e["tokens"]] for rid, e in g6["edits"].items()},
                         {"ARKH4a": ["PI-TI-NE-A"], "GO2r": ["SE"], "IOZa11": ["I-NA-I-DA"], "IOZa2": ["I"],
                          "SYZa1": ["JA"], "SYZa12": ["A"], "SYZa8": ["JA-JA"], "ZA6a": ["I-SE"]})
        self.assertEqual(json.loads(json.dumps(g6)), self.data["translated_words_g6"])
        broken = dict(self.layer, ZA6a=copy.deepcopy(self.layer["ZA6a"]))
        broken["ZA6a"]["translatedWords"][33] = "I-SE-[?]"                      # a gloss that follows the new label
        self.assertFalse(self.mod.g6_glosses(self.pre, broken, pre_undo, self.undo)["all_kept"])

    def test_inherited_variants_whose_tokens_g6_moves_carry_r735s_note(self):
        """Plan risk 6: in the seven records whose token lists step G6 rewrites, every inherited variant whose locus
        names a token at or after the first index G6 moves carries R735's note; the inherited variants with R735's
        note there are LAYER_UPDATES' five (HT 96a's .5 variant, before the move, names TE-NI, which G6 splits); the
        one without, HT 96a's .3 variant (tokens 14-15), stands before the move; none of the seven has a resolved
        variant; NOTES['superseded (R735)'] names all seven."""
        moving = sorted(rid for rid, s in self.mod.TEXT.items() if any(f == self.mod.LISTS for _, f, *_ in s["edits"]))
        self.assertEqual(moving, ["HT72", "HT96a", "HT97a", "MA1a", "MI2", "PH28b", "PYRWc4"])
        names = re.compile(r"\btokens? (\d+)(?:(?:-| and )(\d+))?")
        pre_undo = self.mod.h_undo(self.pre_log.rows)
        need, noted, without = set(), set(), set()
        for rid in moving:
            a = self.mod.without_h(rid, self.pre[rid], pre_undo)["transliteratedWords"]
            b = self.mod.without_h(rid, self.layer[rid], self.undo)["transliteratedWords"]
            first = next(i for i in range(max(len(a), len(b))) if i >= min(len(a), len(b)) or a[i] != b[i])
            ann = self.layer[rid].get("r710") or {}
            self.assertEqual(ann.get("resolved_variants", []), [], rid)
            for v in ann.get("open_variants", []):
                named = [int(x) for m in names.finditer(v["locus"]) for x in m.groups() if x]
                if v.get("source", "").startswith("R735:") or not named:
                    continue
                key = (rid, v["locus"])
                (noted if v.get("note", "").startswith("R735:") else without).add(key)
                if max(named) >= first:
                    need.add(key)
        self.assertEqual(need, {("HT72", "line .1 (token 1, the [?] after SI-VIR+[?])"),
                                ("MA1a", "line .1 (after token 2)"), ("MI2", "line .4 (token 12)"),
                                ("PH28b", "line .1 (before token 6, the numeral 102)")})
        self.assertLessEqual(need, noted)
        self.assertEqual(noted, {(u["record"], u["match"]["locus"]) for u in self.mod.LAYER_UPDATES
                                 if u["record"] in moving})
        self.assertEqual(without, {("HT96a", "line .3 (between tokens 14 and 15)")})
        self.assertLessEqual(set(moving), set(self.mod.NOTES["superseded (R735)"]["records"]))

    def test_labels_contradict_no_stored_glyph(self):
        self.assertEqual(self.r710.r709.label_glyph_errata(self.layer), [])
        stripped = {rid: {**rec, "transliteratedWords": self.mod.without_h(rid, rec, self.undo)["transliteratedWords"]}
                    for rid, rec in self.layer.items()}
        self.assertEqual(self.r710.r709.label_glyph_errata(stripped), [])

    def test_recorded_final_build_check_and_census(self):
        fb = self.data["final_build"]
        self.assertEqual((fb["sha256"], fb["git_blob"], fb["head"]),
                         (self.mod.FINAL_BUILD_SHA256, self.mod.FINAL_BUILD_BLOB, "a527928"))
        chk = self.data["build_check"]
        self.assertIsNotNone(chk)
        self.assertEqual(sorted(chk["text"]), sorted(self.mod.TEXT))
        self.assertEqual(chk["unexplained"], [])
        self.assertEqual(chk["equal_to_build"], ["HT96a"])
        self.assertEqual(chk["equal_to_build"], self.mod.G6_EQUAL_TO_BUILD)
        self.assertTrue(chk["other_fields_as_recorded"])
        self.assertEqual(chk["other_fields_moved_by_the_build"], self.mod.OUTSIDE)
        cen = self.data["census"]
        self.assertEqual(cen["unexplained"], [])
        self.assertEqual((len(cen["differs"]), cen["equal_to_build"]), (154, 1567))
        self.assertEqual(len(cen["differs"]) + cen["equal_to_build"], len(self.base))
        self.assertEqual(sorted(cen["differs"]), sorted(self.mod.NOTES["R735 vs PR #14 (final build)"]["records"]))
        for rid in cen["differs"]:
            self.assertIn("R735 vs PR #14 (final build)", cen["differs"][rid]["explained_by"], rid)
        pre = self.data["census_r734_layer"]
        self.assertEqual((pre["differs"], pre["equal_to_build"]), (155, 1566))
        self.assertEqual(pre["unexplained_by_r728_r734"], self.mod.R735_EXPLAINS_ON_R734_LAYER)
        self.assertEqual(pre["unexplained_with_r735"], [])

    def test_against_the_final_build_where_present(self):
        if not self.mod.final_build_present():
            self.skipTest("the final build is a local copy (set LINA_PR14_FINAL_BUILD to PR #14's build at a527928)")
        self.assertEqual(self.mod.git_blob(self.mod.FINAL_BUILD.read_bytes()), self.mod.FINAL_BUILD_BLOB)
        build = self.mod.read_final_build(self.mod.FINAL_BUILD)
        notes = self.mod.notes_up_to(self.r710, True)
        self.assertEqual(self.mod.build_check(self.layer, build, self.undo, notes), self.data["build_check"])
        self.assertEqual(self.mod.census(self.base, build, self.layer, self.undo, notes), self.data["census"])
        self.assertEqual(self.mod.r734_layer_census(self.base, build, self.pre, self.mod.h_undo(self.pre_log.rows),
                                                    self.r710), self.data["census_r734_layer"])

    def test_tables(self):
        """The tables' own invariants: the fields named by R734's constants, the change ids of step G6, R735-13 as the
        answer to Q1 gives it, the notes' final-build list naming every G6 record but HT 96a, and a malformed entry
        stops the tables' check."""
        self.mod._check_tables()
        final = self.mod.NOTES["R735 vs PR #14 (final build)"]["records"]
        self.assertEqual(sorted(set(self.mod.TEXT) - set(final)), ["HT96a"])
        for rid, spec in self.mod.TEXT.items():
            for _, fields, *_ in spec["edits"]:
                self.assertIn(fields, (self.mod.LISTS, self.mod.TL), rid)
        self.assertEqual(sorted(self.mod.R735_13), ["A", "B", "C"])
        spec = self.mod.LAYER_UPDATES[0]
        saved = dict(spec["check"])
        try:
            spec["check"] = {str(k): v for k, v in saved.items()}     # JSON's string keys would never match a token
            with self.assertRaises(AssertionError):
                self.mod._check_tables()
        finally:
            spec["check"] = saved
        edit = self.mod.TEXT["ZA6a"]["edits"][0]
        try:
            self.mod.TEXT["ZA6a"]["edits"][0] = (edit[0], list(edit[1]), *edit[2:])   # a list of names, not TL
            with self.assertRaises(AssertionError):
                self.mod._check_tables()
        finally:
            self.mod.TEXT["ZA6a"]["edits"][0] = edit
        self.mod._check_tables()

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["answers"], {"Q1": "B", "Q2": "A"})
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["input_hashes"]["r735_module"],          # the report is the module's current output
                         self.mod.text_sha(ROOT / "analysis" / "r735_pr14_final_errata.py"))
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(self.data["layer"]["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual((self.data["layer"]["sha256"], self.manifest["sha256"]), (R735_LAYER, R735_LAYER))
        self.assertNotEqual(hashlib.sha256(CURRENT.read_bytes()).hexdigest(), R735_LAYER)     # R737 moved the layer on
        self.assertTrue(self.data["layer"]["committed"])
        self.assertEqual(json.loads(json.dumps(self.mod.TEXT, ensure_ascii=False)), self.data["text"])
        self.assertEqual(self.manifest_now["inputs"]["r735_module"],
                         self.r710.text_sha256(ROOT / "analysis" / "r735_pr14_final_errata.py"))
        source = (ROOT / "analysis" / "r735_pr14_final_errata.py").read_text(encoding="utf-8")
        self.assertNotIn('environ.get("LINA_PR14_BUILD"', source)     # the 8-commit build stays R728-R734's input
        self.assertIn('environ.get("LINA_PR14_FINAL_BUILD"', source)


if __name__ == "__main__":
    unittest.main()
