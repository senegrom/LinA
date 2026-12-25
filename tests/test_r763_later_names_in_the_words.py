"""R763's further question, on Linear B: names dealt anew keep their make, the count on small lists, the report made again,
the numbers of the section; no word of Linear A is read."""
import importlib.util
import json
import random
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def load():
    spec = importlib.util.spec_from_file_location("test_r763_later", ROOT / "analysis/r763_later_names_in_the_words.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["test_r763_later"] = mod
    spec.loader.exec_module(mod)
    return mod


class SmallLists(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()

    def test_a_word_as_signs(self):
        self.assertEqual(self.m.signs("ko-no-so"), ("KU", "NU", "SU"))                     # o counts as u
        self.assertEqual(self.m.signs("PA-I-TO"), ("PA", "I", "TU"))

    def test_the_last_sign_is_free_and_nothing_else(self):
        names = [("A", "MI", "NI", "SU"), ("TU", "RI", "SU"), ("PA", "I", "TU")]
        self.assertEqual(self.m.standing(names, [("TU", "RI", "JA")]), 1)
        self.assertEqual(self.m.standing(names, [("TU", "RU", "SU"), ("A", "MI", "NI")]), 0)
        self.assertEqual(self.m.standing(names, [("A", "MI", "NI", "SI"), ("PA", "I", "TA"), ("PA", "I", "NE")]), 2)

    def test_names_dealt_anew_keep_their_make(self):
        names = [("A", "B", "C"), ("D", "E", "F"), ("G", "H", "I"), ("A", "K", "L", "M"), ("N", "O", "P", "Q")]
        got = [self.m.dealt(names, random.Random(i)) for i in range(20)]
        for deal in got:
            self.assertEqual([n[0] for n in deal], [n[0] for n in names])                       # the first signs stay
            for size in (3, 4):
                of = lambda ns: [sorted(p) for p in zip(*(n for n in ns if len(n) == size))]
                self.assertEqual(of(deal), of(names))
        self.assertGreater(len({tuple(d) for d in got}), 5)

    def test_p(self):
        names = [(a, b, "X") for a, b in ("AB", "CD", "EF", "GH", "IJ")]
        deals = [self.m.dealt(names, random.Random(i)) for i in range(400)]
        sure = self.m.count(names, [n[:-1] + ("Y",) for n in names], deals)
        self.assertEqual((sure["names"], sure["stand_among_the_words"]), (5, 5))
        self.assertLess(sure["p"], 0.05)
        self.assertEqual(self.m.count(names, [("Z", "Z", "Z")], deals)["p"], 1.0)


class TheReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()
        cls.d = json.loads(cls.m.OUT_JSON.read_text(encoding="utf-8"))

    def test_made_again_and_no_word_of_linear_a_is_read(self):
        opened, real_open, real_read = [], Path.open, Path.read_text

        def opens(path, *args, **kw):
            opened.append(str(path))
            return real_open(path, *args, **kw)

        def reads(path, *args, **kw):
            opened.append(str(path))
            return real_read(path, *args, **kw)
        with mock.patch.object(Path, "open", opens), mock.patch.object(Path, "read_text", reads):
            self.assertEqual(json.loads(json.dumps(self.m.build())), self.d)
        self.assertTrue(any("zolden" in p for p in opened))
        self.assertEqual([p for p in opened if re.search(r"linear_a|inscriptions|corpus_", p)], [])

    def test_the_results_file_is_the_report(self):
        self.assertEqual(self.m.text(self.d), self.m.OUT_RESULTS.read_text(encoding="utf-8"))

    def test_what_the_section_says(self):
        whole, small = self.d["whole_lists"], self.d["samples_of_linear_a_size"]
        crete, main = whole["Knossos"]["Crete"], whole["Knossos"]["the mainland"]
        self.assertLess(max(crete["p"], main["p"]), 0.01)
        self.assertLess(small["found_at_0.01_pct"], 80)
        text = " ".join((ROOT / "docs/REEVALUATION_2026_09.md").read_text(encoding="utf-8").split())
        for words in (
                f"Of {crete['names']} later names of Cretan places with three or four signs "
                f"{crete['stand_among_the_words']} stand, but for the last sign, among {self.d['words']['Knossos']:,} "
                f"words of Knossos, where chance gives {crete['by_chance']:.0f} (p = {crete['p']:.3f})",
                f"of {main['names']} names of the mainland {main['stand_among_the_words']} do so too (chance "
                f"{main['by_chance']:.0f})",
                f"among those of the other archives ({whole['elsewhere']['Crete']['stand_among_the_words']})",
                f"In samples of {small['words']} words of Knossos",
                f"finds the Cretan names in {small['found_at_0.01_pct']} of 100 cases"):
            self.assertIn(words, text)


if __name__ == "__main__":
    unittest.main()
