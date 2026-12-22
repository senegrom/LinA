"""R710 current corpus: regenerates in memory and must equal the committed layer and change log byte for byte, with the
manifest's pins; spot checks of each correction class."""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CUR = ROOT / "data" / "corpus_current" / "linear_a_current.json"
LOG = ROOT / "data" / "corpus_current" / "changelog.tsv"
MANIFEST = ROOT / "data" / "corpus_current" / "manifest.json"


def _module():
    spec = importlib.util.spec_from_file_location("r710_test", ROOT / "analysis" / "r710_current_corpus.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r710_test"] = mod
    spec.loader.exec_module(mod)
    return mod


class R710CurrentCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _module()
        cls.base, cls.built, cls.log, *_ = cls.mod.build()
        cls.committed = json.loads(CUR.read_text(encoding="utf-8"))
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_regeneration_equals_committed_layer(self):
        self.assertEqual(self.built, self.committed)
        text = json.dumps(self.built, ensure_ascii=False, indent=0) + "\n"          # R710's serialisation (main())
        self.assertEqual(text.encode("utf-8"), CUR.read_bytes())                    # key order included

    def test_manifest_and_changelog_agree(self):
        rows = LOG.read_text(encoding="utf-8").strip().split("\n")[1:]
        self.assertEqual(len(rows), sum(self.manifest["corrections"].values()))
        self.assertEqual(len(rows), len(self.log.rows))
        text = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(      # R710's serialisation (main())
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in self.log.rows)
        self.assertEqual(text.encode("utf-8"), LOG.read_bytes())
        for name, path in (("linear_a_current.json", CUR), ("changelog.tsv", LOG)):
            self.assertEqual(self.manifest["outputs"][name], hashlib.sha256(path.read_bytes()).hexdigest(), name)
        self.assertEqual(self.manifest["inputs"]["baseline"],
                         hashlib.sha256((ROOT / "data" / "lineara.xyz" / "inscriptions.json").read_bytes()).hexdigest())
        modules = {"r654_module": "r654_consensus_translation_data.py", "r709_module": "r709_plate_collation_errata.py",
                   "r715_module": "r715_reader_collation_errata.py", "r728_module": "r728_pr14_errata.py",
                   "r729_module": "r729_open_items_errata.py", "r730_module": "r730_complex_signs_errata.py",
                   "r731_module": "r731_open_leads_errata.py", "r732_module": "r732_fields_round_errata.py",
                   "r734_module": "r734_corrigenda_duplicates_errata.py", "r735_module": "r735_pr14_final_errata.py",
                   "r737_module": "r737_younger_census_errata.py", "r738_module": "r738_lost_elements_errata.py",
                   "r740_module": "r740_younger_later_text_errata.py", "r741_module": "r741_first_editions_errata.py",
                   "r742_module": "r742_metadata_errata.py",
                   "r743_module": "r743_petras_first_edition_errata.py",
                   "r746_module": "r746_dates_sites_phaistos_errata.py"}
        for key, rel in modules.items():                    # pinned as LF text: the same on any checkout
            self.assertEqual(self.manifest["inputs"][key], self.mod.text_sha256(ROOT / "analysis" / rel), key)
        self.assertEqual(self.manifest["inputs"]["r744_dating_table"],          # the source of step G13's contexts
                         self.mod.text_sha256(ROOT / "reports" / "r744" / "dating.tsv"))

    def test_untouched_records_equal_the_baseline(self):
        for rid, rec in self.committed.items():
            if "r710" not in rec or "corrections" not in rec["r710"]:
                self.assertEqual({k: v for k, v in rec.items() if k != "r710"}, self.base[rid], rid)

    def test_each_correction_class(self):
        tw = lambda rid: [t for t in self.committed[rid]["transliteratedWords"] if t != "\n"]  # noqa: E731
        self.assertEqual(tw("KH11")[0], "A-DU-[?]-ZA")                  # A: illegible sign inside a word
        self.assertEqual(tw("PK1")[0], "SI-[?]-NE-TI")
        self.assertNotIn("*301-U-RA", tw("HT115a"))                      # B: erased text removed
        self.assertEqual(tw("ZAWc2"), ["A-TI-KA-A-DU-KO-[?]"])             # B: duplicate + contested sign
        self.assertIn("*559+ME", tw("HT24a"))                            # B2 and G: monogram, type label
        self.assertIn("NA-MA-MA-TI-TI-*319", tw("HTZd155"))              # C: label
        self.assertIn("68", tw("HT119"))                                 # D: adopted reading
        self.assertEqual(tw("HT127b")[-1], "292")                        # E: R715 misread total
        self.assertNotIn("KI+MU 14", " ".join(tw("HT127b")))             # E: R715 erased entry removed
        self.assertEqual(tw("MA4b"), [])                                  # E: R715 erased face
        self.assertEqual(tw("PE1")[:2], ["U-KA-RE", "A-SE-SI-NA"])       # F: PR #14 word division
        self.assertEqual(tw("SYZa2")[2:5], ["JA-SU-MA-TU", "OLIV", "\U00010101"])   # F: logogram; divider, not 1
        self.assertEqual(tw("SKOZc1")[-1], "]QA-KI-ZU[")                 # F: ZU, then H marks the breaks
        self.assertNotIn("\U00010101", self.committed["ZA6a"]["transliteratedWords"])  # F: spurious divider gone
        self.assertEqual(tw("GOWc3"), ["*809", "20", "2"])                # F: two numerals
        self.assertEqual(len(tw("KNZg57b")), len(self.committed["KNZg57b"]["words"]))  # F: face B transliterated
        self.assertEqual(tw("HTW231d"), [])                               # F: 'None' removed
        self.assertEqual(self.committed["HT24a"]["transliteratedWords"][14:17], ["PA-SA-RI-JA", "*559+ME", "\n"])  # G
        # (since R731's step G3 joins KI and the monogram, token 1, the line ends one token earlier)
        self.assertEqual(tw("KH43")[0], "*559+RE")                       # G: one complex logogram, not a word
        self.assertEqual(self.committed["HT119"]["translatedWords"][4], "68")          # G: gloss follows step D
        self.assertEqual(self.committed["HTWc3017"]["transcription"].count("\U0001071D"), 1)  # G: duplicate gone
        self.assertNotIn("open_variants", self.committed["HT107"]["r710"])              # R729: settled by step E
        self.assertIn("resolved_variants", self.committed["HT107"]["r710"])
        self.assertIn("open_variants", self.committed["GO2r"]["r710"])                  # R729: GO 2's variant
        self.assertEqual(self.committed["MA4a"]["transliteratedWords"][8], "53")      # recorded, not applied (G2
        # split MA 4a's first token, TA | HIDE+B)
        self.assertEqual(self.committed["MA4a"]["r710"]["open_variants"][0]["alternative"], "63")
        self.assertIn("flags", self.committed["KNZg57b"]["r710"])
        self.assertEqual(self.committed["ZA1a"]["support"], "Tablet")    # M: metadata
        self.assertIn("U-NA-RU-KA-[?]-JA-SI", tw("PKZa12"))              # H: hidden damage explicit
        self.assertIn("flags", self.committed["MIZb3"]["r710"])

    def test_step_f_touches_only_its_records(self):
        before = self.mod.build(with_r728=False)[1]
        after = self.mod.build(with_r729=False)[1]                     # R728's layer
        moved = sorted(r for r in after if {k: v for k, v in after[r].items() if k != "r710"}
                       != {k: v for k, v in before[r].items() if k != "r710"})
        self.assertEqual(moved, sorted(self.mod.r728.TEXT))
        rows = [r for r in self.log.rows if r[1] == "F"]
        self.assertEqual(len(rows), self.manifest["corrections"]["F"])
        self.assertIn("r728_module", self.manifest["inputs"])

    def test_step_g_touches_only_its_records(self):
        before = self.mod.build(with_r729=False)[1]
        after = self.mod.build(with_r730=False)[1]                     # R729's layer
        moved = sorted(r for r in after if {k: v for k, v in after[r].items() if k != "r710"}
                       != {k: v for k, v in before[r].items() if k != "r710"})
        self.assertEqual(moved, sorted(self.mod.r729.TEXT))
        rows = [r for r in self.log.rows if r[1] == "G"]
        self.assertEqual(len(rows), self.manifest["corrections"]["G"])
        self.assertIn("r729_module", self.manifest["inputs"])
        with self.assertRaises(ValueError):                            # G is defined on top of E and F
            self.mod.build(with_r728=False, with_r729=True)

    def test_step_g2_touches_only_its_records(self):
        """R730's step G2: the layer without it is R729's (d8a5fedc...), G2 moves the text of exactly its records (on
        R730's layer, build(with_r731=False)), its rows are the manifest's, every G2 record ends with three token lists
        in step, and G2 needs step G."""
        before = self.mod.build(with_r730=False)[1]
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "d8a5fedc2fd97513acd684cf4565a2d26e2354ca61af2a2ef6cd184d70940a5f")
        r730_layer = self.mod.build(with_r731=False)[1]
        moved = sorted(r for r in r730_layer if {k: v for k, v in r730_layer[r].items() if k != "r710"}
                       != {k: v for k, v in before[r].items() if k != "r710"})
        self.assertEqual(moved, sorted(self.mod.r730.TEXT))
        rows = [r for r in self.log.rows if r[1] == "G2"]
        self.assertEqual(len(rows), self.manifest["corrections"]["G2"])
        self.assertIn("r730_module", self.manifest["inputs"])
        for rid in self.mod.r730.TEXT:
            rec = self.committed[rid]
            self.assertEqual(len(rec["words"]), len(rec["transliteratedWords"]), rid)
            self.assertEqual(len(rec["words"]), len(rec["translatedWords"]), rid)
            self.assertIn("G2", rec["r710"]["corrections"], rid)
        tw = lambda rid: self.committed[rid]["transliteratedWords"]  # noqa: E731
        self.assertIn("NE+KI+[ ]", tw("TY3a"))                          # G2: one complex sign, not a word
        self.assertEqual(tw("HT93a")[2], "GRA+PA3")
        self.assertEqual(tw("KH11")[39], "SI+CYP")                      # G2: '+' for complex signs with a logogram
        self.assertEqual(tw("HT24b")[8:11], ["\n", "*539", "*118"])     # G2: complex sign and logogram apart
        self.assertEqual(tw("KNZa10")[2:5], ["JA-SA-SA-RA-MA-NA", "\U00010101", "\n"])   # G2: the corner join
        with self.assertRaises(ValueError):                            # G2 is defined on top of G
            self.mod.build(with_r729=False, with_r730=True)

    def test_steps_t_g3_and_r731_h(self):
        """R731: the layer without it is R730's (7693d51e..., change log ed33d523...); the text moves in exactly step T's
        and G3's records and the records whose step H rows change (on R731's layer, build(with_r732=False)); T's and
        G3's rows are the manifest's, and R731's H rows are the manifest's as R731 left it (reports/r732/before_r732.json);
        every record's three token lists are in step; R731 needs step G2."""
        _, before, before_log, *_ = self.mod.build(with_r731=False)
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "7693d51ecbcfd535996cd0a454980c57cc764d3e113b0b903097ca005ff119aa")
        log = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in before_log.rows)
        self.assertEqual(hashlib.sha256(log.encode("utf-8")).hexdigest(),
                         "ed33d52317d1b25adf60de1da0fb9194f5c45825aee3650690e7f1820174450f")
        _, r731_layer, r731_log, *_ = self.mod.build(with_r732=False)               # R731's layer (R732 came later)
        r731 = self.mod.r731
        moved = {r for r in r731_layer if {k: v for k, v in r731_layer[r].items() if k != "r710"}
                 != {k: v for k, v in before[r].items() if k != "r710"}}
        hrows = lambda lg, rid: sorted((r[3], r[5]) for r in lg.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r for r in r731_layer if hrows(r731_log, r) != hrows(before_log, r)}
        self.assertEqual(moved, set(r731.GLOSSES) | set(r731.TEXT) | h_moved)
        prev = json.loads((ROOT / "reports" / "r732" / "before_r732.json").read_text(encoding="utf-8"))["layer"]
        for step in ("T", "G3", "H"):
            self.assertEqual(len([r for r in r731_log.rows if r[1] == step]), prev["corrections"][step], step)
        for step in ("T", "G3"):
            self.assertEqual(len([r for r in self.log.rows if r[1] == step]), self.manifest["corrections"][step], step)
        self.assertIn("r731_module", self.manifest["inputs"])
        self.assertEqual([rid for rid, rec in self.committed.items() if not r731.in_step(rec)], [])
        tr = lambda rid: self.committed[rid]["translatedWords"]  # noqa: E731
        self.assertEqual(tr("HT107")[7], "86")                          # T: the gloss follows step E's numeral
        self.assertEqual(tr("ZAWc2"), ["A-TI-KA-A-DU-KO-[?]"])          # T: one token, one gloss
        self.assertEqual(tr("HT12")[16], "*560")                        # T: a relabel keeps the site's gloss
        tw = lambda rid: self.committed[rid]["transliteratedWords"]  # noqa: E731
        self.assertEqual(tw("HT24a")[1], "KI+*559")                     # G3: A 546 as one token
        self.assertEqual(tw("PKZa11")[2], "A-DI-KI-TE-TE-[?]-[?]-RE")    # G3: one [?] per lost sign
        self.assertEqual(tw("IOZa2")[4], "JA-SA-SA-RA[-ME")              # H: a restoration edge
        self.assertEqual(r731_layer["TY3a"]["transliteratedWords"][60], "KI+[ ]")   # (R732's G4 moves it to 59)
        self.assertIn("OLE", tw("TY3a"))                                # H: logograms are no longer bracketed
        self.assertEqual(len(r731_log.held), 107)
        with self.assertRaises(ValueError):                            # R731 is defined on top of G2
            self.mod.build(with_r730=False, with_r731=True)

    def test_step_g4_and_r732_edge_marks(self):
        """R732: the layer without it is R731's (6b7bdb99..., change log b2087d63...); the text moves in exactly step G4's
        records and the records whose step H rows change, and the step H rows that move outside G4's records are the
        edge marks (on R732's layer, build(with_r734=False)); G4's rows are the manifest's, and R732's H rows are the
        manifest's as R732 left it (reports/r734/before_r734.json); every record's three token lists are in step; R732
        needs R731."""
        _, before, before_log, *_ = self.mod.build(with_r732=False)
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "6b7bdb9945bd502675b8bc248716dc3d31b56ff3d7b7219ec6128b179691c22e")
        log = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in before_log.rows)
        self.assertEqual(hashlib.sha256(log.encode("utf-8")).hexdigest(),
                         "b2087d6399e141974f50b157c722c4a637fecd464ad38cad7a75d1d1076dc165")
        _, r732_layer, r732_log, *_ = self.mod.build(with_r734=False)               # R732's layer (R734 came later)
        r732 = self.mod.r732
        moved = {r for r in r732_layer if {k: v for k, v in r732_layer[r].items() if k != "r710"}
                 != {k: v for k, v in before[r].items() if k != "r710"}}
        hrows = lambda lg, rid: sorted((r[3], r[5]) for r in lg.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r for r in r732_layer if hrows(r732_log, r) != hrows(before_log, r)}
        self.assertEqual(moved, set(r732.TEXT) | h_moved)
        self.assertLessEqual(h_moved - set(r732.TEXT), {rid for rid, _ in r732.EDGE_ROWS})
        edge = sorted((r[0], int(r[3].split()[1])) for r in r732_log.rows if r[1] == "H" and r[6] == r732.EDGE_REF)
        self.assertEqual(edge, sorted(r732.EDGE_ROWS))
        prev = json.loads((ROOT / "reports" / "r734" / "before_r734.json").read_text(encoding="utf-8"))["layer"]
        for step in ("G4", "H"):
            self.assertEqual(len([r for r in r732_log.rows if r[1] == step]), prev["corrections"][step], step)
        self.assertEqual(len([r for r in self.log.rows if r[1] == "G4"]), self.manifest["corrections"]["G4"])
        self.assertIn("r732_module", self.manifest["inputs"])
        self.assertEqual([rid for rid, rec in self.committed.items() if not r732.in_step(rec)], [])
        tw = lambda rid: self.committed[rid]["transliteratedWords"]  # noqa: E731
        tr = lambda rid: self.committed[rid]["translatedWords"]  # noqa: E731
        self.assertEqual(tw("HTZd157+156")[1:3], ["WI-JA-SU-MA-TI-TI-*319", "]NE"])    # G4: one word, NE read
        self.assertEqual(tr("HTZd157+156")[1], "WI-JA-SU-MA-TI-TI")
        self.assertEqual((tw("PH(?)31b")[32], tw("THEtab.4")[0]), ("*21M", "*21M"))     # G4: OVIS, not CAP
        self.assertEqual(tw("TY2")[32:34], ["[?]-RU-KA", "*309C"])         # G4: sign group and logogram apart
        self.assertEqual(tw("TY3a")[23], "A-DU-[?]-[?]")                   # G4: the bracket token joined, two lost signs
        self.assertEqual(tw("TY3a")[59], "KI+[ ]")                         # (one token earlier than on R731's layer)
        self.assertEqual((tw("ZA4a")[6], tw("KH7a")[0]), ("]PI-[?]-SE[", "]NE-[?]-KI"))    # H: edge marks
        self.assertEqual(self.committed["HT17"]["r710"]["resolved_variants"][0]["resolution"]["reads"], "alternative")
        self.assertEqual(len(r732_log.held), 110)
        with self.assertRaises(ValueError):                            # R732 is defined on top of R731
            self.mod.build(with_r731=False, with_r732=True)

    def test_step_g5(self):
        """R734: the layer without it is R732's (1300f4e6..., change log 3dd68355...); the text moves in exactly step
        G5's records (on R734's layer, build(with_r735=False); R732's step H is unchanged, and its rows move only there);
        G5's rows are the manifest's, and G5's and H's rows on R734's layer are those of R734's report (the manifest
        moved with R735); every record's three token lists are in step (the emptied records' three lists are empty);
        R734 needs R732."""
        _, before, before_log, *_ = self.mod.build(with_r734=False)
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "1300f4e619e7641e101a1ccbb578af4feb2131905d723e78b095a5b9b29b5232")
        log = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in before_log.rows)
        self.assertEqual(hashlib.sha256(log.encode("utf-8")).hexdigest(),
                         "3dd683554a388cb24d57eb57488f97ce1541a90a1c90fc28454a0f509d8c096b")
        _, r734_layer, r734_log, *_ = self.mod.build(with_r735=False)               # R734's layer (R735 came later)
        r734 = self.mod.r734
        moved = {r for r in r734_layer if {k: v for k, v in r734_layer[r].items() if k != "r710"}
                 != {k: v for k, v in before[r].items() if k != "r710"}}
        hrows = lambda lg, rid: sorted((r[3], r[5]) for r in lg.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r for r in r734_layer if hrows(r734_log, r) != hrows(before_log, r)}
        self.assertEqual(moved, set(r734.TEXT))
        self.assertEqual(h_moved, {"HT128a", "HT9b", "KH79"})
        prev = json.loads((ROOT / "reports" / "r734" / "corrigenda_duplicates_errata.json").read_text(encoding="utf-8"))
        self.assertEqual(len([r for r in r734_log.rows if r[1] == "G5"]), len(prev["g5_rows"]))
        self.assertEqual(len([r for r in r734_log.rows if r[1] == "H"]), prev["step_h"]["r734_rows"])
        self.assertEqual((len(prev["g5_rows"]), prev["step_h"]["r734_rows"]), (24, 613))
        self.assertEqual(len([r for r in self.log.rows if r[1] == "G5"]), self.manifest["corrections"]["G5"])
        self.assertIn("r734_module", self.manifest["inputs"])
        self.assertEqual([rid for rid, rec in self.committed.items() if not r734.in_step(rec)], [])
        tw = lambda rid: self.committed[rid]["transliteratedWords"]  # noqa: E731
        self.assertEqual(tw("MA6a")[4], "45")                              # G5: GORILA V 75's corrigendum and Younger
        self.assertEqual(tw("HT128a")[23:27], ["GRA", "1", "\n", "GRA+KU"])   # G5: ]GRA 1, a token line of its own
        self.assertEqual(tw("HT9b")[3], "WA-JA-PI-[?]")                    # G5: GORILA V 71's illegible sign
        self.assertEqual(tw("KNZc6")[:3], ["*34-TI-RI", "\n", "A-DI-DA-KI-TI-PA-KU"])   # G5: GORILA IV 121's lines
        self.assertEqual((tw("MYZf2"), tw("KNWa51")), (["AI"], ["[?]"]))
        for rid in r734.DUPLICATES:              # G5: the KH 79 rule, on R734's layer (R741-07 refills PE Wy 5)
            self.assertEqual(r734_layer[rid]["transliteratedWords"], [], rid)
            self.assertEqual(r734_layer[rid]["transcription"], self.base[rid]["transcription"], rid)
            self.assertEqual(self.committed[rid]["transcription"], self.base[rid]["transcription"], rid)
        self.assertEqual([rid for rid in r734.DUPLICATES if tw(rid)], ["PEWy5"])
        self.assertEqual(self.committed["MA6a"]["r710"]["resolved_variants"][-1]["resolution"]["round"], "R734")
        self.assertEqual(len(r734_log.held), 111)
        with self.assertRaises(ValueError):                            # R734 is defined on top of R732
            self.mod.build(with_r732=False, with_r734=True)

    def test_step_g6(self):
        """R735: the layer without it is R734's (9dfbc914..., change log 9c58e14d...); the text moves in exactly step
        G6's records (on R735's layer, build(with_r737=False); R732's step H is unchanged, and its rows move only
        there); G6's rows are the manifest's, and G6's and H's rows on R735's layer are those of R735's report (the
        manifest moved with R737); every record's three token lists are in step; R735 needs R734."""
        _, before, before_log, *_ = self.mod.build(with_r735=False)
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "9dfbc914ce0b50066af0bafc632fa6a460efdd43529872b961e8969ed7dd6f3c")
        log = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in before_log.rows)
        self.assertEqual(hashlib.sha256(log.encode("utf-8")).hexdigest(),
                         "9c58e14d1e4008fe4befcd9b768a149d5315b25449653b9d6f343261b883090f")
        _, r735_layer, r735_log, *_ = self.mod.build(with_r737=False)               # R735's layer (R737 came later)
        r735 = self.mod.r735
        moved = {r for r in r735_layer if {k: v for k, v in r735_layer[r].items() if k != "r710"}
                 != {k: v for k, v in before[r].items() if k != "r710"}}
        hrows = lambda lg, rid: sorted((r[3], r[5]) for r in lg.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r for r in r735_layer if hrows(r735_log, r) != hrows(before_log, r)}
        self.assertEqual(moved, set(r735.TEXT))
        self.assertEqual(h_moved, {"ARKH4a", "GO2r", "HT97a", "IOZa11", "SYZa1", "SYZa12", "SYZa8", "ZA6a"})
        prev = json.loads((ROOT / "reports" / "r735" / "pr14_final_errata.json").read_text(encoding="utf-8"))
        self.assertEqual(len([r for r in r735_log.rows if r[1] == "G6"]), len(prev["g6_rows"]))
        self.assertEqual(len([r for r in r735_log.rows if r[1] == "H"]), prev["step_h"]["r735_rows"])
        self.assertEqual((len(prev["g6_rows"]), prev["step_h"]["r735_rows"]), (18, 607))
        self.assertEqual(len([r for r in self.log.rows if r[1] == "G6"]), self.manifest["corrections"]["G6"])
        self.assertIn("r735_module", self.manifest["inputs"])
        self.assertEqual([rid for rid, rec in self.committed.items() if not r735.in_step(rec)], [])
        tw = lambda rid: r735_layer[rid]["transliteratedWords"]  # noqa: E731
        self.assertEqual(tw("HT97a")[38:43], ["3", "\n", "]A", "5", "\n"])          # G6: GORILA I 159's rows
        self.assertEqual(tw("MA1a")[:2], ["*903", "I-DU-WI"])                       # G6: X apart (GORILA I 269, V 206)
        self.assertEqual(tw("HT96a")[31:33], ["TE", "NI"])                          # G6: TE apart from the fig sign
        self.assertEqual(tw("PYRWc4"), ["TI-[?]-I-SI", "*829"])                     # G6: side b's logogram
        self.assertEqual(tw("ZA6a")[33], "I-SE-[?]")                                # G6: the editions' count
        self.assertEqual(tw("HT72")[0], "SI-VIR+[?]-[?]")                           # G6: the lost sign in the word
        self.assertEqual((tw("GO2r")[15], tw("SYZa8")[2]), ("[?]-SE[", "JA-JA-[?]-[?]-[?]"))   # G6: Younger's signs
        self.assertEqual((tw("SYZa1")[4], tw("ARKH4a")[15], tw("IOZa2")[15]),        # G6: the user's answer Q1 B
                         ("JA-[?]", "PI-TI-NE-A-[?]", "I-[?]-[?]"))
        self.assertEqual(r735_layer["APZa2"]["parsedInscription"], "".join(r735_layer["APZa2"]["words"]))
        self.assertIn("\U00010119\U00010112\U0001010D", r735_layer["MA4b"]["transcription"])   # G6: 137
        self.assertEqual(r735_layer["KNZe44"]["r710"]["flags"], r735.FLAGS["KNZe44"])
        self.assertEqual(len(r735_log.held), 111)
        with self.assertRaises(ValueError):                            # R735 is defined on top of R734
            self.mod.build(with_r734=False, with_r735=True)

    def test_step_g7(self):
        """R737: the layer without it is R735's (34cde298..., change log e393dc34...); the text moves in exactly step
        G7's record, IO Za 2 (on R737's layer, build(with_r738=False)), and no step H row moves (R732's step H is
        unchanged); G7's rows are the manifest's, and G7's and H's rows on R737's layer are those of R737's report (the
        manifest moved with R738); every record's three token lists are in step; the annotations move in the eleven
        records that R737's tables name; R737 needs R735."""
        _, before, before_log, *_ = self.mod.build(with_r737=False)
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "34cde29883b2af4f063eb5d15bcbbc86d068b679118332a19df74c5057e72d5c")
        log = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in before_log.rows)
        self.assertEqual(hashlib.sha256(log.encode("utf-8")).hexdigest(),
                         "e393dc34bfa64ae488fa2d10c7e9f1d1a86b3425eccb208adb4c2a0bf971dc14")
        _, r737_layer, r737_log, *_ = self.mod.build(with_r738=False)               # R737's layer (R738 came later)
        r737 = self.mod.r737
        moved = {r for r in r737_layer if {k: v for k, v in r737_layer[r].items() if k != "r710"}
                 != {k: v for k, v in before[r].items() if k != "r710"}}
        hrows = lambda lg, rid: sorted((r[3], r[5]) for r in lg.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r for r in r737_layer if hrows(r737_log, r) != hrows(before_log, r)}
        self.assertEqual((moved, h_moved), ({"IOZa2"}, set()))
        self.assertEqual(moved, set(r737.TEXT))
        prev = json.loads((ROOT / "reports" / "r737" / "younger_census_errata.json").read_text(encoding="utf-8"))
        self.assertEqual([list(r) for r in r737_log.rows if r[1] == "G7"], prev["g7_rows"])
        self.assertEqual(len([r for r in r737_log.rows if r[1] == "H"]), prev["step_h"]["r737_rows"])
        self.assertEqual((len(prev["g7_rows"]), prev["step_h"]["r737_rows"]), (2, 607))
        self.assertEqual(len([r for r in self.log.rows if r[1] == "G7"]), self.manifest["corrections"]["G7"])
        self.assertIn("r737_module", self.manifest["inputs"])
        self.assertEqual([rid for rid, rec in r737_layer.items() if not r737.in_step(rec)], [])
        io = r737_layer["IOZa2"]
        i, da, lac, div = "\U0001061A", "\U00010600", "\U0001076B", "\U00010101"
        self.assertEqual((io["transliteratedWords"][15], io["words"][15], io["translatedWords"][15]),
                         ("I-DA-[?]", i + da + lac, "I"))                 # G7: DA, both editions; the gloss stays
        self.assertEqual(before["IOZa2"]["transliteratedWords"][15], "I-[?]-[?]")
        for f in ("parsedInscription", "transcription"):               # DA before the site's mark of the lost sign
            self.assertTrue(io[f].endswith(div + i + da + lac + div + lac), f)
            self.assertEqual(io[f].replace(i + da + lac + div + lac, i + lac + div + lac), before["IOZa2"][f], f)
        self.assertNotIn("open_variants", io["r710"])                  # R731's variant is settled
        self.assertEqual([(x["resolution"]["round"], x["resolution"]["reading"]) for x in io["r710"]["resolved_variants"]],
                         [("R737", "I-DA-[?]")])
        annotated = {r for r in r737_layer if r737_layer[r].get("r710") != before[r].get("r710")}
        self.assertEqual(annotated, {"CRZg3", "IOZa2", "KH8", "KN49", "MA6a", "MA6c", "PEZb7", "PSIZa2", "SYZa11",
                                     "SYZa12", "SYZa3"})
        kinds = {rid: [f.split(":")[0] for f in r737_layer[rid]["r710"]["flags"][-len(fl):]]
                 for rid, fl in r737.FLAGS.items()}
        self.assertEqual(kinds, {"KH8": ["lost_element_not_in_label"], "MA6a": ["lost_element_not_in_label"],
                                 "MA6c": ["lost_element_not_in_label"], "CRZg3": ["attribution_disputed"],
                                 "PSIZa2": ["divider_or_unread_sign"], "KN49": ["divider_or_unread_sign"],
                                 "SYZa11": ["divider_or_unread_sign"], "SYZa12": ["divider_or_unread_sign"]})
        self.assertEqual(len(r737_log.held), 111)
        with self.assertRaises(ValueError):                            # R737 is defined on top of R735
            self.mod.build(with_r735=False, with_r737=True)

    def test_step_g8(self):
        """R738: the layer without it is R737's (8c6ee7ec..., change log 93a2f6f0...); the text moves in exactly step
        G8's records, KH 8, MA 6a and MA 6c (on R738's layer, build(with_r740=False)), in four tokens of
        transliteratedWords (the glyphs, the glosses and the glyph strings stay), and no step H row moves (R732's step H
        is unchanged); G8's rows are the manifest's, and G8's and H's rows on R738's layer are those of R738's report
        (the manifest moved with R740); every record's three token lists are in step; the annotations move in the four
        records that R738's tables name (R737's three flags lost_element_not_in_label are withdrawn; SKO Zc 1 gains
        R738's open variant); R738 needs R737."""
        _, before, before_log, *_ = self.mod.build(with_r738=False)
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "8c6ee7ec29b3e0336342a5506b1b731bf1486d80a04279d399ca1ad81c423385")
        log = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in before_log.rows)
        self.assertEqual(hashlib.sha256(log.encode("utf-8")).hexdigest(),
                         "93a2f6f0f287515455efb3bc32d13367a4aced6880a14ca82f9cb5508c5e9769")
        _, r738_layer, r738_log, *_ = self.mod.build(with_r740=False)               # R738's layer (R740 came later)
        r738 = self.mod.r738
        moved = {r for r in r738_layer if {k: v for k, v in r738_layer[r].items() if k != "r710"}
                 != {k: v for k, v in before[r].items() if k != "r710"}}
        hrows = lambda lg, rid: sorted((r[3], r[5]) for r in lg.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r for r in r738_layer if hrows(r738_log, r) != hrows(before_log, r)}
        self.assertEqual((moved, h_moved), ({"KH8", "MA6a", "MA6c"}, set()))
        self.assertEqual(moved, set(r738.TEXT))
        prev = json.loads((ROOT / "reports" / "r738" / "lost_elements_errata.json").read_text(encoding="utf-8"))
        self.assertEqual([list(r) for r in r738_log.rows if r[1] == "G8"], prev["g8_rows"])
        self.assertEqual(len([r for r in r738_log.rows if r[1] == "H"]), prev["step_h"]["r738_rows"])
        self.assertEqual((len(prev["g8_rows"]), prev["step_h"]["r738_rows"]), (4, 607))
        self.assertEqual((len(r738_log.rows), len(r738_log.by_rec)), (1262, 459))
        self.assertEqual(len([r for r in self.log.rows if r[1] == "G8"]), self.manifest["corrections"]["G8"])
        self.assertIn("r738_module", self.manifest["inputs"])
        self.assertEqual([rid for rid, rec in r738_layer.items() if not r738.in_step(rec)], [])
        for rid, i, old, new in (("KH8", 19, "VIR+[?]", "VIR+[?]+[ ]"), ("MA6a", 0, "HIDE+[?]", "HIDE+[?]+[ ]"),
                                 ("MA6c", 3, "HIDE+[?]", "HIDE+[?]+[ ]"), ("MA6c", 6, "HIDE+[?]", "HIDE+[?]+[ ]")):
            a, b = before[rid], r738_layer[rid]
            self.assertEqual((a["transliteratedWords"][i], b["transliteratedWords"][i]), (old, new), (rid, i))
            for f in ("words", "translatedWords", "parsedInscription", "transcription"):     # G8: the label alone
                self.assertEqual(a[f], b[f], (rid, f))
        for rid in ("MA6b", "MA6d"):                                   # the plain sign in both editions
            self.assertEqual(r738_layer[rid]["transliteratedWords"][0], "HIDE+[?]", rid)
        self.assertEqual(r738_layer["MA6c"]["r710"], {"corrections": ["G8"]})   # no earlier step; flag withdrawn
        self.assertEqual(r738_layer["KH8"]["r710"]["corrections"], ["E", "T", "G4", "G8", "H"])
        self.assertEqual(r738_layer["MA6a"]["r710"]["corrections"], ["G5", "G8"])
        for rid in r738.FLAGS_WITHDRAWN:
            self.assertNotIn("flags", r738_layer[rid]["r710"], rid)
            # on the layer as it is now the withdrawn kind is still gone (since R746's step G13, MA 6 a and MA 6 c
            # carry a flag of another kind, context_changed)
            self.assertFalse([f for f in self.manifest["flags"].get(rid, [])
                              if f.startswith("lost_element_not_in_label")], rid)
        annotated = {r for r in r738_layer if r738_layer[r].get("r710") != before[r].get("r710")}
        self.assertEqual(annotated, {"KH8", "MA6a", "MA6c", "SKOZc1"})
        (sko,) = r738_layer["SKOZc1"]["r710"]["open_variants"]
        self.assertEqual((sko["status"], sko["layer"]["step"], sko["layer"]["reading"]),
                         ("OPEN_EDITION_VS_YOUNGER", "H", "]QA-KI-ZU["))
        self.assertEqual(r738_layer["SKOZc1"]["transliteratedWords"][3], "]QA-KI-ZU[")    # the text stays
        self.assertEqual((prev["layer"]["open_variant_records"], prev["layer"]["open_variants"],
                          prev["layer"]["resolved_variant_records"]), (148, 199, 11))
        self.assertEqual(len(r738_log.held), 111)
        with self.assertRaises(ValueError):                            # R738 is defined on top of R737
            self.mod.build(with_r737=False, with_r738=True)

    def test_step_g9(self):
        """R740: the layer without it is R738's (cd506675..., change log 49e96415...); the text moves in exactly step
        G9's records, HT 154 ., PK Za 27, LACH Za 1 and HT 97b, three of which change length (on R740's layer,
        build(with_r741=False)); step H's row on HT 154's TI goes (G9 writes *21F[ itself) and rows on LACH Za 1's MI
        (]MI) and PK Za 27's U-NA-KA (U-NA-KA[) come, 607 rows before and 608 after, the same 111 marks withheld; PK Za
        27 keeps its line break; G9's rows are the manifest's, and G9's and H's rows on R740's layer are those of
        R740's report (the manifest moved with R741); every record's three token lists are in step; the annotations
        move in the records that R740's tables name (two variants resolved, six notes, two flags' texts replaced,
        eleven variants and 29 flags added); R740 needs R738."""
        _, before, before_log, *_ = self.mod.build(with_r740=False)
        _, r740_layer, r740_log, *_ = self.mod.build(with_r741=False)              # R740's layer (R741 came later)
        prev = json.loads((ROOT / "reports" / "r740" / "younger_later_text_errata.json").read_text(encoding="utf-8"))
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "cd5066754f164a09220a809b2c9565cd679479590908a92391f7409f6c1ccec7")
        log = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in before_log.rows)
        self.assertEqual(hashlib.sha256(log.encode("utf-8")).hexdigest(),
                         "49e964153ecb4e4b9e665fbcc33df48c7d556ef856fff4be6880adc73212d824")
        r740 = self.mod.r740
        moved = {r for r in r740_layer if {k: v for k, v in r740_layer[r].items() if k != "r710"}
                 != {k: v for k, v in before[r].items() if k != "r710"}}
        self.assertEqual(moved, {"HT154.", "HT97b", "LACHZa1", "PKZa27"})
        self.assertEqual(moved, set(r740.TEXT))
        hrows = lambda lg, rid: sorted((r[3], r[4], r[5]) for r in lg.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r: (sorted(set(hrows(before_log, r)) - set(hrows(r740_log, r))),
                       sorted(set(hrows(r740_log, r)) - set(hrows(before_log, r))))
                   for r in r740_layer if hrows(r740_log, r) != hrows(before_log, r)}
        self.assertEqual(h_moved, {"HT154.": ([("token 3", "TI", "TI[")], []),
                                   "LACHZa1": ([], [("token 0", "MI", "]MI")]),
                                   "PKZa27": ([], [("token 5", "U-NA-KA", "U-NA-KA[")])})
        self.assertEqual([list(r) for r in r740_log.rows if r[1] == "G9"], prev["g9_rows"])
        self.assertEqual(len([r for r in r740_log.rows if r[1] == "H"]), prev["step_h"]["r740_rows"])
        self.assertEqual((len(prev["g9_rows"]), prev["step_h"]["r740_rows"]), (9, 608))
        self.assertEqual(len([r for r in self.log.rows if r[1] == "G9"]), self.manifest["corrections"]["G9"])
        self.assertEqual((len(r740_log.rows), len(r740_log.by_rec)), (1272, 462))
        self.assertIn("r740_module", self.manifest["inputs"])
        self.assertEqual([rid for rid, rec in r740_layer.items() if not r740.in_step(rec)], [])
        self.assertEqual({rid: len(before[rid]["words"]) for rid in sorted(moved)},
                         {"HT154.": 14, "HT97b": 1, "LACHZa1": 5, "PKZa27": 3})
        self.assertEqual({rid: len(r740_layer[rid]["words"]) for rid in sorted(moved)},
                         {"HT154.": 14, "HT97b": 3, "LACHZa1": 6, "PKZa27": 6})
        lac, div = "\U0001076B", "\U00010101"
        ht154, pk, lach, ht97 = (r740_layer[r] for r in ("HT154.", "PKZa27", "LACHZa1", "HT97b"))
        self.assertEqual((ht154["transliteratedWords"][3], ht154["translatedWords"][3], ht154["words"][3]),
                         ("*21F[", "*21F", "\U00010610" + lac))
        self.assertEqual(pk["transliteratedWords"], [lac, div, "JA-SA-SA-RA-ME", div, "\n", "U-NA-KA["])
        self.assertEqual((pk["parsedInscription"].count("\n"), pk["transcription"].count("\n")), (1, 1))
        self.assertEqual(lach["transliteratedWords"], ["]MI", div, "RI-DA-U", div, "SE", "³⁄₄"])
        self.assertEqual(ht97["transliteratedWords"], ["SA", "*332", "¹⁄₄"])
        self.assertEqual(ht97["parsedInscription"], ht97["transcription"])
        self.assertEqual({rid: r740_layer[rid]["r710"]["corrections"] for rid in sorted(moved)},
                         {"HT154.": ["G9", "H"], "HT97b": ["G9"], "LACHZa1": ["G9", "H"], "PKZa27": ["G9", "H"]})
        self.assertEqual([(x["locus"], x["resolution"]["round"]) for x in ht154["r710"]["resolved_variants"]],
                         [("line .1 (token 3)", "R740")])
        self.assertEqual([(x["locus"], x["resolution"]["round"]) for x in ht97["r710"]["resolved_variants"]],
                         [("token 0", "R740")])
        self.assertNotIn("open_variants", ht154["r710"])                # R734's variant is settled
        annotated = {r for r in r740_layer if r740_layer[r].get("r710") != before[r].get("r710")}
        named = (set(r740.TEXT) | set(r740.OPEN_VARIANTS) | set(r740.RESOLVED_VARIANTS) | set(r740.FLAGS_REPLACED)
                 | {u["record"] for u in r740.LAYER_UPDATES} | set(r740.FLAGS))
        self.assertEqual(annotated, named)
        self.assertEqual(len(annotated), 45)
        self.assertEqual((prev["layer"]["open_variant_records"], prev["layer"]["open_variants"],
                          prev["layer"]["resolved_variant_records"], prev["layer"]["flags"]), (157, 208, 13, 70))
        self.assertEqual(len(r740_log.held), 111)
        self.assertEqual(r740_log.held, before_log.held)
        with self.assertRaises(ValueError):                            # R740 is defined on top of R738
            self.mod.build(with_r738=False, with_r740=True)

    def test_step_g10(self):
        """R741: the layer without it is R740's (48ddd0cb..., change log 77b8aa79...); the text moves in exactly step
        G10's records, DRA Zg 1, LACH Za 1, PE Wy 5, PE Zb 7, PE Zg 5, PE Zg 6, THE Zb 15 and THE Zb 5, of which PE Zg
        6, PE Wy 5 and PE Zg 5 change length (PE Zg 5's text moves to PE Wy 5); step H's row on DRA Zg 1 goes (the token
        ends with its lost signs' [?]) and none comes, 608 rows before and 607 after, the same 111 marks withheld; G10's
        and H's rows are the manifest's; every record's three token lists are in step; the annotations move in the
        records that R741's tables name (four variants resolved, one replaced, one moved with the text, one noted, one
        flag withdrawn, eleven flags' texts replaced, four variants and one flag added); R741 needs R740. Since R742 the
        checks run on R741's layer, build(with_r742=False), and R741's report (the manifest moved with R742)."""
        _, before, before_log, *_ = self.mod.build(with_r741=False)
        _, r741_layer, r741_log, *_ = self.mod.build(with_r742=False)              # R741's layer (R742 came later)
        prev = json.loads((ROOT / "reports" / "r741" / "first_editions_errata.json").read_text(encoding="utf-8"))
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "48ddd0cb1e95c6ab01281137d58d7b84521dcad5812358c1643b2d7b7de90f0e")
        log = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in before_log.rows)
        self.assertEqual(hashlib.sha256(log.encode("utf-8")).hexdigest(),
                         "77b8aa796f5002fb979aa039084bf37d54843857bd0eeeac082cce014ebf0846")
        r741 = self.mod.r741
        moved = {r for r in r741_layer if {k: v for k, v in r741_layer[r].items() if k != "r710"}
                 != {k: v for k, v in before[r].items() if k != "r710"}}
        self.assertEqual(moved, {"DRAZg1", "LACHZa1", "PEWy5", "PEZb7", "PEZg5", "PEZg6", "THEZb15", "THEZb5"})
        self.assertEqual(moved, set(r741.TEXT))
        hrows = lambda lg, rid: sorted((r[3], r[4], r[5]) for r in lg.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r: (sorted(set(hrows(before_log, r)) - set(hrows(r741_log, r))),
                       sorted(set(hrows(r741_log, r)) - set(hrows(before_log, r))))
                   for r in r741_layer if hrows(r741_log, r) != hrows(before_log, r)}
        self.assertEqual(h_moved, {"DRAZg1": ([("token 0", "DA-DU-*301", "DA-DU-*301[")], [])})
        self.assertEqual([list(r) for r in r741_log.rows if r[1] == "G10"], prev["g10_rows"])
        self.assertEqual(len([r for r in r741_log.rows if r[1] == "H"]), prev["step_h"]["r741_rows"])
        self.assertEqual((len(prev["g10_rows"]), prev["step_h"]["r741_rows"]), (14, 607))
        self.assertEqual(len([r for r in r741_log.rows if r[1] == "G10"]), self.manifest["corrections"]["G10"])
        self.assertEqual((len(before_log.rows), len(before_log.by_rec)), (1272, 462))
        self.assertEqual((len(r741_log.rows), len(r741_log.by_rec)), (1285, 465))
        self.assertIn("r741_module", self.manifest["inputs"])
        self.assertEqual([rid for rid, rec in r741_layer.items() if not r741.in_step(rec)], [])
        self.assertEqual({rid: (len(before[rid]["words"]), len(r741_layer[rid]["words"])) for rid in sorted(moved)},
                         {"DRAZg1": (1, 1), "LACHZa1": (6, 6), "PEWy5": (0, 4), "PEZb7": (4, 4), "PEZg5": (4, 0),
                          "PEZg6": (7, 11), "THEZb15": (2, 2), "THEZb5": (1, 1)})
        lac, div, nl, rule = "\U0001076B", "\U00010101", "\n", "—"
        dra, lach, pe7, pe6, the = (r741_layer[r] for r in ("DRAZg1", "LACHZa1", "PEZb7", "PEZg6", "THEZb15"))
        self.assertEqual((dra["transliteratedWords"], dra["translatedWords"]), (["DA-DU-*301-[?]-[?]"], ["DA-DU-*301"]))
        self.assertEqual(dra["words"][0], before["DRAZg1"]["words"][0] + lac)          # a second lacuna
        self.assertEqual((lach["translatedWords"][0], before["LACHZa1"]["translatedWords"][0]), ("MI", "liquid?"))
        self.assertEqual(lach["transliteratedWords"], before["LACHZa1"]["transliteratedWords"])
        self.assertEqual(pe7["transliteratedWords"], ["]A", nl, "JA-WA-VIR+[?]", "[?]"])
        self.assertEqual(pe7["words"][2:], ["\U00010631\U0001062E\U00010647", lac])  # A 100/102's glyph, a lacuna
        self.assertEqual(pe6["transliteratedWords"],
                         ["I-NA-[?]-TE", div, nl, rule, nl, "TA-NA-MA-JE", div, nl, rule, nl, lac])
        self.assertEqual([x[-1] for x in (pe6["words"], pe6["translatedWords"])],
                         [r741_layer["HT96a"][f][-1] for f in ("words", "translatedWords")])    # the lost line
        for f in ("parsedInscription", "transcription"):                # a divider after each word, the lost line
            self.assertEqual(pe6[f].replace(div + nl, nl), before["PEZg6"][f] + nl + lac, f)
        self.assertEqual((the["transliteratedWords"], the["words"][0]), (["SE-*332", "2"], "\U00010608\U00010678"))
        self.assertEqual((r741_layer["THEZb5"]["translatedWords"], before["THEZb5"]["translatedWords"]),
                         (["JE"], ["3/4"]))
        wy, zg = r741_layer["PEWy5"], r741_layer["PEZg5"]
        for f in ("words", "transliteratedWords", "translatedWords"):     # the text moves with its glyphs and glosses
            self.assertEqual((wy[f], zg[f], before["PEWy5"][f]), (before["PEZg5"][f], [], []), f)
        for f in ("parsedInscription", "transcription"):
            self.assertEqual((wy[f], zg[f]), (before["PEZg5"][f], before["PEZg5"][f]), f)
        self.assertEqual((wy["support"], wy.get("context"), zg["support"], zg.get("context")),
                         ("Nodule", "", "Stone object", "LMIB"))      # R741-07: PE Wy 5's support alone
        self.assertEqual({rid: r741_layer[rid]["r710"]["corrections"] for rid in sorted(moved)},
                         {"DRAZg1": ["G10"], "LACHZa1": ["G9", "G10", "H"], "PEWy5": ["G3", "G5", "G10"],
                          "PEZb7": ["G10", "H"], "PEZg5": ["G10"], "PEZg6": ["A", "T", "G10"], "THEZb15": ["G10"],
                          "THEZb5": ["G10"]})
        self.assertEqual({rid: [(x["locus"], x["resolution"]["round"]) for x in r741_layer[rid]["r710"].get(
            "resolved_variants", [])] for rid in ("DRAZg1", "PEZb7", "PEZg6", "THEZb15")},
            {"DRAZg1": [("token 0", "R741")], "PEZb7": [("line .b (tokens 2-3)", "R741")],
             "PEZg6": [("lines .1 and .2 (tokens 0-6)", "R741")], "THEZb15": [("tokens 0-1", "R741")]})
        self.assertEqual([x["source"][:5] for x in wy["r710"]["open_variants"]], ["R734:"])     # moved with the text
        self.assertNotIn("open_variants", zg["r710"])
        annotated = {r for r in r741_layer if r741_layer[r].get("r710") != before[r].get("r710")}
        named = (set(r741.TEXT) | set(r741.OPEN_VARIANTS) | set(r741.RESOLVED_VARIANTS) | set(r741.VARIANTS_REPLACED)
                 | {m[k] for m in r741.VARIANTS_MOVED for k in ("from", "to")}
                 | {u["record"] for u in r741.LAYER_UPDATES}
                 | set(r741.FLAGS_WITHDRAWN) | set(r741.FLAGS_REPLACED) | set(r741.FLAGS))
        self.assertEqual(annotated, named)
        self.assertEqual(len(annotated), 16)
        self.assertEqual((prev["layer"]["open_variant_records"], prev["layer"]["open_variants"],
                          prev["layer"]["resolved_variant_records"], prev["layer"]["flags"]), (157, 208, 17, 70))
        self.assertEqual(len(r741_log.held), 111)
        self.assertEqual(r741_log.held, before_log.held)
        with self.assertRaises(ValueError):                            # R741 is defined on top of R740
            self.mod.build(with_r740=False, with_r741=True)

    def test_step_g11(self):
        """R742: the layer without it is R741's (c0fa041d..., change log 193313f3...); the content moves in exactly step
        G11's twenty records: fifteen metadata fields in thirteen records (support, site, context) and seven
        glosses (translatedWords alone); step H writes the same 607 rows and withholds the same 111 marks; G11's and H's
        rows are R742's report's; the annotations move in the records that R742's tables name (four flags' texts
        replaced, one note appended to an open variant, one variant and twenty-one flags added); R742 needs R741. Since
        R743 the checks run on R742's layer, build(with_r743=False), and R742's report (the manifest moved with
        R743)."""
        _, before, before_log, *_ = self.mod.build(with_r742=False)
        _, r742_layer, r742_log, *_ = self.mod.build(with_r743=False)              # R742's layer (R743 came later)
        prev = json.loads((ROOT / "reports" / "r742" / "metadata_errata.json").read_text(encoding="utf-8"))
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "c0fa041d9d6bfea04749e26cd6385b00ca1ae1f4bf97a1332ae0d9b07241efd1")
        log = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in before_log.rows)
        self.assertEqual(hashlib.sha256(log.encode("utf-8")).hexdigest(),
                         "193313f3682ae4d4248ec36b635ba93f1725c8df856487bc0d35f14672dc66d8")
        text = json.dumps(r742_layer, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), prev["layer"]["sha256"])
        self.assertEqual(prev["layer"]["sha256"], "dbfa13cdd7c0d3227fe3c1e96cc01c22856b9a75ae1e04edcc76bb8255f3727e")
        r742 = self.mod.r742
        moved = {r: sorted(k for k in set(r742_layer[r]) | set(before[r]) if k != "r710"
                           and r742_layer[r].get(k) != before[r].get(k)) for r in r742_layer}
        moved = {r: v for r, v in moved.items() if v}
        self.assertEqual(set(moved), set(r742.TEXT))
        self.assertEqual({r: v for r, v in moved.items() if v != ["translatedWords"]},
                         {"DRAZg1": ["site", "support"], "LACHZa1": ["site"], "MAZb15": ["context"],
                          "PEWs": ["support"], "PEWy5": ["context"], "PEZg6": ["context", "support"],
                          "PHWy42": ["support"], "THEZg5": ["support"], "TROZg1": ["support"],
                          "TROZg2": ["support"], "KYZg1": ["support"], "PETSWc": ["site"], "TYZg1": ["support"]})
        meta = {r: (r742_layer[r]["support"], r742_layer[r]["site"], r742_layer[r]["context"])
                for r in ("DRAZg1", "LACHZa1", "MAZb15", "PEWs", "PEWy5", "PEZg6", "PHWy42", "THEZg5", "PEZg5",
                          "TROZg1", "TROZg2", "KYZg1", "PETSWc", "TYZg1")}
        self.assertEqual(meta, {"DRAZg1": ("Clay object", "Drama", ""), "LACHZa1": ("Stone vessel", "Tel Lachish", ""),
                                "MAZb15": ("Clay vessel", "Malia", "MMIII"), "PEWs": ("Nodule", "Petras", ""),
                                "PEWy5": ("Nodule", "Petras", "LMIB"), "PEZg6": ("Clay object", "Petras", "MMIII"),
                                "PHWy42": ("Nodule", "Phaistos", "MMII"), "THEZg5": ("Clay object", "Thera", ""),
                                "PEZg5": ("Stone object", "Petras", "LMIB"), "TROZg1": ("Clay object", "Troy", ""),
                                "TROZg2": ("Clay object", "Troy", ""), "KYZg1": ("Clay object", "Kythera", "LMIA"),
                                "PETSWc": ("Roundel", "Petsophas", ""), "TYZg1": ("Clay object", "Tylissos", "LMI")})
        self.assertEqual(r742_layer["LAZb1(bis)"]["site"], "Larani")
        gl = {r: (r742_layer[r]["transliteratedWords"][i], before[r]["translatedWords"][i],
                  r742_layer[r]["translatedWords"][i])
              for r, i in (("HT56a", 3), ("HT108", 18), ("HT113ter", 0), ("IOZa3", 3), ("KH1", 0), ("KH50", 5),
                           ("KNZb4", 0), ("HT135a", 14), ("KH9", 9), ("ZA20", 3), ("HT23b", 10))}
        self.assertEqual(gl, {"HT56a": ("SA[", "flax", "SA"), "HT108": ("JU[", "flour", "JU"),
                              "HT113ter": ("]MI[", "liquid?", "MI"), "IOZa3": ("AU[", "pig", "AU"),
                              "KH1": ("]JE", "3/4", "JE"), "KH50": ("]JE", "3/4", "JE"),
                              "KNZb4": ("]JU", "flour", "JU"),
                              "HT135a": ("]MI", "liquid?", "liquid?"), "KH9": ("MI[", "liquid?", "liquid?"),
                              "ZA20": ("]MI[", "liquid?", "liquid?"), "HT23b": ("]MU[", "bovine", "bovine")})
        self.assertEqual([r for r in before_log.rows if r[1] == "H"], [r for r in r742_log.rows if r[1] == "H"])
        self.assertEqual([list(r) for r in r742_log.rows if r[1] == "G11"], prev["g11_rows"])
        self.assertEqual(len([r for r in r742_log.rows if r[1] == "H"]), prev["step_h"]["r742_rows"])
        self.assertEqual((len(prev["g11_rows"]), prev["step_h"]["r742_rows"]), (22, 607))
        self.assertEqual(len([r for r in r742_log.rows if r[1] == "G11"]), self.manifest["corrections"]["G11"])
        self.assertEqual((len(before_log.rows), len(before_log.by_rec)), (1285, 465))
        self.assertEqual((len(r742_log.rows), len(r742_log.by_rec)), (1307, 471))
        self.assertEqual(prev["corrections"]["r742"], [1307, 471])
        self.assertIn("r742_module", self.manifest["inputs"])
        self.assertEqual({r[2] for r in r742_log.rows if r[1] == "G11"},
                         {"support_metadata", "site_metadata", "context_metadata", "gloss_as_the_reading"})
        self.assertEqual({rid: r742_layer[rid]["r710"]["corrections"][-2:] for rid in ("HT56a", "PEZg6", "THEZg5")},
                         {"HT56a": ["G11", "H"], "PEZg6": ["G10", "G11"], "THEZg5": ["G11"]})
        annotated = {r for r in r742_layer if r742_layer[r].get("r710") != before[r].get("r710")}
        self.assertEqual(annotated, set(r742.TEXT) | set(r742.OPEN_VARIANTS) | set(r742.FLAGS_REPLACED)
                         | set(r742.FLAGS))
        self.assertEqual(len(annotated), 28)
        counts = self.mod.r735.annotation_counts(r742_layer)
        self.assertEqual(counts, prev["annotations"]["r742"])
        self.assertEqual((counts["open_variant_records"], counts["open_variants"], counts["resolved_variant_records"],
                          counts["flags"]), (158, 209, 17, 91))
        self.assertEqual(r742_log.held, before_log.held)
        self.assertEqual(len(r742_log.held), 111)
        with self.assertRaises(ValueError):                            # R742 is defined on top of R741
            self.mod.build(with_r741=False, with_r742=True)

    def test_step_g13(self):
        """R746: the layer without it is R743's (2a2a7e75..., change log 3bb7e176...); the content moves in exactly step
        G13's records: the fields outside the text that its rows name (context, site), and the text of the records
        whose text it edits; step H's rows and withheld marks move as R746's tables name them, and nowhere else;
        G13's and H's rows are the manifest's, which pins R746's module and R744's dating table; the annotations move
        in the records that R746's tables name; every record's three token lists are in step; R746 needs R743. The
        records and the counts are taken from R746's tables (R746's own tests hold them to typed numbers)."""
        _, before, before_log, *_ = self.mod.build(with_r746=False)
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208")
        log = "record\tcorrection\tkind\tlocus\tbefore\tafter\tref\n" + "".join(
            "\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in row) + "\n" for row in before_log.rows)
        self.assertEqual(hashlib.sha256(log.encode("utf-8")).hexdigest(),
                         "3bb7e176f113028cc72f43adcb7aba86976ed8433e06d5da455ae1e7d2e729b2")
        r746 = self.mod.r746
        text_fields = set(r746.TEXT_FIELDS)
        moved = {r: {k for k in set(self.built[r]) | set(before[r]) if k != "r710"
                     and self.built[r].get(k) != before[r].get(k)} for r in self.built}
        moved = {r: v for r, v in moved.items() if v}
        self.assertEqual(set(moved), set(r746.TEXT))
        self.assertEqual({r: v - text_fields for r, v in moved.items()},
                         {r: {x[1] for x in s.get("metadata", [])} for r, s in r746.TEXT.items()})
        self.assertEqual({r for r, v in moved.items() if v & text_fields},
                         {r for r, s in r746.TEXT.items() if s.get("edits")})
        self.assertLessEqual({x[1] for s in r746.TEXT.values() for x in s.get("metadata", [])}, {"context", "site"})
        rows = [r for r in self.log.rows if r[1] == "G13"]
        self.assertEqual({r[0] for r in rows}, set(r746.TEXT))
        self.assertEqual(len(rows), self.manifest["corrections"]["G13"])
        self.assertEqual(len([r for r in self.log.rows if r[1] == "H"]), self.manifest["corrections"]["H"])
        self.assertEqual((len(self.log.rows), len(self.log.by_rec)),
                         (sum(self.manifest["corrections"].values()), self.manifest["changed_records"]))
        self.assertEqual([r for r in self.log.rows if r[1] not in ("G13", "H")],        # the earlier steps' rows stay
                         [r for r in before_log.rows if r[1] != "H"])
        hrows = lambda lg, rid: sorted((r[3], r[4], r[5]) for r in lg.rows if r[0] == rid and r[1] == "H")  # noqa: E731
        h_moved = {r: (sorted(set(hrows(before_log, r)) - set(hrows(self.log, r))),
                       sorted(set(hrows(self.log, r)) - set(hrows(before_log, r))))
                   for r in self.built if hrows(self.log, r) != hrows(before_log, r)}
        want = {}
        for rid, i, a, b in r746.H_GONE:
            want.setdefault(rid, ([], []))[0].append((f"token {i}", a, b))
        for rid, i, a, b in r746.H_ADDED:
            want.setdefault(rid, ([], []))[1].append((f"token {i}", a, b))
        for rid, i, a, b, c, d in r746.H_CHANGED:
            want.setdefault(rid, ([], []))[0].append((f"token {i}", a, b))
            want[rid][1].append((f"token {i}", c, d))
        self.assertEqual(h_moved, {rid: (sorted(gone), sorted(come)) for rid, (gone, come) in want.items()})
        self.assertLessEqual(set(h_moved), {r for r, s in r746.TEXT.items() if s.get("edits")})
        self.assertEqual({k: tuple(v) for k, v in self.log.held.items() if before_log.held.get(k) != v},
                         {(rid, i): (label, mark) for rid, i, label, mark in r746.HELD_ADDED})
        self.assertEqual({k: tuple(v) for k, v in before_log.held.items() if self.log.held.get(k) != v},
                         {(rid, i): (label, mark) for rid, i, label, mark in r746.HELD_GONE})
        for key in ("r746_module", "r744_dating_table"):
            self.assertIn(key, self.manifest["inputs"])
        self.assertEqual([rid for rid, rec in self.committed.items() if not r746.in_step(rec)], [])
        for rid, spec in r746.TEXT.items():                            # G13 stands before H in a record's corrections
            done = self.built[rid]["r710"]["corrections"]
            self.assertEqual([c for c in done if c != "H"][-1], "G13", rid)
            self.assertEqual([c for c in done if c not in ("G13", "H", "M")], spec["after_steps"], rid)   # M aside
        annotated = {r for r in self.built if self.built[r].get("r710") != before[r].get("r710")}
        self.assertEqual(annotated, set(r746.TEXT) | set(r746.OPEN_VARIANTS) | set(r746.VARIANT_NOTES)
                         | set(r746.FLAGS_REPLACED) | set(r746.FLAGS))
        counts = self.mod.r735.annotation_counts(self.built)
        self.assertEqual((counts["open_variant_records"], counts["open_variants"], counts["resolved_variant_records"],
                          counts["flags"], counts["flag_records"]),
                         (self.manifest["open_variant_records"], self.manifest["open_variants"],
                          self.manifest["resolved_variant_records"],
                          sum(len(v) for v in self.manifest["flags"].values()), len(self.manifest["flags"])))
        was = self.mod.r735.annotation_counts(before)
        self.assertEqual(counts["flags"] - was["flags"], sum(len(v) for v in r746.FLAGS.values()))
        self.assertEqual(counts["open_variants"] - was["open_variants"],
                         sum(len(v) for v in r746.OPEN_VARIANTS.values()))
        self.assertEqual(counts["resolved_variants"], was["resolved_variants"])
        with self.assertRaises(ValueError):                            # R746 is defined on top of R743
            self.mod.build(with_r743=False, with_r746=True)

    def test_token_and_glyph_lists_stay_aligned(self):
        for rid, rec in self.committed.items():
            b = self.base[rid]
            if len(b.get("transliteratedWords") or []) == len(b.get("words") or []):
                self.assertEqual(len(rec.get("transliteratedWords") or []), len(rec.get("words") or []), rid)


if __name__ == "__main__":
    unittest.main()
