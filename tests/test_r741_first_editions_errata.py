"""R741: the first editions newly read, step G10 as data (revision 1, after the round's data review).
build(with_r741=False) is R740's layer and change log byte for byte; each record's edits name the tokens and fragments
they expect, and a broken record raises (a gloss edit guards its label and glyph; the move of PE Zg 5's text to PE Wy 5
reads its tokens from the source record, asserts them and the equal glyph strings); a wrong list of earlier steps stops
the build; step G10 moves exactly DRA Zg 1, LACH Za 1, PE Wy 5, PE Zb 7, PE Zg 5, PE Zg 6, THE Zb 15 and THE Zb 5, each
field as the table gives it (PE Zg 6 gains its dividers and a lost line, HT 96a's form); step H loses its row on DRA Zg
1 and gains none, the same marks withheld; the inherited annotations are R740's except that four variants are resolved,
one is replaced in place (MA Zb 15), one moves with the text (R734's, PE Zg 5 to PE Wy 5, its note extended), one gains
a note (HT 97b), one flag is withdrawn (MA Zb 15) and eleven flag texts are replaced in place (THE Zb 7's and PE Wy 5's
with another kind); R741's four variants and PE Zg 5's duplicate flag are where the tables put them; the annotation
guards raise; the censuses are the report's; R739's census moves the rows of CENSUS_MOVES and no other; Del Freo and
Zurbach's list moves exactly the row THE fr. vase; the layer differs from PR #14's final build in R740's records and in
five of step G10's; the numbers that the texts state about R740's layer hold (step M's 53 supports, 19 of 26 Zg records
with 'Stone object', the three W records with 'Tablet', the records that end with a lost line); the round's local
sources are the pinned files (where LINA_R741_INPUTS holds them), the two visits' logs among them, which give the
counts of OUTWARD; OUTWARD divides step G10's changes between what the pull request's commit 27 holds and what was not
sent; the readers of support or context are counted among the scripts of R740's adoption; the report records the module
it was made from, with FIRST_CHAIN and OUTWARD.

Since R742 the layer has moved on: the tests rebuild R741's layer with build(with_r742=False) and read the manifest's
values as R741 left them from R741_MANIFEST (the manifest committed with R741 at 8202301; its flags are those of
R741's layer)."""
import collections
import copy
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r741" / "first_editions_errata.json"
R740_REPORT = ROOT / "reports" / "r740" / "younger_later_text_errata.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"
NL, DIV, LAC, RULE = "\n", "\U00010101", "\U0001076B", "—"
R740_LAYER = "48ddd0cb1e95c6ab01281137d58d7b84521dcad5812358c1643b2d7b7de90f0e"
R740_LOG = "77b8aa796f5002fb979aa039084bf37d54843857bd0eeeac082cce014ebf0846"
G10_RECORDS = ["DRAZg1", "LACHZa1", "PEWy5", "PEZb7", "PEZg5", "PEZg6", "THEZb15", "THEZb5"]
R741_LAYER = "c0fa041d9d6bfea04749e26cd6385b00ca1ae1f4bf97a1332ae0d9b07241efd1"
R741_LOG = "193313f3682ae4d4248ec36b635ba93f1725c8df856487bc0d35f14672dc66d8"
R741_MANIFEST = {                       # the manifest's values as R741 left them (R742 moved the layer on)
    "outputs": {"linear_a_current.json": R741_LAYER, "changelog.tsv": R741_LOG},
    "changed_records": 465,
    "corrections": {"A": 69, "B": 6, "B2": 4, "C": 10, "D": 1, "E": 13, "F": 17, "G": 21, "G10": 14, "G2": 95, "G3": 46,
                    "G4": 200, "G5": 24, "G6": 18, "G7": 2, "G8": 4, "G9": 9, "H": 607, "M": 53, "T": 72},
    "open_variant_records": 157, "open_variants": 208, "resolved_variant_records": 17}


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


class R741FirstEditionsErrata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r710 = _load("r710_for_r741_test", "analysis/r710_current_corpus.py")
        cls.mod = cls.r710.r741
        cls.r740 = cls.r710.r740
        cls.base, cls.layer, cls.log, *_ = cls.r710.build(with_r742=False)        # R741's layer (R742 came later)
        cls.pre, cls.pre_log = cls.r710.build(with_r741=False)[1:3]                # R740's layer
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.r740_data = json.loads(R740_REPORT.read_text(encoding="utf-8"))
        cls.manifest = {**R741_MANIFEST, "flags": {rid: rec["r710"]["flags"] for rid, rec in cls.layer.items()
                                                 if rec.get("r710", {}).get("flags")}}    # as R741 left it
        cls.manifest_now = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.kw = dict(r729=cls.r710.r729, r730=cls.r710.r730, r731=cls.r710.r731, r732=cls.r710.r732,
                      r734=cls.r710.r734, r735=cls.r710.r735, r737=cls.r710.r737, r738=cls.r710.r738,
                      r740=cls.r710.r740)

    def test_r740_layer_rebuilds_byte_for_byte(self):
        text = json.dumps(self.pre, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), R740_LAYER)
        self.assertEqual(hashlib.sha256(log_text(self.pre_log.rows).encode("utf-8")).hexdigest(), R740_LOG)
        self.assertEqual(self.r740_data["layer"]["sha256"], R740_LAYER)            # R740's own report
        self.assertEqual((self.data["layer"]["r740_sha256"], self.mod.PRE_R741_SHA256), (R740_LAYER, R740_LAYER))
        self.assertEqual((self.data["layer"]["r740_changelog_sha256"], self.mod.PRE_R741_LOG_SHA256),
                         (R740_LOG, R740_LOG))
        self.assertEqual(len(self.pre_log.held), 111)
        with self.assertRaises(ValueError):                     # R741 is defined on top of R740
            self.r710.build(with_r740=False, with_r741=True)

    def test_the_edits_name_the_tokens_and_fragments_they_expect(self):
        m = self.mod
        self.assertEqual(sorted(m.TEXT), G10_RECORDS)
        self.assertEqual({rid: s["after_steps"] for rid, s in m.TEXT.items()},
                         {"DRAZg1": [], "LACHZa1": ["G9"], "PEWy5": ["G3", "G5"], "PEZb7": [], "PEZg5": [],
                          "PEZg6": ["A", "T"], "THEZb15": [], "THEZb5": []})
        for rid in ("DRAZg1", "PEZb7", "PEZg5", "THEZb15", "THEZb5"):     # no earlier step: the baseline's text
            self.assertEqual(m.record_guards(rid, self.base[rid]), [], rid)
        self.assertTrue(m.record_guards("DRAZg1", self.pre["DRAZg1"]))   # step H's DA-DU-*301[: not G10's input
        self.assertTrue(m.record_guards("LACHZa1", self.layer["LACHZa1"]))  # the gloss is MI already
        broken = json.loads(json.dumps(self.base["THEZb5"]))
        broken["transliteratedWords"][0] = "SE"                       # the gloss edit guards its label
        self.assertEqual(m.record_guards("THEZb5", broken), ["THEZb5.transliteratedWords[0] is not 'JE'"])
        broken["transliteratedWords"][0], broken["words"][0] = "JE", "\U00010608"
        self.assertEqual(m.record_guards("THEZb5", broken), ["THEZb5.words[0] is not '\U00010627'"])
        # the move: PE Wy 5 reads PE Zg 5's tokens from the corpus, asserts them and the equal glyph strings
        self.assertEqual(m.record_guards("PEWy5", self.pre["PEWy5"], self.pre), [])
        self.assertIn("is not given", m.record_guards("PEWy5", self.pre["PEWy5"])[0])
        self.assertIn("are not the expected ones", m.record_guards("PEWy5", self.pre["PEWy5"], self.layer)[0])
        self.assertIn("are not empty", m.record_guards("PEWy5", self.layer["PEWy5"], self.pre)[0])
        src = dict(self.pre)
        src["PEZg5"] = json.loads(json.dumps(self.pre["PEZg5"]))
        src["PEZg5"]["parsedInscription"] += LAC
        self.assertIn("glyph strings", m.record_guards("PEWy5", self.pre["PEWy5"], src)[0])
        src["PEZg5"] = json.loads(json.dumps(self.pre["PEZg5"]))
        src["PEZg5"]["translatedWords"][0] = "oil"
        self.assertIn("are not the expected ones", m.record_guards("PEWy5", self.pre["PEWy5"], src)[0])
        self.assertEqual(m.PE_TOKENS, list(zip(*[self.pre["PEZg5"][f] for f in m.LISTS])))   # the assertion holds
        broken = json.loads(json.dumps(self.base["PEZb7"]))
        broken["transliteratedWords"][2] = "JA-WA-PI-A"
        with self.assertRaises(AssertionError) as cm:
            m.apply_record("PEZb7", broken)
        self.assertIn("expected ['JA-WA-PI', '1']", str(cm.exception))
        done = json.loads(json.dumps(self.layer["THEZb15"]))          # the edit does not run twice
        with self.assertRaises(AssertionError):
            m.apply_record("THEZb15", done)
        broken = json.loads(json.dumps(self.base["DRAZg1"]))
        broken["words"].append(DIV)                               # one more glyph token, in two lists only
        broken["transliteratedWords"].append(DIV)
        with self.assertRaises(AssertionError) as cm:
            m.apply_record("DRAZg1", broken)
        self.assertIn("out of step", str(cm.exception))
        broken = json.loads(json.dumps(self.base["THEZb15"]))
        broken["parsedInscription"] += broken["parsedInscription"]  # the fragment twice
        with self.assertRaises(AssertionError) as cm:
            m.apply_record("THEZb15", broken)
        self.assertIn("occurs 2 times", str(cm.exception))

    def test_a_wrong_after_steps_stops_the_build(self):
        r710 = _load("r710_for_r741_after_steps_test", "analysis/r710_current_corpus.py")
        for rid, wrong in (("LACHZa1", []), ("PEZg6", ["A"]), ("DRAZg1", ["H"]), ("PEWy5", ["G3"]), ("THEZb5", ["G"])):
            spec = r710.r741.TEXT[rid]
            saved, spec["after_steps"] = spec["after_steps"], wrong
            try:
                with self.assertRaises(AssertionError) as cm:
                    r710.build()
            finally:
                spec["after_steps"] = saved
            self.assertIn("earlier steps", str(cm.exception), (rid, wrong))

    def test_step_g10_moves_exactly_its_records(self):
        changed = {r for r in self.layer if content(self.layer[r]) != content(self.pre[r])}
        self.assertEqual(sorted(changed), G10_RECORDS)
        rows = [r for r in self.log.rows if r[1] == "G10"]
        self.assertEqual((len(rows), self.manifest["corrections"]["G10"]), (14, 14))
        self.assertEqual([list(r) for r in rows], self.data["g10_rows"])
        pis = "parsedInscription, transcription"
        self.assertEqual([(r[0], r[2], r[3]) for r in rows], [
            ("DRAZg1", "unread_signs_as_the_cited_edition", "words, transliteratedWords token 0"),
            ("DRAZg1", "unread_signs_as_the_cited_edition", pis),
            ("LACHZa1", "gloss_as_the_reading", "translatedWords token 0"),
            ("PEWy5", "text_from_the_duplicate_record", "tokens 0-3"),
            ("PEWy5", "support_metadata", "support"),
            ("PEZb7", "sign_and_unread_sign_as_both_editions", "tokens 2-3"),
            ("PEZb7", "sign_and_unread_sign_as_both_editions", pis),
            ("PEZg5", "duplicate_record_emptied", "tokens 0-3"),
            ("PEZg6", "dividers_and_lost_line_as_both_editions", "tokens 0-6"),
            ("PEZg6", "dividers_and_lost_line_as_both_editions", pis),
            ("PEZg6", "dividers_and_lost_line_as_both_editions", pis),
            ("THEZb15", "signs_as_the_cited_edition", "token 0"),
            ("THEZb15", "signs_as_the_cited_edition", pis),
            ("THEZb5", "gloss_as_the_reading", "translatedWords token 0")])
        self.assertEqual([(r[4], r[5]) for r in rows if r[0] in ("PEWy5", "PEZg5")],
                         [("", "OLE *307 1 ¹⁄₂"), ("Tablet", "Nodule"), ("OLE *307 1 ¹⁄₂", "")])
        self.assertEqual([r[2] for r in self.pre_log.rows if r[0] == "PEWy5" and r[1] == "G5"],
                         ["duplicate_record_emptied"])                  # R734's kind, which PE Zg 5's row takes
        self.assertEqual({r[6] for r in rows}, {s["ref"] for s in self.mod.TEXT.values()}
                         | {m[4] for s in self.mod.TEXT.values() for m in s.get("metadata", [])})
        self.assertEqual([r for r, rec in self.layer.items() if not self.mod.in_step(rec)], [])
        self.assertEqual(self.data["g10_records"], {rid: {f: self.layer[rid].get(f) for f in self.mod.TEXT_FIELDS}
                                                    for rid in G10_RECORDS})
        self.assertEqual({rid: self.layer[rid]["r710"]["corrections"] for rid in self.mod.TEXT},
                         {"DRAZg1": ["G10"], "LACHZa1": ["G9", "G10", "H"], "PEWy5": ["G3", "G5", "G10"],
                          "PEZb7": ["G10", "H"], "PEZg5": ["G10"], "PEZg6": ["A", "T", "G10"], "THEZb15": ["G10"],
                          "THEZb5": ["G10"]})
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)), (1285, 465))
        self.assertEqual(dict(collections.Counter(r[1] for r in self.log.rows)), self.manifest["corrections"])
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)),          # R741's layer, rebuilt
                         (sum(self.manifest["corrections"].values()), self.manifest["changed_records"]))
        self.assertEqual(self.data["corrections"], {"r740": [1272, 462], "r741": [1285, 465]})
        (sup,) = [r for r in rows if r[2] == "support_metadata"]
        self.assertEqual(list(sup[:6]), ["PEWy5", "G10", "support_metadata", "support", "Tablet", "Nodule"])
        self.assertEqual(sup[6], self.mod._PE_SUPPORT_REF)
        self.assertEqual({r[2] for r in self.pre_log.rows if r[1] == "M"}, {"support_metadata"})   # step M's kind
        r735 = self.r710.r735
        edit = self.mod.g10_edit(self.pre, self.layer, r735.h_undo(self.pre_log.rows), r735.h_undo(self.log.rows))
        self.assertTrue(edit["holds"])
        lists, strings = ["words", "transliteratedWords"], ["parsedInscription", "transcription"]
        self.assertEqual({rid: e["fields_that_stay"] for rid, e in edit["edits"].items()},
                         {"DRAZg1": ["translatedWords"], "LACHZa1": lists + strings, "PEWy5": strings,
                          "PEZb7": [], "PEZg5": strings, "PEZg6": [], "THEZb15": [], "THEZb5": lists + strings})
        self.assertEqual({rid: e["lengths"] for rid, e in edit["edits"].items()},
                         {"DRAZg1": [1, 1], "LACHZa1": [6, 6], "PEWy5": [0, 4], "PEZb7": [4, 4], "PEZg5": [4, 0],
                          "PEZg6": [7, 11], "THEZb15": [2, 2], "THEZb5": [1, 1]})
        self.assertEqual(json.loads(json.dumps(edit)), self.data["g10_edit"])

    def test_the_eight_records(self):
        """The eight records' text on the new layer, after steps G10 and H, as the revision gives it."""
        L, P = self.layer, self.pre
        dra = L["DRAZg1"]
        self.assertEqual((dra["transliteratedWords"], dra["translatedWords"]), (["DA-DU-*301-[?]-[?]"], ["DA-DU-*301"]))
        self.assertEqual(cps(dra["words"][0]), "10600 1062C 10655 1076B 1076B")
        for f in self.mod.STRINGS:
            self.assertEqual((dra[f], P["DRAZg1"][f] + LAC), (dra["words"][0], dra["words"][0]), f)
        for rid, i in (("ZA6a", 33), ("IOZa11", 4)):                  # a word with a lost sign keeps the readable gloss
            self.assertEqual(L[rid]["translatedWords"][i], L[rid]["transliteratedWords"][i].replace("-[?]", ""), rid)
        la = L["LACHZa1"]
        self.assertEqual(la["translatedWords"], ["MI", DIV, "RI-DA-U", DIV, "SE", "³⁄₄"])
        self.assertEqual(P["LACHZa1"]["translatedWords"][0], "liquid?")
        for rid, tok in (("HT135a", "]MI"), ("HT113ter", "]MI["), ("KH9", "MI["), ("ZA20", "]MI[")):   # not examined
            self.assertEqual(L[rid]["translatedWords"][L[rid]["transliteratedWords"].index(tok)], "liquid?", rid)
        for rid, tok, gloss in (("PEZb7", "]A", "A"), ("THEZb1", "]SI-NI[", "SI-NI"),
                                ("PKZa27", "U-NA-KA[", "U-NA-KA")):
            self.assertEqual(L[rid]["translatedWords"][L[rid]["transliteratedWords"].index(tok)], gloss, rid)
        pe7 = L["PEZb7"]
        self.assertEqual(pe7["transliteratedWords"], ["]A", NL, "JA-WA-VIR+[?]", "[?]"])
        self.assertEqual(pe7["translatedWords"], ["A", NL, "JA-WA-VIR+[?]", "[?]"])
        self.assertEqual([cps(x) for x in pe7["words"]], ["1076B 10607", "A", "10631 1062E 10647", "1076B"])
        for f in self.mod.STRINGS:
            self.assertEqual(cps(pe7[f]), "1076B 10607 A 10631 1062E 10647 1076B", f)
        vir = [t for r in L.values() for g, t in zip(r.get("words") or [], r.get("transliteratedWords") or [])
               if "\U00010647" in g]
        self.assertTrue(vir and all("VIR+[?]" in t for t in vir))        # the label of A 100/102 in every token
        self.assertEqual((L["KNWa51"]["transliteratedWords"], L["KNWa51"]["translatedWords"], L["KNWa51"]["words"]),
                         (["[?]"], ["[?]"], [LAC]))                        # an unread sign: KN Wa 51 since step G5
        pe6 = L["PEZg6"]
        self.assertEqual(pe6["transliteratedWords"],
                         ["I-NA-[?]-TE", DIV, NL, RULE, NL, "TA-NA-MA-JE", DIV, NL, RULE, NL, LAC])
        self.assertEqual(pe6["translatedWords"], pe6["transliteratedWords"])
        self.assertEqual([pe6[f][-1] for f in self.mod.LISTS], [L["HT96a"][f][-1] for f in self.mod.LISTS])
        self.assertEqual(L["HT96a"]["transliteratedWords"][-3:], [RULE, NL, LAC])   # a lost line after a ruling
        for f in self.mod.STRINGS:
            self.assertEqual(pe6[f].replace(DIV + NL, NL), P["PEZg6"][f] + NL + LAC, f)
            self.assertEqual(pe6[f].count(NL + RULE), 2, f)                   # the two rulings stay
        the = L["THEZb15"]
        self.assertEqual((the["transliteratedWords"], the["translatedWords"]), (["SE-*332", "2"], ["SE-*332", "2"]))
        self.assertEqual([cps(x) for x in the["words"]], ["10608 10678", "10108"])
        self.assertEqual(L["HT97b"]["words"][1], the["words"][0][1])            # the glyph of HT 97b's *332
        th5 = L["THEZb5"]
        self.assertEqual((th5["words"], th5["transliteratedWords"], th5["translatedWords"]), (["\U00010627"], ["JE"],
                                                                                              ["JE"]))
        self.assertEqual(P["THEZb5"]["translatedWords"], ["3/4"])
        self.assertEqual([(L[r]["transliteratedWords"][i], L[r]["translatedWords"][i]) for r, i in (("KH1", 0),
                                                                                                    ("KH50", 5))],
                         [("]JE", "3/4"), ("]JE", "3/4")])                     # the other lone JE: not examined
        wy, zg = L["PEWy5"], L["PEZg5"]
        self.assertEqual(wy["transliteratedWords"], ["OLE", "*307", "1", "¹⁄₂"])
        self.assertEqual(wy["translatedWords"], ["olive oil", "*307", "1", "¹⁄₂"])
        self.assertEqual([cps(x) for x in wy["words"]], ["10656", "1065B", "10107", "10746"])
        for f in self.mod.LISTS:
            self.assertEqual((wy[f], zg[f]), (P["PEZg5"][f], []), f)
        for f in self.mod.STRINGS:
            self.assertEqual((wy[f], zg[f], P["PEWy5"][f]), (P["PEZg5"][f],) * 3, f)
        self.assertEqual((P["PEWy5"]["support"], wy["support"], zg["support"]), ("Tablet", "Nodule", "Stone object"))
        for f in ("context", "site", "names"):              # no other metadata field changes; no context carried over
            self.assertEqual((wy.get(f), zg.get(f)), (P["PEWy5"].get(f), P["PEZg5"].get(f)), f)
        others = {r: [k for k in set(L[r]) | set(P[r]) if k not in self.mod.TEXT_FIELDS and k != "r710"
                      and L[r].get(k) != P[r].get(k)] for r in L}
        self.assertEqual({r: v for r, v in others.items() if v}, {"PEWy5": ["support"]})
        broken = json.loads(json.dumps(P["PEWy5"]))
        broken["support"] = "Nodule"                                  # the support guard
        self.assertIn("PEWy5.support is not 'Tablet'", self.mod.record_guards("PEWy5", broken, P)[0])
        self.assertEqual((P["THEZb15"]["transliteratedWords"], P["PEZb7"]["transliteratedWords"][2:]),
                         (["RE-SA", "2"], ["JA-WA-PI", "1"]))

    def test_step_h(self):
        r732 = self.r710.r732
        hr = self.mod.step_h(self.pre_log.rows, self.log.rows, self.pre_log.held, self.log.held, r732.EDGE_REF)
        self.assertEqual((hr["r740_rows"], hr["r741_rows"], hr["gone"], hr["added"], hr["changed"]),
                         (608, 607, [["DRAZg1", 0, "DA-DU-*301", "DA-DU-*301["]], [], []))
        self.assertEqual(hr["r741_rows"], self.manifest["corrections"]["H"])
        self.assertEqual(hr["r740_rows"], self.r740_data["step_h"]["r740_rows"])          # R740's own report
        self.assertEqual(hr["class_gone"], ["DRAZg1"])
        self.assertTrue(hr["as_recorded"] and hr["class_gone_as_recorded"] and hr["edge_as_recorded"]
                        and hr["inner_losses_as_recorded"] and hr["withheld_equal"])
        self.assertEqual(hr["withheld"], [111, 111])
        self.assertEqual(json.loads(json.dumps(hr)), self.data["step_h"])
        r731 = self.r710.r731
        g = self.layer["DRAZg1"]["words"][0]
        self.assertIsNone(self.r710.mark_damage("DA-DU-*301-[?]-[?]", g))            # R731's rule
        self.assertIsNone(r732.edge_marks("DRAZg1", "DA-DU-*301-[?]-[?]", g))        # R732-04's edge marks
        self.assertIsNone(r732.edge_marks("PEZb7", "[?]", LAC))
        self.assertIsNone(r732.edge_marks("PEZb7", "JA-WA-VIR+[?]", self.layer["PEZb7"]["words"][2]))
        self.assertIsNone(self.r710.mark_damage(LAC, LAC))                           # PE Zg 6's lost line
        self.assertIsNone(r732.edge_marks("PEZg6", LAC, LAC))
        self.assertFalse(r731.restored_form("DRAZg1", 0, "DA-DU-*301-[?]-[?]", g))
        self.assertFalse([r for r in self.log.rows if r[0] in ("PEWy5", "PEZg5", "THEZb5") and r[1] == "H"])

    def test_variants_flags_and_the_resolutions(self):
        m = self.mod
        for rid, vs in m.OPEN_VARIANTS.items():
            stored = [m.stored_variant(v) for v in vs]
            self.assertEqual(ann(self.layer, rid, "open_variants")[-len(vs):], stored, rid)
        self.assertEqual(sorted(m.OPEN_VARIANTS), ["PEZb7", "PEZg6", "THEZb5", "THEZb7"])
        self.assertEqual(sum(len(v) for v in m.OPEN_VARIANTS.values()), 4)
        for rid in ("THEZb7", "MAZb15", "HT97b"):                         # the text does not change
            self.assertEqual(content(self.layer[rid]), content(self.pre[rid]), rid)
        for rid, decision, round_, reads in (("DRAZg1", "R740-DRAZg1", "R740:", "alternative"),
                                             ("THEZb15", "R740-THEZb15", "R740:", "alternative"),
                                             ("PEZg6", "R740-PEZg6", "R740:", "alternative_ruling_kept"),
                                             ("PEZb7", "R737-PEZb7", "R737:", "alternative")):
            res = ann(self.layer, rid, "resolved_variants")
            self.assertEqual(len(res), 1, rid)
            (old,) = [x for x in ann(self.pre, rid, "open_variants") if x["source"].startswith(round_)]
            self.assertEqual({k: v for k, v in res[0].items() if k != "resolution"}, old, rid)
            (e,) = m.RESOLVED_VARIANTS[rid]
            self.assertEqual(res[0]["resolution"], m.resolution_of(e), rid)
            self.assertEqual((res[0]["resolution"]["round"], res[0]["resolution"]["decision"],
                              res[0]["resolution"]["reads"]), ("R741", decision, reads))
            self.assertEqual(e["rows"], m._rows(rid), rid)
        self.assertNotIn("open_variants", self.layer["DRAZg1"]["r710"])
        self.assertNotIn("open_variants", self.layer["THEZb15"]["r710"])
        self.assertEqual(m.resolution_of(m.RESOLVED_VARIANTS["PEZg6"][0])["translatedWords"],
                         "in step since R741's step G10: 'I-NA-[?]-TE' for I-NA-[?]-TE; '—' for —; 'TA-NA-MA-JE' "
                         "for TA-NA-MA-JE; '—' for —")
        ((e,),) = m.VARIANTS_REPLACED.values()
        (old,) = ann(self.pre, "MAZb15", "open_variants")
        self.assertEqual(ann(self.layer, "MAZb15", "open_variants"), [e["new"]])
        self.assertTrue(old["source"].startswith("R740:") and e["new"]["source"].startswith("R741:"))
        # R734's variant moves with the text, its note extended; R740's note on it checks the tokens on PE Wy 5
        (mv,) = m.VARIANTS_MOVED
        (old,) = ann(self.pre, "PEZg5", "open_variants")
        self.assertEqual(ann(self.layer, "PEWy5", "open_variants"), [{**old, "note": old["note"] + mv["note_append"]}])
        self.assertEqual(ann(self.layer, "PEZg5", "open_variants"), [])
        (u740,) = [u for u in self.r740.LAYER_UPDATES if u["record"] == "PEZg5"]
        self.assertEqual([self.layer["PEWy5"]["transliteratedWords"][i] for i in u740["check"]],
                         list(u740["check"].values()))
        self.assertEqual(m.NOTE_CHECKS_MOVED, [{"record": "PEZg5", "locus": u740["match"]["locus"], "round": "R740",
                                                "to": "PEWy5"}])
        (u,) = m.LAYER_UPDATES                                                # the note on HT 97b's variant
        (v97,) = [x for x in ann(self.layer, "HT97b", "open_variants") if x["locus"] == "tokens 0-1"]
        self.assertEqual(v97, {**[x for x in ann(self.pre, "HT97b", "open_variants")
                                  if x["locus"] == "tokens 0-1"][0], "note": u["note"]})
        self.assertEqual(m.FLAGS_WITHDRAWN, {"MAZb15": [self.r740.FLAGS["MAZb15"][0]]})
        self.assertNotIn("flags", self.layer["MAZb15"]["r710"])
        self.assertNotIn("MAZb15", self.manifest["flags"])
        self.assertEqual(sorted(m.FLAGS_REPLACED), ["DRAZg1", "KNWc23", "KNWc43", "LACHZa1", "NEZa1", "PEWy5",
                                                    "PKZb23", "THEZb15", "THEZb5", "THEZb7", "TIZb1"])
        self.assertTrue(m.FLAGS_REPLACED["LACHZa1"][0][1].endswith(
            "the gloss of ]MI is step G10's (R741-01; the user's answer 5 of 2026-11-29); the user's decision of "
            "2026-11-25: a flag"))
        self.assertEqual(m.VARIANTS_MOVED[0]["note_append"][:8], ". R741: ")       # R740's note has no full stop
        self.assertEqual(m.doubtful_partition(), m._PART)
        self.assertEqual(m._PART["lead_extension"], sorted(m.SIX_EXTENDED))
        for rid in m.FLAGS_REPLACED:
            ((old, new),) = m.FLAGS_REPLACED[rid]
            self.assertEqual(ann(self.pre, rid, "flags").count(old), 1, rid)
            self.assertEqual(ann(self.layer, rid, "flags")[:len(ann(self.pre, rid, "flags"))],
                             [new if f == old else f for f in ann(self.pre, rid, "flags")], rid)   # in place
        kinds = {rid: (m._kind(a), m._kind(b)) for rid, ((a, b),) in m.FLAGS_REPLACED.items()
                 if m._kind(a) != m._kind(b)}
        self.assertEqual(kinds, {"THEZb7": ("concordance_uncertain", "attribution_disputed"),
                                 "PEWy5": ("duplicate_record", "support_changed")})
        self.assertEqual(kinds, m.KIND_CHANGES)
        for rid in ("KNWc23", "KNWc43", "NEZa1", "PKZb23", "TIZb1", "THEZb15"):
            ((old, new),) = m.FLAGS_REPLACED[rid]
            self.assertIn("to every document that the list marks, reported to the user with the round)", old, rid)
            self.assertTrue(new.endswith(m._NEW_TAIL), rid)
        for rid in m.OLDER_DOUBT_FLAGS:                               # MI Zb 3, PYR Zb 5: older flags of that kind
            fl = ann(self.layer, rid, "flags")
            self.assertTrue(fl and all(f.startswith("attribution_disputed: ") for f in fl), rid)
            self.assertFalse([f for f in fl if "Del Freo" in f], rid)
        for rid in ("DRAZg1", "THEZb15"):                              # 'The tokens are not changed' is gone
            self.assertNotIn("The tokens are not changed", m.FLAGS_REPLACED[rid][0][1], rid)
        self.assertEqual(sorted(m.FLAGS), ["PEZg5"])
        self.assertEqual(ann(self.layer, "PEZg5", "flags"), m.FLAGS["PEZg5"])
        self.assertTrue(m.FLAGS["PEZg5"][0].startswith("duplicate_record: "))
        self.assertFalse([f for fl in self.manifest["flags"].values() for f in fl if f.startswith("name_superseded")])
        lay = self.data["layer"]
        self.assertEqual((lay["open_variants"], lay["open_variant_records"], lay["resolved_variants"],
                          lay["resolved_variant_records"], lay["flags"], lay["flag_records"]),
                         (208, 157, 17, 17, 70, 63))
        got = self.r710.r735.annotation_counts(self.layer)                     # R741's layer, rebuilt
        self.assertEqual((got["open_variant_records"], got["open_variants"], got["resolved_variant_records"]),
                         (self.manifest["open_variant_records"], self.manifest["open_variants"],
                          self.manifest["resolved_variant_records"]))
        counts = self.r710.r735.annotation_counts
        self.assertEqual(counts(self.layer), self.data["annotations"]["r741"])
        self.assertEqual(counts(self.pre), self.data["annotations"]["r740"])
        before = self.r740_data["layer"]                                       # R740's own report
        self.assertEqual(self.data["annotations"]["r740"], {k: before[k] for k in self.data["annotations"]["r740"]})
        moves = m.annotation_moves(self.pre, self.layer)
        self.assertTrue(moves["holds"])
        self.assertEqual(moves["not_as_the_tables_say"], {})
        self.assertEqual(len(moves["records"]), 16)
        self.assertEqual(moves["records"]["DRAZg1"], ["corrections", "open_variants", "resolved_variants", "flags"])
        self.assertEqual(moves["records"]["LACHZa1"], ["corrections", "flags"])
        self.assertEqual(moves["records"]["MAZb15"], ["open_variants", "flags"])
        self.assertEqual(moves["records"]["PEZg5"], ["corrections", "open_variants", "flags"])
        self.assertEqual(moves["records"]["PEWy5"], ["corrections", "open_variants", "flags"])
        self.assertEqual(moves["records"]["HT97b"], ["open_variants"])
        self.assertEqual(json.loads(json.dumps(moves)), self.data["annotations"]["moves"])

    def test_annotation_moves_sees_what_the_tables_do_not_say(self):
        def broken(rid, change):
            lay = dict(self.layer)
            lay[rid] = copy.deepcopy(self.layer[rid])
            change(lay[rid].setdefault("r710", {}))
            return self.mod.annotation_moves(self.pre, lay)
        ((old, _),) = self.mod.FLAGS_REPLACED["THEZb7"]
        got = broken("THEZb7", lambda a: a["flags"].__setitem__(0, old))        # the replaced text stays
        self.assertEqual((got["holds"], got["not_as_the_tables_say"]), (False, {"THEZb7": ["flags"]}))
        got = broken("MAZb15", lambda a: a.setdefault("flags", []).append(self.mod.FLAGS_WITHDRAWN["MAZb15"][0]))
        self.assertEqual(got["not_as_the_tables_say"], {"MAZb15": ["flags"]})   # the withdrawn flag stays
        got = broken("MAZb15", lambda a: a["open_variants"][0].update(source="R740: x"))
        self.assertEqual(got["not_as_the_tables_say"], {"MAZb15": ["open_variants"]})
        got = broken("PEWy5", lambda a: a["open_variants"][0].update(note=a["open_variants"][0]["note"][:20]))
        self.assertEqual(got["not_as_the_tables_say"], {"PEWy5": ["open_variants"]})   # the moved variant's note
        got = broken("HT97b", lambda a: [x for x in a["open_variants"] if x["locus"] == "tokens 0-1"][0].pop("note"))
        self.assertEqual(got["not_as_the_tables_say"], {"HT97b": ["open_variants"]})   # R741's note goes
        got = broken("PEZb7", lambda a: a["resolved_variants"][0]["resolution"].update(reading="JA-WA-VIR [?]"))
        self.assertEqual(got["not_as_the_tables_say"], {"PEZb7": ["resolved_variants"]})
        got = broken("DRAZg1", lambda a: a.update(corrections=["G10", "H"]))     # step H's class does not stay
        self.assertEqual(got["not_as_the_tables_say"], {"DRAZg1": ["corrections"]})
        got = broken("HT1", lambda a: a.update(flags=["x: y"]))                # a record no table names
        self.assertEqual((got["as_named"], got["not_as_the_tables_say"]), (False, {"HT1": ["flags"]}))

    def test_inherited_annotations_carry_over_unchanged(self):
        """R741's own variants and flags come last in each record; with them set aside, every record's open variants,
        resolutions and flags are R740's (build(with_r741=False)), except the four variants that move to the
        resolutions, MA Zb 15's variant, replaced in place, R734's variant on PE Zg 5, which moves with the text to PE
        Wy 5 (its note extended), HT 97b's variant, which gains R741's note, the withdrawn flag, and the flags whose
        texts are replaced in place."""
        m = self.mod
        own_v = {rid: len(vs) for rid, vs in m.OPEN_VARIANTS.items()}
        own_f = {rid: len(fl) for rid, fl in m.FLAGS.items()}
        gone = {(rid, e["match"]["locus"]) for rid, es in m.RESOLVED_VARIANTS.items() for e in es}
        gone |= {(mv["from"], mv["match"]["locus"]) for mv in m.VARIANTS_MOVED}
        replaced = {(rid, e["match"]["locus"]): e["new"] for rid, es in m.VARIANTS_REPLACED.items() for e in es}
        noted = {(u["record"], u["match"]["locus"]): u["note"] for u in m.LAYER_UPDATES}
        for rid in sorted(self.layer):
            ov, fl = list(ann(self.layer, rid, "open_variants")), list(ann(self.layer, rid, "flags"))
            k, kf = len(ov) - own_v.get(rid, 0), len(fl) - own_f.get(rid, 0)
            want = []
            for x in ann(self.pre, rid, "open_variants"):
                key = (rid, x["locus"])
                if key in gone:
                    continue
                x = replaced.get(key, x)
                want.append({**x, "note": noted[key]} if key in noted else x)
            for mv in m.VARIANTS_MOVED:
                if mv["to"] == rid:
                    want += [{**x, "note": x["note"] + mv["note_append"]} for x in ann(self.pre, mv["from"],
                                                                                       "open_variants")]
            self.assertEqual(ov[:k], want, rid)
            reps = dict(m.FLAGS_REPLACED.get(rid, []))
            out = m.FLAGS_WITHDRAWN.get(rid, [])
            self.assertEqual(fl[:kf], [reps.get(f, f) for f in ann(self.pre, rid, "flags") if f not in out], rid)
            res, old = ann(self.layer, rid, "resolved_variants"), ann(self.pre, rid, "resolved_variants")
            self.assertEqual(res[:len(old)], old, rid)
            self.assertEqual([x["resolution"]["round"] for x in res[len(old):]],
                             ["R741"] * len(m.RESOLVED_VARIANTS.get(rid, [])), rid)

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
        rows = [x for x in self.log.rows if not (x[0] == "IOZa2" and x[1] == "G7" and x[3].endswith("token 15"))]
        raises("an inherited resolution fails on the new layer", rows=rows)    # R737's IO Za 2 resolution
        rows = [x for x in self.log.rows if not (x[0] == "HT154." and x[1] == "G9" and x[3] == "token 3")]
        raises("an inherited resolution fails on the new layer", rows=rows)    # R740's HT 154 resolution
        moved = copy.deepcopy(self.layer)
        moved["HT19"]["transliteratedWords"][7] = "SA-*315"
        raises("an inherited note (R740) on HT19 no longer points at its tokens", layer=moved)
        moved = copy.deepcopy(self.layer)
        moved["PEWy5"]["transliteratedWords"][1] = "*308"            # R740's note, moved with the text, is checked
        raises("an inherited note (R740) on PEZg5 does not point at its tokens on PEWy5", layer=moved)
        moved = copy.deepcopy(self.layer)
        moved["PEZg5"]["transliteratedWords"] = ["OLE", "*307"]      # the moved check must fail where it was
        raises("a note check that moves with the text still holds on its record", layer=moved)
        noted = copy.deepcopy(v)
        [x for x in noted["HT97b"] if x["locus"] == "tokens 0-1"][0]["note"] = "a note of another round"
        raises("R741 HT97b: the variant at 'tokens 0-1' is not open exactly once without a note", variants=noted)
        (u,) = self.mod.LAYER_UPDATES                                  # the note's token check
        saved_check = u["check"]
        try:
            u["check"] = {**saved_check, 1: "RA₂"}
            raises("R741 HT97b: token 1 is not 'RA₂'")
        finally:
            u["check"] = saved_check
        twice = copy.deepcopy(v)
        twice["PEZg5"].append(copy.deepcopy(twice["PEZg5"][0]))
        raises("R741 PEZg5: the variant to move is not open exactly once with a note (2)", variants=twice)
        twice = copy.deepcopy(v)
        twice["PEZb7"].append(copy.deepcopy(twice["PEZb7"][0]))
        raises("R741 PEZb7: the variant to resolve is not open exactly once (2)", variants=twice)
        rows = [x for x in self.log.rows if not (x[0] == "THEZb15" and x[1] == "G10" and x[3] == "token 0")]
        raises("R741 THEZb15: the step G10 row", rows=rows)            # the row that settles R740's variant is gone
        moved = copy.deepcopy(self.layer)
        moved["PEZg6"]["translatedWords"][0] = "I-NA-TE"
        raises("R741 PEZg6: R741's reading does not occur once with its glosses", layer=moved)
        gone = copy.deepcopy(v)
        gone["MAZb15"][0]["locus"] = "tokens 0-1"
        raises("R741 MAZb15: the variant to replace is open 0 times", variants=gone)
        for n, change in ((0, lambda fl: fl["MAZb15"].clear()),
                          (2, lambda fl: fl["MAZb15"].append(fl["MAZb15"][0]))):
            flags = copy.deepcopy(f)
            change(flags)
            raises(f"R741 MAZb15: the flag to withdraw occurs {n} times among the inherited flags", flags=flags)
        ((old, _),) = self.mod.FLAGS_REPLACED["THEZb5"]
        for n, change in ((0, lambda fl: fl["THEZb5"].clear()), (2, lambda fl: fl["THEZb5"].append(old))):
            flags = copy.deepcopy(f)
            change(flags)
            raises(f"R741 THEZb5: the flag to replace occurs {n} times among the inherited flags", flags=flags)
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
        self.assertEqual(((ls_pre["tokens"], ls_pre["records"]), (ls["tokens"], ls["records"])), ((94, 74), (96, 76)))
        self.assertEqual(json.loads(json.dumps({"r740": ls_pre, "r741": ls})), self.data["lost_signs"])
        gs_pre, gs = r735.glyph_string_census(self.pre), r735.glyph_string_census(self.layer)
        self.assertEqual([(g["equal"], g["differs"], g["empty"]) for g in (gs_pre, gs)], [(1596, 110, 15)] * 2)
        self.assertEqual(r735.glyph_string_moves(gs_pre, gs),
                         {"now_equal": ["PEWy5"], "now_empty": [], "now_differing": ["PEZg5"]})
        self.assertEqual(self.data["glyph_strings"], json.loads(json.dumps(
            {"r740": gs_pre, "r741": gs, "moves": r735.glyph_string_moves(gs_pre, gs)})))
        wc = r735.word_census(self.pre, self.layer)
        for name in ("standard", "r705"):
            self.assertEqual((wc[name]["types"], wc[name]["tokens"], wc[name]["types_lost"], wc[name]["types_gained"],
                              wc[name]["tokens_moved"]),
                             ([592, 591], [849, 848], ["JA-WA-PI", "RE-SA"], ["SE-*332"],
                              {"JA-WA-PI": [1, 0], "RE-SA": [1, 0], "SE-*332": [0, 1]}), name)
        self.assertEqual(self.data["word_census"], wc)
        res = r735.translated_words_residue(self.base, self.layer, r735.h_undo(self.log.rows), self.r710.r731)
        res_pre = r735.translated_words_residue(self.base, self.pre, r735.h_undo(self.pre_log.rows), self.r710.r731)
        self.assertEqual(res["n_out_of_step"], 0)
        self.assertEqual(res_pre["stale_in_place"], {"G5+G8": ["MA6a"], "G8": ["MA6c"]})
        self.assertEqual(res["stale_in_place"], {"G10": ["DRAZg1"], "G5+G8": ["MA6a"], "G8": ["MA6c"]})  # the gloss
        self.assertEqual(json.loads(json.dumps({"r740": res_pre, "r741": res})), self.data["translated_words"])
        r738 = self.r710.r738
        plus_pre, plus = r738.lost_element_tokens(self.pre), r738.lost_element_tokens(self.layer)
        self.assertEqual(plus, plus_pre)
        self.assertEqual(self.data["lost_element_tokens"], {"r740": len(plus_pre), "r741": len(plus)})

    def test_the_numbers_that_the_texts_state(self):
        """Step M's 53 supports, the 19 of 26 records named Zg with 'Stone object' (no other record has it), the three
        W records with 'Tablet', and the records that end with a lost line, HT 96a's form (one more after G10)."""
        m = self.mod
        pre, new = m.layer_facts(self.pre, self.base), m.layer_facts(self.layer, self.base)
        self.assertEqual({k: pre[k] for k in m.STATED_FACTS}, m.STATED_FACTS)
        self.assertEqual({k: v for k, v in m.STATED_FACTS.items()
                          if not isinstance(v, (list, dict)) or k == "w_named_tablets"},
                         {"step_m_support_records": 53, "zg_records": 26, "zg_stone_object": 19,
                          "stone_object_not_zg": 0, "w_named_tablets": ["PEWs", "PEWy5", "PHWy42"], "zc_inked": 9,
                          "zc_records": 9})
        self.assertEqual(len([r for r in self.pre_log.rows if r[1] == "M"]), pre["step_m_support_records"])
        self.assertEqual((pre["lost_line_records"], new["lost_line_records"]), (207, 208))
        self.assertEqual(pre["lost_line_precedent"], [list(m.LOST_LINE)])
        meta = [k for k in m.STATED_FACTS if k not in ("ruling_then_lost_line", "step_m_support_records",
                                                        "w_named_tablets", "w_class_supports_r740")]
        self.assertEqual({k: new[k] for k in meta}, {k: m.STATED_FACTS[k] for k in meta})   # Zg, Zc, the snapshot
        self.assertEqual((new["step_m_support_records"], new["w_named_tablets"]), (54, ["PEWs", "PHWy42"]))  # + PEWy5
        self.assertEqual(new["w_class_supports_r740"], {**m.STATED_FACTS["w_class_supports_r740"],
                                                        "Wy": {"Nodule": 1, "Tablet": 1}})
        self.assertEqual(new["ruling_then_lost_line"], sorted(m.STATED_FACTS["ruling_then_lost_line"] + ["PEZg6"]))
        self.assertEqual(self.data["layer_facts"], json.loads(json.dumps({"r740": pre, "r741": new})))
        self.assertEqual(pre["w_named_tablets_site"], ["HTWd1617", "HTWd1663", "PEWs", "PEWy5", "PHWg45", "PHWy42",
                                                     "SAMWe4"])                     # seven on the snapshot, three now
        self.assertEqual(pre["ruling_then_lost_line"], ["HT75", "HT78", "HT96a", "PH8a"])
        self.assertEqual((pre["zc_records"], pre["zc_inked"]), (9, 9))
        nf = m.new_layer_facts(self.layer)
        self.assertEqual(nf, m.NEW_LAYER_FACTS)
        self.assertEqual((nf["edge_marked"], nf["edge_marked_gloss_label"], nf["lost_sign_words"],
                          nf["lost_sign_words_readable_gloss"], nf["lost_sign_words_gloss_with_lost"],
                          len(nf["lone_signs_with_site_gloss"])), (585, 537, 85, 58, 24, 11))
        self.assertEqual(self.data["new_layer_facts"], nf)
        self.assertEqual(len(self.layer["THEZb6"]["words"][0]), 4)                # 'four signs' (THE Zb 5's flag)
        self.assertIn("for 19 of the 26 records whose own name has Zg", m.FLAGS["PEZg5"][0])
        for rid in ("PEZg5", "PEWy5"):
            for f in m.FLAGS.get(rid, []) + [n for _, n in m.FLAGS_REPLACED.get(rid, [])]:
                self.assertNotIn("the five text fields and no other", f, rid)

    def test_labels_contradict_no_stored_glyph(self):
        self.assertEqual(self.r710.r709.label_glyph_errata(self.layer), [])

    def test_r739_census_on_the_new_layer(self):
        """R739's census from its tables with R740's moves: the rows of CENSUS_MOVES move from the outcomes after
        R740, each with a check that holds on the new layer and fails on R740's (and R740's check of the row fails on
        the new layer); every other check still holds; no candidate is left; the outcomes before are those after R740
        in R740's report."""
        cen = self.mod.r739_census(self.pre, self.layer)
        self.assertEqual(json.loads(json.dumps(cen)), self.data["r739_census"])
        self.assertTrue(cen["holds"])
        self.assertEqual((cen["problems"], cen["unmoved_checks_failing"], cen["candidates_left"],
                          cen["r740_checks_failing_on_r740_layer"]), ([], [], [], []))
        self.assertEqual([(m["entry"], m["kind"], m["before"], m["after"]) for m in cen["moves"]],
                         [("PE Zb 7", "signs", "VARIANT", "LAYER_HAS_IT"),
                          ("PE Zg 6", "a ruling", "VARIANT", "VARIANT"),
                          ("PE Zg 6", "dividers", "VARIANT", "LAYER_HAS_IT"),
                          ("PE Zg 6", "(no kind)", "SAME", "SAME"),
                          ("PE Zg 5", "(no kind)", "SAME", "SAME")])
        self.assertTrue(all(m["found"] and m["outcome_as_recorded"] and m["holds_on_the_new_layer"]
                            and m["fails_on_r740_layer"] and m["r740_check_on_the_new_layer"] is False
                            for m in cen["moves"]))
        self.assertEqual(cen["places_by_outcome"]["changes"]["after"],
                         {"FLAG": 8, "LAYER_HAS_IT": 7, "LEAD": 1, "LINA_NOTATION": 2, "NOT_TRANSCRIPTION": 9,
                          "SAME": 18, "VARIANT": 10})
        self.assertEqual(cen["places_by_outcome"]["added"]["after"], cen["places_by_outcome"]["added"]["before"])
        r740_cen = self.r740_data["r739_census"]["places_by_outcome"]
        for t in ("changes", "added"):
            self.assertEqual(cen["places_by_outcome"][t]["before"], r740_cen[t]["after"], t)

    def test_final_build_recorded(self):
        fb = self.data["final_build"]
        self.assertIsNotNone(fb)
        r735 = self.r710.r735
        self.assertEqual((fb["head"], fb["sha256"]), ("a527928", r735.FINAL_BUILD_SHA256))
        self.assertEqual(fb["differs"], [160, 165])
        self.assertEqual(fb["differs"][0], self.r740_data["final_build"]["differs"][1])    # R740's own report
        self.assertEqual((fb["differ_on_the_new_layer_only"], fb["differ_on_r740_layer_only"]),
                         (["DRAZg1", "PEZb7", "PEZg5", "THEZb15", "THEZb5"], []))
        self.assertEqual((fb["unexplained"], fb["unexplained_on_r740_layer"]), ([], []))
        for rid in G10_RECORDS:
            self.assertIn("step G10 (R741)", fb["g10_records"][rid]["explained_by"], rid)

    def test_against_the_final_build_where_present(self):
        r735 = self.r710.r735
        if not r735.final_build_present():
            self.skipTest("the final build is a local copy (set LINA_PR14_FINAL_BUILD to PR #14's build at a527928)")
        got = self.mod.final_build(self.base, self.pre, self.layer, r735.h_undo(self.pre_log.rows),
                                   r735.h_undo(self.log.rows), self.r710)
        self.assertEqual(json.loads(json.dumps(got)), self.data["final_build"])

    def test_the_list_of_del_freo_and_zurbach(self):
        m = self.mod
        lc = m.list_census(self.pre, self.layer)
        self.assertEqual({k: v for k, v in json.loads(json.dumps(lc)).items() if k != "pages_as_pinned"},
                         {k: v for k, v in self.data["list"].items() if k != "pages_as_pinned"})
        self.assertTrue(lc["holds"] and lc["r740_on_r740_layer_holds"] and lc["problems_are_the_moves"])
        self.assertEqual(lc["problems_on_the_new_layer"],
                         ["doubtful: THE fr. vase (THEZb7) is not as its row says (CONCORDANCE)"])
        self.assertEqual(lc["by_flag_after"], {"NO_TEXT": 1, "None": 2, "OTHER_SOURCE": 2, "R737": 1, "R740": 13,
                                               "R741": 1})
        self.assertEqual(lc["by_flag_before"], self.r740_data["list"]["by_flag"])          # R740's own report
        self.assertTrue(lc["excluded_equal"] and lc["unpublished_equal"])
        broken = dict(self.layer)                                     # THE Zb 7 without R741's flag is seen
        broken["THEZb7"] = {k: v for k, v in self.layer["THEZb7"].items() if k != "r710"}
        self.assertFalse(m.list_census(self.pre, broken)["holds"])

    def test_the_rounds_sources_where_present(self):
        """The ten Persée page images, the two visits' logs and the two PDFs are the pinned files (a local input,
        LINA_R741_INPUTS), and the logs give OUTWARD's counts of the two visits."""
        pins = self.mod.input_pins()
        if pins is None:
            self.skipTest("the round's sources are a local input (LINA_R741_INPUTS)")
        self.assertEqual(len(pins), 14)
        self.assertTrue(all(pins.values()), pins)
        self.assertEqual(self.mod.outward_logs(), self.mod.OUTWARD["persee"])

    def test_outward_record(self):
        """OUTWARD: the pull request's commit 27 holds one of step G10's seven changes, LACH Za 1's gloss (R741-01, by
        the user's answer 5), and the other six are not sent; the two lists divide G10_CHANGES between them. The
        pages kept from each visit are the pinned page images, no human check was shown, and the two addresses of
        the open-access files are those of the two pinned PDFs."""
        m = self.mod
        pr = m.OUTWARD["pull_request"]
        self.assertEqual(sorted(pr["holds_of_step_g10"] + pr["not_sent"]), sorted(m.G10_CHANGES))
        self.assertFalse(set(pr["holds_of_step_g10"]) & set(pr["not_sent"]))
        self.assertEqual(pr["holds_of_step_g10"], m.TEXT["LACHZa1"]["changes"])
        self.assertEqual(m.TEXT["LACHZa1"]["rule"], "answer_5")
        self.assertFalse(pr["head_compared_with_the_layer"])
        for name, v in m.OUTWARD["persee"].items():
            kept = sorted(int(f.rsplit("/", 1)[1][1:5]) for f in m.INPUT_PINS if f.startswith(name + "/pages/p"))
            self.assertEqual(v["pages_kept"], kept, name)
            self.assertFalse(v["human_check_shown"], name)
            self.assertIn(name + "/pages/log_pages.json", m.INPUT_PINS)
        self.assertEqual(sorted(m.OUTWARD["downloads"]), sorted(f for f in m.INPUT_PINS if f.endswith(".pdf")))

    def test_support_context_readers(self):
        """The scripts run on the layer, as R740's adoption lists them now, are those its report recorded; the
        readers of support or context among them are the report's."""
        adoption = _load("r740_adoption_for_r741_test", "analysis/r740_current_corpus_adoption.py")
        scripts = adoption.translated_words_readers(self.r710.r709)["scripts"]
        self.assertEqual(scripts, self.mod.run_scripts())
        got = self.mod.support_context_readers(scripts)
        self.assertEqual({"scripts": len(scripts), "readers": got}, self.data["support_context_readers"])
        self.assertIn("analysis/r692_language_typology_probes.py", got)        # if rec["support"] != "Tablet"
        r476 = (ROOT / "analysis" / "r476_document_genre_typology.py").read_text(encoding="utf-8")
        r538 = (ROOT / "analysis" / "r538_orthographic_standardization.py").read_text(encoding="utf-8")
        self.assertIn('"stone object"', r476[r476.index("CULT_SUPPORTS = {"):][:200])     # DECISIONS' two claims
        self.assertIn("'CULT' if re.search(r'Z[a-z]', name)", r538)

    def test_tables(self):
        """The tables' own invariants, and a malformed entry stops the tables' check."""
        m = self.mod
        m._check_tables()
        named = sorted(m._named())
        self.assertEqual(m.NOTES["the user's answers of 2026-11-29 (R741)"]["records"], named)
        self.assertEqual(len(named), 16)
        self.assertEqual(m.G10_CHANGES, tuple(f"R741-0{i}" for i in range(1, 8)))
        self.assertEqual({rid: s["rule"] for rid, s in m.TEXT.items()},
                         {"LACHZa1": "answer_5", "DRAZg1": "own_edition_alone", "THEZb15": "own_edition_alone",
                          "PEZb7": "edition_and_younger", "PEZg6": "edition_and_younger",
                          "THEZb5": "gloss_after_review", "PEWy5": "answer_4", "PEZg5": "answer_4"})
        self.assertEqual((m.RESOLUTION_UPDATES, m.NOTE_CHECKS_SUPERSEDED, len(m.LAYER_UPDATES)), ({}, [], 1))
        self.assertNotIn("name_superseded", m.FLAG_KINDS)
        for rid in sorted({r for n in m.NOTES.values() for r in n["records"]}):
            self.assertIn(rid, self.layer, rid)                      # every record a note names is a record

        def raises(change, undo):
            change()
            try:
                with self.assertRaises(AssertionError):
                    m._check_tables()
            finally:
                undo()
        note = m.NOTES["step G10 (R741)"]
        saved = list(note["records"])
        raises(lambda: note.update(records=saved[::-1]), lambda: note.update(records=saved))   # sorted
        saved_fl = list(m.FLAGS["PEZg5"])
        raises(lambda: m.FLAGS.update(PEZg5=["name_superseded: " + saved_fl[0]]),
               lambda: m.FLAGS.update(PEZg5=saved_fl))
        saved_rep = list(m.FLAGS_REPLACED["THEZb5"])
        raises(lambda: m.FLAGS_REPLACED.update(THEZb5=[(saved_rep[0][0], saved_rep[0][0])]),
               lambda: m.FLAGS_REPLACED.update(THEZb5=saved_rep))                   # the same text
        raises(lambda: m.FLAGS_REPLACED.update(THEZb5=[(saved_rep[0][0], "attribution_disputed: x")]),
               lambda: m.FLAGS_REPLACED.update(THEZb5=saved_rep))                   # a change of kind not declared
        variant = m.OPEN_VARIANTS["THEZb7"][0]
        saved_source = variant["source"]
        raises(lambda: variant.update(source="R740: " + saved_source), lambda: variant.update(source=saved_source))
        spec = m.TEXT["PEZg6"]
        saved_rule = spec["rule"]
        raises(lambda: spec.update(rule="the lead"), lambda: spec.update(rule=saved_rule))
        res = m.RESOLVED_VARIANTS["PEZb7"][0]
        saved_rows = res["rows"]
        raises(lambda: res.update(rows=[["G10", "x", "tokens 2-3", "JA-WA-PI 1", "JA-WA-VIR [?]"]]),
               lambda: res.update(rows=saved_rows))                                 # rows other than the edits'
        wy = m.TEXT["PEWy5"]
        raises(lambda: wy.update(move_expect=m.PE_TOKENS[:3]), lambda: wy.update(move_expect=m.PE_TOKENS))
        raises(lambda: wy.update(move_from="PEWs"), lambda: wy.update(move_from="PEZg5"))
        mv = m.VARIANTS_MOVED[0]
        raises(lambda: mv.update(to="PEWs"), lambda: mv.update(to="PEWy5"))
        u = m.LAYER_UPDATES[0]
        saved_note = u["note"]
        raises(lambda: u.update(note=saved_note[6:]), lambda: u.update(note=saved_note))   # no 'R741:'
        saved_moves = list(m.CENSUS_MOVES)
        raises(lambda: m.CENSUS_MOVES.append(("HTtexts", "HT 1", None, "CANDIDATE", "VARIANT", ("r736_note", "x"))),
               lambda: m.CENSUS_MOVES.__setitem__(slice(None), saved_moves))
        m._check_tables()

    def test_recorded_inputs(self):
        self.assertTrue(self.data["post_hoc"])
        self.assertEqual(self.data["decisions"], self.mod.DECISIONS)
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertEqual(self.data["input_hashes"]["r741_module"],          # the report is the module's current output
                         self.mod.text_sha(ROOT / "analysis" / "r741_first_editions_errata.py"))
        text = json.dumps(self.layer, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(self.data["layer"]["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual((self.data["layer"]["sha256"], self.manifest["outputs"]["linear_a_current.json"]),
                         (R741_LAYER, R741_LAYER))
        self.assertEqual(hashlib.sha256(log_text(self.log.rows).encode("utf-8")).hexdigest(), R741_LOG)
        self.assertNotEqual(hashlib.sha256(CURRENT.read_bytes()).hexdigest(), R741_LAYER)     # R742 moved the layer on
        self.assertEqual(self.data["layer"]["changelog_sha256"], self.manifest["outputs"]["changelog.tsv"])
        self.assertTrue(self.data["layer"]["committed"])
        self.assertEqual(json.loads(json.dumps(self.mod.TEXT, ensure_ascii=False)), self.data["text"])
        for key in ("open_variants", "resolved_variants", "variants_replaced", "flags_withdrawn", "flags_replaced",
                    "flags", "layer_updates", "note_checks_superseded", "resolution_updates", "census_moves",
                    "list_moves", "h_gone", "h_added", "h_class_gone", "input_pins", "notes", "rules",
                    "first_chain", "outward",
                    "variants_moved", "note_checks_moved", "kind_changes", "stated_facts", "pe_tokens"):
            self.assertEqual(json.loads(json.dumps(getattr(self.mod, key.upper()), ensure_ascii=False)),
                             self.data[key], key)
        self.assertEqual(self.data["layer_strings"], json.loads(json.dumps(
            self.mod.layer_strings(self.layer, self.log.rows), ensure_ascii=False)))
        self.assertEqual(self.manifest_now["inputs"]["r741_module"],
                         self.r710.text_sha256(ROOT / "analysis" / "r741_first_editions_errata.py"))
        self.assertEqual(self.manifest_now["inputs"]["r740_module"],  # R740's module stays as R740 left it
                         self.r740_data["input_hashes"]["r740_module"])
        self.assertEqual(self.manifest["outputs"]["linear_a_current.json"], self.data["layer"]["sha256"])


if __name__ == "__main__":
    unittest.main()
