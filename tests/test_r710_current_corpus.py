"""R710 current corpus: regenerates in memory and must equal the committed layer; spot checks of each correction class."""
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

    def test_manifest_and_changelog_agree(self):
        rows = LOG.read_text(encoding="utf-8").strip().split("\n")[1:]
        self.assertEqual(len(rows), sum(self.manifest["corrections"].values()))
        self.assertEqual(len(rows), len(self.log.rows))
        self.assertEqual(self.manifest["inputs"]["baseline"],
                         hashlib.sha256((ROOT / "data" / "lineara.xyz" / "inscriptions.json").read_bytes()).hexdigest())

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
        self.assertIn("MA+RU+ME", tw("HT24a"))                           # B2: monogram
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
        self.assertEqual(self.committed["MA4a"]["transliteratedWords"][7], "53")      # recorded, not applied
        self.assertEqual(self.committed["MA4a"]["r710"]["open_variants"][0]["alternative"], "63")
        self.assertIn("flags", self.committed["KNZg57b"]["r710"])
        self.assertEqual(self.committed["ZA1a"]["support"], "Tablet")    # M: metadata
        self.assertIn("U-NA-RU-KA-[?]-JA-SI", tw("PKZa12"))              # H: hidden damage explicit
        self.assertIn("flags", self.committed["MIZb3"]["r710"])

    def test_step_f_touches_only_its_records(self):
        before = self.mod.build(with_r728=False)[1]
        moved = sorted(r for r in self.built if {k: v for k, v in self.built[r].items() if k != "r710"}
                       != {k: v for k, v in before[r].items() if k != "r710"})
        self.assertEqual(moved, sorted(self.mod.r728.TEXT))
        rows = [r for r in self.log.rows if r[1] == "F"]
        self.assertEqual(len(rows), self.manifest["corrections"]["F"])
        self.assertIn("r728_module", self.manifest["inputs"])

    def test_token_and_glyph_lists_stay_aligned(self):
        for rid, rec in self.committed.items():
            b = self.base[rid]
            if len(b.get("transliteratedWords") or []) == len(b.get("words") or []):
                self.assertEqual(len(rec.get("transliteratedWords") or []), len(rec.get("words") or []), rid)


if __name__ == "__main__":
    unittest.main()
