"""R731: the leads R730 left open, as data. build(with_r731=False) is R730's layer byte for byte; the baseline-anchored
records name the tokens they expect and a broken record raises; a T or G3 record whose earlier steps differ from the
declared ones stops the build; step T re-derives from the step definitions and puts every record's three token lists in
step; step G3 does what its evidence says and moves exactly its records; R731's step H writes 607 rows, withholds the
logograms (the difference from R730's rows is the withheld marks plus the rows on tokens G3 rewrites), writes the 12
restoration forms and keeps the 9 real inner losses; every G3 gloss is its label, a site gloss of it, or the gloss it
comes from; the open variants, layer updates, resolution texts and flag are where the tables put them, every other
inherited annotation is R730's unchanged, and the annotation guards raise; the recorded censuses explain every difference
from PR #14's build and are repeated where the local inputs are present; the report records the module it was made
from. Since R732 added step G4 and edge marks to step H, R731's own layer is R710's build without R732 (it rebuilds byte
for byte), and the manifest's values before R732 come from reports/r732/before_r732.json."""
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
REPORT = ROOT / "reports" / "r731"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
BEFORE_R732 = ROOT / "reports" / "r732" / "before_r732.json"
NL, DIV, LAC = "\n", "\U00010101", "\U0001076B"
R730_LAYER = "7693d51ecbcfd535996cd0a454980c57cc764d3e113b0b903097ca005ff119aa"
R730_LOG = "ed33d52317d1b25adf60de1da0fb9194f5c45825aee3650690e7f1820174450f"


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


class R731OpenLeadsErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r731_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r731
        cls.base, cls.layer, cls.log, cls.splits, *_ = cls.r710.build(with_r732=False)   # R731's layer (R732 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r731=False)[1:3]                # R730's layer
        cls.data = json.loads((REPORT / "open_leads_errata.json").read_text(encoding="utf-8"))
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.prev732 = json.loads(BEFORE_R732.read_text(encoding="utf-8"))["layer"]   # the manifest as R731 left it
        cls.undo = cls.mod.h_undo(cls.log.rows)

    def tw(self, rid):
        return self.layer[rid]["transliteratedWords"]

    def test_r730_layer_rebuilds_byte_for_byte(self):
        text = json.dumps(self.pre, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), R730_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R730_LOG)
        self.assertEqual(self.pre_log.held, {})
        with self.assertRaises(ValueError):                     # R731 is defined on top of step G2
            self.r710.build(with_r730=False, with_r731=True)

    def test_every_baseline_anchored_edit_names_the_tokens_it_expects(self):
        self.assertEqual(self.mod.guards(self.base), [])
        anchored = [r for r in self.mod.TEXT if not self.mod.TEXT[r]["after_steps"]]
        self.assertEqual(len(anchored), 16)
        broken = json.loads(json.dumps(self.base["KNZb35"]))
        broken["transliteratedWords"][0] = "JA-[?]-DI-[?]-WI"
        with self.assertRaises(AssertionError):
            self.mod.apply_record("KNZb35", broken)
        broken = json.loads(json.dumps(self.base["HT128a"]))
        broken["transcription"] = broken["transcription"].replace("\U00010634\U00010639", "\U00010634")
        with self.assertRaises(AssertionError):                   # a glyph-string fragment that no longer occurs
            self.mod.apply_record("HT128a", broken)
        for rid in ("HT62+73", "IOZa11"):                         # their edits expect step A's (and T's) tokens
            with self.assertRaises(AssertionError):
                self.mod.apply_record(rid, json.loads(json.dumps(self.base[rid])))
        broken = json.loads(json.dumps(self.base["HT107"]))
        broken["translatedWords"][7] = "86"
        with self.assertRaises(AssertionError):                   # step T expects the baseline's gloss
            self.mod.apply_glosses("HT107", broken)

    def test_a_wrong_after_steps_stops_the_build(self):
        """The comparison with the logged steps stops the build, for step T and for step G3, also where the edits would
        still find their tokens."""
        r710 = _load("r710_for_r731_after_steps_test", "analysis/r710_current_corpus.py")
        cases = ((r710.r731.TEXT, "HT37", []), (r710.r731.TEXT, "HT24a", ["B2", "C"]), (r710.r731.TEXT, "KH103", ["A"]),
                 (r710.r731.TEXT, "PKZa11", ["A", "G2", "T"]), (r710.r731.GLOSSES, "HT107", ["A"]),
                 (r710.r731.GLOSSES, "ZAWc2", []))
        for table, rid, wrong in cases:
            spec = table[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_steps_t_and_g3_move_exactly_their_records(self):
        """The text moves in step T's and G3's records and in the records whose step H rows change; T and G3 rows are
        the manifest's; every record's three token lists are in step."""
        changed = {r for r in self.layer if content(self.layer[r]) != content(self.pre[r])}
        t_g3 = set(self.mod.GLOSSES) | set(self.mod.TEXT)
        self.assertLessEqual(t_g3, changed)
        hrows = lambda log, rid: sorted((r[3], r[5]) for r in log.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r for r in changed - t_g3 if hrows(self.log, r) != hrows(self.pre_log, r)}
        self.assertEqual(changed - t_g3, h_moved)
        self.assertEqual(len(changed), 164)
        self.assertEqual((len(self.mod.GLOSSES), len(self.mod.TEXT)), (60, 26))
        for step, n in (("T", 72), ("G3", 46)):
            rows = [r for r in self.log.rows if r[1] == step]
            self.assertEqual(len(rows), n, step)
            self.assertEqual(len(rows), self.prev732["corrections"][step], step)
        self.assertEqual([list(r) for r in self.log.rows if r[1] == "G3"], self.data["g3_rows"])
        self.assertEqual([list(r) for r in self.log.rows if r[1] == "T"], self.data["t_rows"])
        self.assertEqual([r for r, rec in self.layer.items() if not self.mod.in_step(rec)], [])
        for rid, rec in self.data["g3_records"].items():
            self.assertEqual(rec, {f: self.layer[rid].get(f) for f in self.mod.TEXT_FIELDS}, rid)
        for rid in t_g3:
            self.assertIn("T" if rid in self.mod.GLOSSES else "G3", self.layer[rid]["r710"]["corrections"], rid)

    def test_step_t(self):
        excluded = (set(self.r710.r728.TEXT) | set(self.r710.r729.TEXT) | set(self.r710.r730.TEXT)
                    | set(self.r710.r709.LOGOGRAM_OVERLAY))
        derived, kept = self.mod.derive_glosses(self.base, self.splits, self.r710.r709, self.r710.r715,
                                                self.r710.LABEL_FIXES, excluded)
        self.assertEqual(json.loads(json.dumps(derived)), json.loads(json.dumps(self.mod.GLOSSES)))
        self.assertEqual(kept, self.mod.RELABELS_KEEP_SITE_GLOSS)
        self.assertEqual(sum(len(s["edits"]) for s in self.mod.GLOSSES.values()), 72)
        tr = lambda rid: self.layer[rid]["translatedWords"]  # noqa: E731
        self.assertEqual(tr("HT107")[7], "86")                         # the gloss follows step E's numeral
        self.assertEqual(tr("ZAWc2"), ["A-TI-KA-A-DU-KO-[?]"])          # decision 6: the label
        self.assertEqual(tr("HT68")[0], "[?]-JU")                       # decision 6: the label, not 'flour'
        self.assertEqual(tr("HT12")[16], "*560")                        # decision 4: a relabel keeps the site's gloss
        self.assertEqual(tr("PKZg22")[0], "wine")
        self.assertEqual(tr("KH85")[12], "*304-CYP")                    # a join takes the site's gloss of the pair
        self.assertEqual(tr("HT24a")[1], "KI-MA-RU")
        res = self.mod.translated_words_residue(self.base, self.layer, self.undo)
        self.assertEqual(res, self.data["translated_words"])
        self.assertEqual((res["n_out_of_step"], res["n_stale_in_place"]), (0, 0))
        self.assertEqual(res["relabels_keeping_the_site_gloss"], {"C": ["HT12", "HT132", "HTZd155", "PH3a"],
                                                                  "G3": ["KH103", "PEWs", "PEWy5"]})
        self.assertTrue(self.data["derive_glosses_equals_glosses"])

    def test_step_h_rows(self):
        """607 rows; R730's 716, less the 107 withheld marks and the 10 rows on tokens step G3 removes or rewrites
        (counted by record and token before H), plus the 8 rows on the tokens G3 splits or joins."""
        rows = [r for r in self.log.rows if r[1] == "H"]
        self.assertEqual(len(rows), 607)
        self.assertEqual(len(rows), self.prev732["corrections"]["H"])             # the manifest before R732
        self.assertEqual(len(self.log.held), 107)
        hr = self.mod.step_h_rows(self.pre_log.rows, self.log.rows, self.log.held)
        self.assertEqual((hr["r730_rows"], hr["gone"], hr["withheld"]), (716, 117, 107))
        self.assertTrue(hr["withheld_within_gone"])
        self.assertEqual([tuple(x) for x in hr["gone_by_g3"]], sorted(self.mod.H_ROWS_REWRITTEN_BY_G3))
        self.assertEqual([tuple(x) for x in hr["added_by_g3"]], sorted(self.mod.H_ROWS_NEW_FROM_G3))
        self.assertEqual(716 - 117 + len(self.mod.H_ROWS_NEW_FROM_G3), 607)
        for (rid, i), (tok, mark) in self.log.held.items():
            self.assertFalse(self.mod.eligible(rid, tok), (rid, tok))
            self.assertEqual(self.tw(rid)[i], tok, rid)                  # the withheld token stays unmarked
        labels = {}
        for tok, _ in self.log.held.values():
            labels[tok] = labels.get(tok, 0) + 1
        self.assertEqual({k: labels[k] for k in ("NI", "GRA", "OLE", "*22F", "*131C", "*559")},
                         {"NI": 27, "GRA": 15, "OLE": 14, "*22F": 7, "*131C": 5, "*559": 2})
        numbered = sum(v for k, v in labels.items() if k.startswith("*3") and 301 <= int(k[1:4]) <= 371)
        self.assertEqual(numbered, 27)                                   # A 301-371 standing alone
        self.assertEqual(self.data["step_h"]["rows"], json.loads(json.dumps(hr)))
        self.assertEqual(self.data["step_h"]["withheld"]["n"], 107)
        held = {(rid, tok) for (rid, _), (tok, _) in self.log.held.items()}
        self.assertLessEqual(set(self.mod.YOUNGER_BY_HAND) | set(self.mod.YOUNGER_NO_TABLE), held)
        wh = self.data["step_h"]["withheld"]
        if "in_younger_logogram_column" in wh:                # recorded where the local step H census was present
            self.assertEqual(wh["in_younger_logogram_column"], 106)
            self.assertEqual([(r["record"], r["label"]) for r in wh["rows"]
                              if not r["younger_column"].startswith("logogram")], list(self.mod.YOUNGER_NO_TABLE))
        for rid, tok in (("PH15b", "*357"), ("PH17a", "*359"), ("PH26", "*314")):
            self.assertTrue(self.mod.eligible(rid, tok))                 # the three word fragments stay marked
            self.assertFalse(self.mod.eligible("HT1", tok))
        self.assertFalse(self.mod.eligible("HT1", "NI") or self.mod.eligible("HT1", "GRA"))
        self.assertTrue(self.mod.eligible("HT1", "KU-*301") and self.mod.eligible("HT1", "JU"))
        self.assertFalse(self.mod.eligible("HT1", "OLE-JA"))

    def test_restoration_forms_and_inner_losses(self):
        forms = {(r[0], r[3]): (r[5], r[6]) for r in self.log.rows if r[1] == "H"
                 and r[6] in (self.mod.REF_EDGE, self.mod.REF_SPACE)}
        want = {("IOZa2", "token 4"): "JA-SA-SA-RA[-ME", ("IOZa2", "token 6"): "U-NA-KA-NA-]SI[",
                ("IOZa9", "token 0"): "JA-SA-SA[-RA-ME", ("IOZa9", "token 3"): "U-NA-KA[-NA-SI",
                ("IOZa14", "token 0"): "SI-]RU-TE", ("IOZa15", "token 2"): "SI-RU[-TE",
                ("IOZa16", "token 5"): "U-NA-RU-KA[-NA-SI", ("SYZa3", "token 0"): "A-TA-I-*301-WA[-JA",
                ("SYZa8", "token 0"): "A-TA-]I-*301-WA-JA", ("TLZa1", "token 9"): "I-PI-]NA-MA",
                ("TLZa1", "token 10"): "SI-RU[-TE", ("ZA11a", "token 0"): "DI-DI-KO-RA-ME[-]TA₂"}
        self.assertEqual({k: v[0] for k, v in forms.items()}, want)
        self.assertEqual(forms[("ZA11a", "token 0")][1], self.mod.REF_SPACE)
        self.assertEqual(sum(1 for v in forms.values() if v[1] == self.mod.REF_EDGE), 11)
        hc = self.r710.r730.step_h_census(self.log.rows)
        self.assertEqual(hc["n_logogram_rows"], 0)
        self.assertEqual(hc["inner_lost_sign_rows"], [f"{rid} token {i}: {self.tw(rid)[i]}"
                                                      for rid, i in self.mod.INNER_LOSSES])
        self.assertEqual(self.tw("PKZa12")[7], "]A-[?]-NE")
        self.assertEqual(self.tw("PKZa12")[9], "U-NA-RU-KA-[?]-JA-SI")
        with self.assertRaises(AssertionError):                   # the token must be the listed one
            self.mod.restored_form("IOZa2", 4, "JA-SA-SA-RA", self.layer["IOZa2"]["words"][4])

    def test_dividers(self):
        tw = self.tw
        self.assertEqual(tw("HT128a")[3:5], ["PA-RA", DIV])
        self.assertIn("\U00010634" + DIV + "\U00010639", self.layer["HT128a"]["transcription"])
        self.assertEqual(tw("HT123+124b")[22:26], [NL, DIV, NL, "KA-NA["])               # b.4 on its own token line
        self.assertIn("\U00010653\U0001062C" + DIV + "\U00010110", self.layer["HT123+124b"]["transcription"])  # b.3
        self.assertEqual(tw("HT33")[:4], [LAC, DIV, NL, "SA-RA₂"])
        self.assertEqual(tw("HTZd157+156")[:2], [DIV, "WI-JA-SU-MA-TI-TI"])
        self.assertEqual(tw("MA1a")[:3], ["*903-I-DU-WI", DIV, "*47"])
        self.assertEqual(tw("ZAZb3")[3:7], ["DI-DI-KA-SE", DIV, "A-SA-MU-NE", DIV])
        self.assertEqual(tw("PKZa12")[3:12], [NL, "]SI[", "]RA-ME[", NL, "]A-[?]-NE", DIV, "U-NA-RU-KA-[?]-JA-SI", DIV, NL])
        self.assertEqual(tw("HT37")[3:6], ["KA-KI", DIV, "SU["])
        self.assertEqual(tw("HT29")[3], "[?]")
        self.assertEqual(self.layer["HT29"]["translatedWords"][3], "[?]")
        self.assertEqual(tw("PH1a")[2], "[?]")
        h = self.layer["HT62+73"]
        self.assertEqual(h["transliteratedWords"][16:18], ["*28B-TI-[?]", "6"])
        self.assertEqual(h["transliteratedWords"][38:44], ["]KU[", NL, DIV, "1", NL, "PA-I-KI["])
        self.assertEqual(h["words"][40], DIV)
        self.assertIn(LAC + DIV + "\U00010107", h["transcription"])               # the lead's ruling b
        self.assertEqual(h["parsedInscription"], self.base["HT62+73"]["parsedInscription"])
        self.assertEqual(tw("HT93a")[38:40], ["O-TI-[?]", "3"])
        self.assertEqual(tw("PH(?)31a")[13:15], [NL, "]NE"])
        self.assertEqual(content(self.layer["HTW231c"]), self.base["HTW231c"])      # the lead's ruling a
        self.assertEqual(self.layer["HTW231c"]["r710"]["corrections"], ["A", "T", "G3"])

    def test_corners_complex_signs_and_fragments(self):
        tw, tr = self.tw, lambda rid: self.layer[rid]["translatedWords"]  # noqa: E731
        self.assertEqual(tw("PKZa16"), ["]TO-SA", DIV, NL, "PU₂-RE-JA["])
        self.assertEqual(tr("PKZa16")[3], "PU₂")
        p = self.layer["PKZa11"]
        self.assertEqual(p["transliteratedWords"][2:5], ["A-DI-KI-TE-TE-[?]-[?]-RE", DIV, NL])   # decision 5
        self.assertEqual(p["words"][2][-3:], LAC + LAC + "\U00010619")
        self.assertEqual(p["translatedWords"][2], "from Dikte")
        self.assertEqual(p["transcription"], self.base["PKZa11"]["transcription"])         # the physical break stays
        self.assertEqual((tw("KH85")[12], self.layer["KH85"]["words"][12]),
                         ("*304+CYP", LAC + "\U00010658" + LAC + LAC + "\U00010657" + LAC))
        self.assertEqual(tw("HT24a")[:3], ["KU-PA₃-RI-JA", "KI+*559", NL])                 # decision 3
        self.assertEqual(tw("HT24a")[18], "*559")                                           # withheld on the wide line
        self.assertEqual(tw("KH103")[3], "OLE+JA")
        self.assertEqual(tw("KH103")[6], "OLE+TA")
        self.assertEqual(tw("PEWs")[0], "GRA+TI+E")
        self.assertEqual(tw("PEWy5")[0], "OLE+*307")
        for rid in ("KH103", "PEWs", "PEWy5"):
            self.assertEqual(self.layer[rid]["words"], self.base[rid]["words"], rid)     # the stored glyphs stay
            self.assertEqual(tr(rid), self.base[rid]["translatedWords"], rid)
        self.assertEqual(tw("KNZb35")[:3], ["]JA[", "]DI[", "]WI["])
        self.assertEqual(tw("KNZf31")[:2], ["]SI[", "]SI-ZA-NE-*310"])
        self.assertEqual(tw("PKZa8")[8:12], ["JA-SA[", "]U-NA-KA-NA-SI[", NL, "I-PI["])
        self.assertEqual(tr("PKZa8")[9], "requesting")
        for rid in ("KNZb35", "KNZf31", "PKZa8"):                       # the transcription keeps the site's text
            self.assertEqual(self.layer[rid]["transcription"], self.base[rid]["transcription"], rid)
        for rid in ("KNZb35", "PKZa8"):                                  # parsedInscription equals the glyph tokens
            self.assertEqual("".join(self.layer[rid]["words"]), self.layer[rid]["parsedInscription"], rid)
        self.assertEqual((tw("IOZa11")[0], tr("IOZa11")[0]), ("NA-[?]-DA-DA-[?]", "NA-[?]-DA-DA-[?]"))
        self.assertEqual((tw("PLZf1")[12:14], tr("PLZf1")[13]), ([LAC, "[?]-I-[?]"], "I"))
        for rid, toks in self.mod.GORILA_NUMBERS.items():
            if rid == "source":
                continue
            for locus in toks:
                t = tw(rid)[int(locus.split()[1])]
                self.assertTrue("+" in t or t.startswith("*"), (rid, locus, t))

    def test_g3_glosses_follow_the_rule(self):
        """Every translatedWords token of a G3 record (dividers and line breaks aside) is its label (step H's marks
        undone), a site gloss of that label, or a gloss on R730's layer at one of the token's provenance() indices. In
        step T's records the reference is R730's glosses as step T leaves them, the state G3 starts from (R730's own
        are out of step there). Only the two join glosses the evidence names stand outside the rule."""
        site = collections.defaultdict(set)
        for rec in self.base.values():
            tw, tr = rec.get("transliteratedWords") or [], rec.get("translatedWords") or []
            if len(tw) == len(tr):
                for t, g in zip(tw, tr):
                    site[t].add(g)
        allowed = {("KH85", 12): "*304-CYP", ("HT24a", 1): "KI-MA-RU"}   # the site's glosses of the joined pair
        outside, n = {}, 0
        for rid in sorted(self.mod.TEXT):
            labels = self.mod.without_h(rid, self.layer[rid], self.undo)["transliteratedWords"]
            ref = copy.deepcopy(self.pre[rid])
            if rid in self.mod.GLOSSES:
                self.mod.apply_glosses(rid, ref)
            prov = self.mod.provenance(rid, len(self.pre[rid]["transliteratedWords"]))
            trw = self.layer[rid]["translatedWords"]
            self.assertEqual(len(prov), len(trw), rid)
            for i, (t, g) in enumerate(zip(labels, trw)):
                if t in (DIV, NL):
                    continue
                n += 1
                if not (g == t or g in site.get(t, ()) or g in {ref["translatedWords"][j] for j in prov[i]}):
                    outside[(rid, i)] = g
        self.assertEqual(outside, allowed)
        self.assertEqual(n, 317)                                     # the tokens of the 26 G3 records checked

    def test_open_variants_updates_and_flag(self):
        ann = {rid: rec["r710"] for rid, rec in self.layer.items() if "r710" in rec}
        n = 0
        for rid, vs in self.mod.OPEN_VARIANTS.items():
            for v in vs:
                hit = [x for x in ann[rid]["open_variants"] if {k: x.get(k) for k in v if k != "layer"} ==
                       {k: v[k] for k in v if k != "layer"}]
                self.assertEqual(len(hit), 1, rid)
                if "layer" in v:
                    self.assertEqual((hit[0]["layer"]["round"], hit[0]["layer"]["reading"]),
                                     ("R731", " ".join(v["layer"]["reading"])))
                n += 1
        self.assertEqual((n, len(self.mod.OPEN_VARIANTS)), (28, 26))
        ht27 = [x for x in ann["HT27b"]["open_variants"] if x["source"].startswith("R730:")]
        self.assertEqual(len(ht27), 1)
        self.assertNotIn("layer", ht27[0])                               # step H no longer marks GRA
        self.assertTrue(ht27[0]["note"].startswith("R731: step H marks syllabic tokens only"))
        for rid in ("HT33", "HT24a"):
            notes = [x["note"] for x in ann[rid]["open_variants"] if x["source"].startswith("R730:") and "note" in x]
            self.assertEqual(len(notes), 1, rid)
        for rid, u in self.mod.RESOLUTION_UPDATES.items():
            res = [x["resolution"] for x in ann[rid]["resolved_variants"] if x["resolution"]["decision"] == u["decision"]]
            self.assertEqual([r["translatedWords"] for r in res], [u["translatedWords"]], rid)
            self.assertEqual(res[0]["round"], "R729", rid)              # R729's resolution stays R729's
        self.assertEqual(ann["KNZg57a"]["flags"], self.mod.FLAGS["KNZg57a"])
        manifest = self.prev732                                         # the manifest as R731 left it, before R732
        self.assertEqual((manifest["open_variant_records"], manifest["open_variants"],
                          manifest["resolved_variant_records"]), (70, 77, 7))
        self.assertEqual(manifest["open_variants"], sum(len(a.get("open_variants", [])) for a in ann.values()))
        self.assertEqual(sorted(rid for rid, a in ann.items() if a.get("flags")), ["KNZg57a", "KNZg57b", "MIZb3", "ZAWc2"])
        dropped = [r for r in self.pre if "r710" in self.pre[r] and "r710" not in self.layer[r]]
        self.assertEqual(len(dropped), 30)                               # their only rows were withheld step H rows
        for rid in dropped:
            self.assertEqual(self.layer[rid], self.base[rid], rid)

    def test_inherited_annotations_carry_over_unchanged(self):
        """R731's own variants and flag come last in each record; with them set aside, every record's open variants,
        resolutions and flags are R730's (build(with_r731=False)), except the entries LAYER_UPDATES and
        RESOLUTION_UPDATES name, which change exactly as declared."""
        own_v = {rid: len(vs) for rid, vs in self.mod.OPEN_VARIANTS.items()}
        own_f = {rid: len(fl) for rid, fl in self.mod.FLAGS.items()}
        updates = collections.defaultdict(list)
        for u in self.mod.LAYER_UPDATES:
            updates[u["record"]].append(u)
        n_layer = n_res = 0
        for rid in sorted(self.layer):
            new, old = self.layer[rid].get("r710") or {}, self.pre[rid].get("r710") or {}
            ov, fl = list(new.get("open_variants", [])), list(new.get("flags", []))
            k, kf = len(ov) - own_v.get(rid, 0), len(fl) - own_f.get(rid, 0)
            mine = self.mod.OPEN_VARIANTS.get(rid, [])
            self.assertEqual([{key: x.get(key) for key in v if key != "layer"} for x, v in zip(ov[k:], mine)],
                             [{key: v[key] for key in v if key != "layer"} for v in mine], rid)
            self.assertEqual(fl[kf:], self.mod.FLAGS.get(rid, []), rid)
            want = copy.deepcopy(old.get("open_variants", []))
            for u in updates.get(rid, []):
                m = u["match"]
                hits = [x for x in want if x.get("locus") == m["locus"] and x.get("source", "").startswith(
                    m["source_prefix"]) and ("layer_reading" not in m or x.get("layer", {}).get("reading") ==
                                             m["layer_reading"])]
                self.assertEqual(len(hits), 1, (rid, m))
                if u.get("pop"):
                    hits[0].pop(u["pop"])
                hits[0]["note"] = u["note"]
                n_layer += 1
            want_res = copy.deepcopy(old.get("resolved_variants", []))
            if rid in self.mod.RESOLUTION_UPDATES:
                u = self.mod.RESOLUTION_UPDATES[rid]
                hits = [x for x in want_res if x["resolution"]["decision"] == u["decision"]
                        and x["resolution"]["round"] == "R729"]
                self.assertEqual(len(hits), 1, rid)
                hits[0]["resolution"]["translatedWords"] = u["translatedWords"]
                n_res += 1
            self.assertEqual(ov[:k], want, rid)
            self.assertEqual(new.get("resolved_variants", []), want_res, rid)
            self.assertEqual(fl[:kf], old.get("flags", []), rid)
        self.assertEqual((n_layer, n_res), (len(self.mod.LAYER_UPDATES), len(self.mod.RESOLUTION_UPDATES)))

    def test_annotation_guards_raise(self):
        """R731's pass re-checks the inherited annotations: a broken one, an unchanged legacy text or a held mark that
        is not there raises."""
        snap, snap_log = copy.deepcopy(self.pre), self.pre_log
        inherited_v = {rid: [{k: v for k, v in x.items()} for x in rec["r710"].get("open_variants", [])]
                       for rid, rec in snap.items() if rec.get("r710", {}).get("open_variants")}
        inherited_r = {rid: rec["r710"]["resolved_variants"] for rid, rec in snap.items()
                       if rec.get("r710", {}).get("resolved_variants")}
        inherited_f = {rid: rec["r710"]["flags"] for rid, rec in snap.items() if rec.get("r710", {}).get("flags")}
        dec = self.r710.r654d.DECISIONS
        out = self.mod.annotate(self.layer, inherited_v, inherited_r, inherited_f, self.log.rows, self.log.held, dec,
                                r729=self.r710.r729, r730=self.r710.r730)
        self.assertEqual(out[0], {rid: rec["r710"]["open_variants"] for rid, rec in self.layer.items()
                                  if "open_variants" in rec.get("r710", {})})
        broken = copy.deepcopy(inherited_v)
        pe2 = [x for x in broken["PE2"] if "layer" in x]
        pe2[0]["layer"]["reading"] = "RU-PI-[?]-*305"                   # an inherited reading the layer lacks
        with self.assertRaises(AssertionError):
            self.mod.annotate(self.layer, broken, inherited_r, inherited_f, self.log.rows, self.log.held, dec,
                              r729=self.r710.r729, r730=self.r710.r730)
        held = {k: v for k, v in self.log.held.items() if k != ("HT27b", 36)}
        with self.assertRaises(AssertionError):                   # HT 27b's note relies on the withheld ]GRA
            self.mod.annotate(self.layer, inherited_v, inherited_r, inherited_f, self.log.rows, held, dec,
                              r729=self.r710.r729, r730=self.r710.r730)
        saved = self.mod.RESOLUTION_UPDATES["HT107"]["translatedWords"]
        self.mod.RESOLUTION_UPDATES["HT107"]["translatedWords"] = "in step since R731's step T: '84' for 86"
        try:
            with self.assertRaises(AssertionError):
                self.mod.annotate(self.layer, inherited_v, inherited_r, inherited_f, self.log.rows, self.log.held, dec,
                                  r729=self.r710.r729, r730=self.r710.r730)
        finally:
            self.mod.RESOLUTION_UPDATES["HT107"]["translatedWords"] = saved

    def test_labels_contradict_no_stored_glyph(self):
        self.assertEqual(self.r710.r709.label_glyph_errata(self.layer), [])
        stripped = {rid: {**rec, "transliteratedWords": self.mod.without_h(rid, rec, self.undo)["transliteratedWords"]}
                    for rid, rec in self.layer.items()}
        self.assertEqual(self.r710.r709.label_glyph_errata(stripped), [])

    def test_recorded_build_check_and_census(self):
        chk = self.data["build_check"]
        self.assertIsNotNone(chk)
        self.assertEqual(self.data["build_sha256"], self.mod.BUILD_SHA256)
        self.assertEqual(sorted(chk["text"]), sorted(set(self.mod.GLOSSES) | set(self.mod.TEXT)))
        self.assertEqual(chk["unexplained"], [])
        self.assertEqual(chk["equal_to_build"], self.mod.T_G3_EQUAL_TO_BUILD)
        self.assertTrue(chk["other_fields_as_recorded"])
        self.assertEqual(chk["other_fields_moved_by_the_build"], self.mod.OUTSIDE)
        cen = self.data["census"]
        self.assertEqual(cen["unexplained"], [])
        self.assertEqual(len(cen["differs"]) + cen["equal_to_build"], len(self.base))
        for rid in self.mod.NOTES["R731 vs PR #14"]["records"]:          # each listed record differs from the build
            self.assertIn(rid, cen["differs"], rid)
            self.assertIn("R731 vs PR #14", cen["differs"][rid]["explained_by"], rid)
        cs = self.data["complex_sign_census"]
        self.assertEqual(cs["attestations"], 443)
        self.assertTrue(cs["remaining_are_sign_groups"])
        self.assertEqual(sorted({e for v in cs["words_after"].values() for e in v}), ["HT34 SI-*516 (A 516)"])

    def test_against_the_build_where_present(self):
        if not self.mod.BUILD.exists():
            self.skipTest("the PR build is a local copy (set LINA_PR14_BUILD)")
        self.assertEqual(hashlib.sha256(self.mod.BUILD.read_bytes()).hexdigest(), self.mod.BUILD_SHA256)
        build = self.mod.read_build(self.mod.BUILD)
        notes = {**{f"R729 {k}": v for k, v in self.r710.r729.NOTES.items()},
                 **{f"R730 {k}": v for k, v in self.r710.r730.NOTES.items()}, **self.mod.NOTES}
        self.assertEqual(self.mod.build_check(self.layer, build, self.undo, notes), self.data["build_check"])
        self.assertEqual(self.mod.census(self.base, build, self.layer, self.undo, notes), self.data["census"])

    def test_complex_sign_census_where_present(self):
        if not self.mod.CENSUS_TSV.exists():
            self.skipTest("the printed census is a local transcription of GORILA V's index (set LINA_R730_CENSUS)")
        with self.mod.CENSUS_TSV.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        pre729 = self.r710.build(with_r730=False)[1]
        cs = self.mod.complex_sign_census(pre729, self.pre, self.layer, rows, self.r710.r730)
        cs["input_sha256"] = self.mod.text_sha(self.mod.CENSUS_TSV)
        self.assertEqual(json.loads(json.dumps(cs)), self.data["complex_sign_census"])

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["input_hashes"]["r731_module"],          # the report is the module's current output
                         self.mod.text_sha(ROOT / "analysis" / "r731_open_leads_errata.py"))
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"            # R731's layer, rebuilt
        self.assertEqual(self.data["layer"]["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual(self.data["layer"]["sha256"], self.prev732["sha256"])         # committed until R732
        self.assertTrue(self.data["layer"]["committed"])
        self.assertEqual(json.loads(json.dumps(self.mod.TEXT, ensure_ascii=False)), self.data["text"])
        self.assertEqual(json.loads(json.dumps(self.mod.GLOSSES, ensure_ascii=False)), self.data["glosses"])
        self.assertEqual(self.manifest["inputs"]["r731_module"],
                         self.r710.text_sha256(ROOT / "analysis" / "r731_open_leads_errata.py"))


if __name__ == "__main__":
    unittest.main()
