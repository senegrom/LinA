"""R768: the count finds a division of the signs by goods where there is one, and none where there is none; the
committed report comes from the committed program."""
import collections
import importlib.util
import json
import random
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r768" / "fractions_by_goods.json"


def program():
    spec = importlib.util.spec_from_file_location("r768", ROOT / "analysis" / "r768_fractions_by_goods.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class FractionsByGoods(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = program()
        cls.d = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.measures = json.loads(cls.m.MEASURES.read_text(encoding="utf-8"))
        cls.rows, cls.every, cls.joined = cls.m.rows_of_linear_a()

    def test_g_by_hand(self):
        """Two goods and two signs that never meet: 2 n log 2; the same signs with both goods: nothing."""
        m = self.m
        apart = [("a", "grain", ["T"])] * 5 + [("a", "oil", ["S"])] * 5
        self.assertAlmostEqual(m.g_of(apart), 2 * 10 * 0.6931471805599453)
        self.assertAlmostEqual(m.g_of([("a", g, ["J"]) for g in ("grain", "oil") for _ in range(5)]), 0)
        # a row with two signs counts once with each
        some = [("a", "grain", ["T", "V"]), ("a", "oil", ["S", "V"])]
        self.assertAlmostEqual(m.g_of(some), 2 * 2 * 0.6931471805599453)

    def test_the_names_of_the_signs(self):
        """Unicode names the signs for fractions by the letters of the edition: LINEAR A SIGN A701 A"""
        for glyph, name in self.m.NAMES.items():
            self.assertEqual(unicodedata.name(glyph).split()[-1], name)
        for code, words in self.m.JOINED.items():
            self.assertEqual(unicodedata.name(chr(code)).split()[-1], words.split(":")[0].replace(" ", ""))

    def test_the_line_with_an_early_end_is_the_same_line(self):
        """below_the_line() and p say the same for the same exchanges"""
        m = self.m
        for seed in range(25):
            rng = random.Random(seed)
            some = [(i, g, ["S" if g in m.LIQUID and rng.random() < .35 else rng.choice("JED")])
                    for i, g in enumerate(rng.choices(m.GOODS, k=60))]
            some = m.by_kind(some)
            self.assertEqual(m.below_the_line(some, random.Random(9), 199),
                             m.test(some, random.Random(9), times=199)["p"] < m.LINE, seed)

    def test_fractions_joined_to_the_sign_for_the_good(self):
        """Only with grain and CYP; HT 22 has GRA+L2 with 230, KH 6 CYP+D with J in the number"""
        d = self.d["linear_a"]["joined_to_the_sign_for_the_good"]
        self.assertEqual({r[1] for r in self.joined}, {"grain", "spices"})
        self.assertIn(("HT22", "grain", "GRA+L2", False), self.joined)
        self.assertIn(("KH6", "spices", "CYP+D", True), self.joined)
        self.assertEqual(sum(n for n, _ in d["rows"].values()), len(self.joined))
        self.assertEqual({g: m for g, (_, m) in d["rows"].items()}, {g: self.every[g] for g in self.m.GOODS})
        self.assertEqual(d["with_a_whole_number"], sum(not r[3] for r in self.joined))

    def test_what_is_exchanged(self):
        m, rng = self.m, random.Random(1)
        rows = [("one", g, ["J"]) for g in ("grain", "oil", "wine")] + [("two", g, ["E"]) for g in ("figs", "figs")]
        for _ in range(50):
            inside, free = m.exchanged(rows, rng, True), m.exchanged(rows, rng)
            self.assertEqual(sorted(r[1] for r in inside[:3]), ["grain", "oil", "wine"])
            self.assertEqual([r[1] for r in inside[3:]], ["figs", "figs"])
            for some in (inside, free):
                self.assertEqual([(r[0], r[2]) for r in some], [(r[0], r[2]) for r in rows])
                self.assertEqual(sorted(r[1] for r in some), sorted(r[1] for r in rows))
        self.assertTrue(any(m.exchanged(rows, rng)[3][1] != "figs" for _ in range(20)))

    def test_a_division_is_found_and_none_is_not(self):
        m, rng = self.m, random.Random(2)
        goods = [rng.choice(m.GOODS) for _ in range(120)]
        apart = [(i, g, ["S" if g in m.LIQUID else "T"]) for i, g in enumerate(goods)]
        alike = [(i, g, [rng.choice("JEDB")]) for i, g in enumerate(goods)]
        self.assertLess(m.test(m.by_kind(apart), rng, times=300)["p"], .01)
        found = sum(m.test(m.by_kind([(i, g, [rng.choice("JEDB")]) for i, g, _ in alike]), rng, times=99)["p"] <= .05
                    for _ in range(100))
        self.assertLessEqual(found, 12)                                                    # five of 100 by chance

    def test_the_rows_are_those_of_the_paper(self):
        """R755's count, by its own functions: so many rows with known measured goods, so many with a fraction."""
        m, own = self.m, collections.Counter(r[1] for r in self.rows)
        r750 = m._load("r750_for_the_test_of_r768", ROOT / "analysis" / "r750_short_paper_numbers.py")
        r490 = r750.r747._load("r490_for_the_test_of_r768", "analysis/r490_decipherment_scorecard.py")
        layer = r750.prepared(json.loads(m.CORPUS.read_text(encoding="utf-8")), r490)
        measured = r750.counted_or_measured(layer, r490, r750.Signs(layer, r490))["known_case"]["MEASURED"]
        self.assertEqual((measured["rows"], measured["with_a_fraction"]), (sum(self.every.values()), len(self.rows)))
        self.assertEqual({g: v for g, v in measured["goods"].items()}, {g: [self.every[g], own[g]] for g in own})

    def test_the_report_of_linear_a(self):
        """Everything that is no lot is made again; the lots only roughly"""
        a, new = self.d["linear_a"], self.m.linear_a(self.rows, self.every, self.joined, random.Random(3))
        for key in ("rows_with_known_goods", "rows", "sides", "goods", "dry", "liquid", "signs", "table",
                    "five_times_or_more", "of_one_kind_only", "joined_to_the_sign_for_the_good"):
            self.assertEqual(a[key], new[key], key)
        for one, other in ((a["dry_and_liquid"], new["dry_and_liquid"]), (a["six_goods"], new["six_goods"])):
            for how in ("all", "inside_a_side"):
                self.assertEqual(one[how]["G"], other[how]["G"])
                self.assertAlmostEqual(one[how]["p"], other[how]["p"], delta=.03)
        self.assertEqual(sum(map(sum, a["table"].values())), sum(len(r[2]) for r in self.rows))
        self.assertGreater(a["dry_and_liquid"]["all"]["p"], .1)
        self.assertGreater(a["each_portion_once_on_a_side"]["all"]["p"], .1)
        self.assertGreater(a["each_portion_once_on_a_side"]["dry_and_liquid"]["inside_a_side"]["p"], .1)

    def test_the_known_case(self):
        m, d, rng = self.m, self.d, random.Random(4)
        for name, archive in self.measures.items():
            self.assertEqual({g: sum(v.values()) for g, v in archive.items()}, d["linear_b"][name]["rows"])
            for goods, some in archive.items():                        # T never with a liquid, S never with a dry one
                self.assertNotIn("T" if goods in m.LIQUID else "S", " ".join(some).split())
            self.assertEqual(d["linear_b"][name]["found_of_100"], {"as they are": 100, "a tenth misread": 100})
        again = m.known_case({"Knossos": self.measures["Knossos"]}, d["linear_a"]["goods"], rng, 5)["Knossos"]
        self.assertEqual((again["rows_in_a_sample"], again["found_of_100"]["as they are"]),
                         (d["linear_b"]["Knossos"]["rows_in_a_sample"], 100))
        some = [("a", "oil", [str(i)]) for i in range(50)]
        other = m.misread(some, rng, .1)                                       # signs change places and none is lost
        self.assertEqual(sorted(other, key=lambda r: int(r[2][0])), some)
        self.assertTrue(0 < sum(a != b for a, b in zip(some, other)) <= 5)

    def test_a_small_difference_shows_less_often(self):
        found = self.d["how_small"]
        self.assertTrue(found["0.1"] < 40 < 75 < found["0.2"] <= found["0.3"])

    def test_the_results_are_the_report(self):
        self.assertEqual(self.m.OUT_RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(self.d)) + "\n")


if __name__ == "__main__":
    unittest.main()
