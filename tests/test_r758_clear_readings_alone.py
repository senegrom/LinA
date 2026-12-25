"""The main results on clear readings alone (R758): the marks find their places, a marked token counts as damaged, the
report is made again, and the documents have its numbers."""
import importlib.util
import json
import re
import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "analysis/r758_clear_readings_alone.py"


def load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


def mark(doc: str, at: int, kind: str, norm: str) -> dict:
    return {"doc_id": doc, "tok_index": str(at), "kind": kind, "norm": norm}


class Marks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("test_r758", SCRIPT)

    def test_a_number_and_its_fraction_are_one_item(self):
        words = ["KU-RO", "\n", "TE", "20", "¹⁄₂", "\n", "3", "SI", "4"]
        items = self.m.merged(words)
        self.assertEqual([x for _, x in items], ["KU-RO", "\n", "TE", Fraction(41, 2), "\n", Fraction(3),
                                                 "SI", Fraction(4)])
        self.assertEqual(items[3][0], [3, 4])

    def test_values(self):
        for t, v in (("17", 17), ("³⁄₄", Fraction(3, 4)), ("≈ ¹⁄₆", Fraction(1, 6)), ("¹⁄₁₆", Fraction(1, 16)),
                     (".3", 0), ("\U00010749", 0), ("?", 0), ("KU-RO", None), ("[?]", None), ("—", None)):
            self.assertEqual(self.m.value(t), v, t)

    def test_places(self):
        corpus = {"A1": {"transliteratedWords": ["RA₂-TI", "3", "\n", "RA₂-TI", "3", "¹⁄₂", "\n", "SU-KU", "5"]}}
        rows = [mark("A1", 3, "WORD", "RA2-TI"), mark("A1", 4, "NUM", "7/2"), mark("A1", 6, "WORD", "SU-KI"),
                mark("A1", 7, "NUM", "6"), mark("B9", 0, "WORD", "SU")]
        places, left = self.m.align(corpus, rows)
        # the second RA2-TI, both parts of 3 1/2, SU-KU for the table's SU-KI
        self.assertEqual(places, {"A1": {3, 4, 5, 7}})
        self.assertEqual(left, [["A1", "6"], ["B9", "SU"]])       # a number is not taken for another

    def test_a_marked_token_counts_as_damaged(self):
        corpus = {"A1": {"transliteratedWords": ["TE", "3", "SU["], "words": ["a", "b", "c" + self.m.LOST]}}
        out = self.m.struck(corpus, {"A1": {1, 2}})
        self.assertEqual(out["A1"]["transliteratedWords"], ["TE", "3[", "SU["])
        self.assertEqual([self.m.LOST in g for g in out["A1"]["words"]], [False, True, True])
        self.assertEqual(corpus["A1"]["transliteratedWords"][1], "3")

    def test_the_exact_test(self):
        self.assertAlmostEqual(self.m.tail(2, 2, 2, 4), 1 / 6)     # both of two marks fall on the two of four
        self.assertAlmostEqual(self.m.tail(0, 2, 2, 4), 1.0)
        self.assertAlmostEqual(self.m.tail(1, 2, 2, 4), 5 / 6)


class TheReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("test_r758_report", SCRIPT)
        cls.old = json.loads(cls.m.OUT_JSON.read_text(encoding="utf-8"))
        cls.new = json.loads(json.dumps(cls.m.build(), ensure_ascii=False))

    def test_made_again(self):
        self.assertEqual(self.new, self.old)
        self.assertEqual(self.m.OUT_RESULTS.read_text(encoding="utf-8"), self.m.text(self.new))

    def test_the_whole_corpus_gives_the_papers_numbers(self):
        paper = json.loads((ROOT / "reports/r750/short_paper_numbers.json").read_text(encoding="utf-8"))[
            "on_the_version_before"]                                   # the paper counts on a newer version since R764
        all_ = self.new["counts_all"]
        self.assertEqual(self.new["share"]["all"]["items"], paper["understood"]["everything_written"])
        self.assertEqual(self.new["share"]["all"]["can_be_followed"][0], paper["understood"]["can_be_followed"][0])
        self.assertEqual(all_["word_before_goods"], paper["order"]["word_first"])
        self.assertEqual(all_["words_of_account"]["haghia_triada"], paper["offices"]["haghia_triada"])
        self.assertEqual(all_["last_vowel_e"], paper["last_vowels"]["linear_a_e"])
        lists = self.new["totals"]["lists"]
        self.assertEqual([len(lists), sum(r["agrees"] for r in lists)],
                         [paper["totals"]["with_a_list"], paper["totals"]["agree_with_the_list"]])

    def test_most_marks_find_a_place(self):
        marks = self.new["marks"]
        self.assertLess(len(marks["not_placed"]), 0.03 * marks["in_the_table"])

    def test_the_documents_have_the_numbers(self):
        t, share, clear = self.new["totals"], self.new["share"]["clear"], self.new["counts_clear"]
        a, b = t["with_a_marked_entry"]["agree"], t["with_a_marked_entry"]["do_not"]
        words = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven"]
        section = re.search(r"## 54\. (.*?)(?=## 55\. |$)", flat("docs/REEVALUATION_2026_09.md"), re.S)[1]
        for s in (f"{share['can_be_followed'][0]:,} of {share['items']:,}", f"p = {t['with_a_marked_entry']['p']:.4f}",
                  f"{clear['word_before_goods'][0]} of {clear['word_before_goods'][1]}",
                  f"{clear['words_of_account']['haghia_triada'][0]} of {clear['words_of_account']['haghia_triada'][1]}",
                  f"{clear['vowels_first']['vowels'][0]} of {clear['vowels_first']['vowels'][1]}",
                  f"{t['marked_entries']['do_not'][0]} of {t['marked_entries']['do_not'][1]}",
                  f"{words[t['all_numbers_clear'][0] - 1]} of the {words[t['all_numbers_clear'][1] - 1]}"):
            self.assertIn(s, section)
        self.assertEqual([a[0], b[0]], [2, 8])
        self.assertIn("eight of the ten", section)
        self.assertEqual([a[0], b[0]], [
            self.new["totals_with_youngers_marks"]["with_a_marked_entry"]["agree"][0] + 1, 8])   # HT 13's 18

    def test_the_numbers_doubted_in_print(self):
        raw = json.loads((ROOT / "data/corpus_current/linear_a_current.json").read_text(encoding="utf-8"))
        places = self.m.in_print(raw)
        words = lambda rid: [raw[rid]["transliteratedWords"][i] for i in sorted(places[rid])]
        self.assertEqual([words("HT13"), words("HT104"), words("HT27a")[:3]],
                         [["18"], ["20", "¹⁄₂"], ["90", "20", "43"]])
        old = raw["HT13"]["transliteratedWords"]
        raw["HT13"]["transliteratedWords"] = [t if t != "18" else "19" for t in old]
        with self.assertRaises(SystemExit):                                   # another figure than the print's
            self.m.in_print(raw)


if __name__ == "__main__":
    unittest.main()
