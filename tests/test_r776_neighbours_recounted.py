"""R776: the two counts of other projects that were made again on our corpus (analysis/r776_neighbours_recounted.py), on
small cases worked out by hand; the committed report comes from the committed program. by_names() came on 29 December
2026."""
import importlib.util
import json
import os
import random
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r776"


class Recounted(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r776", ROOT / "analysis" / "r776_neighbours_recounted.py")
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.P = cls.m.P
        cls.d = json.loads((FOLDER / "recounted.json").read_text(encoding="utf-8"))

    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(self.m.build(self.d["linear_b"]), self.d)
        text = (ROOT / "analysis" / "r776_neighbours_recounted_results.txt").read_text(encoding="utf-8")
        self.assertEqual(text, "\n".join(self.m.results_lines(self.d)) + "\n")

    @unittest.skipUnless(os.environ.get("LINA_LINEARB_JS"), "local copy of Linear B")
    def test_the_places_of_knossos_are_counted_afresh(self):
        got = self.m.at_the_rate_of_knossos(self.m.R767.tablets()["Knossos"], self.m.the_places(),
                                            self.d["known_places"]["words of the accounts"],
                                            random.Random(f"{self.m.SEED} 3"))
        self.assertEqual(got, self.d["linear_b"]["places"])

    # -------------------------------------------------------------------------------------------- larger amounts first
    def test_one_list(self):
        """5, 2, 2, 1: five unequal pairs, all with the larger one first; 1, 3, 2: one of three"""
        t = self.m.larger_first
        self.assertEqual((t([5, 2, 2, 1]), t([1, 2, 5]), t([4, 4, 4])), (1, -1, None))
        self.assertAlmostEqual(t([1, 3, 2]), -1 / 3)
        self.assertEqual(self.m.usable({"a": [1, 2], "b": [3, 3, 3], "c": [1, 2, 2]}), {"c": [1, 2, 2]})
        self.assertEqual([self.m.amount(self.P.Amount(*x)) for x in ((4, "", True), (4, "J", True), (0, "E", True))],
                         [4, 4.5, .5])

    def test_the_lists_of_a_side(self):
        """The amounts of one kind of goods in the order of the rows; totals, owed ones and damaged ones left out"""
        P, a = self.P, lambda n, whole=True: self.P.Amount(n, "", whole)
        rows = (P.Row("entry", "grain", (a(20),)), P.Row("entry", "oil", (a(3),)), P.Row("entry", "grain", (a(7),)),
                P.Row("rest", None, (a(9),)), P.Row("entry", "grain", (a(5, False),)),
                P.Row("entry", "grain", (a(8), a(1))), P.Row("total", "KU-RO", (a(36),)))
        self.assertEqual(self.m.lists_of({"HT1a": P.Side("HT1", self.m.HT, True, rows)}),
                         {("HT1a", "grain"): [20, 7, 8, 1]})

    def test_against_shuffled_lists(self):
        """Twenty falling lists of four: hardly a shuffle has as much; twenty rising ones: every one has"""
        falling = {(f"HT{i}a", "grain"): [9, 5, 3, 1] for i in range(20)}
        rising = {k: v[::-1] for k, v in falling.items()}
        got, other = (self.m.against_shuffled(x, random.Random(1), 499) for x in (falling, rising))
        self.assertEqual((got["T"], got["larger first, of 100 pairs"], got["p"], got["tablets"]), (1, 100, .002, 20))
        self.assertEqual((other["T"], other["larger first, of 100 pairs"], other["p"]), (-1, 0, 1))
        self.assertEqual(self.m.against_shuffled({}, random.Random(1)), {"lists": 0})

    def test_two_groups(self):
        got = self.m.difference([1.0] * 9, [0.0] * 9, random.Random(2), 999)
        self.assertEqual((got["by"], got["p"]), (1, .001))
        self.assertGreater(self.m.difference([0, 1] * 5, [1, 0] * 5, random.Random(2), 999)["p"], .5)
        lists = {("HT1a", "x"): [3, 2, 1], ("HT1b", "x"): [1, 2, 3], ("HT2", "x"): [3, 2, 1]}
        self.assertEqual(self.m.by_tablet(lists), [0, 1])

    # ------------------------------------------------------------------------------- the lists of names by themselves
    def test_what_is_a_list_of_names(self):
        """Two of three entries with a word are enough, one of two is not; a word that comes twice, or one for an item
        of a set, makes it no list of names"""
        words = ("ka-du", "te-ri", None), ("ka-du", None), (None, None, None), ("ka-du", "ka-du", "te-ri"), (
            "ti-nwa-si-ja", "ko-wa", "ko-wo"), ("ka-du", "te-ri", "o-pe-ro"), ("ka-du", "te-ri", "ma-so", None, None)
        self.assertEqual([*map(self.m.names, map(list, words))], [True] + 6 * [False])

    def made_up(self, *sides) -> dict:
        """Records of Haghia Triada from their rows of tokens; the glyphs matter only for what is lost"""
        out = {}
        for name, text in sides:
            tokens = text.replace("/", "\n").split(" ")
            out[name] = {"name": name, "site": self.m.HT, "support": "Tablet", "transliteratedWords": tokens,
                         "words": ["x" if t != "\n" else t for t in tokens]}
        return out

    def test_a_made_up_archive(self):
        """HT 901 and HT 904 have a total. Of names: 9, 2, 5, 5 (the last has no word; A-DU is in the heading; T 1/5)
        and 4, 4, 1 (T 1). Without words: 7, 3, 1 (T 1) and 1, 2, 2 (T -1). HT 902 and HT 903 have no total: names with
        1, 2, 3 (T -1), and a list with one word twice, so that it is none of names (T 1)"""
        corpus = self.made_up(
            ("HT901", "A-DU GRA / DA-RE 9 / KU-NA 2 / TE-KI 5 / *305 5 / KU-RO 21 / OLE 7 / OLE 3 / OLE 1"),
            ("HT902", "DA-RE GRA 1 / KU-NA GRA 2 / TE-KI GRA 3"), ("HT903", "DA-RE GRA 3 / DA-RE GRA 2 / TE-KI GRA 1"),
            ("HT904", "DA-RE GRA 4 / KU-NA GRA 4 / TE-KI GRA 1 / KU-RO 9 / OLE 1 / OLE 2 / OLE 2"))
        sides, m = self.P.read(corpus, registered=True), self.m
        self.assertEqual(m.first_words(corpus, sides)["HT901", "grain"], ["DA-RE", "KU-NA", "TE-KI", None])
        self.assertEqual(m.groups(sides), {
            m.WITH: {("HT901", "grain"): [9, 2, 5, 5], ("HT901", "oil"): [7, 3, 1], ("HT904", "grain"): [4, 4, 1],
                     ("HT904", "oil"): [1, 2, 2]},
            m.WITHOUT: {("HT902", "grain"): [1, 2, 3], ("HT903", "grain"): [3, 2, 1]}, m.ELSEWHERE: {}})
        with unittest.mock.patch.multiple(m, DEALS=99, SAMPLES=2):
            got = m.by_names(corpus, random.Random(4))
        self.assertEqual([got[kind][g]["T"] for kind in (m.NAMES, m.OTHERS) for g in (m.WITH, m.WITHOUT)],
                         [.6, -1, 0, 1])
        self.assertEqual(got[m.NAMES]["with and without a total"]["by"], 1.6)
        self.assertEqual(got[m.NAMES]["with a total, T without any one tablet"], [.2, 1])

    def test_what_stands_below_ki_ro(self):
        """A heading with KI-RO reaches to a total or a ruled line; R773's reader knows it only beside a number"""
        corpus = self.made_up(("HT905", "DA-RE 5 / KU-NA 4 / TE-KI 3 / KI-RO / DA-RE 1 / KU-NA 2 / KU-RO 15 / TE-KI 6"),
                              ("HT906", "KI-RO / DA-RE 1 / KU-NA 2 / TE-KI 3"))
        sides = self.P.read(corpus, registered=True)
        self.assertEqual(sorted(map(list, self.m.lists_of(sides).values())), [[1, 2, 3], [5, 4, 3, 1, 2, 6]])
        self.assertEqual([*self.m.not_owed(corpus, sides).values()], [[5, 4, 3, 6]])
        left = self.d["by_size"][self.m.NOT_OWED]
        self.assertEqual([left[g]["larger first, of 100 pairs"] for g in (self.m.WITH, self.m.WITHOUT)], [74, 54])
        self.assertTrue(left["with and without a total"]["p"] < .01 and left["the same by tablets"]["p"] < .01, left)

    def test_the_lists_of_names(self):
        """What section 71 and the short paper say of them"""
        n = self.d["by_names"]["names"]
        told = lambda m: (m["lists"], m["tablets"], m["larger first, of 100 pairs"])
        self.assertEqual([told(n[g]) for g in (self.m.WITH, self.m.WITHOUT)], [(12, 11, 69), (14, 12, 62)])
        self.assertTrue(n[self.m.WITH]["p"] < .01 < .05 < n[self.m.WITHOUT]["p"], n)
        self.assertTrue(all(n[q]["p"] > .1 for q in ("with and without a total", "the same by tablets")), n)
        others = self.d["by_names"]["all other lists"]
        self.assertEqual([told(others[g]) for g in (self.m.WITH, self.m.WITHOUT)], [(15, 10, 80), (35, 33, 49)])
        self.assertLess(others["the same by tablets"]["p"], .01)
        self.assertLess(self.d["by_names"][self.m.DRAWN], 50)
        for g in (self.m.WITH, self.m.WITHOUT):                                           # together they are all lists
            self.assertEqual(n[g]["lists"] + others[g]["lists"], self.d["by_size"][g]["lists"])

    def test_the_names_of_linear_b(self):
        """No order of size is seen in them, and none at Knossos without the flocks"""
        b = self.d["linear_b"]["names"]
        self.assertEqual([(b[q]["lists"], b[q]["larger first, of 100 pairs"]) for q in (
            "Knossos", "Pylos", self.m.BOTH, self.m.NO_FLOCKS)], [(25, 56), (42, 52), (67, 54), (54, 51)])
        self.assertTrue(all(m["p"] > .1 for m in b.values()), b)

    @unittest.skipUnless(os.environ.get("LINA_LINEARB_JS") and os.environ.get("LINA_R772_DAMOS"), "local Linear B")
    def test_the_names_of_linear_b_are_counted_afresh(self):
        got = self.m.names_in_linear_b(self.m.documents_of_b(), random.Random(f"{self.m.SEED} 5"))
        self.assertEqual(got, self.d["linear_b"]["names"])

    def test_what_section_71_says_of_the_order(self):
        x = self.d["by_size"]
        self.assertGreater(x[self.m.WITH]["larger first, of 100 pairs"], 70)
        self.assertLess(x[self.m.WITH]["p"], .001)
        self.assertGreater(x[self.m.WITHOUT]["p"], .05)
        self.assertLess(x["with and without a total"]["p"], .01)
        self.assertLess(x["the same by tablets"]["p"], .01)
        self.assertTrue(all(b["p"] < .001 for b in self.d["linear_b"]["by size"].values()))

    # ------------------------------------------------------------------------------------------------ the known places
    def test_names_among_drawn_tablets(self):
        """Ten tablets of two words, one of them a place on every second tablet: 5 of 20 words; all words are drawn"""
        tablets = [[f"xa-{i}", f"pa-{i}" if i % 2 else f"ta-{i}"] for i in range(10)]
        got = self.m.at_the_rate_of_knossos(tablets, {f"pa-{i}" for i in range(10)}, 20, random.Random(3))
        self.assertEqual(got, {"names, on average": 5, "middle 95 of 100": [5, 5], "fewest": 5})
        fewer = self.m.at_the_rate_of_knossos(tablets, {f"pa-{i}" for i in range(10)}, 8, random.Random(3))
        self.assertTrue(fewer["fewest"] < fewer["names, on average"] < 5, fewer)

    def test_the_names_among_the_words(self):
        k = self.d["known_places"]
        self.assertEqual(k["names among them"], ["ka-pa", "pa-i-to"])
        self.assertLessEqual(set(k["names among them"]), set(k["names among these"]))
        self.assertLessEqual(set(k["names among these"]), self.m.the_places())
        self.assertGreater(self.d["linear_b"]["places"]["fewest"], 5 * len(k["names among them"]))


if __name__ == "__main__":
    unittest.main()
