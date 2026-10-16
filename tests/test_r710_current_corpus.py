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
                   "r729_module": "r729_open_items_errata.py", "r730_module": "r730_complex_signs_errata.py"}
        for key, rel in modules.items():                    # pinned as LF text: the same on any checkout
            self.assertEqual(self.manifest["inputs"][key], self.mod.text_sha256(ROOT / "analysis" / rel), key)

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
        self.assertEqual(self.committed["HT24a"]["transliteratedWords"][15:18], ["PA-SA-RI-JA", "*559+ME", "\n"])  # G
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
        """R730's step G2: the layer without it is R729's (d8a5fedc...), G2 moves the text of exactly its records, its
        rows are the manifest's, every G2 record ends with three token lists in step, and G2 needs step G."""
        before = self.mod.build(with_r730=False)[1]
        text = json.dumps(before, ensure_ascii=False, indent=0) + "\n"
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(),
                         "d8a5fedc2fd97513acd684cf4565a2d26e2354ca61af2a2ef6cd184d70940a5f")
        moved = sorted(r for r in self.built if {k: v for k, v in self.built[r].items() if k != "r710"}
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

    def test_token_and_glyph_lists_stay_aligned(self):
        for rid, rec in self.committed.items():
            b = self.base[rid]
            if len(b.get("transliteratedWords") or []) == len(b.get("words") or []):
                self.assertEqual(len(rec.get("transliteratedWords") or []), len(rec.get("words") or []), rid)


if __name__ == "__main__":
    unittest.main()
