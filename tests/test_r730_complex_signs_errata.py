"""R730: GORILA's complex signs and R729's leads, as data. The baseline-anchored records name the tokens they expect and a
broken record raises; a G2 record whose earlier steps differ from the declared ones stops the build; each correction does
what its evidence says, with all three token lists in step; step H's rows move only in G2 records; no GORILA complex sign
is still a multi-sign syllabic word except a GORILA sign group; the recorded check against PR #14's build and the census
explain every difference, and are repeated where the build is present; the open, noted and resolved variants are where
the tables put them; the labels contradict no stored glyph. Since R731 added steps T and G3 and revised step H, R730's
own layer is R710's build without R731 (it rebuilds byte for byte), and the manifest's values before R731 come from
reports/r731/before_r731.json."""
import copy
import csv
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r730"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
BEFORE_R731 = ROOT / "reports" / "r731" / "before_r731.json"
NL, DIV, LAC = "\n", "\U00010101", "\U0001076B"
A508, A510, A653 = "\U000106B9", "\U000106BB", "\U0001072B"
GRA, PA3 = "\U00010649", "\U00010630"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def lines(tokens):
    out = [[]]
    for t in tokens:
        if t == NL:
            out.append([])
        else:
            out[-1].append(t)
    return out


class R730ComplexSignsErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r730_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r730
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r731=False)       # R730's layer (R731 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r730=False)[1:3]
        cls.data = json.loads((REPORT / "complex_signs_errata.json").read_text(encoding="utf-8"))
        cls.prev731 = json.loads(BEFORE_R731.read_text(encoding="utf-8"))
        cls.undo = cls.mod.h_undo(cls.log.rows)

    def test_every_baseline_anchored_edit_names_the_tokens_it_expects(self):
        self.assertEqual(self.mod.guards(self.base), [])
        anchored = [r for r in self.mod.TEXT if not self.mod.TEXT[r]["after_steps"]]
        self.assertEqual(len(anchored), 43)
        broken = json.loads(json.dumps(self.base["KHWc2054"]))
        broken["transliteratedWords"][0] = "*805+MI"
        with self.assertRaises(AssertionError):
            self.mod.apply_record("KHWc2054", broken)
        broken = json.loads(json.dumps(self.base["HT23a"]))
        broken["transcription"] = broken["transcription"].replace(A508, A510)
        with self.assertRaises(AssertionError):                   # a glyph-string fragment that no longer occurs
            self.mod.apply_record("HT23a", broken)
        with self.assertRaises(AssertionError):                   # AP Za 2's edits expect step A's merged tokens
            self.mod.apply_record("APZa2", json.loads(json.dumps(self.base["APZa2"])))

    def test_a_misaligned_divider_fails_the_guard(self):
        """A record whose three lists would end with a divider at different indices fails its guard, although the three
        lengths agree."""
        self.assertEqual(self.mod.record_guards("HT28a", self.base["HT28a"]), [])
        broken = json.loads(json.dumps(self.base["HT28a"]))
        tr = broken["translatedWords"]
        self.assertEqual(tr[1], DIV)
        tr[0], tr[1] = tr[1], tr[0]
        self.assertEqual(self.mod.record_guards("HT28a", broken),
                         ["HT28a: dividers at different indices in the three token lists"])
        with self.assertRaises(AssertionError):
            self.mod.apply_record("HT28a", broken)

    def test_a_wrong_after_steps_stops_the_build(self):
        """The comparison with the logged steps stops the build, also where the edits would still find their tokens
        (TY 3a's relabels, HT Wc 3017's)."""
        r710 = _load("r710_for_r730_after_steps_test", "analysis/r710_current_corpus.py")
        for rid, wrong in (("TY3a", []), ("HT36", ["A"]), ("HTWc3017", []), ("KNZa10", ["A", "H"])):
            spec = r710.r730.TEXT[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_corrected_records_follow_from_the_tables(self):
        self.assertEqual(sorted(self.data["g2_records"]), sorted(self.mod.TEXT))
        self.assertEqual(len(self.mod.TEXT), 58)
        for rid, rec in self.data["g2_records"].items():
            self.assertEqual(rec, {f: self.layer[rid].get(f) for f in self.mod.TEXT_FIELDS}, rid)
            self.assertEqual(len(rec["words"]), len(rec["transliteratedWords"]), rid)
            self.assertEqual(len(rec["words"]), len(rec["translatedWords"]), rid)
        rows = [list(r) for r in self.log.rows if r[1] == "G2"]
        self.assertEqual(rows, self.data["g2_rows"])
        self.assertEqual(len(rows), json.loads(MANIFEST.read_text(encoding="utf-8"))["corrections"]["G2"])

    def test_complex_signs(self):
        tw = lambda rid: self.layer[rid]["transliteratedWords"]  # noqa: E731
        tr = lambda rid: self.layer[rid]["translatedWords"]  # noqa: E731
        self.assertEqual((tw("TY3a")[8], tr("TY3a")[8]), ("NE+KI+[ ]", "NE-KI"))      # one complex sign, the site's gloss
        self.assertEqual((tw("TY3a")[60], tr("TY3a")[60]), ("KI+[ ]", "KI"))          # A 544, no longer bracketed by H
        for rid in ("KHWc2054", "KHWc2055"):
            self.assertEqual((tw(rid)[0], tr(rid)[0]), ("*805+MI", "*805-MI"), rid)
        self.assertEqual(tw("KHWc2065")[0], "*805+*351")
        self.assertEqual(tw("KH94")[2], "QA+[?]+PU")                                 # the stored glyphs' labels
        self.assertEqual(self.layer["KH94"]["words"][2], LAC + "\U0001060C" + LAC + "\U0001062B")
        h = self.layer["HT93a"]
        self.assertEqual((h["transliteratedWords"][2], h["words"][2], h["translatedWords"][2]),
                         ("GRA+PA3", GRA + PA3, "GRA-PA₃"))                         # ASCII digit; both glyphs kept
        self.assertEqual([h["transliteratedWords"][i] for i in (19, 28)], ["I+GRA+PA", "I+GRA+PA"])
        plus = {"ZA15a": {1: "SA+VIN", 9: "ME+VIN"}, "HT114b": {0: "SA+VIN"}, "HT120": {13: "I+GRA+PA"},
                "ZA11b": {9: "I+OLIV"}, "ZA5a": {2: "VIN+SU"}, "KH11": {19: "*348+CYP", 39: "SI+CYP"},
                "KH60": {5: "TA2+CYP"}, "KH13": {9: "*304+CYP"}, "KH2": {9: "*306+CYP+E"}, "KH19": {0: "*306+VIR+*307"},
                "PYR1": {1: "*806+VIN"}, "HTWc3016": {1: "*304+PA+CYP+D"}, "HTWeWc3020": {1: "*304+PA+CYP+D"},
                "HTWa1021bis": {0: "*304+PA+CYP+D"}, "HTWc3017": {4: "CYP+D+*304+PA"}}
        self.assertEqual(sum(len(v) for v in plus.values()) + 2, 19)               # with HT 93a's two I+GRA+PA
        for rid, toks in plus.items():
            for i, t in toks.items():
                self.assertEqual(tw(rid)[i], t, rid)
                self.assertEqual(tr(rid)[i], self.base[rid]["translatedWords"][i + (2 if rid == "KH11" else 0)], rid)
        for rid in self.mod.TEXT:                                   # no hyphenated complex sign with a logogram is left
            self.assertNotIn("TA₂+CYP", tw(rid), rid)

    def test_splits(self):
        tw = lambda rid: self.layer[rid]["transliteratedWords"]  # noqa: E731
        tr = lambda rid: self.layer[rid]["translatedWords"]  # noqa: E731
        self.assertEqual(tw("HT24b")[4:6] + tw("HT24b")[9:11], ["SI+ME+KI", "*118", "*539", "*118"])
        self.assertEqual(tr("HT24b")[4:6] + tr("HT24b")[9:11], ["SI+ME-KI", "talent", "*539", "talent"])
        self.assertEqual(tw("HT38")[14:16], ["*554", "*118"])
        self.assertEqual(tw("KH74")[4:6], ["]SI", "*805+MI"])                          # step H brackets the split-off SI
        self.assertEqual(tw("KH9")[28:30], ["SI+TA2", "*304"])
        self.assertEqual((tw("HT99b")[0:2], tr("HT99b")[0:2]), (["SI+SE", "NI"], ["SI+SE", "figs"]))
        self.assertEqual(tw("HTWa1021")[5:7], ["SI+SE", "RA+KA"])
        self.assertEqual(tw("HT28a")[30:32], ["VIR+KA", "VIN"])
        self.assertEqual(tw("HT36")[1:3], ["*307+*307", "GRA+QE"])                     # split, then the label follows A638
        self.assertEqual(tr("HT36"), ["JE-DI", "*307+*387", "grain", "44", "¹⁄₂", NL, "DU-ZU-WA", "7", "¹⁄₂", NL,
                                      "\U0001076B"])
        self.assertEqual(tw("HT44b")[2:4], ["TE", "GRA+F"])
        self.assertEqual(tw("MA4a")[0:2], ["TA", "HIDE+B"])
        self.assertEqual(tw("HT130")[16:18], ["SI", "CYP"])
        for rid in ("HT24b", "HT38", "KH74", "KH9", "HT99b", "HTWa1021", "HT28a", "HT36", "HT44b", "MA4a", "HT130"):
            for f in ("parsedInscription", "transcription"):       # the glyph strings have no token separators
                self.assertEqual(self.layer[rid][f], self.pre[rid][f], (rid, f))
            self.assertEqual("".join(self.layer[rid]["words"]), "".join(self.pre[rid]["words"]), rid)

    def test_glyphs_labels_and_small_leads(self):
        a = self.layer["HT23a"]
        self.assertEqual((a["words"][23], a["words"][26]), (A510, A508))                # every source's reading
        self.assertIn(A510 + "\U00010110" + NL + A508, a["parsedInscription"])
        self.assertIn(A510 + "\U00010110" + A508, a["transcription"])
        b = self.layer["HT82"]
        self.assertEqual((b["words"][5], b["transliteratedWords"][5]), (LAC + A653, "*401+*304"))
        relabels = {"KH31": (8, "*401+RA"), "KH91": (27, "*401+RA"), "MI2": (10, "*401+RA"), "MA10b": (10, "*404+A"),
                    "HT39": (14, "*407+A"), "PH8a": (2, "*417+L2"), "HT85a": (2, "*307+*307"), "HT97a": (2, "*307+*307"),
                    "HT86a": (4, "GRA+K+L2"), "HT120": (4, "GRA+K+L2"), "HT15": (6, "GRA+L3+L3"),
                    "HT115a": (4, "GRA+*22M"), "KHWa1001": (0, "*317+KI"), "KHWa1002": (0, "*317+KI")}
        for rid, (i, label) in relabels.items():
            self.assertEqual(self.layer[rid]["transliteratedWords"][i], label, rid)
            self.assertEqual(self.layer[rid]["words"][i], self.pre[rid]["words"][i], rid)  # the glyph stays
        p = self.layer["APZa2"]
        self.assertEqual(p["transliteratedWords"], ["]NA-SI", DIV, "I-PI-NA-MA[", "]I-KU-PA₃-NA-TU-NA-TE[", NL,
                                                    "]PI-MI-NA-TE", DIV, "I-NA-JA-RE-TA[", "]QA", DIV])
        self.assertEqual(len(p["translatedWords"]), 10)
        self.assertEqual(p["parsedInscription"], self.base["APZa2"]["parsedInscription"])  # as step A left them
        h = self.layer["HT127a"]
        self.assertEqual((h["words"][6], h["transliteratedWords"][6], h["translatedWords"][6]), ("\U00010107" + LAC, "1",
                                                                                                  "1"))
        self.assertTrue(h["parsedInscription"].endswith("\U00010642\U00010107" + LAC))
        c = self.layer["HT23b"]
        for f in ("words", "transliteratedWords", "translatedWords"):
            self.assertEqual(c[f][1], DIV, f)
        self.assertIn("\U00010634" + DIV + "\U00010657", c["parsedInscription"])
        self.assertIn("\U00010634" + DIV + "\U00010657", c["transcription"])

    def test_every_g2_record_is_in_step(self):
        """The same length in all three lists, dividers and line breaks at the same indices; step A's [?] at KH 91, MI 2
        and IO Za 12 no longer carries the divider's gloss; GORILA_NUMBERS point at complex-sign tokens."""
        for rid in self.mod.TEXT:
            w, tl, tr = (self.layer[rid][f] for f in ("words", "transliteratedWords", "translatedWords"))
            self.assertEqual(len({len(w), len(tl), len(tr)}), 1, rid)
            for mark in (DIV, NL):
                self.assertEqual([i for i, t in enumerate(w) if t == mark], [i for i, t in enumerate(tl) if t == mark],
                                 (rid, mark))
                self.assertEqual([i for i, t in enumerate(w) if t == mark], [i for i, t in enumerate(tr) if t == mark],
                                 (rid, mark))
        for rid, i in (("KH91", 3), ("MI2", 6), ("IOZa12", 0)):
            rec = self.layer[rid]
            self.assertEqual((rec["words"][i], rec["transliteratedWords"][i], rec["translatedWords"][i]),
                             (LAC, "[?]", "[?]"), rid)
            self.assertEqual(self.pre[rid]["translatedWords"][i], DIV, rid)          # the divider's gloss, before G2
        self.assertEqual(self.data["translated_words"]["g2_records_with_dividers_or_line_breaks_misaligned"], [])
        for rid, toks in self.mod.GORILA_NUMBERS.items():
            if rid == "source":
                continue
            for locus, number in toks.items():
                i = int(locus.split()[1])
                t = self.layer[rid]["transliteratedWords"][i]
                self.assertTrue("+" in t or t.startswith("*"), (rid, locus, t))
                self.assertFalse(self.mod.word_tests(t, self.layer[rid]["words"][i])["r705"], (rid, locus, t))

    def test_corner_joins_follow_ko_za_1(self):
        """One token on the face line that holds most of its signs, the divider after it; parsedInscription follows the
        token lists, the transcription keeps the physical break."""
        joins = {"KNZa10": ["JA-SA-SA-RA-MA-NA", DIV, NL], "PKZa11": [NL, "A-SA-SA-RA-ME", DIV],
                 "PKZa14": ["]TU-ME-I", DIV, NL], "IOZa16": ["JA-SA-SA-RA-ME", DIV, NL], "IOZa12": [NL, "JA-SA-SA-RA-ME", DIV]}
        for rid, run in joins.items():
            rec = self.layer[rid]
            tw = rec["transliteratedWords"]
            self.assertTrue(any(tw[i:i + 3] == run for i in range(len(tw))), rid)
            word = [t for t in run if t not in (NL, DIV)][0].strip("]")
            line = next(k for k, x in enumerate(lines(tw)) if any(t.strip("]") == word for t in x))
            self.assertIn(rec["words"][tw.index(next(t for t in tw if t.strip("]") == word))],
                          rec["parsedInscription"].split(NL)[line], rid)
            self.assertEqual(rec["transcription"], self.base[rid]["transcription"], rid)     # the physical break stays
        glosses = {"KNZa10": (2, 2), "PKZa11": (13, 12), "PKZa14": (0, 0), "IOZa16": (2, 2), "IOZa12": (3, 2)}
        for rid, (i, j) in glosses.items():                       # the first part's site gloss; the second part's goes
            self.assertEqual(self.layer[rid]["translatedWords"][i], self.base[rid]["translatedWords"][j], rid)
        self.assertEqual([self.layer[r]["translatedWords"][i] for r, (i, _) in glosses.items()],
                         ["this dedication", "A", "TU-ME", '"to" A-SA-SA-RA', "JA-SA"])
        ko = self.layer["KOZa1"]                                   # the site's own model, unchanged
        self.assertEqual(ko["transliteratedWords"][6:9], ["I-DA-A", DIV, NL])
        i_da_a = "𐘚𐘀𐘇"
        self.assertIn(i_da_a, ko["parsedInscription"].split(NL)[1])             # one token, on face b's line
        self.assertIn(i_da_a[:2] + NL + i_da_a[2], ko["transcription"])          # the face break in the transcription

    def test_step_a_merges_undone(self):
        io = self.layer["IOZa2"]
        self.assertEqual(io["transliteratedWords"][6:9], ["U-NA-KA-NA-[?]-SI[", DIV, "]I-PI-NA-MA"])
        self.assertEqual(len(io["translatedWords"]), 16)
        self.assertEqual(io["transcription"].count("\U00010639\U00010639"), 0)            # one TU, as the other fields
        self.assertEqual(io["parsedInscription"], self.base["IOZa2"]["parsedInscription"])
        ht = self.layer["HT27b"]
        self.assertEqual(ht["transliteratedWords"][34:37], ["VIN", DIV, "]GRA"])          # step H brackets the logogram
        self.assertEqual(len(ht["translatedWords"]), len(ht["words"]))
        ht = self.layer["HT140"]
        self.assertEqual(ht["transliteratedWords"][15:17], ["U-*34-SI[", DIV])           # step H marks the stored lacuna
        self.assertEqual(ht["words"][15:17], self.base["HT140"]["words"][15:17])
        self.assertEqual(ht["parsedInscription"], self.base["HT140"]["parsedInscription"])
        self.assertEqual({len(ht[f]) for f in ("words", "transliteratedWords", "translatedWords")}, {50})
        undone = {r[0] for r in self.log.rows if r[1] == "G2" and r[2] in (
            "open_gap_between_fragments", "divider_partly_preserved_not_a_sign", "restored_divider_not_a_sign")}
        self.assertEqual(undone, {"APZa2", "IOZa2", "HT27b", "HT140"})

    def test_h_count_and_change_log(self):
        rows = [r for r in self.log.rows if r[1] == "H"]
        self.assertEqual(len(rows), self.prev731["layer"]["corrections"]["H"])   # the manifest before R731
        self.assertEqual(len(rows), 716)
        old, new = set(self.pre_log.rows), set(self.log.rows)
        moved = sorted(r[:6] for r in (new - old) | (old - new) if r[1] != "G2")
        self.assertTrue(all(r[1] == "H" and r[0] in self.mod.TEXT for r in moved))
        lost = {(r[0], r[5]) for r in old - new}
        self.assertIn(("KH94", "]QA-[?]-PU"), lost)
        self.assertIn(("TY3a", "]KI"), lost)
        self.assertIn(("HT27b", "]GRA"), {(r[0], r[5]) for r in new - old})
        self.assertIn(("HT140", "U-*34-SI["), {(r[0], r[5]) for r in new - old})

    def test_no_complex_sign_is_a_word(self):
        for tok in ("NE+KI+[ ]", "*805+MI", "*805+*351", "GRA+PA3", "QA+[?]+PU", "SI+CYP", "*539", "SI+ME+KI"):
            t = self.mod.word_tests(tok, "")
            self.assertFalse(t["standard"] or t["r705"], tok)
            self.assertFalse(self.r710.is_syllabic(tok) and "-" in tok, tok)
        for tok in ("NE-KI", "*805-MI", "GRA-PA₃", "*539-*118"):
            self.assertTrue(self.mod.word_tests(tok, "")["r705"], tok)
        cs = self.data["complex_sign_census"]
        self.assertEqual(cs["attestations"], 443)
        self.assertTrue(cs["remaining_are_sign_groups"])
        self.assertEqual(sorted({e for v in cs["words_after"].values() for e in v}), ["HT34 SI-*516 (A 516)"])
        self.assertEqual(sorted(cs["words_before"]["HYPHEN_TOKEN_COUNTED_AS_WORD"]),
                         ["HT24b *539-*118 (A 539)", "HT38 *554-*118 (A 554)", "HT93a GRA-PA₃ (A 577)",
                          "KHWc2054 *805-MI (A 605)", "KHWc2055 *805-MI (A 605)", "KHWc2065 *805-*351 (A 607)",
                          "TY3a NE-KI (A 514)"])

    def test_complex_sign_census_where_present(self):
        if not self.mod.CENSUS_TSV.exists():
            self.skipTest("the printed census is a local transcription of GORILA V's index (set LINA_R730_CENSUS)")
        with self.mod.CENSUS_TSV.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        cs = self.mod.complex_sign_census(self.pre, self.layer, rows)
        cs["input_sha256"] = self.mod.text_sha(self.mod.CENSUS_TSV)
        self.assertEqual(cs, self.data["complex_sign_census"])

    def test_recorded_build_check_and_census(self):
        chk = self.data["build_check"]
        self.assertIsNotNone(chk)
        self.assertEqual(self.data["build_sha256"], self.mod.BUILD_SHA256)
        self.assertEqual(sorted(chk["text"]), sorted(self.mod.TEXT))
        self.assertEqual(chk["unexplained"], [])
        self.assertTrue(chk["other_fields_as_recorded"])
        self.assertEqual(chk["other_fields_moved_by_the_build"], self.mod.OUTSIDE)
        cen = self.data["census"]
        self.assertEqual(cen["unexplained"], [])
        self.assertEqual(len(cen["differs"]) + cen["equal_to_build"], len(self.base))
        for rid in self.mod.TEXT:                            # every G2 record that differs is explained by R730's note
            if rid in cen["differs"]:
                self.assertIn("R730 vs PR #14", cen["differs"][rid]["explained_by"], rid)

    def test_against_the_build_where_present(self):
        if not self.mod.BUILD.exists():
            self.skipTest("the PR build is a local copy (set LINA_PR14_BUILD)")
        self.assertEqual(hashlib.sha256(self.mod.BUILD.read_bytes()).hexdigest(), self.mod.BUILD_SHA256)
        build = self.mod.read_build(self.mod.BUILD)
        notes = {**{f"R729 {k}": v for k, v in self.r710.r729.NOTES.items()}, **self.mod.NOTES}
        self.assertEqual(self.mod.build_check(self.layer, build, self.undo, notes), self.data["build_check"])
        self.assertEqual(self.mod.census(self.base, build, self.layer, self.undo, notes), self.data["census"])

    def test_open_noted_and_resolved_variants(self):
        ann = {rid: rec["r710"] for rid, rec in self.layer.items() if "r710" in rec}
        for rid, vs in self.mod.OPEN_VARIANTS.items():
            for v in vs:
                hit = [x for x in ann[rid]["open_variants"] if {k: x.get(k) for k in v if k != "layer"} ==
                       {k: v[k] for k in v if k != "layer"}]
                self.assertEqual(len(hit), 1, rid)
                if "layer" in v:
                    self.assertEqual(hit[0]["layer"]["round"], "R730")
                    self.assertEqual(hit[0]["layer"]["reading"], " ".join(v["layer"]["reading"]))
        ht27 = [x for x in ann["HT27b"]["open_variants"] if x["source"].startswith("R730:")]
        self.assertEqual((ht27[0]["layer"]["step"], ht27[0]["layer"]["reading"]), ("H", "]GRA"))  # step H rewrote it
        n = 0
        for rid, entries in self.mod.R729_VARIANT_LAYERS.items():   # R729's variants whose token G2 writes with '+'
            for e in entries:
                hit = [x for x in ann[rid]["open_variants"] if x["locus"] == e["locus"] and x["source"].startswith("R729:")]
                self.assertEqual(len(hit), 1, (rid, e["locus"]))
                lay = hit[0]["layer"]
                self.assertEqual((lay["round"], lay["step"]), ("R730", "G2"), rid)
                self.assertIn(lay["reading"], self.layer[rid]["transliteratedWords"], rid)
                self.assertTrue(hit[0]["baseline"] in ("*304+PA-CYP+D", "CYP+D-*304+PA", "no divider", "CYP+D (*624)"),
                                rid)                          # R729's fields unchanged: the frozen baseline's reading
                n += 1
        self.assertEqual(n, 6)
        pre_ann = {rid: rec["r710"] for rid, rec in self.pre.items() if "r710" in rec}
        for rid in self.mod.R729_VARIANT_LAYERS:              # before R730 none of them had a 'layer' entry
            self.assertTrue(all("layer" not in x for x in pre_ann[rid]["open_variants"]), rid)
        ap = [x for x in ann["APZa2"]["open_variants"] if "layer" in x]
        self.assertEqual(len(ap), 1)                         # R730's entry replaces R729's (step A, the merged token)
        self.assertEqual((ap[0]["layer"]["round"], ap[0]["layer"]["step"], ap[0]["layer"]["reading"]),
                         ("R730", "H", "I-NA-JA-RE-TA["))
        note = ap[0]["layer"]["note"]                          # R729's ]-QA is recorded as a misreading, not repeated
        self.assertIn("R729's note read ]-QA: both copies print ]QA", note)
        self.assertIn("I-NA-JA-RE-TA[ ]QA", note)
        self.assertNotIn("not applied", note)
        self.assertNotIn("open_variants", ann["KNZa10"])         # resolved: steps A and G2, and R635's sort
        res = ann["KNZa10"]["resolved_variants"]
        self.assertEqual(len(res), 1)
        self.assertEqual(sorted(res[0]["resolution"]), ["decision", "reading", "reads", "ref", "round", "step",
                                                        "translatedWords"])
        self.assertEqual((res[0]["resolution"]["round"], res[0]["resolution"]["reads"]),
                         ("R730", "superseded_lost_sign_marked"))
        self.assertEqual(res[0]["layer"]["round"], "R730")       # R729's 'not applied' note is superseded
        self.assertNotIn("not applied", res[0]["layer"]["note"])
        for rid in self.r710.r729.RESOLVED_VARIANTS:            # R729's resolutions stand
            self.assertEqual(ann[rid]["resolved_variants"][0]["resolution"]["round"], "R729", rid)
        manifest = self.prev731["layer"]                       # the manifest as R730 left it, before R731
        self.assertEqual(manifest["open_variant_records"], sum(1 for a in ann.values() if a.get("open_variants")))
        self.assertEqual(manifest["open_variants"], sum(len(a.get("open_variants", [])) for a in ann.values()))
        self.assertEqual(manifest["resolved_variant_records"], sum(1 for a in ann.values() if a.get("resolved_variants")))
        self.assertEqual((manifest["open_variant_records"], manifest["open_variants"],
                          manifest["resolved_variant_records"]), (45, 49, 7))

    def test_annotation_guards_raise(self):
        variants = self.r710.open_variants()
        for rid, vs in self.r710.r728.OPEN_VARIANTS.items():
            variants[rid] = variants.get(rid, []) + vs
        view = self.r710.pre_g2_view(self.layer, {rid: self.pre[rid] for rid in self.mod.TEXT})
        v29, r29 = self.r710.r729.annotate(view, variants, self.log.rows, self.r710.r654d.DECISIONS)
        out = self.mod.annotate(self.layer, v29, r29, self.log.rows, self.r710.r654d.DECISIONS)
        self.assertEqual(out[0], {rid: rec["r710"]["open_variants"] for rid, rec in self.layer.items()
                                  if "open_variants" in rec.get("r710", {})})
        without = {k: v for k, v in v29.items() if k != "KNZa10"}        # the variant R730 resolves is not open
        with self.assertRaises(AssertionError):
            self.mod.annotate(self.layer, without, r29, self.log.rows, self.r710.r654d.DECISIONS)
        saved = copy.deepcopy(self.mod.VARIANT_NOTES["APZa2"])
        self.mod.VARIANT_NOTES["APZa2"]["layer"]["reading"] = ["I-NA-JA-RE-TA-[?]-QA"]    # R729's reading, gone
        try:
            with self.assertRaises(AssertionError):
                self.mod.annotate(self.layer, v29, r29, self.log.rows, self.r710.r654d.DECISIONS)
        finally:
            self.mod.VARIANT_NOTES["APZa2"] = saved
        saved = copy.deepcopy(self.mod.R729_VARIANT_LAYERS["HTWc3016"])
        self.mod.R729_VARIANT_LAYERS["HTWc3016"][0]["layer"]["reading"] = ["*304+PA-CYP+D"]   # the hyphen, gone since G2
        try:
            with self.assertRaises(AssertionError):
                self.mod.annotate(self.layer, v29, r29, self.log.rows, self.r710.r654d.DECISIONS)
        finally:
            self.mod.R729_VARIANT_LAYERS["HTWc3016"] = saved
        with self.assertRaises(AssertionError):                   # R729's pass needs the layer before G2 for AP Za 2
            self.r710.r729.annotate(self.layer, variants, self.log.rows, self.r710.r654d.DECISIONS)

    def test_labels_contradict_no_stored_glyph(self):
        self.assertEqual(self.r710.r709.label_glyph_errata(self.layer), [])
        stripped = {rid: {**rec, "transliteratedWords": self.mod.without_h(rid, rec, self.undo)["transliteratedWords"]}
                    for rid, rec in self.layer.items()}
        self.assertEqual(self.r710.r709.label_glyph_errata(stripped), [])

    def test_translated_words_and_step_h_recorded(self):
        res = self.data["translated_words"]
        self.assertEqual(res, self.mod.translated_words_residue(self.base, self.layer, self.undo))
        self.assertEqual(res["g2_records_out_of_step"], [])
        self.assertEqual(res["g2_records_with_dividers_or_line_breaks_misaligned"], [])
        self.assertEqual((res["n_out_of_step"], res["n_stale_in_place"]), (48, 17))
        self.assertEqual(len(res["g2_records_with_relabels_keeping_the_site_gloss"]), 36)
        hc = self.data["step_h"]
        self.assertEqual(hc["after"], self.mod.step_h_census(self.log.rows))
        self.assertEqual((hc["before"]["n_logogram_rows"], hc["after"]["n_logogram_rows"]), (78, 79))

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"            # R730's layer, rebuilt
        self.assertEqual(self.data["layer"]["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual(self.data["layer"]["sha256"], self.prev731["layer"]["sha256"])   # committed until R731
        self.assertTrue(self.data["layer"]["committed"])
        self.assertEqual(json.loads(json.dumps(self.mod.TEXT, ensure_ascii=False)), self.data["text"])


if __name__ == "__main__":
    unittest.main()
