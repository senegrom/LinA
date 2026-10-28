"""R732: R731's open leads and the two censuses it did not do, as data. build(with_r732=False) is R731's layer byte for
byte; the baseline-anchored records name the tokens they expect and a broken record raises; a G4 record whose earlier
steps differ from the declared ones stops the build; step G4 does what its evidence says (the readings, the sheep and goat
logograms, the lost signs, word divisions, line breaks, erasures, glyph strings, TY 2's structure, the text that is not
Linear A) and moves exactly its records, with every record's three token lists in step, and a string row is logged with
its fragment's own kind; R732's step H writes 615 rows, 10 of them R732-04's edge marks, keeps R731's rule (110 withheld
marks) and the 7 inner losses; the open variants, resolutions, layer update and flags are where the tables put them,
every other inherited annotation is R731's unchanged,
and the annotation guards raise; the recorded censuses explain every difference from PR #14's build and are repeated
where the local inputs are present; the report records the module it was made from. Since R734 added step G5, R732's
own layer is R710's build without R734 (it rebuilds byte for byte), and the manifest's values before R734 come from
reports/r734/before_r734.json."""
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
REPORT = ROOT / "reports" / "r732"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
BEFORE_R734 = ROOT / "reports" / "r734" / "before_r734.json"
NL, DIV, LAC = "\n", "\U00010101", "\U0001076B"
R731_LAYER = "6b7bdb9945bd502675b8bc248716dc3d31b56ff3d7b7219ec6128b179691c22e"
R731_LOG = "b2087d6399e141974f50b157c722c4a637fecd464ad38cad7a75d1d1076dc165"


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


class R732FieldsRoundErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r732_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r732
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r734=False)         # R732's layer (R734 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r732=False)[1:3]                # R731's layer
        cls.data = json.loads((REPORT / "fields_round_errata.json").read_text(encoding="utf-8"))
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.prev734 = json.loads(BEFORE_R734.read_text(encoding="utf-8"))["layer"]   # the manifest as R732 left it
        cls.undo = cls.mod.h_undo(cls.log.rows)

    def tw(self, rid):
        return self.layer[rid]["transliteratedWords"]

    def tr(self, rid):
        return self.layer[rid]["translatedWords"]

    def test_r731_layer_rebuilds_byte_for_byte(self):
        text = json.dumps(self.pre, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), R731_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R731_LOG)
        self.assertEqual(len(self.pre_log.held), 107)
        with self.assertRaises(ValueError):                     # R732 is defined on top of R731
            self.r710.build(with_r731=False, with_r732=True)

    def test_every_baseline_anchored_edit_names_the_tokens_it_expects(self):
        self.assertEqual(self.mod.guards(self.base), [])
        anchored = [r for r in self.mod.TEXT if not self.mod.TEXT[r]["after_steps"]]
        self.assertEqual(len(anchored), 43)
        broken = json.loads(json.dumps(self.base["TLZa1"]))
        broken["transliteratedWords"][8] = "U-NA-KA-NA-SI"
        with self.assertRaises(AssertionError):
            self.mod.apply_record("TLZa1", broken)
        broken = json.loads(json.dumps(self.base["HT17"]))
        broken["transcription"] = broken["transcription"].replace("\U00010112\U0001010D", "\U00010112")
        with self.assertRaises(AssertionError):                   # a glyph-string fragment that no longer occurs
            self.mod.apply_record("HT17", broken)
        broken = json.loads(json.dumps(self.base["KHZc106"]))
        broken["parsedInscription"] = "\U0001061E"
        with self.assertRaises(AssertionError):                   # an empty fragment sets an empty field only
            self.mod.apply_record("KHZc106", broken)
        for rid in ("HTZd157+156", "IOZa11", "KNZa18", "PKZa11", "TY3a"):   # their edits expect earlier steps' tokens
            with self.assertRaises(AssertionError):
                self.mod.apply_record(rid, json.loads(json.dumps(self.base[rid])))
        for rid in ("HT62+73", "TY2"):        # edits that find their tokens in the baseline too: the build's comparison
            self.assertEqual(self.mod.record_guards(rid, self.base[rid]), [])        # with the logged steps guards them
            self.assertTrue(self.mod.TEXT[rid]["after_steps"])

    def test_a_wrong_after_steps_stops_the_build(self):
        """The comparison with the logged steps stops the build, also where the edits would still find their tokens."""
        r710 = _load("r710_for_r732_after_steps_test", "analysis/r710_current_corpus.py")
        for rid, wrong in (("HT17", ["A"]), ("HTZd157+156", ["C"]), ("KNZa18", ["A"]), ("PKZa11", ["A", "G2"]),
                           ("TY2", ["E"])):
            spec = r710.r732.TEXT[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_step_g4_moves_exactly_its_records(self):
        """The text moves in step G4's records and in the records whose step H rows change; G4's rows are the
        manifest's; every record's three token lists are in step."""
        changed = {r for r in self.layer if content(self.layer[r]) != content(self.pre[r])}
        g4 = set(self.mod.TEXT)
        self.assertLessEqual(g4, changed)
        hrows = lambda log, rid: sorted((r[3], r[5]) for r in log.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r for r in changed - g4 if hrows(self.log, r) != hrows(self.pre_log, r)}
        self.assertEqual(changed - g4, h_moved)
        self.assertEqual(sorted(h_moved), ["HT79+83", "IOZa13", "KH90", "PKZa9", "ZA4a"])    # edge marks only
        self.assertEqual((len(changed), len(g4)), (92, 87))
        rows = [r for r in self.log.rows if r[1] == "G4"]
        self.assertEqual(len(rows), 200)
        self.assertEqual(len(rows), self.prev734["corrections"]["G4"])             # the manifest before R734
        self.assertEqual([list(r) for r in rows], self.data["g4_rows"])
        self.assertEqual([r for r, rec in self.layer.items() if not self.mod.in_step(rec)], [])
        for rid, rec in self.data["g4_records"].items():
            self.assertEqual(rec, {f: self.layer[rid].get(f) for f in self.mod.TEXT_FIELDS}, rid)
        for rid in g4:
            self.assertIn("G4", self.layer[rid]["r710"]["corrections"], rid)
        self.assertEqual(sum(len(s["edits"]) for s in self.mod.TEXT.values()), 91)

    def test_string_rows_take_their_fragment_kind(self):
        """A record whose glyph-string fragments belong to different change groups logs each with its own kind; the
        others take the record's string_kind (default 'glyph_string'). A malformed fragment stops the tables' check."""
        kinds = collections.defaultdict(set)
        for r in self.log.rows:
            if r[1] == "G4" and r[3] in ("parsedInscription", "transcription", "parsedInscription, transcription"):
                kinds[(r[0], r[3])].add(r[2])
        self.assertEqual(kinds[("HT136a", "parsedInscription")], {"ovis_not_cap"})
        self.assertEqual(kinds[("HT136a", "transcription")], {"line_of_another_record"})
        self.assertEqual(kinds[("HT17", "parsedInscription")], {"private_use_not_a_sign", "numeral_as_editions"})
        self.assertEqual(kinds[("HT17", "transcription")], {"numeral_as_editions"})
        self.assertEqual(kinds[("PSZa2", "transcription")], {"estimate_not_a_numeral", "sign_read_ra"})
        self.assertEqual(kinds[("TY2", "parsedInscription")], {"sign_group_and_logogram_apart"})
        self.assertEqual(kinds[("TY2", "transcription")], {"lost_sign_not_written"})
        self.assertEqual(kinds[("HT49a", "transcription")], {"lost_sign_not_a370", "illegible_sign_follows_editions"})
        self.assertEqual(kinds[("ZA22", "transcription")], {"glyph_string"})
        spec = self.mod.TEXT["HT17"]["strings"]["transcription"]
        saved = list(spec)
        try:
            spec[0] = spec[0][:2] + ("",)                      # an empty kind
            with self.assertRaises(AssertionError):
                self.mod._check_tables()
        finally:
            spec[:] = saved
        self.mod._check_tables()

    def test_step_h_rows(self):
        """615 rows: R731's rule on the new tokens and R732-04's 10 edge marks; 110 withheld marks; the inner losses."""
        rows = [r for r in self.log.rows if r[1] == "H"]
        self.assertEqual(len(rows), 615)
        self.assertEqual(len(rows), self.prev734["corrections"]["H"])              # the manifest before R734
        edge = sorted((r[0], int(r[3].split()[1])) for r in rows if r[6] == self.mod.EDGE_REF)
        self.assertEqual(edge, sorted(self.mod.EDGE_ROWS))
        self.assertEqual(sorted(self.mod.inner_losses(self.log.rows)), sorted(self.mod.INNER_LOSSES))
        self.assertEqual(len(self.log.held), 110)
        hr = self.mod.step_h_rows(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held)
        self.assertEqual((hr["r731_rows"], hr["r732_rows"], hr["edge_rows"]), (607, 615, 10))
        self.assertIn(["HT49a", "SU-KI", "SU-KI["], hr["gone"])          # SU-[?] takes no mark (a final [?])
        self.assertEqual(hr["withheld_labels_moved"], {"*21F": [2, 9], "*22F": [7, 1], "*22M": [0, 1], "*309": [2, 3]})
        self.assertEqual(json.loads(json.dumps({**hr, "inner_losses": self.mod.inner_losses(self.log.rows)})),
                         self.data["step_h"])
        self.assertEqual(self.tw("KH7a")[0], "]NE-[?]-KI")
        self.assertEqual(self.tw("HT135b")[2], "[?]-[?]-TA-NE[")
        self.assertEqual(self.tw("IOZa11")[0], "]NA-[?]-DA-DA-[?]-[?]-[?]")
        self.assertEqual(self.tw("KN22c")[2], "[?]-NA[")
        e = self.mod.edge_marks
        self.assertEqual(e("X", "[?]-JA", LAC + "\U00010631" + LAC)[0], "[?]-JA[")
        self.assertEqual(e("X", "NI-[?]", LAC + "\U0001061D" + LAC)[0], "]NI-[?]")    # NI inside a word (the correction)
        self.assertIsNone(e("X", "[?]", LAC))                                          # a lone lost sign
        self.assertIsNone(e("X", "[?]-JA", "\U00010631"))                             # no edge lacuna
        self.assertIsNone(e("X", "]A-[?]-NE", LAC + "\U00010607" + LAC + "\U00010617"))  # already marked
        self.assertIsNone(e("X", "QA+[?]+PU", LAC + "\U0001060C" + LAC))               # a complex sign
        self.assertIsNone(e("X", "GRA-[?]", "\U00010649" + LAC))                       # a logogram part
        r731 = self.r710.r731
        self.assertEqual(self.mod.WIDE_LINE, r731.SYLLABOGRAMS)
        self.assertEqual(self.mod.NUMBERED.pattern, r731.NUMBERED.pattern)

    def test_readings_and_animals(self):
        self.assertEqual(self.tw("HTZd157+156")[1:6], ["WI-JA-SU-MA-TI-TI-*319", "]NE", "1", "NE", "1"])
        self.assertEqual(self.tr("HTZd157+156")[1:3], ["WI-JA-SU-MA-TI-TI", "NE"])     # the first part's gloss
        self.assertNotIn(NL, self.tw("HTZd157+156"))                                    # one line
        self.assertEqual(self.tw("TLZa1")[7:9], ["U-NA-KA-NA-SI[", NL])
        self.assertEqual(self.tr("TLZa1")[7], "requesting")
        self.assertEqual((self.tw("HT17")[0], self.tw("HT17")[5]), ("RA-*164-TI", "38"))
        self.assertEqual(self.layer["HT17"]["words"][0], "\U00010634\U00010650\U00010620")
        for rid, i, label, gloss in (("HT132", 7, "*21F", "ewe"), ("KN28a", 4, "*21F", "ewe"), ("HT20", 11, "*22M", "he-goat"),
                                     ("KNWc29", 0, "*22M", "he-goat"), ("HT38", 11, "QI", "sheep"),
                                     ("KHWc2063", 0, "QI", "sheep"), ("KH6", 19, "*22M", "he-goat"),
                                     ("PH(?)31b", 32, "*21M", "ram"), ("THEtab.4", 0, "*21M", "ram"),
                                     ("THEtab.4", 3, "*21F", "ewe"), ("ZA22", 4, "*21M", "ram")):
            self.assertEqual((self.tw(rid)[i], self.tr(rid)[i]), (label, gloss), (rid, i))
        self.assertEqual(self.tw("PH(?)31b")[14:16], ["]NE", "*22M"])
        self.assertEqual((self.tw("ZA22")[13], self.tr("ZA22")[13], self.layer["ZA22"]["words"][13]),
                         ("7", "7", LAC + "\U0001010D"))                    # GORILA V 79's corrigendum and Younger
        self.assertNotIn(LAC + "\U0001010C", self.layer["ZA22"]["parsedInscription"] + self.layer["ZA22"]["transcription"])
        self.assertEqual(self.tw("THEZb13"), ["QI", "VIN+TE", "120", "KA-A-SI-[?]-[?]-TE"])
        self.assertEqual(self.tw("PRZa1")[4], "A-SA-SA-RA-ME")
        self.assertNotIn("\U00010762", self.layer["PRZa1"]["parsedInscription"] + self.layer["HT6b"]["transcription"])
        self.assertEqual(self.tw("KNZc6")[:2], ["*34-TI-RI", "A-DI-DA-KI-TI-PA-KU"])
        self.assertEqual(self.tw("HT96a")[14:16], ["*323", "*317"])
        self.assertEqual(self.tw("KH97a")[:2], ["]RE", "A-JA["])
        self.assertEqual(self.tw("HT111b")[11:14], ["NI", "1", "NA["])    # NI alone is FIC: its break stays in the glyph
        self.assertEqual(self.tw("KH79")[2], "]PA-DA[")
        self.assertEqual(self.tw("PSZa2")[4], "]JA-TI")
        self.assertEqual(self.tw("HTZb162"), ["DI", "3", "TI-DU"])
        self.assertEqual(self.tw("KAMZb1"), ["NU-RO", "[?]-[?]-[?]"])
        self.assertEqual(self.tw("SYZb7"), ["[?]-RA-KI-[?]-NI-SE"])
        self.assertEqual(self.tw("SAMWa1"), ["TE", "10", "¹⁄₁₆"])
        self.assertNotIn("*811", self.tw("PH28b"))
        self.assertEqual(self.tw("KHWc2123"), [])
        self.assertEqual(self.tw("HT10a")[21], "10")
        self.assertEqual((self.tw("KH99")[0], self.tw("THEZb3")[0]), ("]PA-RI-DE", "A-NE"))

    def test_lost_signs(self):
        self.assertEqual(self.tw("KNZa18"), ["[?]-[?]-JA", DIV, "[?]-[?]-[?]-JA", DIV, "JA-WA[", "[?]"])
        self.assertEqual(self.tw("KNZa19")[:2], ["]KE-JU-MI[", "[?]"])
        self.assertEqual(self.tw("HT115b")[23], "A-I-[?]-[?]")
        self.assertEqual(self.tr("HT115b")[23], "A-I")                               # the word keeps its gloss
        self.assertEqual(self.tw("HT62+73")[0], "[?]-[?]-SA-RA")
        self.assertEqual(self.tw("HT49a")[29], "[?]")
        self.assertEqual((self.tw("HT49a")[13], self.tr("HT49a")[13], self.layer["HT49a"]["words"][13]),
                         ("SU-[?]", "SU-[?]", "\U00010632" + LAC + LAC))     # GORILA V 72's corrigendum and Younger
        for f in ("parsedInscription", "transcription"):                    # the strings take the reading too (P6)
            self.assertNotIn("\U00010632\U00010638" + LAC, self.layer["HT49a"][f], f)
        self.assertEqual(self.tw("HT6b")[7], "MA-RI-[?]-I")
        self.assertEqual(self.tw("HT122a")[10], "PA-[?]-[?]")
        self.assertEqual(self.tw("HT128b")[7], "RU-[?]-[?]")
        self.assertEqual(self.layer["HT128b"]["words"][7], "\U00010618" + LAC + LAC)  # the bracket's glyph joins the token
        self.assertEqual(self.tw("TY3a")[23], "A-DU-[?]-[?]")
        self.assertEqual(self.tw("MI2")[6], "[?]-[?]")
        self.assertEqual((self.tw("ARKH4a")[9], self.tr("ARKH4a")[9]), ("A-[?]-[?]-JU", "A-[?]-[?]-JU"))
        self.assertEqual(self.tw("IOZa12")[0], "[?]-[?]")
        self.assertEqual(self.tw("HT95b")[6], "[?]")
        self.assertEqual(self.layer["HT95b"]["words"][6], LAC * 3)
        self.assertEqual(self.mod.bare_lacuna_census(self.layer), [["HT72", 2], ["KH91", 2], ["KNWc43", 0]])
        self.assertEqual(len(self.mod.bare_lacuna_census(self.pre)), 14)

    def test_ty2(self):
        tw, tr = self.tw("TY2"), self.tr("TY2")
        self.assertEqual(len(tw), 47)
        self.assertEqual(tw[:3], ["[?]-*34-PU-PI", "*309B", "500"])
        self.assertEqual(tw[15:18], ["PA-DA-RU-JU-KI", "*309", "100"])
        self.assertEqual(tw[28:30], ["DA-[?]-JU", "*309C"])
        self.assertEqual(tw[32:34], ["[?]-RU-KA", "*309C"])                        # the sceptic's correction
        self.assertEqual(tw[36:38], ["RI-[?]-WA-JU", "*309"])
        self.assertEqual((tr[32], tr[36]), ("RU-KA", "RI-WA-JU"))
        self.assertEqual(tw[11], "DA-PU[")
        self.assertEqual(tw[40], "]RI-JU")
        self.assertFalse([t for t in tw if t.startswith("*309") and "-" in t])     # no *309-word is left
        self.assertTrue(self.mod._r731_resolution_text("TY2", self.layer["TY2"]["r710"]["resolved_variants"][0][
            "resolution"], self.layer, self.r710.r729).endswith("'84' for 84"))

    def test_glyph_strings(self):
        for rid in ("HT29", "PH1a", "HT93a", "HT115b"):                             # the lost-sign notation completed
            self.assertIn(LAC + DIV + LAC, self.layer[rid]["parsedInscription"], rid)
        for rid in ("HT86b", "MA4b", "KHWc2123"):                                  # removed text leaves parsedInscription
            self.assertEqual(self.layer[rid]["parsedInscription"], "", rid)
            self.assertEqual(self.layer[rid]["transcription"], self.base[rid]["transcription"], rid)  # the site's text
        for rid in ("HT34", "HT36", "HT46b", "HT127b", "KH8", "PKZg22", "KYZg1", "HTWc3024", "PKZa12", "SAMWa1"):
            self.assertEqual(self.layer[rid]["parsedInscription"], "".join(self.layer[rid]["words"]), rid)
        self.assertEqual(self.layer["KHZc106"]["parsedInscription"], "".join(self.layer["KHZc106"]["words"]))
        self.assertIn(DIV + LAC + "\U00010617", self.layer["PH(?)31a"]["transcription"])  # the transcription keeps it
        self.assertNotIn(DIV + LAC + "\U00010617", self.layer["PH(?)31a"]["parsedInscription"])
        self.assertTrue(self.layer["HT136a"]["transcription"].startswith("\U00010610\U00010112" + LAC + NL))
        self.assertNotIn("\U00010610\U00010112", self.layer["HT135b"]["transcription"])
        gs = self.mod.glyph_string_census(self.layer)
        self.assertEqual((gs["equal"], gs["differs"], gs["empty"]), (1605, 101, 15))
        self.assertEqual(json.loads(json.dumps(gs)), self.data["glyph_strings"]["r732"])
        moves = self.mod.glyph_string_moves(self.mod.glyph_string_census(self.pre), gs)
        self.assertEqual(moves, {"now_equal": ["HT127b", "HT34", "HT36", "HT46b", "HTWc3024", "KH8", "KHZc106", "KYZg1",
                                               "PH(?)31a", "PH(?)31b", "PKZa12", "PKZg22", "SAMWa1"],
                                 "now_empty": ["HT86b", "KHWc2123", "MA4b"], "now_differing": ["HT115b"]})
        self.assertEqual(moves, self.data["glyph_strings"]["moves"])        # 1594 + 13 - 1 - 1 = 1605

    def test_open_variants_resolutions_update_and_flags(self):
        ann = {rid: rec["r710"] for rid, rec in self.layer.items() if "r710" in rec}
        n = 0
        for rid, vs in self.mod.OPEN_VARIANTS.items():
            for v in vs:
                hit = [x for x in ann[rid]["open_variants"] if {k: x.get(k) for k in v if k != "layer"} ==
                       {k: v[k] for k in v if k != "layer"}]
                self.assertEqual(len(hit), 1, rid)
                if "layer" in v:
                    self.assertEqual((hit[0]["layer"]["round"], hit[0]["layer"]["reading"]),
                                     ("R732", " ".join(v["layer"]["reading"])))
                n += 1
        self.assertEqual((n, len(self.mod.OPEN_VARIANTS)), (33, 22))
        self.assertEqual((self.tw("PH(?)31b")[26], self.tw("PH(?)31b")[31]), ("RI-RU-MA-TI", "A-MI-DA-O"))   # their loci
        the4 = {v["locus"]: v["alternative"] for v in ann["THEtab.4"]["open_variants"]}
        self.assertTrue(all("A306=OVIS" in a for a in the4.values()))          # Younger's one note covers both lines
        kh7 = [x for x in ann["KH7a"]["open_variants"] if x["source"].startswith("R730:")]
        self.assertEqual(len(kh7), 1)
        self.assertNotIn("layer", kh7[0])                               # the edge mark rewrites R730's reading
        self.assertTrue(kh7[0]["note"].startswith("R732: R732-04's edge mark"))
        for rid, decision, reads in (("HT10a", "R652-HT10A", "superseded_erasure_removed"),
                                     ("HT17", "R652-HT17", "alternative")):
            res = [x["resolution"] for x in ann[rid]["resolved_variants"] if x["resolution"]["decision"] == decision]
            self.assertEqual([(r["round"], r["reads"]) for r in res], [("R732", reads)], rid)
            self.assertFalse([x for x in ann[rid].get("open_variants", []) if x.get("source") == "r636/r637/r652"], rid)
        self.assertEqual(ann["KH79"]["flags"], self.mod.FLAGS["KH79"])
        self.assertEqual(ann["PH28b"]["flags"], self.mod.FLAGS["PH28b"])
        manifest = self.prev734                                         # the manifest as R732 left it, before R734
        self.assertEqual((manifest["open_variant_records"], manifest["open_variants"],
                          manifest["resolved_variant_records"]), (88, 108, 9))
        self.assertEqual(manifest["open_variants"], sum(len(a.get("open_variants", [])) for a in ann.values()))
        self.assertEqual(sorted(rid for rid, a in ann.items() if a.get("flags")),
                         sorted({"KNZg57a", "KNZg57b", "MIZb3", "ZAWc2"} | set(self.mod.FLAGS)))
        self.assertEqual([r for r in self.pre if "r710" in self.pre[r] and "r710" not in self.layer[r]], [])

    def test_inherited_annotations_carry_over_unchanged(self):
        """R732's own variants and flags come last in each record; with them set aside, every record's open variants,
        resolutions and flags are R731's (build(with_r732=False)), except the entries LAYER_UPDATES name, which change
        exactly as declared, and the R654 variants RESOLVED_VARIANTS settle, which move to the resolutions."""
        own_v = {rid: len(vs) for rid, vs in self.mod.OPEN_VARIANTS.items()}
        own_f = {rid: len(fl) for rid, fl in self.mod.FLAGS.items()}
        own_r = {rid: len(es) for rid, es in self.mod.RESOLVED_VARIANTS.items()}
        updates = collections.defaultdict(list)
        for u in self.mod.LAYER_UPDATES:
            updates[u["record"]].append(u)
        dec = {d.decision_id: d for d in self.r710.r654d.DECISIONS}
        n_layer = 0
        for rid in sorted(self.layer):
            new, old = self.layer[rid].get("r710") or {}, self.pre[rid].get("r710") or {}
            ov, fl, rv = list(new.get("open_variants", [])), list(new.get("flags", [])), list(new.get("resolved_variants", []))
            k, kf, kr = len(ov) - own_v.get(rid, 0), len(fl) - own_f.get(rid, 0), len(rv) - own_r.get(rid, 0)
            want = copy.deepcopy(old.get("open_variants", []))
            for u in updates.get(rid, []):
                m = u["match"]
                hits = [x for x in want if x.get("locus") == m["locus"] and x.get("source", "").startswith(
                    m["source_prefix"]) and x.get("layer", {}).get("reading") == m.get("layer_reading")]
                self.assertEqual(len(hits), 1, (rid, m))
                hits[0].pop(u["pop"])
                hits[0]["note"] = u["note"]
                n_layer += 1
            for e in self.mod.RESOLVED_VARIANTS.get(rid, []):
                v = self.mod._variant(dec[e["decision"]])
                want = [x for x in want if {key: x.get(key) for key in v} != v]
            self.assertEqual(ov[:k], want, rid)
            self.assertEqual(rv[:kr], old.get("resolved_variants", []), rid)
            self.assertEqual(fl[:kf], old.get("flags", []), rid)
            self.assertEqual(fl[kf:], self.mod.FLAGS.get(rid, []), rid)
        self.assertEqual(n_layer, len(self.mod.LAYER_UPDATES))

    def test_annotation_guards_raise(self):
        """R732's pass re-checks the inherited annotations: a broken one, an update that covers nothing or a resolution
        text that no longer describes the layer raises."""
        snap = copy.deepcopy(self.pre)
        inherited_v = {rid: [dict(x) for x in rec["r710"].get("open_variants", [])]
                       for rid, rec in snap.items() if rec.get("r710", {}).get("open_variants")}
        inherited_r = {rid: copy.deepcopy(rec["r710"]["resolved_variants"]) for rid, rec in snap.items()
                       if rec.get("r710", {}).get("resolved_variants")}
        inherited_f = {rid: rec["r710"]["flags"] for rid, rec in snap.items() if rec.get("r710", {}).get("flags")}
        dec = self.r710.r654d.DECISIONS
        kw = dict(r729=self.r710.r729, r730=self.r710.r730, r731=self.r710.r731)
        out = self.mod.annotate(self.layer, inherited_v, inherited_r, inherited_f, self.log.rows, self.log.held, dec, **kw)
        self.assertEqual(out[0], {rid: rec["r710"]["open_variants"] for rid, rec in self.layer.items()
                                  if "open_variants" in rec.get("r710", {})})
        broken = copy.deepcopy(inherited_v)
        [x for x in broken["PE2"] if "layer" in x][0]["layer"]["reading"] = "RU-PI-[?]-*305"
        with self.assertRaises(AssertionError):                   # an inherited reading the layer lacks
            self.mod.annotate(self.layer, broken, inherited_r, inherited_f, self.log.rows, self.log.held, dec, **kw)
        fixed = copy.deepcopy(inherited_v)
        [x for x in fixed["KH7a"] if "layer" in x][0].pop("layer")
        with self.assertRaises(AssertionError) as cm:             # the update covers an entry that no longer fails
            self.mod.annotate(self.layer, fixed, inherited_r, inherited_f, self.log.rows, self.log.held, dec, **kw)
        self.assertIn("pops an entry that still holds", str(cm.exception))
        stale = copy.deepcopy(inherited_r)
        stale["TY2"][0]["resolution"]["translatedWords"] = "in step since R731's step T: '82' for 84"
        with self.assertRaises(AssertionError):                   # R731's text no longer describes the layer
            self.mod.annotate(self.layer, inherited_v, stale, inherited_f, self.log.rows, self.log.held, dec, **kw)

    def test_labels_contradict_no_stored_glyph(self):
        self.assertEqual(self.r710.r709.label_glyph_errata(self.layer), [])
        stripped = {rid: {**rec, "transliteratedWords": self.mod.without_h(rid, rec, self.undo)["transliteratedWords"]}
                    for rid, rec in self.layer.items()}
        self.assertEqual(self.r710.r709.label_glyph_errata(stripped), [])

    def test_translated_words(self):
        res = self.mod.translated_words_residue(self.base, self.layer, self.undo, self.r710.r731)
        self.assertEqual((res["n_out_of_step"], res["n_stale_in_place"]), (0, 0))
        self.assertEqual(res["kept_by_design"]["G4"], ["HT115b", "SYZb7"])
        self.assertEqual(json.loads(json.dumps(res)), self.data["translated_words"])

    def test_recorded_build_check_and_census(self):
        chk = self.data["build_check"]
        self.assertIsNotNone(chk)
        self.assertEqual(self.data["build_sha256"], self.mod.BUILD_SHA256)
        self.assertEqual(sorted(chk["text"]), sorted(self.mod.TEXT))
        self.assertEqual(chk["unexplained"], [])
        self.assertEqual(chk["equal_to_build"], self.mod.G4_EQUAL_TO_BUILD)
        self.assertTrue(chk["other_fields_as_recorded"])
        self.assertEqual(chk["other_fields_moved_by_the_build"], self.mod.OUTSIDE)
        cen = self.data["census"]
        self.assertEqual(cen["unexplained"], [])
        self.assertEqual(len(cen["differs"]) + cen["equal_to_build"], len(self.base))
        for rid in self.mod.NOTES["R732 vs PR #14"]["records"]:          # each listed record differs from the build
            self.assertIn(rid, cen["differs"], rid)
            self.assertIn("R732 vs PR #14", cen["differs"][rid]["explained_by"], rid)

    def test_against_the_build_where_present(self):
        if not self.mod.BUILD.exists() or hashlib.sha256(self.mod.BUILD.read_bytes()).hexdigest() != self.mod.BUILD_SHA256:
            self.skipTest("the PR build is a local copy (set LINA_PR14_BUILD to R728's build)")
        build = self.mod.read_build(self.mod.BUILD)
        notes = {**{f"R729 {k}": v for k, v in self.r710.r729.NOTES.items()},
                 **{f"R730 {k}": v for k, v in self.r710.r730.NOTES.items()},
                 **{f"R731 {k}": v for k, v in self.r710.r731.NOTES.items()}, **self.mod.NOTES}
        self.assertEqual(self.mod.build_check(self.layer, build, self.undo, notes), self.data["build_check"])
        self.assertEqual(self.mod.census(self.base, build, self.layer, self.undo, notes), self.data["census"])

    def test_censuses(self):
        """The two censuses of GORILA: recorded in the report, and repeated where the investigators' tables are present."""
        lrc, dvc = self.data["line_range_census"], self.data["divider_census"]
        self.assertEqual(lrc["by_state"]["r731"], {"one_token": 97, "one_token_count_differs": 2,
                                                   "one_token_reading_differs": 2, "removed_erased": 1, "split": 1})
        self.assertEqual(lrc["by_state"]["r732"], {"one_token": 100, "one_token_reading_differs": 1,
                                                   "removed_erased": 1, "split": 1})
        self.assertEqual(sorted(m["record"] for m in lrc["moved"]), ["ARKH4a", "HT122a", "HT6b"])
        self.assertEqual(dvc["missing"], [])
        pre_undo = self.mod.h_undo(self.pre_log.rows)
        if self.mod.LINE_RANGE_TSV.exists():
            with self.mod.LINE_RANGE_TSV.open(encoding="utf-8", newline="") as fh:
                rows = list(csv.DictReader(fh, delimiter="\t"))
            got = self.mod.line_range_census(rows, self.pre, self.layer, self.undo, pre_undo)
            got["input_sha256"] = self.mod.text_sha(self.mod.LINE_RANGE_TSV)
            self.assertEqual(json.loads(json.dumps(got)), lrc)
        if self.mod.DIVIDER_CENSUS_TSV.exists():
            with self.mod.DIVIDER_CENSUS_TSV.open(encoding="utf-8", newline="") as fh:
                rows = list(csv.DictReader(fh, delimiter="\t"))
            got = self.mod.divider_census(rows, self.layer)
            got["input_sha256"] = self.mod.text_sha(self.mod.DIVIDER_CENSUS_TSV)
            self.assertEqual(got, dvc)

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["input_hashes"]["r732_module"],          # the report is the module's current output
                         self.mod.text_sha(ROOT / "analysis" / "r732_fields_round_errata.py"))
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"            # R732's layer, rebuilt
        self.assertEqual(self.data["layer"]["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual(self.data["layer"]["sha256"], self.prev734["sha256"])         # committed until R734
        self.assertTrue(self.data["layer"]["committed"])
        self.assertEqual(json.loads(json.dumps(self.mod.TEXT, ensure_ascii=False)), self.data["text"])
        self.assertEqual(self.manifest["inputs"]["r732_module"],
                         self.r710.text_sha256(ROOT / "analysis" / "r732_fields_round_errata.py"))


if __name__ == "__main__":
    unittest.main()
