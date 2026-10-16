"""R728: lineara.xyz PR #14's reading corrections as data. Every edit names the baseline tokens and fragments it
expects; the corrected records follow from the tables, with their token lists in step; each correction does what its
evidence says; the recorded check against the PR's final build holds, and is repeated where the build is present (the
census on R728's own layer, rebuilt without R729's step G); MA 4a is recorded, not applied; KH 101 is a single entry in
the baseline."""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r728"
DIV = "\U00010101"


def _module():
    spec = importlib.util.spec_from_file_location("r728_errata_test", ROOT / "analysis" / "r728_pr14_errata.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r728_errata_test"] = mod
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


class R728PR14Errata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _module()
        cls.base = json.loads(cls.mod.BASELINE.read_text(encoding="utf-8"))
        cls.data = json.loads((REPORT / "pr14_errata.json").read_text(encoding="utf-8"))
        cls.fixed = cls.mod.apply_errata(cls.base)

    def test_every_edit_names_the_baseline_tokens_it_expects(self):
        self.assertEqual(self.mod.guards(self.base), [])
        broken = json.loads(json.dumps(self.base["PE1"]))
        broken["transliteratedWords"][0] = "U-KA-RE"
        with self.assertRaises(AssertionError):
            self.mod.apply_record("PE1", broken)

    def test_corrected_records_follow_from_the_tables(self):
        self.assertEqual(self.fixed, self.data["corrected_records"])
        self.assertEqual(sorted(self.fixed), sorted(self.mod.TEXT))
        for rid, rec in self.fixed.items():
            self.assertEqual(len(rec["words"]), len(rec["transliteratedWords"]), rid)
            self.assertEqual(len(rec["words"]), len(rec["translatedWords"]), rid)

    def test_each_correction(self):
        c = self.fixed
        tw = {rid: [t for t in rec["transliteratedWords"] if t != "\n"] for rid, rec in c.items()}
        self.assertEqual(tw["PE1"][:2], ["U-KA-RE", "A-SE-SI-NA"])                       # word division
        self.assertEqual("".join(c["PE1"]["words"][:2]), self.base["PE1"]["words"][0])   # the glyphs only re-divided
        self.assertEqual(c["PE1"]["parsedInscription"], self.base["PE1"]["parsedInscription"])
        self.assertEqual(tw["SYZa2"], ["A-TA-I-*301-WA-JA", DIV, "JA-SU-MA-TU", "OLIV", DIV, "U-NA-KA-NA-SI", "OLE",
                                       "A-JA"])                                             # logograms; divider, not 1
        self.assertNotIn("\U00010107", c["SYZa2"]["parsedInscription"] + c["SYZa2"]["transcription"])
        self.assertEqual(tw["SKOZc1"][-1], "QA-KI-ZU")
        self.assertEqual(c["SKOZc1"]["words"][-1][-2], "\U00010640")                     # ZU's glyph
        za = c["ZA6a"]
        self.assertNotIn(DIV, za["words"] + za["transliteratedWords"])
        self.assertNotIn(DIV, za["parsedInscription"] + za["transcription"])
        za_lines = lines(za["words"])                                                   # one entry per line, as the
        self.assertEqual(["".join(x) for x in za_lines], za["parsedInscription"].split("\n"))   # glyph string has them
        self.assertNotIn([], za_lines)
        self.assertEqual(tw["GOWc3"], ["*809", "20", "2"])
        self.assertNotIn(",", c["GOWc3"]["parsedInscription"] + c["GOWc3"]["transcription"])
        k = c["KNZg57b"]
        self.assertEqual(k["words"], self.base["KNZg57b"]["words"])                      # the words do not change
        self.assertEqual(k["parsedInscription"], "".join(k["words"]))
        self.assertEqual(k["transcription"], "".join(k["words"]))
        self.assertNotEqual(k["parsedInscription"], self.base["KNZg57a"]["parsedInscription"])
        for rid in ("HTW231d", "HTW231e", "HTW231f"):
            self.assertEqual([c[rid][f] for f in self.mod.LISTS], [[], [], []], rid)
            self.assertEqual(self.base[rid]["words"], ["None"], rid)

    def test_recorded_build_check(self):
        chk = self.data["build_check"]
        self.assertIsNotNone(chk)
        self.assertTrue(all(chk["text_equal_to_build"].values()))
        self.assertEqual(sorted(chk["text_equal_to_build"]), sorted(self.mod.TEXT))
        self.assertTrue(chk["other_fields_as_recorded"])
        self.assertEqual(chk["other_fields_moved_by_the_build"], self.mod.OUTSIDE)
        self.assertTrue(chk["ma4a_build_reads_63_at_the_recorded_token"])
        self.assertTrue(chk["kh101_baseline_equals_build_text"])
        self.assertEqual(self.data["build_sha256"], self.mod.BUILD_SHA256)
        cen = self.data["census"]
        self.assertEqual(cen["F"], sorted(self.mod.TEXT))
        self.assertEqual(cen["open_variant"], ["MA4a"])
        self.assertEqual(cen["upstream_not_pr14"], list(self.mod.UPSTREAM_NOT_PR14))
        self.assertEqual(cen["unexplained"], [])

    def test_against_the_build_where_present(self):
        if not self.mod.BUILD.exists():
            self.skipTest("the PR build is a local copy (set LINA_PR14_BUILD)")
        self.assertEqual(hashlib.sha256(self.mod.BUILD.read_bytes()).hexdigest(), self.mod.BUILD_SHA256)
        build = self.mod.read_build(self.mod.BUILD)
        self.assertEqual(self.mod.build_check(self.base, self.fixed, build), self.data["build_check"])
        spec = importlib.util.spec_from_file_location("r710_for_r728_errata_test",
                                                      ROOT / "analysis" / "r710_current_corpus.py")
        r710 = importlib.util.module_from_spec(spec)
        sys.modules["r710_for_r728_errata_test"] = r710
        spec.loader.exec_module(r710)
        layer = r710.build(with_r729=False)[1]                  # R728's layer (R729's step G came later)
        self.assertEqual(self.mod.census(self.base, build, layer), self.data["census"])

    def test_ma4a_recorded_not_applied(self):
        self.assertNotIn("MA4a", self.mod.TEXT)
        v = self.mod.OPEN_VARIANTS["MA4a"][0]
        self.assertEqual((v["baseline"], v["alternative"]), ("53", "63"))
        i = self.mod.MA4A_BUILD["index"]
        self.assertEqual(self.base["MA4a"]["transliteratedWords"][i], "53")
        spec = importlib.util.spec_from_file_location("r710_for_r728_ma4a_test",
                                                      ROOT / "analysis" / "r710_current_corpus.py")
        r710 = importlib.util.module_from_spec(spec)
        sys.modules["r710_for_r728_ma4a_test"] = r710
        spec.loader.exec_module(r710)
        cur = r710.build(with_r729=False)[1]            # R728's layer (R730's step G2 later split MA 4a's first token)
        self.assertEqual(cur["MA4a"]["transliteratedWords"][i], "53")
        self.assertIn(v, cur["MA4a"]["r710"]["open_variants"])
        self.assertNotIn("corrections", cur["MA4a"]["r710"])

    def test_kh101_is_one_entry_in_the_baseline(self):
        raw = self.mod.BASELINE.read_text(encoding="utf-8")
        self.assertEqual(raw.count('"KH101": {'), 1)
        self.assertEqual(self.base["KH101"]["transliteratedWords"], ["32", "CYP", "\n", "³⁄₄"])   # the populated entry
        self.assertIn("KH101", self.mod.NOT_IN_BASELINE)

    def test_recorded_inputs(self):
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.text_sha(self.mod.BASELINE))
        self.assertTrue(self.data["post_hoc"])


if __name__ == "__main__":
    unittest.main()
