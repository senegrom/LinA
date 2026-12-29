"""R765, what a count of sounds can tell of the language of accounts: the count on small lists worked out by hand, the
lists held against the rules in their heads, what must stay unseen, a shorter run beside the report, and the numbers in
the documents (analysis/r765_what_sounds_can_tell.py)."""
import collections
import importlib.util
import json
import os
import random
import re
import sys
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"test_{name}", ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[f"test_{name}"] = mod
    spec.loader.exec_module(mod)
    return mod


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("r765_what_sounds_can_tell")


class TheCount(Base):
    def test_no_word_of_linear_a_is_read(self):
        source = Path(self.m.__file__).read_text(encoding="utf-8")
        for name in ("corpus_", "CURRENT", "account_words", "R761.usable", "R761.count", "R761.build", "R761.held"):
            self.assertNotIn(name, source)

    def test_what_stays_unseen(self):
        """The 77 places, the names at Knossos that are not surely Greek and later Cretan names may be held against
        Greek, and not against the four languages; nor may a list that has more than a quarter of them."""
        m = self.m
        later = [r["written"] for r in m.R761.table(ROOT / "reports" / "r763" / "lists_by_region.tsv")
                 if r["region"] == "Crete"]
        names = m.linear_b()["names of Knossos, the others"]
        for words in (m.linear_b()["towns"], names, later, names[:40] + m.in_all_ways("hittite_words")[0][:100]):
            for q in (m.ANATOLIAN, m.SEMITIC):
                with self.assertRaises(SystemExit):
                    m.ranked(words, m.asked(q))
        self.assertEqual(list(m.ranked(names[:30], m.asked(m.GREEK))), [m.GREEK])
        self.assertEqual(len(m.ranked(m.in_all_ways("hittite_words")[0], m.asked(m.ANATOLIAN, m.SEMITIC))), 2)

    def test_levelled(self):
        for a, b in (("wi-na-to", "i-na-to"), ("ja-qe-ra", "a-ki-ra"), ("da-zo-na", "ta-su-na"), ("de-ma", "ti-ma")):
            self.assertEqual(self.m.cells(a), self.m.cells(b), a)
            self.assertNotEqual(self.m.cells(a, False), self.m.cells(b, False), a)
        row = self.m.R761.ROWS.index
        self.assertEqual(self.m.cells("ka-*47-ra2-to"), (row("k"), 26, 13 + row("r"), 30))
        self.assertEqual(self.m.cells("qa-no-so", False), self.m.R761.cells("qa-no-so"))
        self.assertEqual(self.m.packed("*47-ka"), 0)                                       # nothing but the last sign
        self.assertEqual(self.m.once(["*47-ka", "ka-ta-na", "ka-ta-no", "ka-ta"]), ["ka-ta", "ka-ta-na"])

    def test_a_list_added_up_by_hand(self):
        x, row = self.m.Counted(["ka-ka-ka-to", "a-pi", "*47-so"]), self.m.R761.ROWS.index
        self.assertEqual((x.n, x.size), (2, [2, 2, 2, 2]))
        self.assertEqual((x.sum[row("k")], x.sum[13 + row("k")], x.sum[26], x.sum[30]), (1, 2, 2, 2))
        self.assertEqual((x.square[13 + row("k")], x.square[26], x.signs), (4, 2, (2, 4, 2, 4)))
        self.assertEqual(self.m.share_of_a(["ka-ka-ti", "ke-to-ra", "a-pi"]), 0.6)                 # a a, e o, a

    def test_the_distance_is_that_of_r761(self):
        m, lists, rng = self.m, self.m.linear_b(), random.Random(1)
        for a, b in (("words", "towns"), ("names", "towns"), ("names of Pylos, the others", "words")):
            self.assertAlmostEqual(m.distance(m.Counted(lists[a], False), m.Counted(lists[b], False)),
                                   m.R761.distance(lists[a], lists[b], rng, 600), delta=45)
            for some in (m.CONSONANTS, range(2, 4)):                        # two of the four tables: R761's halves()
                self.assertAlmostEqual(
                    m.distance(m.Counted(lists[a], False), m.Counted(lists[b], False), some),
                    m.R761.distance(lists[a], lists[b], rng, 600, m.R761.BLOCKS[some.start:some.stop]), delta=45)
        words = lists["words"][:]
        rng.shuffle(words)
        self.assertAlmostEqual(m.distance(m.Counted(words[:233]), m.Counted(words[233:])), 0, delta=200)

    def test_the_rank_by_hand(self):
        m, greek = self.m, self.m.linear_b()["words"]
        near, mine = m.Counted(greek[1::2]), greek[::2]
        far = [m.Counted(["wi-ki-wi-ki", "pi-si-pi-si", "ti-ni-ti"] * 20)]
        some = [("X", [near]), ("Y", far), ("Y", [*far, near]), ("Z", far), ("Indo-European", [near])]
        with mock.patch.object(m, "rivals", lambda: some):
            rank = lambda q, own="": round(m.ranked(mine, {q: [m.Counted(greek[1::2])]}, own)[q][0], 3)
            self.assertEqual(rank(m.GREEK), 0.6)                                # two of the four that are not related
            self.assertEqual((rank(m.GREEK, "X"), rank(m.GREEK, "Y")), (0.5, 0.667))
            self.assertEqual(rank("a language without living relatives"), 0.667)
            self.assertEqual(round(m.ranked(mine, {m.GREEK: far})[m.GREEK][0], 3), 1.0)

    def test_what_is_recognised(self):
        for found, which in (({"a": (0.03, 600), "b": (0.4, 700)}, "a"), ({"a": (0.031, 100)}, None),
                             ({"a": (0.01, 601), "b": (0.02, 599)}, "b"), ({"a": (0.01, 300), "b": (0.02, 200)}, "b")):
            self.assertEqual(self.m.recognised(found), which)
        x = [dict(zip("ab", some)) for some in (((0.01, 300), (0.02, 200)), ((0.02, 100), (0.3, 200)),
                                                ((0.6, 900), (0.6, 7)))]
        self.assertEqual(self.m.rates(x, "a"), {"trials": 3, "recognised": 33, "the other pair": 33, "within 10%": 67,
                                                "beyond 50%": 33, "rank": 2.0, "distance": [100, 300, 900]})
        self.assertNotIn("the other pair", self.m.rates([{"a": (0.01, 300)}], "a"))

    def test_samples_and_other_habits(self):
        m, words = self.m, self.m.once(self.m.words_at("Pylos"))
        some = m.sample(words, random.Random(2))
        self.assertEqual((len(some), len(set(some)), m.R761.lengths(some)), (382, 382, m.R761.LENGTHS))
        self.assertEqual(m.sample(words[:50], random.Random(2)), words[:50])
        spoiled = m.sample(some, random.Random(2), 0.1)
        self.assertEqual(len(spoiled), 382)
        self.assertTrue(20 < sum(a != b for a, b in zip(some, spoiled)) < 200)
        self.assertEqual([m.written("qe-ja-do-*47-ra2", x) for x in m.HABITS.values()],
                         ["qi-ja-du-*47-ra", "ke-a-du-*47-ra", "qe-ja-tu-*47-ra"])            # o and u are one vowel
        some = m.now_and_then(["de-ro2-*47-mu-ra2"] * 1000, {"e": ("i", 0.7), "o": ("a", 1)}, random.Random(5))
        self.assertEqual({w[2:] for w in some}, {"-ra-*47-mu-ra2"})
        self.assertEqual(sorted({w[:2] for w in some}), ["de", "di"])
        self.assertAlmostEqual(sum(w[1] == "i" for w in some), 700, delta=50)
        self.assertEqual({w.partition("-")[2] for w in m.now_and_then(["de-ro2-*47-mu-ra2"] * 9, {"e": ("i", 0.5)},
                                                                      random.Random(5))}, {"ro2-*47-mu-ra2"})
        self.assertEqual([m.share_of(v, ["ke-ra-me", "do-e-ro2", "*47-re-u-e", "ko-wa"]) for v in "aeiou"],
                         [14.3, 42.9, 0.0, 28.6, 14.3])                                          # ke ra, do e, re u, ko

    def test_how_much_is_misread(self):
        m, seen = self.m, []
        with mock.patch.object(m.R761, "misread", lambda words, share, rng: seen.append(share) or words):
            m.by_the_rule_of_r761(random.Random(1), 1)
            self.assertEqual(seen, [0.1, 0.2] * 2)
            m.by_the_consonants_alone(random.Random(1), 1)
            self.assertEqual(seen[4:], [0.2] * 2)
            words = m.in_all_ways("hittite_words")[0][:120]
            with mock.patch.object(m, "ranked", lambda front, lists, own="": {q: (0.01, 10.0) for q in lists}):
                m.tried(m.ANATOLIAN, lambda rng: (words, [words]), 1, random.Random(1), 0.1)
                m.against_greek(words, random.Random(1), 1)
        self.assertEqual(seen[6:], [0.1, 0.1])

    def test_lists_made_up(self):
        """Common Greek words and words with the signs of the 77 places: how many of each, and whose signs."""
        m, lists = self.m, self.m.linear_b()
        greek, signs = set(lists["words"]), {s for w in lists["towns"] for s in w.split("-")}
        for n in (0, 38, 51):
            some = m.greek_and_made_up(n, random.Random(n))
            self.assertEqual((len(some), sum(w in greek for w in some[:n])), (m.SIZE, n))
            self.assertLessEqual({s for w in some[n:] for s in w.split("-")}, signs)
        seen = collections.Counter()

        def look(n, rng):
            seen[n] += 1
            return lists["towns"]

        with mock.patch.object(m, "greek_and_made_up", look), mock.patch.object(m, "by_r761", lambda *some: [1, 2, 3]):
            got = m.greek_words_among_names(random.Random(1), 2)
            self.assertEqual(seen, {0: 6, 38: 6, 51: 6, 76: 6, 115: 6})           # three times 2; 13.4% of 382 are 51
            self.assertEqual([k.partition("%")[0] for k in got], "0 0 10 10 13 13 20 20 30 30".split())
            m.by_the_consonants_alone(random.Random(1), 1)
            self.assertEqual(seen, {0: 7, 38: 7, 51: 6, 76: 7, 115: 6})

    def test_a_language_against_lists_without_its_words(self):
        """What is held against the lists, and what is taken out of them before."""
        m, seen = self.m, []
        words, others = m.in_all_ways("hittite_words")[0][:120], m.in_all_ways("luwian_words")[0][:60]

        def look(front, lists, own=""):
            seen.append((front, {q: [x.n for x in some] for q, some in lists.items()}, own))
            return {q: (0.01, 10.0 + (q == m.SEMITIC)) for q in lists}

        with mock.patch.object(m, "ranked", look):
            got = m.tried(m.ANATOLIAN, lambda rng: (words, [words[:20] + others, others]), 2, random.Random(1))
            far = [x.n for x in m.asked(m.SEMITIC)[m.SEMITIC]]
        apart = len(set(others) - set(words))
        self.assertEqual(seen, [(words, {m.ANATOLIAN: [apart, apart], m.SEMITIC: far}, "")] * 2)
        self.assertEqual((got["trials"], got["recognised"], got["the other pair"]), (2, 100, 0))
        for _, name, make in m.cases():
            some, lists = make(random.Random(7))
            self.assertEqual(len(lists), 4, name)
            self.assertGreater(len(some), 100, name)
        marked = {r[way] for r in m.rows_of("luwian_words") if r["in_hittite_texts"] for way in m.WAYS}
        self.assertLessEqual(set(m.luwian_in_hittite_texts(random.Random(7))[0]), marked)

    def test_r761s_distances(self):
        """Words that stand in one of the lists are taken out of it; other habits change the words alone."""
        m, words = self.m, self.m.linear_b()["words"]
        some, rest, instead = words[::2], m.Counted(words[1::2], False), {"e": "i"}
        other = [m.written(w, instead) for w in some]
        for front in (None, other):
            self.assertEqual(m.by_r761(some, front)[1], round(m.distance(m.Counted(front or some, False), rest)))
        self.assertGreater(m.by_r761(some, other)[1], m.by_r761(some)[1] + 500)
        self.assertEqual(m.by_r761(some, other, m.CONSONANTS), m.by_r761(some, None, m.CONSONANTS))     # vowels alone
        self.assertEqual(m.by_r761(some, None, m.CONSONANTS)[1],
                         round(m.distance(m.Counted(some, False), rest, m.CONSONANTS)))
        self.assertEqual(list(m.linear_a().values()), [37, 1448, 1712])
        self.assertEqual(m.told([[600, 900, 900], [100, 2000, 1700], [30, 1448, 1712], [700, 1500, 1800]]), {
            "trials": 4, "Cretan places": [30, 600, 700], "Greek words": [900, 1500, 2000],
            "Greek names": [900, 1712, 1800], "one kind with the places": 75.0, "as far from Greek as Linear A": 50.0,
            "and within 600 of the places": 25.0})

    def test_words_of_tablets(self):
        """A word beside a break is not whole; the words before the first number; words on two tablets."""
        clay = (["ko-no-so pa-ro 5", "a-mi-ni-so [ 3", "pa-ro 2"], ["qa-ra 1 pa-ro", "wa-to 7"], ["4"])
        some = self.m.tablets(load("r761_linear_b_lists"), [("KN", "", [x.split() for x in lines]) for lines in clay])
        self.assertEqual(some, [({"ko-no-so", "pa-ro"}, {"ko-no-so", "pa-ro"}),
                                ({"qa-ra", "pa-ro", "wa-to"}, {"qa-ra"})])
        self.assertEqual(self.m.by_tablets(some, random.Random(3)), {
            "all their words": ["ko-no-so", "pa-ro", "qa-ra", "wa-to"], "words on two tablets or more": ["pa-ro"],
            "words before the first number": ["ko-no-so", "pa-ro", "qa-ra"]})

    def test_a_made_up_archive(self):
        words = self.m.once(self.m.words_at("Pylos"))
        names = {way: [f"mi-mi-{i}" for i in range(400)] for way in self.m.WAYS}
        some, lists = self.m.with_names(lambda rng: (words, [["da-da-da", *words[:9]]]), names, 0.75)(random.Random(4))
        self.assertEqual((len(some), sum(w.startswith("mi-mi") for w in some), lists), (382, 286, [["da-da-da"]]))
        few, _ = self.m.with_names(lambda rng: (words[:10], []), names, 0.8)(random.Random(4))
        self.assertEqual((len(few), sum(w.startswith("mi-mi") for w in few)), (50, 40))


class TheLists(Base):
    """The rules of spelling that the heads of the lists tell, in short: letters to sounds, and the signs by R748."""
    SOUND = {**{x: x for x in "aeiou"}, **dict(zip("bpgkqdtmnlrsšwyjfv", "PPKKKDTMNRRSSWJJPW"))}
    ANATOLIAN = {**SOUND, "z": "Z", "ḫ": "K", "h": "K"}
    SEMITIC = {**SOUND, **dict.fromkeys("śṣzẓ", "S"), **dict.fromkeys("ṭṯ", "T"), "ḏ": "D", "ŋ": "N",
               **dict.fromkeys("ḫġ", "K"), **dict.fromkeys("ḥhʾʿ'", "-")}

    @staticmethod
    def letters(form: str) -> list:
        """The letters without the marks of length; marks that make another sound are kept."""
        out = []
        for c in unicodedata.normalize("NFD", form.lower()):
            if unicodedata.category(c) != "Mn":
                out.append(c)
            elif out[-1][0] not in "aeiou" and c in "\u030c\u032e\u0323\u0331\u0307\u0301":
                out[-1] = unicodedata.normalize("NFC", out[-1] + c)
        return out

    def spelled(self, form: str, table: dict, hittite: bool) -> str:
        """hittite: ku before a, e, i is q; a double t or d is t, a single one between vowels d, any other t."""
        x, sounds, i = self.letters(form), [], 0
        vowel = lambda k: 0 <= k < len(x) and x[k] in "aeiou"
        while i < len(x):
            k = i + 1 + (x[i + 1:i + 3] == ["u", "w"])
            if hittite and x[i] in "kgq" and x[i + 1:i + 2] in (["u"], ["w"]) and k + 1 < len(x) and x[k + 1] in "aei":
                sounds.append("Q")
                i = k
            elif hittite and x[i] in "td":
                sounds.append("D" if vowel(i - 1) and vowel(i + 1) else "T")
                i += x[i + 1:i + 2] in (["t"], ["d"])
            else:
                sounds.append(table[x[i]])
            i += 1
        signs = self.m.glide(self.r748.spell(sounds))
        return "-".join(signs).lower() if len(signs) > 1 else ""

    def test_the_spelling_follows_the_rules(self):
        self.r748 = load("r748_other_languages_control")
        rows = {n: self.m.rows_of(n) for q in (self.m.ANATOLIAN, self.m.SEMITIC) for n in self.m.LISTS[q]}
        self.assertEqual({n: len(r) for n, r in rows.items()},
                         {"luwian_words": 1196, "hittite_words": 1134, "akkadian_words": 2895, "ugaritic_words": 318})
        for name, some in rows.items():
            hittite = name in self.m.LISTS[self.m.ANATOLIAN]
            table = self.ANATOLIAN if hittite else self.SEMITIC
            silent = {**table, **dict.fromkeys("ḫh" if hittite else "ḫġ", "-")}
            for r in some:
                got = [self.spelled(r["form"], sounds, hittite) for sounds in (table, silent)]
                self.assertEqual(got, [r["way_k"], r["way_0"]], r["form"])

    def test_greek_and_the_words_of_the_accounts(self):
        for r in self.m.rows_of("greek_words_cited_from_homer"):
            self.assertEqual(r["written"].replace("-", "").replace("j", "").replace("w", ""), r["key"])
        rows = self.m.rows_of("archives")
        self.assertEqual(list(rows[0]), ["word", "sites"])                                # no text, no tablet, no gloss
        for r in rows:
            self.assertRegex(r["word"], r"^(\*\d+|[a-z][a-z0-9]*)(-(\*\d+|[a-z][a-z0-9]*))+$")
            self.assertTrue(set(r["sites"].split(",")) <= set(self.m.FULL_NAME), r)
        self.assertEqual([len(self.m.once(self.m.words_at(name))) for name in self.m.ARCHIVES], [1291, 1650, 382])

    def test_the_living_languages(self):
        self.assertEqual((len(self.m.living()), len(self.m.rivals())), (106, 106))
        families = [family for family, _ in self.m.rivals()]
        self.assertEqual([len(families) - families.count(x) for x in ("Indo-European", "Afro-Asiatic")], [70, 104])
        nouns = self.m.living()["Finnish"][1]["nouns"]
        self.assertTrue("ka-ra" in nouns[0] and "i-ka-na" in nouns[0] and "i-na" in nouns[1])        # kala, ikkuna

    def test_the_sources_are_named(self):
        readme = flat("reports/r765/README.md")
        for name, some in {
                "luwian_words": ("Melchert", "1993", "without charge"), "hittite_words": ("Sturtevant", "1936"),
                "akkadian_words": ("ORACC", "CC BY-SA 3.0", "Lauinger", "TCMA"), "archives": ("linearb.xyz",),
                "ugaritic_words": ("Wiktionary", "CC BY-SA 4.0"), "living_languages": ("NorthEuraLex", "CC BY 4.0"),
                "greek_words_cited_from_homer": ("Liddell", "Logeion", "Perseus", "CC BY-SA 4.0")}.items():
            text = (ROOT / "reports" / "r765" / f"{name}.tsv").read_text(encoding="utf-8")
            head = " ".join(x.lstrip("# ") for x in text.split("\n") if x.startswith("#"))
            self.assertIn(f"`{name}.tsv`", readme)
            for words in some:
                self.assertIn(words, head, name)
                self.assertIn(words, readme, name)

    def test_the_readme_has_the_numbers(self):
        readme, n = flat("reports/r765/README.md"), lambda x: f"{x:,}"
        for q in self.m.LISTS:
            for name in self.m.LISTS[q]:
                rows, words = self.m.rows_of(name), self.m.in_all_ways(name)[0]
                self.assertRegex(readme, rf"`{name}\.tsv` \| {n(len(rows))} [^|]*\({n(len(words))}\) \|")
        self.assertIn(f"`archives.tsv` | {n(len(self.m.rows_of('archives')))} words", readme)
        families = [family for family, _ in self.m.rivals()]
        self.assertIn(f"{families.count('Uralic')} of the 70 that are not Indo-European are Uralic", readme)
        broken = {r["word"] for r in self.m.R761.table(self.m.ZOLDEN / "lb2_lexicon.tsv")
                  if "Knossos" in r["sites"].split(",")}
        self.assertIn(f"{n(len(broken - self.m.words_at('Knossos')))} of the {n(len(broken))} words that", readme)

    @unittest.skipUnless(os.environ.get("LINA_NORTHEURALEX"), "needs LINA_NORTHEURALEX")
    def test_the_living_languages_made_again(self):
        self.assertEqual(self.m.make_living(Path(os.environ["LINA_NORTHEURALEX"])),
                         self.m.LIVING_TSV.read_text(encoding="utf-8"))

    @unittest.skipUnless(os.environ.get("LINA_LINEARB_JS"), "needs LINA_LINEARB_JS")
    def test_the_words_of_the_accounts_made_again(self):
        self.assertEqual(self.m.make_archives(), self.m.ARCHIVES_TSV.read_text(encoding="utf-8"))


class TheReport(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.d = json.loads(cls.m.OUT_JSON.read_text(encoding="utf-8"))

    def test_the_results_file_is_the_report(self):
        self.assertEqual(self.m.text(self.d), self.m.OUT_RESULTS.read_text(encoding="utf-8"))

    def near(self, a, b, where: str) -> None:
        """A shorter run says the same, but for the luck of the draw: rates are not compared, the distances of samples
        that nothing has spoiled loosely, and what is not drawn has to be the same."""
        if isinstance(a, dict):
            self.assertEqual(list(a), list(b), where)
            for k in a:
                if k == "whole list" or k.startswith("words") or k in ("lists", "of all words"):
                    self.assertEqual(a[k], b[k], f"{where}, {k}")
                elif k == "distance" and isinstance(a[k], list):
                    self.assertLess(abs(a[k][1] - b[k][1]), 150, f"{where}, {k}")
                elif k in self.m.AGAINST:                       # by R761's rule: the middle one (Linear A's: a number)
                    x, y = (v[k][1] if isinstance(v[k], list) else v[k] for v in (a, b))
                    self.assertLess(abs(x - y), 250, f"{where}, {k}")
                elif where.endswith("before the last sign"):
                    self.assertEqual(a[k], b[k], f"{where}, {k}")
                elif isinstance(a[k], dict) and "misread" not in k:
                    self.near(a[k], b[k], f"{where}, {k}")

    def test_a_shorter_run_gives_the_same_picture(self):
        got = json.loads(json.dumps(self.m.build(5)))
        self.near(self.d, got, "report")
        self.assertEqual(self.d["local_trials"], got["local_trials"])                                 # read, not drawn
        self.assertEqual(self.d["by_chance"]["share of a"], got["by_chance"]["share of a"])
        for q in self.m.LISTS:
            a, b = (x["by_chance"][q] for x in (self.d, got))
            self.assertEqual(a["which"], b["which"])                                               # the false friends
            self.assertLess(abs(a["beyond 50%"] - b["beyond 50%"]), 8)
        for x in (self.d, got):                              # as Linear B's scribes wrote, none is as far as Linear A's
            far = {k for k, v in x["by_the_rule_of_r761"].items() if v.get("as far from Greek as Linear A")}
            self.assertLessEqual({"Knossos, e written as i", "Pylos, e written as i"}, far)
            self.assertLessEqual(far, {f"{name}, {habit}" for name in ("Knossos", "Pylos")
                                       for habit in (*self.m.HABITS, *self.m.NOW_AND_THEN)})

    def test_the_local_table_agrees_with_what_can_be_made_again(self):
        local = self.d["local_trials"]["words of the language"]
        for name, x in self.d["the_four_languages"].items():
            q, _, case = name.partition(": ")
            for state in self.m.STATES:
                self.assertLess(abs(x[state]["recognised"] - local[f"{case}; {state}; {q}"]["recognised"]), 14, name)

    def test_what_the_round_says(self):
        """The order that the text gives, whatever the exact numbers."""
        d, local = self.d, self.d["local_trials"]
        mean = local["means over the lists"]
        for x in d["greek_in_sorted_lists"].values():
            self.assertEqual(x["as it is"]["recognised"], 100)
        accounts = d["accounts_as_they_stand"]
        for name in self.m.ARCHIVES:
            self.assertGreater(accounts[name]["whole list"]["rank"], 3)
        self.assertLess(accounts["Knossos"]["as it is"]["recognised"], 15)
        self.assertLess(accounts["Pylos"]["as it is"]["recognised"], 65)
        for name in ("Knossos", "Pylos"):
            kinds = d["by_kind_of_word"]
            self.assertLess(kinds[f"{name}, common words"]["rank"], 3)
            self.assertGreater(kinds[f"{name}, names of persons"]["rank"], 10)
            others = kinds[f"{name}, all words but the names of persons and places"]
            self.assertGreater(others["as it is"]["recognised"], accounts[name]["as it is"]["recognised"] + 25)
        for q in (self.m.ANATOLIAN, self.m.SEMITIC):
            self.assertGreaterEqual(mean[f"words of the language; {q}; as it is"]["recognised"], 99)
            self.assertLess(mean[f"made-up archives, three quarters names of persons; {q}; as it is"]["recognised"], 80)
            self.assertLess(d["by_chance"][q]["recognised"], 3)
        far = d["by_the_rule_of_r761"]
        for state in ("as they stand", "a tenth misread", "a fifth misread", "without the words of the three lists"):
            self.assertLess(far[f"Knossos, {state}"]["Greek words"][2], self.m.linear_a()["Greek words"])
            self.assertLess(far[f"Knossos, {state}"]["one kind with the places"], 2 if "fifth" in state else 0.1)
        for habit in self.m.HABITS:                    # a habit without exception leads away from Greek and the places
            self.assertGreater(far[f"Knossos, {habit}"]["Cretan places"][0], self.m.R761.NEAR)
        e, e_more, both, both_more = (far[f"Knossos, {habit}"] for habit in self.m.NOW_AND_THEN)
        self.assertLess(e["one kind with the places"], 20)
        self.assertGreater(e_more["one kind with the places"], 70)
        self.assertGreater(both["one kind with the places"], 90)
        self.assertGreater(both_more["as far from Greek as Linear A"], 90)
        self.assertGreater(both_more["and within 600 of the places"], 80)
        here, there = far["e and o among the vowels before the last sign"].values()
        for i in (0, 1):                                                # half of the e and o: as few as in the 77 names
            self.assertAlmostEqual(here[i] / 2, there[i], delta=1.1)
        among = [x["as far from Greek as Linear A"] for k, x in d["greek_words_among_names"].items() if "like" in k]
        self.assertGreater(among[0], 80)
        self.assertEqual((among, among[3:]), (sorted(among, reverse=True), [0, 0]))              # none with a fifth
        self.assertGreater(among[1], 5)                                                               # but with a tenth
        alone = d["by_the_consonants_alone"]
        self.assertGreater(alone["0% Greek words, the rest built like the places"]["Greek words"][0],
                           2 * alone["Knossos, as they stand"]["Greek words"][2])


class TheDocuments(Base):
    """Every number of the round in section 61, PAPER.md, STATE.md and FINDINGS.md is that of the report."""
    # what is no count of this round: other rounds, sections, years with pages, a number from the first design
    NO_COUNT = re.compile(r"R\d{3}|r76[15]|25 December|§\d+|## 61|section 4|\((?:2016|2024|2025, 45)\)"
                          r"|some 60 Hittite and Luwian")
    NUMBER = re.compile(r"\d[\d,.]*\d|\d")

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.d = json.loads(cls.m.OUT_JSON.read_text(encoding="utf-8"))
        text = flat("docs/REEVALUATION_2026_09.md")
        cls.section = text[text.index("## 61. "):].partition("*Nothing here gives a value to a sign or")[0]
        # the note of R776 has the numbers of other projects
        cls.section = re.sub(r"\*Added on 2026-12-29 \(R776\):\*.*?\(17 September\)\. ", "", cls.section)

    def said(self) -> dict:
        """{document: what it says with a number, made from the report}"""
        d, m, n = self.d, self.m, lambda x: f"{x:,}".replace("-", "−")
        lists, accounts, kinds = d["greek_in_sorted_lists"], d["accounts_as_they_stand"], d["by_kind_of_word"]
        chance, far, alone, local = (d[k] for k in ("by_chance", "by_the_rule_of_r761", "by_the_consonants_alone",
                                                    "local_trials"))
        hit = lambda x, state="as it is": x[state]["recognised"]
        both_ways = lambda x: f"| {hit(x)} | {hit(x, 'a tenth misread')} |"
        common, knossos, pylos, mycenae = (lists["common words of the accounts"], *(accounts[x] for x in m.ARCHIVES))
        others = [kinds[f"{x}, all words but the names of persons and places"] for x in ("Knossos", "Pylos")]
        words, made = ({(q, state): local["means over the lists"][f"{part}; {q}; {state}"]
                        for q in (m.ANATOLIAN, m.SEMITIC) for state in m.STATES}
                       for part in ("words of the language", "made-up archives, three quarters names of persons"))
        span = lambda x: "{recognised} ({from} to {to})".format(**x)
        poor = [words[q, "a tenth misread"] for q in (m.ANATOLIAN, m.SEMITIC)]
        clean = [words[q, "as it is"]["recognised"] for q in (m.ANATOLIAN, m.SEMITIC)]
        tablets = lambda x, which: local["whole tablets by lot"][f"{x}, {which}; as they stand; Greek"]["recognised"]
        hebrew = local["made-up archives, three quarters names of persons"][
            f"Ugaritic words; Hebrew names; as it is; {m.SEMITIC}"]
        linear_a, wrote, fifth = m.linear_a(), far["Knossos, as they stand"], far["Knossos, a fifth misread"]
        by_lot = local["R761's rule, whole tablets by lot"]["Knossos; a fifth misread; Greek words"]
        labels = [(fifth["trials"], fifth["one kind with the places"]), (by_lot["trials"], by_lot["recognised"])]
        e, e_more, both, more = (far[f"Knossos, {habit}"] for habit in m.NOW_AND_THEN)
        label, as_far = "one kind with the places", "as far from Greek as Linear A"
        order = ("Greek words", "Greek names", "Cretan places")
        plain, mine, even = (alone[k] for k in (
            "Knossos, as they stand", "Linear A's accounts (R761, after its run)",
            "Linear A's accounts; w, j, q, d and z levelled"))
        row = lambda x: " | ".join(", ".join(map(n, x[k])) for k in order)
        greek = {k: d["greek_words_among_names"][f"{k}% Greek words, the rest built like the places"]
                 for k in (10, 13, 20)}
        families, a = [family for family, _ in m.rivals()], chance[m.ANATOLIAN]
        unrelated = [len(families) - families.count(m.RELATED[q]) for q in (m.ANATOLIAN, m.SEMITIC)]
        (near, _, farthest), places = wrote["Greek words"], len(m.once(m.linear_b()["towns"]))
        section = [
            f"names of {places} Cretan places", f"as in the {places} names", f"them, the {places} places",
            f"| from the {places} places |",
            "of {} unrelated living languages (for Akkadian or Ugaritic {}, with Latin)".format(*unrelated),
            f"its rank is within {100 * m.WITHIN:.0f}% and its distance {m.NEAR} or less",
            f"Of 100 samples of Linear A's size ({m.SIZE} words", f"as Greek {both_ways(common)}",
            f"| words of Luwian or Hittite (five lists) | {clean[0]} | {span(poor[0])} |",
            f"| words of Akkadian or Ugaritic (four lists) | {clean[1]} | {span(poor[1])} |",
            f"each once, as Greek** | **{hit(knossos)}** | {hit(knossos, 'a tenth misread')} |",
            f"the same of Pylos, as Greek {both_ways(pylos)}",
            *(f"| {span(made[q, 'as it is'])} | {span(made[q, 'a tenth misread'])} |" for q, _ in list(made)[::2]),
            f"Of 100 lists of unrelated living languages {a['recognised']} are taken for Luwian or Hittite, "
            f"{chance[m.SEMITIC]['recognised']} for Akkadian or Ugaritic, none for Greek",
            f"Knossos {tablets('Knossos', 'all their words')}, Pylos {tablets('Pylos', 'all their words')}. "
            f"The {mycenae['words']} words of Mycenae and Thebes, as one list, are not recognised",
            f"their {n(knossos['words'])} words Greek has rank {knossos['whole list']['rank']}%, by the common words "
            f"alone {kinds['Knossos, common words']['rank']}%, by the names of persons, Greek or not, "
            f"{kinds['Knossos, names of persons']['rank']}%",
            f"the other {others[0]['words']} words are recognised in {hit(others[0])} of 100 samples",
            f"(rank correlation {n(a['rank correlation of the share of a with the rank'])}, {a['lists']} living lists)",
            f"Ugaritic words among Hebrew names in {hebrew['other_pair']} of 100 cases",
            f"the highest of {wrote['trials']} samples",
            "| **{:,}** | **{:,}** | **{}** |".format(*(linear_a[k] for k in order)),
            f"wrote | {row(wrote)} |", f"of the *o* as *a* | {row(both)} |",
            f"nor with a fifth misread (at most {n(max(fifth['Greek words'][2], by_lot['farthest']))} from Greek words",
            f"and {both[label]:.0f} of 100 samples of Knossos get Linear A's label (near the places, far from Greek); "
            f"with seven of ten {more[as_far]:.0f} are as far from Greek as its words, "
            f"{more['and within 600 of the places']:.0f} near the places too. (With *e* alone {e[label]:.0f} and "
            f"{e_more[label]:.0f} get it",
            f"none of {greek[20]['trials']} as far, as many as Knossos has (13%) {greek[13][as_far]:.0f} of 100, a "
            f"tenth {greek[10][as_far]:.0f}.",
            "in {} of 100 cases (Pylos {})".format(*(kinds[f"{x}, a hundred common words by lot"]["recognised"]
                                                     for x in ("Knossos", "Pylos"))),
            "find Greek in {} and {} of 100.".format(*(tablets("Knossos", f"words {x}") for x in (
                "on two tablets or more", "before the first number"))),
            "| **{}** | **{}** | **{}** |\n| Knossos, as".format(*(mine[k] for k in order)).replace("\n", " "),
            f"Knossos, as its scribes wrote | {row(plain)} |",
            f"levelled | {' | '.join(f'**{even[k]}**' for k in order)} |",
            f"Knossos, the same | {row(alone['Knossos, as they stand; w, j, q, d and z levelled'])} |",
            "With a fifth misread Knossos lies at most at {} from".format(
                alone["Knossos, a fifth misread"]["Greek words"][2]),
            "at {} to {} from Greek words if a tenth of them is Greek, at {} to {} if a fifth is".format(*(
                x for k in (10, 20) for x in alone[f"{k}% Greek words, the rest built like the places"][
                    "Greek words"][::2])),
            f"nine lists behind {poor[0]['recognised']} and {poor[1]['recognised']} only one",
            f"Hittite words of a second dictionary: {poor[0]['from']} with a tenth misread",
            f"the {lists['names at Pylos, Greek beyond doubt']['words']} surely Greek names of Pylos are missed"]
        self.assertEqual((greek[20][as_far], hit(mycenae)), (0, 0))                                 # "none", "are not"
        for a, b in ((mine, plain), (even, alone["Knossos, as they stand; w, j, q, d and z levelled"])):
            self.assertTrue(all(a[k] > b[k][2] for k in order[:2]))                     # beyond every sample of Knossos
        by_consonants = f"{n(plain['Greek words'][0])} to {plain['Greek words'][2]}"
        between = f"{near} to {farthest} from Greek words, Linear A's"
        half = f"half of the *e* written as *i* and half of the *o* as *a* {both[label]:.0f} of 100 samples of Knossos"
        return {
            "section 61": section,
            "PAPER.md": [f"Greek in only {hit(knossos)} of 100 samples of the accounts of Knossos",
                         f"The samples lie at {between} accounts at {linear_a['Greek words']:,}.†",
                         f"By the consonants alone it is {by_consonants} against {mine['Greek words']}.†"],
            "STATE.md": [f"({clean[0]} of 100; with a tenth of the text misread {poor[0]['recognised']} and "
                         f"{poor[1]['recognised']})",
                         f"as Greek in {hit(knossos)} of 100 cases, of Pylos in {hit(pylos)}, because names hide the "
                         f"language (without them {hit(others[0])} and {hit(others[1])})",
                         f"of Knossos lie at {between} words at {linear_a['Greek words']:,}", half,
                         f"with seven of ten {more[as_far]:.0f} are as far from Greek",
                         f"lie at {by_consonants} from Greek words, Linear A's words at {mine['Greek words']} (R761",
                         "misread {:.0f} of {} get the label".format(sum(k * x / 100 for k, x in labels),
                                                                     sum(k for k, _ in labels))],
            "FINDINGS.md": [f"Greek is recognised in {hit(knossos)} of 100 samples of the accounts of Knossos and in "
                            f"{hit(pylos)} of those of Pylos, against {hit(common)} for sorted lists",
                            f"of Knossos lie at {between} words at {linear_a['Greek words']:,}", half,
                            f"lie at {by_consonants} from Greek words, Linear A's words at {mine['Greek words']}."]}

    def test_the_documents_have_the_numbers(self):
        for name, some in self.said().items():
            text = self.section if name == "section 61" else flat(name)
            for words in some:
                self.assertIn(words, text, name)

    def without_source(self, section: str) -> list:
        """The numbers of section 61 that stand in none of these sentences and are counts."""
        taken = [x.span() for words in self.said()["section 61"] for x in re.finditer(re.escape(words), section)]
        taken += [x.span() for x in self.NO_COUNT.finditer(section)]
        return [section[max(0, x.start() - 25):x.end() + 15] for x in self.NUMBER.finditer(section)
                if not any(i <= x.start() and x.end() <= j for i, j in taken)
                and not re.match(r"100 (samples|lists|cases)", section[x.start():])]

    def test_every_number_of_the_section_has_a_source(self):
        self.assertEqual(self.without_source(self.section), [])
        for old, new in (("1.4 are taken", "0.4 are taken"), ("Pylos 55", "Pylos 65"), ("other 697", "other 967"),
                         ("seven of ten 97", "seven of ten 79"), ("Weak spots.** Of", "Weak spots.** In 61% of")):
            self.assertIn(old, self.section)
            self.assertTrue(self.without_source(self.section.replace(old, new)), new)

    def test_the_condition_stands_with_the_sentence_on_greek(self):
        """Wherever it is said that Linear A's accounts are not Greek ones like those of Knossos."""
        for name, words in {
                "PAPER.md": "So Linear A's accounts, read with Linear B's sounds, are not Greek ones like those of Knossos, "
                            "even if *e*",
                "STATE.md": "no accounts in Greek like those of Knossos, if its signs have the sounds of Linear B. By "
                            "all that is counted this hangs on *e* and *o*",
                "FINDINGS.md": "not accounts in Greek like those of Knossos, if its consonants have the sounds of "
                               "Linear B"}.items():
            self.assertIn(words, flat(name))
        self.assertIn("not Greek ones like those of Knossos, if its consonants have the sounds of Linear B, however "
                      "*e* and *o* were written.**", self.section)


if __name__ == "__main__":
    unittest.main()
