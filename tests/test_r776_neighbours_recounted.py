"""R776: the two counts of other projects that were made again on our corpus (analysis/r776_neighbours_recounted.py), on
small cases worked out by hand; the committed report comes from the committed program."""
import importlib.util
import json
import os
import random
import unittest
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
