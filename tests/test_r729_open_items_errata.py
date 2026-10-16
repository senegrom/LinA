"""R729: what R728 left open, as data. The baseline-anchored record names the tokens it expects and a broken record
raises; a G record whose earlier steps differ from the declared ones stops the build, even where its edits would still
find their tokens; each correction does what its
evidence says, with the token lists in step; step H's count stays 710; the recorded check against PR #14's build and
the census explain every difference, and are repeated where the build is present; the open, noted and resolved
variants are where the tables put them; the type labels contradict no stored glyph. Since R730 added step G2, R729's own
layer is R710's build without step G2 (it rebuilds byte for byte), and the manifest's values before R730 come from
reports/r730/before_r730.json."""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r729"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
BEFORE_R730 = ROOT / "reports" / "r730" / "before_r730.json"
A559, A629, LAC, MA, RU = "\U000106E2", "\U0001071D", "\U0001076B", "\U00010641", "\U00010618"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def lines(tokens):
    out = [[]]
    for t in tokens:
        if t == "\n":
            out.append([])
        else:
            out[-1].append(t)
    return out


class R729OpenItemsErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r729_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r729
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r730=False)        # R729's layer (G2 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r729=False)[1:3]
        cls.prev730 = json.loads(BEFORE_R730.read_text(encoding="utf-8"))
        cls.data = json.loads((REPORT / "open_items_errata.json").read_text(encoding="utf-8"))
        cls.undo = cls.mod.h_undo(cls.log.rows)

    def test_every_baseline_anchored_edit_names_the_tokens_it_expects(self):
        self.assertEqual(self.mod.guards(self.base), [])
        self.assertEqual([r for r in self.mod.TEXT if not self.mod.TEXT[r]["after_steps"]], ["HTWc3017"])
        broken = json.loads(json.dumps(self.base["HTWc3017"]))
        broken["transcription"] = broken["transcription"].replace(A629 + A629, A629)
        with self.assertRaises(AssertionError):
            self.mod.apply_record("HTWc3017", broken)
        with self.assertRaises(AssertionError):           # HT 24a's edits expect the tokens B2 and C left
            self.mod.apply_record("HT24a", json.loads(json.dumps(self.base["HT24a"])))

    def test_a_wrong_after_steps_stops_the_build(self):
        """The comparison with the logged steps stops the build. For HT 24a and KH 43 nothing else would: their edits
        still find the tokens they name. HT 119 with [] would also fail the baseline check."""
        r710 = _load("r710_for_r729_after_steps_test", "analysis/r710_current_corpus.py")
        for rid, wrong in (("HT119", []), ("HT24a", ["C", "B2"]), ("HT24a", ["B2"]), ("KH43", ["C", "E"])):
            spec = r710.r729.TEXT[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_corrected_records_follow_from_the_tables(self):
        self.assertEqual(sorted(self.data["g_records"]), sorted(self.mod.TEXT))
        for rid, rec in self.data["g_records"].items():
            self.assertEqual(rec, {f: self.layer[rid].get(f) for f in self.mod.TEXT_FIELDS}, rid)
            self.assertEqual(len(rec["words"]), len(rec["transliteratedWords"]), rid)
            self.assertEqual(len(rec["words"]), len(rec["translatedWords"]), rid)
        rows = [list(r) for r in self.log.rows if r[1] == "G"]
        self.assertEqual(rows, self.data["g_rows"])
        self.assertEqual(len(rows), json.loads(MANIFEST.read_text(encoding="utf-8"))["corrections"]["G"])

    def test_each_correction(self):
        h = self.layer["HT24a"]
        self.assertEqual(h["transliteratedWords"], ["KU-PA₃-RI-JA", "KI", "*559[", "\n", "6", "\n", "*559+ME", "10", "\n",
                                                    "9", "¹⁄₂", "\n", "*559+ME", "6", "\n", "PA-SA-RI-JA", "*559+ME",
                                                    "\n", "RU-I-KO", "*559["])            # step H adds its brackets
        self.assertEqual(h["translatedWords"], ["KU-PA₃-RI-JA", "KI", "*560", "\n", "6", "\n", "MA-RU-ME", "10", "\n",
                                                "9", "¹⁄₂", "\n", "MA-RU-ME", "6", "\n", "from PA-SA-RI", "MA-RU-ME",
                                                "\n", "RU-I-KO", "*560"])                 # the site's glosses
        self.assertEqual(["".join(x) for x in lines(h["words"])], h["parsedInscription"].split("\n"))
        for f in ("words", "parsedInscription", "transcription"):
            self.assertNotIn(MA + RU, "".join(h[f]), f)                                 # one monogram glyph throughout
        self.assertEqual(h["parsedInscription"].count(A559), 5)
        self.assertEqual(h["transcription"].count(A559), 5)
        k = self.layer["KH43"]
        self.assertEqual((k["transliteratedWords"][0], k["translatedWords"][0]), ("*559+RE", "*560-RE"))
        self.assertEqual(k["transcription"][:3], LAC + A559 + "\U00010619")
        self.assertNotIn("H", k["r710"]["corrections"])                                   # no longer a syllabic word
        self.assertFalse(self.r710.is_syllabic("*559+RE"))
        self.assertTrue(self.r710.is_syllabic("*559-RE"))
        v = self.layer["HT119"]
        self.assertEqual((v["words"][4], v["transliteratedWords"][4], v["translatedWords"][4]),
                         ("\U00010115\U0001010E", "68", "68"))
        self.assertIn("\U00010647\U00010115\U0001010E", v["parsedInscription"])
        self.assertIn("\U00010647\U00010115\U0001010E", v["transcription"])
        c = self.layer["HTWc3017"]
        self.assertEqual(c["transcription"], self.base["HTWc3017"]["transcription"][:-1])
        self.assertTrue(c["transcription"].endswith("\U00010657\U00010742" + A629))         # the site's *625 composite
        self.assertEqual(c["transliteratedWords"][-1], "CYP+D-*304+PA")                    # one token (the user's call)
        for f in ("words", "transliteratedWords", "translatedWords", "parsedInscription"):
            self.assertEqual(c[f], self.base["HTWc3017"][f], f)

    def test_h_count_and_change_log(self):
        rows = [r for r in self.log.rows if r[1] == "H"]
        self.assertEqual(len(rows), 710)
        old, new = set(self.pre_log.rows), set(self.log.rows)
        gained = sorted(r[:6] for r in new - old if r[1] != "G")
        lost = sorted(r[:6] for r in old - new)
        self.assertEqual(gained, [("HT24a", "H", "hidden_damage_explicit", "token 2", "*559", "*559[")])
        self.assertEqual(lost, [("KH43", "H", "hidden_damage_explicit", "token 0", "*559-RE", "]*559-RE")])

    def test_recorded_build_check_and_census(self):
        chk = self.data["build_check"]
        self.assertIsNotNone(chk)
        self.assertEqual(self.data["build_sha256"], self.mod.BUILD_SHA256)
        self.assertEqual(sorted(chk["text"]), sorted(self.mod.TEXT))
        self.assertTrue(chk["text"]["HT119"]["equal"])
        for rid in ("HT24a", "HTWc3017", "KH43"):
            self.assertTrue(chk["text"][rid]["explained_by"], rid)
        self.assertEqual(chk["text"]["HT24a"]["fields_differ"], ["words", "transliteratedWords", "translatedWords"])
        self.assertEqual(chk["unexplained"], [])
        self.assertTrue(chk["other_fields_as_recorded"])
        self.assertEqual(chk["other_fields_moved_by_the_build"], self.mod.OUTSIDE)
        cen = self.data["census"]
        self.assertEqual(cen["unexplained"], [])
        self.assertEqual(len(cen["equal_to_build"]) + len(cen["differs"]), 41)
        self.assertEqual(cen["G"], sorted(self.mod.TEXT))
        self.assertEqual(sorted(cen["open_variant"]), ["HT127a", "HTWa1020", "HTWa1021bis", "HTWc3016", "HTWeWc3020",
                                                       "MA4a"])
        for rid in self.mod.OPEN_VARIANTS:                    # the six records of upstream 9c81beb's split
            self.assertIn("open_variant", cen["differs"][rid]["explained_by"], rid)
        res = self.data["translated_words"]
        listed = {r for k, v in list(res["stale_in_place"].items()) + list(res["out_of_step"].items())
                  if set(k.split("+")) & {"B", "C", "E"} for r in v}
        self.assertEqual(self.mod.NOTES["translatedWords"]["records"], sorted(listed & set(cen["differs"])))
        for rid, d in cen["differs"].items():  # outside step G and the open variants, a translatedWords difference
            if "translatedWords" in d["fields"] and rid not in cen["G"] and "open_variant" not in d["explained_by"]:
                self.assertIn("translatedWords", d["explained_by"], rid)  # is the residue's
        self.assertEqual(len(self.mod.NOTES["translatedWords"]["records"]), 22)

    def test_against_the_build_where_present(self):
        if not self.mod.BUILD.exists():
            self.skipTest("the PR build is a local copy (set LINA_PR14_BUILD)")
        self.assertEqual(hashlib.sha256(self.mod.BUILD.read_bytes()).hexdigest(), self.mod.BUILD_SHA256)
        build = self.mod.read_build(self.mod.BUILD)
        self.assertEqual(self.mod.build_check(self.base, self.layer, build, self.undo), self.data["build_check"])
        self.assertEqual(self.mod.census(self.base, build, self.layer, self.undo), self.data["census"])
        for f in ("parsedInscription", "transcription"):                   # HT 24a's glyph strings are the build's
            self.assertEqual(self.layer["HT24a"][f], build["HT24a"][f], f)

    def test_open_noted_and_resolved_variants(self):
        ann = {rid: rec["r710"] for rid, rec in self.layer.items() if "r710" in rec}
        for rid, vs in self.mod.OPEN_VARIANTS.items():
            for v in vs:
                self.assertIn(v, ann[rid]["open_variants"], rid)
        go2 = ann["GO2r"]["open_variants"]
        self.assertEqual(len(go2), 1)
        self.assertEqual(go2[0]["alternative"], "SI-TE; RO; KA; SI-RO-PA; KU-SE; DA; SE-SI; RE")   # R654's, verbatim
        self.assertIn("GO 2a reads RO; KA; SI-TE; SI-RO-PA; KU-SE and GO 2b DA; RE; SE-SI", go2[0]["note"])
        self.assertNotIn("open_variants", ann["GO2v"])
        for rid, entries in self.mod.RESOLVED_VARIANTS.items():
            self.assertNotIn("open_variants", ann[rid], rid)
            res = ann[rid]["resolved_variants"]
            self.assertEqual([r["resolution"]["decision"] for r in res], [e["decision"] for e in entries])
            for r in res:
                self.assertEqual(sorted(r["resolution"]), ["decision", "reading", "reads", "ref", "round", "step",
                                                           "translatedWords"])
                self.assertIn("legacy field, not updated by steps A-E", r["resolution"]["translatedWords"])
        self.assertIn("42̣0[", ann["HT67"]["resolved_variants"][0]["resolution"]["ref"])   # GORILA's underdot
        pe1 = ann["PE1"]["open_variants"]                     # not resolved: the first edition is unread
        self.assertEqual(len(pe1), 1)
        self.assertEqual(pe1[0]["layer"]["step"], "F")
        for rid, spec in self.mod.VARIANT_NOTES.items():
            hit = [v for v in ann[rid]["open_variants"] if ("layer" in v) == ("layer" in spec)
                   and ("note" in v) == ("note" in spec)]
            self.assertEqual(len(hit), 1, rid)
        ma4a = ann["MA4a"]["open_variants"]                   # R728's variant untouched
        self.assertEqual((ma4a[0]["baseline"], ma4a[0]["alternative"]), ("53", "63"))
        manifest = self.prev730["layer"]                       # the manifest as R729 left it, before R730
        self.assertEqual(manifest["open_variant_records"], sum(1 for a in ann.values() if a.get("open_variants")))
        self.assertEqual(manifest["open_variants"], sum(len(a.get("open_variants", [])) for a in ann.values()))
        self.assertEqual(manifest["resolved_variant_records"], len(self.mod.RESOLVED_VARIANTS))
        self.assertEqual((manifest["open_variant_records"], manifest["open_variants"]), (28, 30))

    def test_a_variant_on_a_non_record_id_raises(self):
        variants = self.r710.open_variants()                  # as R710's build merges them before R729's pass
        for rid, vs in self.r710.r728.OPEN_VARIANTS.items():
            variants[rid] = variants.get(rid, []) + vs
        self.assertIn("GO2r/GO2v", variants)
        stray = dict(variants, NOT_A_RECORD=[{"locus": "x", "baseline": "x", "alternative": "y", "status": "s",
                                              "source": "s"}])
        with self.assertRaises(AssertionError):
            self.mod.annotate(self.layer, stray, self.log.rows, self.r710.r654d.DECISIONS)
        without_go2 = {k: v for k, v in variants.items() if k != "GO2r/GO2v"}
        with self.assertRaises(AssertionError):
            self.mod.annotate(self.layer, without_go2, self.log.rows, self.r710.r654d.DECISIONS)

    def test_type_labels_contradict_no_stored_glyph(self):
        self.assertEqual(self.r710.r709.label_glyph_errata(self.layer), [])
        stripped = {rid: {**rec, "transliteratedWords": self.mod.without_h(rid, rec, self.undo)["transliteratedWords"]}
                    for rid, rec in self.layer.items()}
        self.assertEqual(self.r710.r709.label_glyph_errata(stripped), [])

    def test_sigla_orders(self):
        sig = self.mod.sigla_orders(self.r710.r654d.DECISIONS)
        self.assertEqual(sig, self.data["sigla_orders"])
        self.assertEqual(sig["line_values"], ["0", "1", "2"])
        for rid in self.mod.SIGLA_FACES:
            self.assertTrue(sig[rid]["r635_order_is_r654_alternative"], rid)
        self.assertEqual(sig["KH104"]["sigla_order"], "SE; PA-AB47; DA-RE")
        self.assertEqual(sig["KNZa10"]["sigla_order"], "TA-NU-MU-TI; JA-SA-SA-RA-MA; NA; DA-WA-DU-WA-TO; I-JA")

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["input_hashes"]["sigla_signs"], self.mod.text_sha(self.mod.SIGLA_SIGNS))
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"            # R729's layer, rebuilt
        self.assertEqual(self.data["layer"]["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual(self.data["layer"]["sha256"], self.prev730["layer"]["sha256"])   # committed until R730
        self.assertTrue(self.data["layer"]["committed"])


if __name__ == "__main__":
    unittest.main()
