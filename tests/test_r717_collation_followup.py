"""R717: the collation follow-up. The sign/glyph check reproduces from the committed baseline; TY 2's edition value is
its glyph value and is in the current corpus; every sampled flag's recorded corpus value is in its record."""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R717CollationFollowup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r717_test", "analysis/r717_collation_followup.py")
        cls.r715 = _load("r715_for_r717_test", "analysis/r715_reader_collation_errata.py")
        cls.base = json.loads(cls.mod.BASELINE.read_text(encoding="utf-8"))
        cls.data = json.loads((ROOT / "reports" / "r717" / "collation_followup.json").read_text(encoding="utf-8"))

    def test_sign_glyph_check_reproduces(self):
        chk = self.mod.sign_glyph_check(self.base)
        self.assertEqual(chk, self.data["sign_glyph_check"])
        self.assertEqual(chk["disagreements"], [])
        self.assertEqual(chk["count_differs"], chk["count_differs_notation"])

    def test_ty2_is_applied_at_the_glyph_value(self):
        spec = self.r715.NUMERAL_MISREAD["TY2"]
        self.assertEqual(self.r715.glyph_value(self.base["TY2"]["words"][spec["index"]]), int(spec["edition"]))
        cur = json.loads(self.mod.CURRENT.read_text(encoding="utf-8"))
        self.assertIn("84", cur["TY2"]["transliteratedWords"])
        self.assertNotIn("82", cur["TY2"]["transliteratedWords"])
        self.assertEqual(self.r715.UNVERIFIED_NUMERAL, {})

    def test_sampled_corpus_values_are_in_their_records(self):
        for s in self.mod.NUMERAL_FLAG_SAMPLE:
            self.assertIn(s["corpus"], self.base[s["record"]]["transliteratedWords"], s["record"])
            self.assertEqual(s["verdict"], "corpus = edition")

    def test_recorded_input(self):
        self.assertEqual(self.data["input_sha256"]["baseline"],
                         hashlib.sha256(self.mod.BASELINE.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
