"""R783: the partners of a place, the two kinds of chance of the rule and the fair one on small cases by hand, and the
committed report made again (analysis/r783_places_with_other_vowels.py; the fresh run takes about a minute)."""
import collections
import importlib.util
import json
import random
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r783_places_with_other_vowels.py"
REPORT = ROOT / "reports" / "r783" / "places_with_other_vowels.json"
RESULTS = ROOT / "analysis" / "r783_places_with_other_vowels_results.txt"
PAIRS = ROOT / "reports" / "r783" / "pairs_with_other_vowels.tsv"


class OtherVowels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r783_tested", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.d = json.loads(REPORT.read_text(encoding="utf-8"))

    def words(self, *some) -> list:
        return [self.m.sounds(w) for w in some]

    def test_the_sounds_of_a_word(self):
        self.assertEqual(self.m.sounds("PA-I-TO"), (("p", "a"), ("", "i"), ("t", "o")))
        self.assertEqual(self.m.sounds("KI-RI-TA\u2082"), self.m.sounds("ki-ri-ta"))      # special signs as plain
        self.assertEqual(self.m.sounds("a-nwa-a2"), (("", "a"), ("n", "a"), ("", "a")))
        self.assertIsNone(self.m.sounds("da-*47"))

    def test_partners(self):
        """The same consonants in every place, and as many signs; a word spelled alike is no pair with other vowels"""
        there = self.m.by_consonants(self.words("KU-NI-SU", "PA-I-TO", "TU-RU-SA-I", "A-MA"))
        places = self.words("ko-no-so", "pa-i-to", "tu-ri-so", "e-mi", "pa-ti-to")
        self.assertEqual(self.m.partners(places, there), [3, 2])                            # ko-no-so, pa-i-to, e-mi
        self.assertEqual(self.m.partners(places[1:2], there), [1, 0])

    def test_held(self):
        """Of 199 made-up lists 99 have one, one has five: as many as five in 2 of 200; only six have p below 0.01"""
        self.assertEqual(self.m.held(5, [1] * 99 + [5] + [0] * 99), [5, 0.52, 0.01, 6])

    def test_the_consonants_dealt_anew(self):
        """KU and SU are the only signs with u, KI and SI with i: KU-KI has the consonants k-k in one of four deals"""
        words, places = self.words("KU-KI", "SU-SI"), {"some": self.words("ka-ka")}
        (own, mean, p, _), other = self.m.dealt(words, places, random.Random(1), 4000)["some"]
        self.assertEqual(own, 1)
        self.assertAlmostEqual(mean, 0.5, delta=0.03)                            # k-k by KU-KI or by SU-SI: two of four
        self.assertAlmostEqual(p, 0.5, delta=0.03)
        self.assertEqual(other[:3], [own, mean, p])                                        # never spelled alike
        plain = self.m.dealt(self.words("A-I"), {"some": self.words("e-o")}, random.Random(1), 150)["some"]
        self.assertEqual(plain[0][:3], [1, 1.0, 1.0])                                       # plain vowels stay

    def test_wrong_lists(self):
        there, places = self.m.by_consonants(self.words("KU-NI")), self.words("ka-na", "ka-ma")
        lists = {"all": self.words("ko-no", "ki-ne", "ka-na"), "none": self.words("pa-pa", "ta-ta")}
        got = self.m.wrong_lists(lists, places, there, random.Random(1))
        self.assertEqual(got["all"], [2, [2.0, 100.0], [2.0, 100.0]])            # without ka-na, a place here
        self.assertEqual(got["none"], [2, [0.0, 0.0], [0.0, 0.0]])

    def test_the_exact_chance_of_a_wrong_list(self):
        """Two of three names of two signs, one of which has a partner, and one of two of three signs: (2/3, 1/3) and
        (1/2, 1/2) for one partner or none"""
        pool = {2: self.words("ka-na", "pa-pa", "ta-ta"), 3: self.words("ka-na-sa", "pa-pa-pa")}
        there = self.m.by_consonants(self.words("KU-NI", "KU-NI-SU"))
        for k, chance in enumerate((1, 5 / 6, 1 / 3, 0)):
            self.assertAlmostEqual(self.m.as_many(pool, {2: 2, 3: 1}, there, k), chance)

    def test_made_up_words(self):
        """columns() keeps what stands at each place of the words of one length, ends() also each sign's neighbours"""
        words = self.words("KU-NI-SU", "TU-RU-SA", "SA-RU-TA", "KA-RU-NO", "DI-NA-U", "A-MI-NI-SO", "U-MI-NA-SI",
                           "A-DU")
        at = lambda some: collections.Counter((len(w), i, s) for w in some for i, s in enumerate(w))
        beside = lambda some: collections.Counter((len(w), i, w[i:i + 2]) for w in some for i in range(len(w) - 1))
        rng, seen, groups = random.Random(1), set(), self.m.by_length(words)
        self.assertEqual(sorted((n, len(some)) for n, some in groups.items()), [(2, 1), (3, 5), (4, 2)])
        for _ in range(60):
            self.assertEqual(at(self.m.every(self.m.columns(groups, rng))), at(words))
            made = self.m.every(self.m.ends(groups, rng))
            self.assertEqual(beside(made), beside(words))
            seen |= set(made)
        new = {"-".join(c + v for c, v in w) for w in seen - set(words)}
        self.assertEqual(new, {"tu-ru-ta", "tu-ru-no", "sa-ru-sa", "sa-ru-no", "ka-ru-sa", "ka-ru-ta", "a-mi-na-si",
                               "u-mi-ni-so"})

    def test_inner_vowels_and_one_sign_less(self):
        place, near, far = self.words("ko-no-so", "KU-NI-SU", "KA-NI-SU")
        self.assertEqual([self.m.like(place, near), self.m.like(place, far)], [1, 0])          # o is taken with u
        there = self.m.by_consonants([near, far, *self.words("PA-I-TO", "KU-DO-NI")])
        places = [place, *self.words("pa-i-to", "ku-do-ni-ja", "ma-ma-ma")]
        self.assertEqual(self.m.inner_vowels(places, there), [1, 2])               # the nearest one; none spelled alike
        self.assertEqual(self.m.one_less(places, there), 1)

    def test_names_that_are_planted(self):
        """Unchanged consonants make a partner, changed ones of three signs with three consonants do not"""
        groups = self.m.by_length(self.words("MA-MA-MA", "MI-MA-MI", "JA-JA", "KU-NI-SU"))
        places, rng = self.words("ta-ra-so", "pa-i-to"), random.Random(1)
        self.assertEqual(self.m.partners(places, self.m.planted(groups, places, 0, rng, 0, 0)), [0, 0])
        there = self.m.planted(groups, places, 2, rng, 1, 0)
        self.assertEqual(self.m.partners(places, there), [2, 2])                         # every inner vowel is another
        self.assertEqual(sum(map(len, there.values())), 4)                       # they stand in the place of two words
        self.assertEqual(self.m.partners(places, self.m.planted(groups, places, 2, rng, 0, 1)), [0, 0])

    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(self.m.build(), self.d)
        self.assertEqual("\n".join(self.m.results_lines(self.d)) + "\n", RESULTS.read_text(encoding="utf-8"))

    def test_not_shown(self):
        """By the rule that was fixed before the count, and by the fair chance, on the pairs with other vowels"""
        rule, chance = self.d["the rule"], self.d["fair chance"]
        number, mean, p, _ = rule["consonants dealt anew"][self.m.ALL][1]
        self.assertEqual((number, round(mean)), (8, 4))
        self.assertGreater(p, self.m.LINE)
        for which in (1, 2):                                          # with any vowels, and with other vowels only
            self.assertGreater(rule["wrong lists"]["persons at Knossos, not surely Greek"][which][1], 5)
        for way in (self.m.SIGNS, self.m.ENDS, self.m.PLACES):
            number, mean, p, _ = chance[way][self.m.REST]
            self.assertEqual(number, 8)
            self.assertTrue(6 < mean < 8 and p > .2, (way, mean, p))
            number, mean, p, _ = chance[way][self.m.ALIKE]                 # these are more than chance, but they are four
            self.assertEqual(number, 4)
            self.assertTrue(mean < 1 and p < self.m.LINE, (way, mean, p))

    def test_the_table_of_the_pairs(self):
        """The table made by hand has the pairs of the report that are not spelled alike, each word once"""
        rows = [x.split("\t") for x in PAIRS.read_text(encoding="utf-8").split("\n") if x and x[0] != "#"]
        self.assertEqual({len(r) for r in rows}, {len(rows[0])})
        self.assertEqual({r[0]: [r[1].lower()] for r in rows[1:]},
                         {w: x["words"] for w, x in self.d["pairs"].items() if not x["alike"]})


if __name__ == "__main__":
    unittest.main()
