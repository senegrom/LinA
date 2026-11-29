"""R740: Younger's later text and the printed editions, step G9 as data. build(with_r740=False) is R738's layer and
change log byte for byte; each record's edits name the tokens and fragments they expect, and a broken record raises; a
wrong list of earlier steps stops the build; step G9 moves exactly HT 154 ., PK Za 27, LACH Za 1 and HT 97b, each field
as the table gives it (three of them change length; PK Za 27 keeps its line break, and its last token is the three
signs that the first edition and Younger print, not the edition's restoration); step H loses its row on HT 154's TI (G9
writes *21F[) and gains one on LACH Za 1's MI (]MI) and one on PK Za 27's U-NA-KA (U-NA-KA[), 607 rows before and 608
after, the same marks withheld; the inherited annotations are R738's except that two variants are resolved (HT 154 ., HT
97b), six gain a note and two flag texts are replaced (PE Wy 5, SAM Wa 1); R740's eleven variants and 29 flags are
where the tables put them; the annotation guards raise (a failing inherited 'layer' entry or resolution, a flag to
replace that is not found exactly once, an own 'layer' entry without its row, a note for a variant that already has
one, a resolution whose row is not in the change log); the censuses are the report's; R739's census, run again from its
tables on the new layer, moves the seventeen places of CENSUS_MOVES (each new check holds on the new layer and fails on
R738's), leaves no candidate, and every other check still holds; the three tables of Del Freo and Zurbach's list
(doubtful, excluded, unpublished: its two columns of status and the entry 'inédit' of its column of editions) are on
the layer as the tables say, and a record that loses its flag is seen (the page images in a test of their own);
the layer differs from PR #14's final build in R738's records and in step G9's four (repeated where
LINA_PR14_FINAL_BUILD holds the pinned copy); the report records the module it was made from.

Since R741 the layer has moved on: the tests rebuild R740's layer with build(with_r741=False) and read the manifest's
values as R740 left them from R740_MANIFEST (the manifest committed with R740 at 8effb49)."""
import copy
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r740" / "younger_later_text_errata.json"
R738_REPORT = ROOT / "reports" / "r738" / "lost_elements_errata.json"
R739_REPORT = ROOT / "reports" / "r739" / "younger_later_pages_census.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
NL, DIV, LAC = "\n", "\U00010101", "\U0001076B"
R738_LAYER = "cd5066754f164a09220a809b2c9565cd679479590908a92391f7409f6c1ccec7"
R738_LOG = "49e964153ecb4e4b9e665fbcc33df48c7d556ef856fff4be6880adc73212d824"
G9_RECORDS = ["HT154.", "HT97b", "LACHZa1", "PKZa27"]
R740_LAYER = "48ddd0cb1e95c6ab01281137d58d7b84521dcad5812358c1643b2d7b7de90f0e"
R740_LOG = "77b8aa796f5002fb979aa039084bf37d54843857bd0eeeac082cce014ebf0846"
R740_MANIFEST = {                       # the manifest's values as R740 left them (R741 moved the layer on)
    "outputs": {"linear_a_current.json": R740_LAYER, "changelog.tsv": R740_LOG},
    "changed_records": 462,
    "corrections": {"A": 69, "B": 6, "B2": 4, "C": 10, "D": 1, "E": 13, "F": 17, "G": 21, "G2": 95, "G3": 46,
                    "G4": 200, "G5": 24, "G6": 18, "G7": 2, "G8": 4, "G9": 9, "H": 608, "M": 53, "T": 72},
    "open_variant_records": 157, "open_variants": 208, "resolved_variant_records": 13}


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


def cps(s):
    return " ".join(f"{ord(c):X}" for c in s)


class R740YoungerLaterTextErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r740_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r740
        cls.r738 = cls.r710.r738
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r741=False)         # R740's layer (R741 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r740=False)[1:3]                # R738's layer
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.r738_data = json.loads(R738_REPORT.read_text(encoding="utf-8"))
        cls.r739_data = json.loads(R739_REPORT.read_text(encoding="utf-8"))
        cls.manifest = R740_MANIFEST                                               # as R740 left it
        cls.manifest_now = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.kw = dict(r729=cls.r710.r729, r730=cls.r710.r730, r731=cls.r710.r731, r732=cls.r710.r732,
                      r734=cls.r710.r734, r735=cls.r710.r735, r737=cls.r710.r737, r738=cls.r710.r738)

    def test_r738_layer_rebuilds_byte_for_byte(self):
        text = json.dumps(self.pre, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), R738_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R738_LOG)
        self.assertEqual(self.r738_data["layer"]["sha256"], R738_LAYER)            # R738's own report
        self.assertEqual((self.data["layer"]["r738_sha256"], self.mod.PRE_R740_SHA256), (R738_LAYER, R738_LAYER))
        self.assertEqual((self.data["layer"]["r738_changelog_sha256"], self.mod.PRE_R740_LOG_SHA256),
                         (R738_LOG, R738_LOG))
        self.assertEqual(len(self.pre_log.held), 111)
        with self.assertRaises(ValueError):                     # R740 is defined on top of R738
            self.r710.build(with_r738=False, with_r740=True)

    def test_the_edits_name_the_tokens_and_fragments_they_expect(self):
        self.assertEqual(sorted(self.mod.TEXT), G9_RECORDS)
        self.assertEqual({rid: s["after_steps"] for rid, s in self.mod.TEXT.items()}, {rid: [] for rid in G9_RECORDS})
        for rid in self.mod.TEXT:                                 # no earlier step: the baseline's text
            self.assertEqual(self.mod.record_guards(rid, self.base[rid]), [], rid)
        self.assertTrue(self.mod.record_guards("HT154.", self.pre["HT154."]))   # step H's TI[ is not G9's input
        broken = json.loads(json.dumps(self.base["PKZa27"]))
        broken["transliteratedWords"][2] = "U-NA-KA-NA"
        with self.assertRaises(AssertionError) as cm:
            self.mod.apply_record("PKZa27", broken)
        self.assertIn("expected ['JA-SA-SA-RA-ME', '\\n', 'U-NA-KA-NA-SI']", str(cm.exception))
        done = json.loads(json.dumps(self.layer["HT97b"]))           # the edit does not run twice
        with self.assertRaises(AssertionError):
            self.mod.apply_record("HT97b", done)
        broken = json.loads(json.dumps(self.base["LACHZa1"]))
        broken["words"].append(DIV)                               # one more glyph token, in one list only
        with self.assertRaises(AssertionError) as cm:
            self.mod.apply_record("LACHZa1", broken)
        self.assertIn("out of step", str(cm.exception))
        broken = json.loads(json.dumps(self.base["HT97b"]))
        broken["parsedInscription"] += broken["parsedInscription"]  # the fragment twice
        with self.assertRaises(AssertionError) as cm:
            self.mod.apply_record("HT97b", broken)
        self.assertIn("occurs 2 times", str(cm.exception))

    def test_a_wrong_after_steps_stops_the_build(self):
        r710 = _load("r710_for_r740_after_steps_test", "analysis/r710_current_corpus.py")
        for rid, wrong in (("HT154.", ["H"]), ("PKZa27", ["G8"])):
            spec = r710.r740.TEXT[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_step_g9_moves_exactly_its_records(self):
        changed = {r for r in self.layer if content(self.layer[r]) != content(self.pre[r])}
        self.assertEqual(sorted(changed), G9_RECORDS)
        rows = [r for r in self.log.rows if r[1] == "G9"]
        self.assertEqual((len(rows), self.manifest["corrections"]["G9"]), (9, 9))
        self.assertEqual([list(r) for r in rows], self.data["g9_rows"])
        self.assertEqual([(r[0], r[2], r[3]) for r in rows], [
            ("HT154.", "sign_as_both_editions", "token 3"),
            ("HT154.", "sign_as_both_editions", "parsedInscription, transcription"),
            ("HT97b", "signs_as_both_editions", "token 0"), ("HT97b", "signs_as_both_editions", "parsedInscription"),
            ("LACHZa1", "break_as_both_editions", "words, transliteratedWords token 0"),
            ("LACHZa1", "logogram_and_fraction_not_a_word", "token 4"),
            ("LACHZa1", "break_as_both_editions", "parsedInscription, transcription"),
            ("PKZa27", "dividers_and_break_as_both_editions", "tokens 0-2"),
            ("PKZa27", "dividers_and_break_as_both_editions", "parsedInscription, transcription")])
        self.assertEqual([r for r, rec in self.layer.items() if not self.mod.in_step(rec)], [])
        self.assertEqual(self.data["g9_records"], {rid: {f: self.layer[rid].get(f) for f in self.mod.TEXT_FIELDS}
                                                   for rid in G9_RECORDS})
        self.assertEqual({rid: self.layer[rid]["r710"]["corrections"] for rid in self.mod.TEXT},
                         {"HT154.": ["G9", "H"], "HT97b": ["G9"], "LACHZa1": ["G9", "H"], "PKZa27": ["G9", "H"]})
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)), (1272, 462))
        self.assertEqual((sum(self.manifest["corrections"].values()), self.manifest["changed_records"]), (1272, 462))
        self.assertEqual(self.data["corrections"], {"r738": [1262, 459], "r740": [1272, 462]})
        r735 = self.r710.r735
        edit = self.mod.g9_edit(self.pre, self.layer, r735.h_undo(self.pre_log.rows), r735.h_undo(self.log.rows))
        self.assertTrue(edit["holds"])
        self.assertEqual({rid: e["fields_that_stay"] for rid, e in edit["edits"].items()},
                         {"HT154.": [], "HT97b": ["transcription"], "LACHZa1": [], "PKZa27": []})
        self.assertEqual({rid: e["lengths"] for rid, e in edit["edits"].items()},
                         {"HT154.": [14, 14], "HT97b": [1, 3], "LACHZa1": [5, 6], "PKZa27": [3, 6]})
        self.assertEqual(json.loads(json.dumps(edit)), self.data["g9_edit"])

    def test_the_four_records(self):
        """The four records' text on the new layer, after steps G9 and H, as the lead's brief lists it."""
        ti, s21f = "\U00010620", "\U00010610"
        L = self.layer
        ht = L["HT154."]
        self.assertEqual(ht["transliteratedWords"],
                         ["*516", DIV, NL, "*21F[", NL, "100", NL, "7", NL, "40", NL, "KI[", NL, LAC])
        self.assertEqual((ht["translatedWords"][3], cps(ht["words"][3])), ("*21F", "10610 1076B"))
        for f in self.mod.STRINGS:
            a, b = self.pre["HT154."][f], ht[f]
            self.assertEqual((a.count(ti + LAC), b.replace(s21f + LAC, ti + LAC, 1)), (1, a), f)
        pk = L["PKZa27"]
        self.assertEqual(self.base["PKZa27"]["transliteratedWords"], ["JA-SA-SA-RA-ME", NL, "U-NA-KA-NA-SI"])
        self.assertEqual(pk["transliteratedWords"], [LAC, DIV, "JA-SA-SA-RA-ME", DIV, NL, "U-NA-KA["])
        self.assertEqual(pk["translatedWords"], [LAC, DIV, "this dedication", DIV, NL, "U-NA-KA"])
        self.assertEqual(cps(pk["words"][5]), "10609 10605 1063E 1076B")       # no restored sign in the glyph
        self.assertEqual((L["PKZa20"]["transliteratedWords"], L["PKZa20"]["translatedWords"]),
                         (["]U-NA-KA["], ["U-NA-KA"]))                          # the site's gloss of the fragment
        for f in self.mod.STRINGS:                                    # the line break stays, after the new divider
            self.assertEqual(pk[f], "".join(pk["words"]), f)
            self.assertEqual((pk[f].count(NL), pk[f].index(NL), self.base["PKZa27"][f].count(NL)),
                             (1, pk[f].index(DIV + NL) + 1, 1), f)
        self.assertEqual(L["KNZa10"]["transliteratedWords"][2:5], ["JA-SA-SA-RA-MA-NA", DIV, NL])   # as step G2 does
        la = L["LACHZa1"]
        self.assertEqual(la["transliteratedWords"], ["]MI", DIV, "RI-DA-U", DIV, "SE", "³⁄₄"])
        self.assertEqual(la["translatedWords"], ["liquid?", DIV, "RI-DA-U", DIV, "SE", "³⁄₄"])
        self.assertEqual(cps(la["words"][0]), "1076B 1063B")
        ht97 = L["HT97b"]
        self.assertEqual(ht97["transliteratedWords"], ["SA", "*332", "¹⁄₄"])
        self.assertEqual(ht97["translatedWords"], ["SA", "*332", "¹⁄₄"])
        self.assertEqual([cps(x) for x in ht97["words"]], ["1061E", "10678", "10743"])
        self.assertEqual((cps(ht97["parsedInscription"]), cps(ht97["transcription"])),
                         ("1061E 10678 10743",) * 2)
        self.assertEqual(self.pre["HT97b"]["transcription"], ht97["transcription"])     # the record stored the three
        self.assertEqual(self.base["HT97b"]["transliteratedWords"], ["SA-RA₂"])
        self.assertEqual([(r[3], r[4], r[5]) for r in self.log.rows if r[0] == "PKZa27" and r[1] == "H"],
                         [("token 5", "U-NA-KA", "U-NA-KA[")])                  # step H writes the break mark

    def test_step_h(self):
        r732 = self.r710.r732
        hr = self.mod.step_h(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held, r732.EDGE_REF)
        self.assertEqual((hr["r738_rows"], hr["r740_rows"], hr["gone"], hr["added"], hr["changed"]),
                         (607, 608, [["HT154.", 3, "TI", "TI["]],
                          [["LACHZa1", 0, "MI", "]MI"], ["PKZa27", 5, "U-NA-KA", "U-NA-KA["]], []))
        self.assertEqual(hr["r740_rows"], self.manifest["corrections"]["H"])
        self.assertEqual((self.mod.H_ROWS, self.mod.H_WITHHELD), ((607, 608), 111))
        self.assertTrue(hr["as_recorded"] and hr["edge_as_recorded"] and hr["inner_losses_as_recorded"])
        self.assertTrue(hr["withheld_equal"])
        self.assertEqual(hr["withheld"], [111, 111])
        self.assertEqual(json.loads(json.dumps(hr)), self.data["step_h"])
        self.assertEqual(self.r738_data["step_h"]["r738_rows"], hr["r738_rows"])    # R738's own report
        r731 = self.r710.r731
        self.assertFalse(r731.restored_form("PKZa27", 5, "U-NA-KA", self.layer["PKZa27"]["words"][5]))
        self.assertNotIn("PKZa27", r731.RESTORED_SIGNS)               # no restoration is written at PK Za 27

    def test_variants_notes_flags_and_the_resolutions(self):
        m = self.mod
        for rid, vs in m.OPEN_VARIANTS.items():
            stored = [m.stored_variant(v) for v in vs]
            self.assertEqual(ann(self.layer, rid, "open_variants")[-len(vs):], stored, rid)
        self.assertEqual(sum(len(v) for v in m.OPEN_VARIANTS.values()), 11)
        self.assertEqual(sorted(m.OPEN_VARIANTS), ["DRAZg1", "HT8b", "HT97b", "KH21", "LACHZa1", "MAZb15", "PEZg6",
                                                   "PH22a", "PKZa27", "THEZb15", "ZAZg34"])
        self.assertEqual({rid: ann(self.layer, rid, "open_variants")[-1]["layer"]["reading"]
                          for rid, vs in m.OPEN_VARIANTS.items() if "layer" in vs[0]},
                         {"LACHZa1": "SE ³⁄₄", "HT97b": "SA *332 ¹⁄₄", "PKZa27": "U-NA-KA["})
        self.assertEqual({rid: vs[0]["layer"]["step"] for rid, vs in m.OPEN_VARIANTS.items() if "layer" in vs[0]},
                         {"LACHZa1": "G9", "HT97b": "G9", "PKZa27": "H"})
        for rid in ("HT8b", "KH21", "PH22a", "ZAZg34", "MAZb15", "PEZg6", "DRAZg1",
                    "THEZb15"):                                       # the text does not change
            self.assertEqual(self.layer[rid]["transliteratedWords"], self.pre[rid]["transliteratedWords"], rid)
        for rid, decision, round_ in (("HT154.", "R734-HT154", "R734:"), ("HT97b", "R732-HT97b", "R732:")):
            res = ann(self.layer, rid, "resolved_variants")
            self.assertEqual(len(res), 1, rid)
            (old,) = [x for x in ann(self.pre, rid, "open_variants") if x["source"].startswith(round_)]
            self.assertEqual({k: v for k, v in res[0].items() if k != "resolution"}, old, rid)
            (e,) = m.RESOLVED_VARIANTS[rid]
            self.assertEqual(res[0]["resolution"], m.resolution_of(e), rid)
            self.assertEqual((res[0]["resolution"]["round"], res[0]["resolution"]["decision"]), ("R740", decision))
        self.assertEqual(m.resolution_of(m.RESOLVED_VARIANTS["HT154."][0])["translatedWords"],
                         "in step since R740's step G9: '*21F' for *21F[")
        self.assertEqual(len(m.LAYER_UPDATES), 6)
        for u in m.LAYER_UPDATES:
            hits = [x for x in ann(self.layer, u["record"], "open_variants")
                    if x["locus"] == u["match"]["locus"] and x["source"].startswith(u["match"]["source_prefix"])]
            self.assertEqual(len(hits), 1, u["record"])
            self.assertEqual(hits[0]["note"], u["note"], u["record"])
            for i, tok in u["check"].items():
                self.assertEqual(self.layer[u["record"]]["transliteratedWords"][i], tok, u["record"])
        self.assertEqual(sorted(m.FLAGS_REPLACED), ["PEWy5", "SAMWa1"])
        for rid in m.FLAGS_REPLACED:
            ((old, new),) = m.FLAGS_REPLACED[rid]
            self.assertEqual(ann(self.pre, rid, "flags").count(old), 1, rid)
            self.assertEqual(ann(self.layer, rid, "flags"),
                             [new if f == old else f for f in ann(self.pre, rid, "flags")], rid)   # in place
        self.assertIn("PE Wy 5 has no source; since R734", m.FLAGS_REPLACED["PEWy5"][0][0])
        self.assertIn("Younger 'H: JA-SA <-SA-RA>'", m.FLAGS_REPLACED["SAMWa1"][0][0])
        self.assertNotIn("SAMWa1", m.FLAGS)                           # one flag on the record, not two
        for rid, fl in m.FLAGS.items():
            self.assertEqual(ann(self.layer, rid, "flags")[-len(fl):], fl, rid)
        kinds = {}
        for fl in m.FLAGS.values():
            for f in fl:
                kinds[f.split(":")[0]] = kinds.get(f.split(":")[0], 0) + 1
        self.assertEqual(kinds, {"attribution_disputed": 13, "concordance_uncertain": 7, "younger_later_text": 5,
                                 "reading_unverified": 4})
        self.assertEqual((sum(kinds.values()), len(m.FLAGS)), (29, 29))
        lay = self.data["layer"]
        self.assertEqual((lay["open_variants"], lay["open_variant_records"], lay["resolved_variants"],
                          lay["resolved_variant_records"], lay["flags"], lay["flag_records"]),
                         (208, 157, 13, 13, 70, 63))
        self.assertEqual((self.manifest["open_variant_records"], self.manifest["open_variants"],
                          self.manifest["resolved_variant_records"]), (157, 208, 13))
        counts = self.r710.r735.annotation_counts
        self.assertEqual(counts(self.layer), self.data["annotations"]["r740"])
        self.assertEqual(counts(self.pre), self.data["annotations"]["r738"])
        before = self.r738_data["layer"]                                       # R738's own report
        self.assertEqual(self.data["annotations"]["r738"], {k: before[k] for k in self.data["annotations"]["r738"]})
        moves = m.annotation_moves(self.pre, self.layer)
        self.assertTrue(moves["holds"])
        self.assertEqual(moves["not_as_the_tables_say"], {})
        self.assertEqual(len(moves["records"]), 45)
        self.assertEqual(moves["records"]["SAMWa1"], ["flags"])
        self.assertEqual(moves["records"]["PKZa27"], ["corrections", "open_variants"])
        self.assertEqual(moves["records"]["HT154."], ["corrections", "open_variants", "resolved_variants"])
        self.assertEqual(moves["records"]["PEWy5"], ["flags"])
        self.assertEqual(moves["records"]["LACHZa1"], ["corrections", "open_variants", "flags"])
        self.assertEqual(json.loads(json.dumps(moves)), self.data["annotations"]["moves"])

    def test_annotation_moves_sees_what_the_tables_do_not_say(self):
        def broken(rid, change):
            lay = dict(self.layer)
            lay[rid] = copy.deepcopy(self.layer[rid])
            change(lay[rid].setdefault("r710", {}))
            return self.mod.annotation_moves(self.pre, lay)
        ((old, _),) = self.mod.FLAGS_REPLACED["PEWy5"]
        got = broken("PEWy5", lambda a: a["flags"].__setitem__(0, old))        # the replaced text stays
        self.assertEqual((got["holds"], got["not_as_the_tables_say"]), (False, {"PEWy5": ["flags"]}))
        got = broken("MI2", lambda a: a["flags"].pop(0))                        # an inherited flag goes
        self.assertEqual(got["not_as_the_tables_say"], {"MI2": ["flags"]})
        got = broken("HT9a", lambda a: [x for x in a["open_variants"]                  # R740's note goes
                                        if x["source"].startswith("R734:")][0].pop("note"))
        self.assertEqual(got["not_as_the_tables_say"], {"HT9a": ["open_variants"]})
        got = broken("HT97b", lambda a: a["resolved_variants"][0]["resolution"].update(reading="SA-*332"))
        self.assertEqual(got["not_as_the_tables_say"], {"HT97b": ["resolved_variants"]})
        got = broken("PKZa27", lambda a: a.update(corrections=["G9"]))          # step H's class is missing
        self.assertEqual(got["not_as_the_tables_say"], {"PKZa27": ["corrections"]})
        got = broken("HT1", lambda a: a.update(flags=["x: y"]))                # a record no table names
        self.assertEqual((got["as_named"], got["not_as_the_tables_say"]), (False, {"HT1": ["flags"]}))

    def test_inherited_annotations_carry_over_unchanged(self):
        """R740's own variants and flags come last in each record; with them set aside, every record's open variants,
        resolutions and flags are R738's (build(with_r740=False)), except the six variants that gain R740's note, the
        two that move to the resolutions, and PE Wy 5's and SAM Wa 1's flags, whose texts are replaced in place."""
        m = self.mod
        own_v = {rid: len(vs) for rid, vs in m.OPEN_VARIANTS.items()}
        own_f = {rid: len(fl) for rid, fl in m.FLAGS.items()}
        gone = {(rid, e["match"]["locus"]) for rid, es in m.RESOLVED_VARIANTS.items() for e in es}
        for rid in sorted(self.layer):
            ov, fl = list(ann(self.layer, rid, "open_variants")), list(ann(self.layer, rid, "flags"))
            k, kf = len(ov) - own_v.get(rid, 0), len(fl) - own_f.get(rid, 0)
            want = [x for x in copy.deepcopy(ann(self.pre, rid, "open_variants")) if (rid, x["locus"]) not in gone]
            for u in m.LAYER_UPDATES:
                for x in want:
                    if u["record"] == rid and x["locus"] == u["match"]["locus"]:
                        x["note"] = u["note"]
            self.assertEqual(ov[:k], want, rid)
            reps = dict(m.FLAGS_REPLACED.get(rid, []))
            self.assertEqual(fl[:kf], [reps.get(f, f) for f in ann(self.pre, rid, "flags")], rid)
            res, old = ann(self.layer, rid, "resolved_variants"), ann(self.pre, rid, "resolved_variants")
            self.assertEqual(res[:len(old)], old, rid)
            self.assertEqual([x["resolution"]["round"] for x in res[len(old):]],
                             ["R740"] * len(m.RESOLVED_VARIANTS.get(rid, [])), rid)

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

        def raises(text, layer=None, variants=None, resolved=None, flags=None, rows=None):
            with self.assertRaises(AssertionError) as cm:
                self.mod.annotate(layer or self.layer, variants or v, resolved or r, flags or f,
                                  rows if rows is not None else self.log.rows, self.log.held, dec, **self.kw)
            self.assertIn(text, str(cm.exception))
        broken = copy.deepcopy(v)
        [x for x in broken["PE2"] if "layer" in x][0]["layer"]["reading"] = "RU-PI-[?]-*305"
        raises("inherited 'layer' entries fail", variants=broken)     # an inherited reading the layer lacks
        rows = [x for x in self.log.rows if not (x[0] == "MA6a" and x[1] == "G5" and x[3] == "token 4")]
        raises("an inherited resolution fails on the new layer", rows=rows)    # R734's MA 6a resolution
        rows = [x for x in self.log.rows if not (x[0] == "IOZa2" and x[1] == "G7" and x[3].endswith("token 15"))]
        raises("an inherited resolution fails on the new layer", rows=rows)    # R737's IO Za 2 resolution
        moved = copy.deepcopy(self.layer)
        moved["SYZa3"]["transliteratedWords"][2] = "SI-RU"
        raises("an inherited note (R737) on SYZa3 no longer points at its tokens", layer=moved)
        noted = copy.deepcopy(v)
        [x for x in noted["HT9a"] if x["source"].startswith("R734:")][0]["note"] = "a note of another round"
        raises("R740 HT9a: the variant at 'line .1 (token 0)' is not open exactly once without a note", variants=noted)
        moved = copy.deepcopy(self.layer)
        moved["HT19"]["transliteratedWords"][7] = "SA-*315"
        raises("R740 HT19: token 7 is not 'SA-RO'", layer=moved)
        rows = [x for x in self.log.rows if not (x[0] == "HT97b" and x[1] == "G9" and x[3] == "token 0")]
        raises("R740 HT97b: the step G9 row", rows=rows)               # the row that settles R732's variant is gone
        rows = [x for x in self.log.rows if not (x[0] == "PKZa27" and x[1] == "H")]
        raises("R740 PKZa27: no step H row holds 'U-NA-KA['", rows=rows)       # R740's own 'layer' entry
        rows = [x for x in self.log.rows if not (x[0] == "LACHZa1" and x[1] == "G9" and x[3] == "token 4")]
        raises("R740 LACHZa1: no step G9 row holds 'SE ³⁄₄'", rows=rows)
        ((old, _),) = self.mod.FLAGS_REPLACED["PEWy5"]
        for n, change in ((0, lambda fl: fl["PEWy5"].clear()), (2, lambda fl: fl["PEWy5"].append(old))):
            flags = copy.deepcopy(f)
            change(flags)
            raises(f"R740 PEWy5: the flag to replace occurs {n} times among the inherited flags", flags=flags)
        self.assertEqual(self.mod.NOTE_CHECKS_SUPERSEDED, [])
        r737 = self.r710.r737
        saved = list(r737.NOTE_CHECKS_SUPERSEDED)
        try:
            r737.NOTE_CHECKS_SUPERSEDED[:] = []
            raises("an inherited note (R735) on IOZa2 no longer points at its tokens")    # as R737 recorded
        finally:
            r737.NOTE_CHECKS_SUPERSEDED[:] = saved

    def test_censuses(self):
        r735 = self.r710.r735
        ls_pre, ls = r735.lost_sign_census(self.pre), r735.lost_sign_census(self.layer)
        self.assertEqual(((ls_pre["tokens"], ls_pre["records"]), (ls["tokens"], ls["records"])), ((94, 74), (94, 74)))
        self.assertEqual(ls, ls_pre)
        self.assertEqual(json.loads(json.dumps({"r738": ls_pre, "r740": ls})), self.data["lost_signs"])
        gs_pre, gs = r735.glyph_string_census(self.pre), r735.glyph_string_census(self.layer)
        self.assertEqual((gs["equal"], gs["differs"], gs["empty"]), (1596, 110, 15))
        self.assertEqual(gs_pre, gs)
        self.assertEqual(self.data["glyph_strings"], json.loads(json.dumps(
            {"r738": gs_pre, "r740": gs, "moves": {"now_equal": [], "now_empty": [], "now_differing": []}})))
        wc = r735.word_census(self.pre, self.layer)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"], wc[name]["types_lost"], wc[name]["types_gained"],
                              wc[name]["tokens_moved"]),
                             ([593, 592], [852, 849], ["SE-JE"], [],
                              {"SA-RA₂": [19, 18], "SE-JE": [1, 0], "U-NA-KA-NA-SI": [3, 2]}), name)
        self.assertEqual(self.data["word_census"], wc)
        res = r735.translated_words_residue(self.base, self.layer, r735.h_undo(self.log.rows), self.r710.r731)
        res_pre = r735.translated_words_residue(self.base, self.pre, r735.h_undo(self.pre_log.rows), self.r710.r731)
        self.assertEqual(res, res_pre)
        self.assertEqual(res["n_out_of_step"], 0)
        self.assertEqual(res["stale_in_place"], {"G5+G8": ["MA6a"], "G8": ["MA6c"]})    # R735's rule knows no G8
        self.assertEqual(json.loads(json.dumps({"r738": res_pre, "r740": res})), self.data["translated_words"])
        plus_pre, plus = self.r738.lost_element_tokens(self.pre), self.r738.lost_element_tokens(self.layer)
        self.assertEqual((len(plus_pre), len(plus)), (17, 17))
        self.assertEqual(plus, plus_pre)
        self.assertEqual(self.data["lost_element_tokens"], {"r738": 17, "r740": 17})

    def test_labels_contradict_no_stored_glyph(self):
        self.assertEqual(self.r710.r709.label_glyph_errata(self.layer), [])

    def test_r739_census_on_the_new_layer(self):
        """R739's census from its tables alone: the 17 places of CENSUS_MOVES move from the outcomes that R739
        recorded, each with a check that holds on the new layer and fails on R738's; every other check of R739's
        tables still holds; no candidate is left; the places by outcome before are those of R739's report."""
        cen = self.mod.r739_census(self.pre, self.layer)
        self.assertEqual(cen, self.data["r739_census"])
        self.assertTrue(cen["holds"])
        self.assertEqual((cen["problems"], cen["unmoved_checks_failing"], cen["candidates_left"]), ([], [], []))
        self.assertEqual(len(cen["moves"]), 17)
        self.assertEqual(cen["places_by_outcome"]["changes"]["after"],
                         {"FLAG": 8, "LAYER_HAS_IT": 5, "LEAD": 1, "LINA_NOTATION": 2, "NOT_TRANSCRIPTION": 9,
                          "SAME": 18, "VARIANT": 12})
        self.assertEqual(cen["places_by_outcome"]["added"]["after"],
                         {"CROSS_REFERENCE": 1, "LAYER_HAS_IT": 3, "MOVED": 2, "NOT_IN_CORPUS": 3, "NO_TEXT": 15,
                          "RECORD_HAS_TEXT": 6, "VARIANT": 1})
        self.assertTrue(all(m["found"] and m["outcome_as_recorded"] and m["holds_on_the_new_layer"]
                            and m["fails_on_r738_layer"] for m in cen["moves"]))
        r739 = _load("r739_for_r740_test", "analysis/r739_younger_later_pages_census.py")
        notes = json.loads((ROOT / "reports" / "r737" / "younger_census_errata.json").read_text(encoding="utf-8"))
        leads = r739.r736.r734_lead_records()
        for row in self.mod.CENSUS_MOVES:
            self.assertTrue(r739.check_holds(row[5], self.layer, leads, notes["notes"]), row[:3])
            self.assertFalse(r739.check_holds(row[5], self.pre, leads, notes["notes"]), row[:3])
        self.assertEqual(cen["places_by_outcome"]["changes"]["before"], self.r739_data["census"]["places_by_outcome"])
        self.assertEqual(cen["places_by_outcome"]["added"]["before"], self.r739_data["added"]["by_outcome"])
        self.assertNotIn("CANDIDATE", cen["places_by_outcome"]["changes"]["after"])
        self.assertNotIn("CANDIDATE", cen["places_by_outcome"]["added"]["after"])
        self.assertEqual({(m["page"], m["entry"]): m["r739_check_on_the_new_layer"] for m in cen["moves"]
                          if m["before"] == "VARIANT"},
                          {("HTtexts", "HT 154"): False, ("HTtexts", "HT 97"): False})   # their variants are resolved

    def test_final_build_recorded(self):
        fb = self.data["final_build"]
        self.assertIsNotNone(fb)
        r735 = self.r710.r735
        self.assertEqual((fb["head"], fb["sha256"]), ("a527928", r735.FINAL_BUILD_SHA256))
        self.assertEqual(fb["differs"], [156, 160])
        self.assertEqual(fb["differs"][0], self.r738_data["final_build"]["differs"][1])    # R738's own report
        self.assertEqual((fb["differ_on_the_new_layer_only"], fb["differ_on_r738_layer_only"]), (G9_RECORDS, []))
        self.assertEqual((fb["unexplained"], fb["unexplained_on_r738_layer"]), ([], []))
        for rid in G9_RECORDS:
            self.assertIn("step G9 (R740)", fb["g9_records"][rid]["explained_by"], rid)
        self.assertEqual(tuple(fb["differs"]), self.mod.FINAL_BUILD_DIFFERS)
        self.assertEqual(fb["differ_on_the_new_layer_only"], self.mod.FINAL_BUILD_NEWLY_DIFFERING)

    def test_against_the_final_build_where_present(self):
        r735 = self.r710.r735
        if not r735.final_build_present():
            self.skipTest("the final build is a local copy (set LINA_PR14_FINAL_BUILD to PR #14's build at a527928)")
        got = self.mod.final_build(self.base, self.pre, self.layer, r735.h_undo(self.pre_log.rows),
                                   r735.h_undo(self.log.rows), self.r710, self.r738)
        self.assertEqual(json.loads(json.dumps(got)), self.data["final_build"])

    def test_the_list_of_del_freo_and_zurbach(self):
        m = self.mod
        lc = m.list_census(self.layer)
        self.assertEqual({k: v for k, v in lc.items() if k not in ("pages", "pages_as_pinned")}, self.data["list"])
        self.assertEqual((lc["rows"], lc["with_record"]), (20, 18))
        self.assertEqual(lc["by_flag"], {"CONCORDANCE": 1, "NO_TEXT": 1, "None": 2, "OTHER_SOURCE": 2, "R737": 1,
                                         "R740": 13})
        self.assertTrue(lc["marked_r740_as_flagged"])
        self.assertEqual(lc["problems"], [])
        self.assertEqual(lc["excluded"], {"rows": 26,
                                          "by_reason": {"Anépigraphe": 19, "Pas d'inscription": 1, "Signe isolé": 6},
                                          "by_verdict": {"AGREES": 1, "DIFFERS": 2, "NO_RECORD": 20, "NO_TEXT": 2,
                                                         "UNREAD_ONLY": 1}})
        self.assertEqual((self.layer["PSIZa2"]["transliteratedWords"], m._signs_of(self.layer["PSIZa2"])),
                         ([DIV, LAC], []))                            # a divider before a break is not a sign
        self.assertEqual({r[4]: r[5] for r in m.LIST_EXCLUDED if r[5] in ("AGREES", "UNREAD_ONLY")},
                         {"PEZb8": "AGREES", "PSIZa2": "UNREAD_ONLY"})
        self.assertEqual(lc["unpublished"], {"rows": 22, "by_verdict": {"FLAGGED": 7, "LINKED": 4, "NAME_ONLY": 1,
                                                                        "NO_RECORD": 7, "NO_TEXT": 3}})
        self.assertEqual((lc["younger_citations"], lc["other_rows"]),
                         ({"HOLDS": 15, "HOLDS_AND_MORE": 2, "HOLDS_PAGE_DIFFERS": 1}, 15))
        for table, at in ((m.LIST_DOUBTFUL, 3), (m.LIST_EXCLUDED, 4), (m.LIST_UNPUBLISHED, 3)):
            for row in table:                                        # every record that a row names is a record
                self.assertTrue(row[at] is None or row[at] in self.layer, row[:2])
        self.assertEqual({r[4] for r in m.LIST_EXCLUDED if r[5] == "DIFFERS"}, {"MILZb4", "VRYZb2"})
        text = [r[3] for r in m.LIST_UNPUBLISHED          # a record that holds a text is FLAGGED, LINKED or NAME_ONLY
                if r[3] and [x for x in self.layer[r[3]]["transliteratedWords"] if x not in (NL, LAC)]]
        self.assertEqual(sorted(text), sorted(r[3] for r in m.LIST_UNPUBLISHED
                                              if r[4] in ("FLAGGED", "LINKED", "NAME_ONLY")))
        broken = dict(self.layer)                                     # a record that loses its flags is seen
        broken["MILZb4"] = {k: v for k, v in self.layer["MILZb4"].items() if k != "r710"}
        self.assertEqual(m.list_census(broken)["problems"],
                         ["excluded: MIL Zb 4 (MILZb4) is not as its row says (DIFFERS)",
                          "unpublished: MIL Zb 4 (MILZb4) is not as its row says (FLAGGED)"])
        broken = dict(self.layer)                                     # PSE Zb 2 without its flag of R737
        broken["PSIZa2"] = {k: v for k, v in self.layer["PSIZa2"].items() if k != "r710"}
        self.assertEqual(m.list_census(broken)["problems"],
                         ["excluded: PSE Zb 2 (PSIZa2) is not as its row says (UNREAD_ONLY)"])
        broken = dict(self.layer)
        broken["THEZb7"] = {k: v for k, v in self.layer["THEZb7"].items() if k != "r710"}
        self.assertEqual(m.list_census(broken)["problems"],
                         ["doubtful: THE fr. vase (THEZb7) is not as its row says (CONCORDANCE)"])
        self.assertEqual(len(m.LIST_PAGES), 8)
        for row in m.LIST_DOUBTFUL:                                   # a record of the list holds no flag before R740
            if row[5] == "R740":
                self.assertFalse([f for f in ann(self.pre, row[3], "flags")
                                  if f.startswith("attribution_disputed: ")], row[3])
        name_only = [r[3] for r in m.LIST_UNPUBLISHED if r[4] == "NAME_ONLY"]     # ARKH Zb <10>: a second name of the
        self.assertEqual(name_only, ["ARKHZc8"])                                  # record ARKH Zc 8, whose text is its
        self.assertEqual((self.layer["ARKHZc8"]["transliteratedWords"],           # own: no source link and no flag
                          self.layer["ARKHZc8"].get("imageRightsURL"), ann(self.layer, "ARKHZc8", "flags")),
                         (["*306-TA-JE"], "", []))

    def test_the_lists_page_images_where_present(self):
        """The eight page images of Del Freo and Zurbach's list are the pinned ones (a local input,
        LINA_R740_INPUTS; the tables' rows are checked against the layer without them, in the test above)."""
        lc = self.mod.list_census(self.layer)
        if lc["pages"] is None:
            self.skipTest("the page images are a local input (LINA_R740_INPUTS)")
        self.assertTrue(lc["pages_as_pinned"], lc["pages"])

    def test_tables(self):
        """The tables' own invariants, and a malformed entry stops the tables' check."""
        m = self.mod
        m._check_tables()
        named = sorted(set(m.TEXT) | set(m.OPEN_VARIANTS) | set(m.RESOLVED_VARIANTS) | set(m.FLAGS_REPLACED)
                       | {u["record"] for u in m.LAYER_UPDATES} | set(m.FLAGS))
        self.assertEqual(m.NOTES["the user's answers of 2026-11-25 (R740)"]["records"], named)
        self.assertEqual(len(named), 45)
        self.assertEqual(m.G9_CHANGES, ("R740-01", "R740-02", "R740-03", "R740-04"))
        self.assertEqual((m.RESOLUTION_UPDATES, m.NOTE_CHECKS_SUPERSEDED), ({}, []))
        self.assertEqual(len(m.NOTES), 10)
        for rid in sorted({r for n in m.NOTES.values() for r in n["records"]}):
            self.assertIn(rid, self.layer, rid)                      # every record a note names is a record

        def raises(change, undo):
            change()
            try:
                with self.assertRaises(AssertionError):
                    m._check_tables()
            finally:
                undo()
        note = m.NOTES["step G9 (R740)"]
        saved = list(note["records"])
        raises(lambda: note.update(records=saved[::-1]), lambda: note.update(records=saved))   # sorted
        saved_fl = list(m.FLAGS["PH9a"])
        raises(lambda: m.FLAGS.update(PH9a=["note: " + saved_fl[0]]), lambda: m.FLAGS.update(PH9a=saved_fl))
        saved_rep = list(m.FLAGS_REPLACED["PEWy5"])
        raises(lambda: m.FLAGS_REPLACED.update(PEWy5=[(saved_rep[0][0], saved_rep[0][0])]),
               lambda: m.FLAGS_REPLACED.update(PEWy5=saved_rep))                     # the same text
        raises(lambda: m.FLAGS_REPLACED.update(PEWy5=[(saved_rep[0][0], "flag: " + saved_rep[0][1])]),
               lambda: m.FLAGS_REPLACED.update(PEWy5=saved_rep))                     # another kind
        variant = m.OPEN_VARIANTS["HT8b"][0]
        saved_status = variant["status"]
        raises(lambda: variant.update(status="RESOLVED"), lambda: variant.update(status=saved_status))
        saved_source = variant["source"]
        raises(lambda: variant.update(source="R739: " + saved_source), lambda: variant.update(source=saved_source))
        spec = m.TEXT["HT97b"]
        saved_kind = spec.pop("string_kind")
        raises(lambda: None, lambda: spec.update(string_kind=saved_kind))            # strings without a string_kind
        saved_moves = list(m.CENSUS_MOVES)
        raises(lambda: m.CENSUS_MOVES.append(("HTtexts", "HT 1", None, "CANDIDATE", "VARIANT", ("r736_note", "x"))),
               lambda: m.CENSUS_MOVES.__setitem__(slice(None), saved_moves))
        edit = spec["edits"][0]
        bad = (edit[0], ("words", "translatedWords"), edit[2], edit[3], edit[4])    # not a field constant
        raises(lambda: spec["edits"].__setitem__(0, bad), lambda: spec["edits"].__setitem__(0, edit))
        m._check_tables()

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["decisions"], self.mod.DECISIONS)
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["input_hashes"]["r740_module"],          # the report is the module's current output
                         self.mod.text_sha(ROOT / "analysis" / "r740_younger_later_text_errata.py"))
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(self.data["layer"]["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual((self.data["layer"]["sha256"], self.manifest["outputs"]["linear_a_current.json"]),
                         (R740_LAYER, R740_LAYER))
        self.assertEqual(hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest(), R740_LOG)
        self.assertNotEqual(hashlib.sha256(CURRENT.read_bytes()).hexdigest(), R740_LAYER)     # R741 moved the layer on
        self.assertTrue(self.data["layer"]["committed"])
        self.assertEqual(json.loads(json.dumps(self.mod.TEXT, ensure_ascii=False)), self.data["text"])
        for key in ("open_variants", "resolved_variants", "layer_updates", "note_checks_superseded", "flags_replaced",
                    "flags", "notes", "census_moves", "list_pages", "list_doubtful", "list_excluded",
                    "list_unpublished", "younger_citations", "list_other"):
            self.assertEqual(json.loads(json.dumps(getattr(self.mod, key.upper()), ensure_ascii=False)),
                             self.data[key], key)
        self.assertEqual(self.manifest_now["inputs"]["r740_module"],
                         self.r710.text_sha256(ROOT / "analysis" / "r740_younger_later_text_errata.py"))
        self.assertEqual(self.manifest_now["inputs"]["r738_module"],  # R738's module stays as R738 left it
                         self.r738_data["input_hashes"]["r738_module"])
        self.assertEqual(self.manifest["outputs"]["linear_a_current.json"], self.data["layer"]["sha256"])


if __name__ == "__main__":
    unittest.main()
