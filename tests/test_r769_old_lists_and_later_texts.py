"""R769, old lists and later texts: the count, the weights, the line and the damage on cases worked out by hand; made-up
languages, where the later stage has to be found and an unrelated text must not; what the program reads; the report, and
the numbers in the documents (analysis/r769_old_lists_and_later_texts.py)."""
import collections
import importlib.util
import json
import math
import os
import random
import re
import statistics
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


def counts(**number) -> list:
    """counts(p=1, none=2, a=3): the thirteen counts"""
    order = ("p", "t", "k", "r", "m", "n", "s", "w", "none", "a", "e", "i", "u")
    assert set(number) <= set(order)
    return [number.get(x, 0) for x in order]


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("test_r769", ROOT / "analysis/r769_old_lists_and_later_texts.py")
        cls.m = importlib.util.module_from_spec(spec)
        sys.modules["test_r769"] = cls.m
        spec.loader.exec_module(cls.m)


class TheCount(Base):
    def test_a_list(self):
        """a-ke-ro, wa-na-ka, do-e-ro: every sign gives a consonant and a vowel, the last one too."""
        words = [self.m.signs(w) for w in ("a-ke-ro", "wa-na-ka", "do-e-ro")]
        self.assertEqual(words[2], ("do", "e", "ro"))
        self.assertEqual(self.m.of_list(words), counts(none=2, k=2, r=2, w=1, n=1, t=1, a=4, e=2, u=3))
        self.assertEqual(self.m.of_list(words, False), counts(none=2, k=1, w=1, n=1, t=1, a=3, e=2, u=1))

    def test_sounds_that_fall_together(self):
        """Voiced and aspirated sounds, q with k, z with s, o with u; j is none; a sign without a sound is left out."""
        self.assertEqual(self.m.of_list([self.m.signs("da-ta-qe-ke-ze-se-jo-o-u"), self.m.signs("*34-pu2-ra3-ai")]),
                         counts(t=2, k=2, s=2, p=1, r=1, none=4, a=4, e=4, u=4))

    def test_the_spelling_is_that_of_linear_b(self):
        for sounds, signs in (("TRiPo", "ti-ri-po"), ("KNoSoS", "ko-no-so"), ("aNTRoPoS", "a-to-ro-po")):
            self.assertEqual("-".join(self.m.spelled(sounds)), signs)

    def test_a_text(self):
        """KaTaS, two letters lost, NaiR, two letters lost, aTa: a vowel counts with the consonant right before it, the
        first letter of a stretch without what stood before it."""
        text = self.m.letters(["KaTaSTeNaiRo", "SaTa-", "Ko"])
        self.assertEqual(text, "KaTaSTeNaiRoSaTaKo")
        self.assertEqual(self.m.of_text(text, (5, 4, 3)), counts(k=1, t=2, n=1, none=1, a=5, i=1))
        self.assertEqual(self.m.of_text("KaTa", (3, 3)), counts(k=2, a=2))                   # from the beginning again
        self.assertEqual(self.m.letters(["iJa", "Ja", "Ro-e"]), "iaiaRoe")

    def test_the_stretches_are_those_of_the_stones(self):
        m, s = self.m, self.m.STONES
        self.assertEqual((sum(m.CUT), len(m.CUT), sum(m.LONG)), (434, 54, 5700))
        self.assertEqual((s["letters with the scraps"], s["stretches"]), (434, 54))
        self.assertEqual(s["letters of the shortest and the longest"], [1, 20])
        with mock.patch.object(m, "CELL", collections.defaultdict(int)):                     # every letter is looked at
            self.assertEqual(sum(m.of_text("a" * 700)), 434 + 434 - 54)
        # a letter is a vowel or stands before a vowel, before another consonant or before a gap
        self.assertLess(s["vowels"] + s["consonants right before a vowel"] + s["consonants before another one"], 386)

    def test_the_shares(self):
        m, n = self.m, counts(p=1, t=4, w=3, none=8, a=4, e=1, i=3, u=1)
        self.assertEqual(m.shares(n)[:3], (1 / 4, 1 / 2, 0))
        for got, want in ((m.shares(n), [1, 4, 0, 0, 0, 0, 0, 3, 8]),
                          (m.shares(n, w=False), [1, 4, 0, 0, 0, 0, 0, 11])):
            for x, y in zip(got, want):
                self.assertAlmostEqual(x * x, y / 16)
        self.assertEqual(len(m.shares(n, w=False, e=False)), 11)
        self.assertAlmostEqual(m.shares(n, e=False)[10] ** 2, 4 / 9)                               # e and i together
        self.assertAlmostEqual(sum(x * x for x in m.shares(n)), 2)


class TheWeights(Base):
    def test_the_root_of_the_inverse(self):
        """[[4, 2], [2, 3]] has the inverse [[3, -2], [-2, 4]] / 8; (1, 2) weighed by it is 11 / 8."""
        w = self.m.root_of_the_inverse([[4, 2], [2, 3]])
        self.assertAlmostEqual(sum(math.sumprod(row, (1, 2)) ** 2 for row in w), 11 / 8)

    def test_moments(self):
        """(1, 0) and (3, 2), around (0, 0) and around their middle (2, 1)"""
        some = self.m.Moments([(1, 0), (3, 2)])
        self.assertEqual((some.around([0, 0]), some.around([2, 1])), ([[5, 3], [3, 2]], [[1, 1], [1, 1]]))

    @staticmethod
    def small() -> types.SimpleNamespace:
        """Seven languages of three families, drawn twice: A, B, C are sisters, D and E too; F is related to A, B, C and
        no sister of theirs, and its branch bears the name of G's in another family."""
        rng, family = random.Random(1), "XXXYYXZ"
        some = lambda: [[[rng.randrange(5, 60) for _ in range(13)] for _ in family] for _ in range(2)]
        return types.SimpleNamespace(names=list("ABCDEFG"), family=list(family), branch=list(zip(family, "1112233")),
                                     lists=[[(x, x) for x in y] for y in some()], texts=some())

    def test_learned_as_it_is_described(self):
        """A pair of sisters weighs one over the square root of the number of pairs in its branch: three languages make
        six pairs, two make two."""
        m, drawn = self.m, self.small()
        lists, texts = ([[m.shares(n[0] if side is drawn.lists else n) for n in x] for x in side]
                        for side in (drawn.lists, drawn.texts))
        for weights, out in (("sisters", {"Z"}), ("one language", {"Z"}), ("one language", {"Y"})):
            left = [j for j, f in enumerate(drawn.family) if f not in out]
            one = [[a - b for a, b in zip(lists[t][j], texts[t][j])] for t in range(2) for j in left]
            mean = [statistics.fmean(x) for x in zip(*one)]
            pairs = [(j, j, 1) for j in left]
            if weights == "sisters":
                pairs = [(a, b, 6 ** -.5) for a in range(3) for b in range(3) if a != b]
                pairs += [(3, 4, 2 ** -.5), (4, 3, 2 ** -.5)]
            scatter = [[0.0] * 13 for _ in range(13)]
            for a, b, weight in pairs:
                for t in range(2):
                    d = [x - y - z for x, y, z in zip(lists[t][a], texts[t][b], mean)]
                    for i in range(13):
                        for j in range(13):
                            scatter[i][j] += weight * d[i] * d[j] / 2 / sum(w for *_, w in pairs)
            got_mean, w = m.Measure(drawn, weights=weights).learned(frozenset(out))
            for x, y in zip(got_mean, mean):
                self.assertAlmostEqual(x, y)
            for i in range(13):                                                      # W' W times the scatter is 1
                for j in range(13):
                    got = sum(w[k][i] * sum(w[k][n] * (scatter[n][j] + 1e-4 * (n == j)) for n in range(13))
                              for k in range(13))
                    self.assertAlmostEqual(got, float(i == j), places=6)

    def test_a_place(self):
        """Without weights it is the plain distance of the shares, less the mean difference. X is left out: three
        languages stay."""
        m, drawn, out = self.m, self.small(), frozenset("X")
        with mock.patch.object(m, "DRAWS", 2):
            measure = m.Measure(drawn, weights="none")
            mean, _ = measure.learned(out)
            far = lambda x, y: math.dist([a - b for a, b in zip(x, mean)], y)
            for a, b in ((0, 1), (1, 0), (2, 5), (5, 2)):
                for draw in (0, 1, 3):
                    some, text = drawn.lists[0][a], drawn.texts[1][b]
                    x, y = m.shares(some[0]), m.shares(text)
                    texts = [far(x, m.shares(drawn.texts[draw % 2][j])) < far(x, y) for j in (3, 4, 6)]
                    lists = [far(m.shares(drawn.lists[draw % 2][j][0]), y) < far(x, y) for j in (3, 4, 6)]
                    self.assertEqual(measure.place(some, text, draw, out), (sum(texts) / 3, sum(lists) / 3, 3))


class TheLine(Base):
    def test_so_many_unrelated_texts_pass(self):
        """Two groups of two weigh the same: each place a quarter. 45 of 100 pass: all at 0 and four fifths of 0.1."""
        passes = self.m.line([[(0.0,), (0.5,)], [(0.1,), (0.2,)]], 0, 0.45)
        self.assertEqual([round(passes((x,)), 6) for x in (0.0, 0.05, 0.1, 0.2)], [1, 1, 0.8, 0])
        some = [[(0.0,)] * 2 + [(0.4,)] * 8, [(0.0,)] + [(0.2,)] * 9]               # 15 of 100 are first: 2 of the 15
        self.assertAlmostEqual(self.m.line(some, 0)((0.0,)), 2 / 15)

    def test_rates(self):
        """Each language of a stage, each stage and each family beside a stage weighs the same."""
        place = {"hit": (0, 0.5, 9), "near": (1 / 3, 0, 9), "far": (8 / 9, 0.9, 9)}
        measure = types.SimpleNamespace(place=lambda x: place[x])
        hits = {("one", "a"): [["hit"]] * 3 + [["far"]], ("one", "b"): [["far"]] * 3, ("two", "c"): [["hit"], ["near"]]}
        false = {("one", "X"): [["far"]] * 9 + [["hit"]], ("two", "Y"): [["far"]] * 4}
        x = self.m.rates(measure, hits, false)
        self.assertEqual((x["first"], x["unrelated"]), ({"one": 37.5, "two": 50}, 5))
        self.assertEqual({k: round(v) for k, v in x["place"].items()}, {"one": 90, "two": 25})   # 9; 1 and 4 of 10
        self.assertAlmostEqual(x["by the texts"]["two"], 20)                        # 2 of the 5 that are false pass
        self.assertAlmostEqual(x["by the lists"]["two"], 100 * (0.4 + 1) / 2)         # the place 0 lies before them all
        self.assertEqual(self.m.told(x, "first", "unrelated"), {"first": 43.8, "unrelated": 5})


class TheDamage(Base):
    def test_signs_exchange_their_sounds(self):
        """A tenth of the text, by R761's rule; each sign has one wrong value, and no two the same."""
        rng = random.Random(2)
        signs = [c + v for c in ("", *"ptkrmnswdjqz") for v in "aeiou"]
        words = [tuple(rng.choices(signs, [1 + k % 9 for k in range(len(signs))], k=3)) for _ in range(400)]
        for seed in range(20):
            change, wrong = collections.defaultdict(set), 0
            for a, b in zip(words, self.m.misread(words, random.Random(seed))):
                for x, y in zip(a, b):
                    change[x].add(y)
                    wrong += x != y
            self.assertTrue(all(len(x) == 1 for x in change.values()))
            self.assertEqual(len({y for x in change.values() for y in x}), len(change))
            self.assertTrue(0.1 <= wrong / 1200 <= 0.125, wrong)

    def test_letters_go_wrong_and_greek_comes_in(self):
        text, greek = "KaTiRo" * 2000, "PePe" * 50
        got = self.m.damaged(text, greek, random.Random(3))
        self.assertEqual(len(got), len(text))
        self.assertAlmostEqual(sum(x in "Pe" for x in got) / len(got), 0.1, delta=0.015)
        wrong = sum(x != y and y not in "Pe" for x, y in zip(text, got)) / len(got)
        self.assertAlmostEqual(wrong, 0.9 * 0.04 * 5 / 6, delta=0.008)

    def test_a_messy_state_spoils_every_list_and_every_text(self):
        """Not the list and the text of the trial alone, but those of all other languages too."""
        m, living = self.m, made_up(self.m, 6, random.Random(4))
        with mock.patch.object(m, "DRAWS", 2), mock.patch.object(m, "misread", wraps=m.misread) as lists, \
                mock.patch.object(m, "damaged", wraps=m.damaged) as texts:
            m.Drawn(living, 64, random.Random(1))
            self.assertEqual((lists.call_count, texts.call_count), (0, 0))
            m.Drawn(living, 64, random.Random(1), "PePe" * 100)
            self.assertEqual((lists.call_count, texts.call_count), (2 * len(living), 2 * len(living)))


def word(shares: tuple, rng: random.Random) -> str:
    """Two to four syllables of a consonant, or none, and a vowel, by the shares of a made-up language"""
    consonants, vowels = shares
    return "".join(rng.choices(list(consonants), consonants.values())[0].strip("-") + rng.choices(
        list(vowels), vowels.values())[0] for _ in range(rng.randrange(2, 5)))


def make(rng: random.Random, of=None, change: float = 1.0) -> tuple:
    """The shares of a language, or of one that has moved away from `of` a little"""
    new = [{x: rng.gammavariate(1.3, 1) + 0.05 for x in some} for some in ("PTKRMNSW-", "aeiu")]
    new = [{x: v / sum(some.values()) for x, v in some.items()} for some in new]
    return tuple({x: (1 - change) * a[x] + change * b[x] for x in b} for a, b in zip(of or new, new))


def made_up(m, families: int, rng: random.Random, sounds=None) -> dict:
    """Families of two sisters that have moved apart by a tenth, as words and as running text"""
    living = {}
    for f in range(families):
        mother = make(rng)
        for x in "ab":
            own = make(rng, mother, 0.1)
            if sounds is not None:
                sounds[f"{x}{f}"] = own
            words = list(dict.fromkeys(word(own, rng) for _ in range(700)))
            living[f"{x}{f}"] = m.Living(f"F{f}", "", words, "".join(word(own, rng) for _ in range(700)))
    return living


class MadeUpLanguages(Base):
    """Thirty languages of fifteen families. First the older list has nearly the shares of the later text; then those of
    another family."""

    def test_the_later_stage_is_found_and_an_unrelated_text_is_not(self):
        m, rng, sounds, rate = self.m, random.Random(7), {}, {}
        living = made_up(m, 15, rng, sounds)
        stages = {f"Old {f}": (1000, f"F{f}", (f"a{f}",)) for f in range(5)}
        for name, step in (("its own", 0), ("another", 5)):
            older = [make(random.Random(f), sounds[f"a{f + step}"], 0.1) for f in range(5)]
            old = {s: {"word": [m.spelled(word(x, rng)) for _ in range(400)]} for s, x in zip(stages, older)}
            data = types.SimpleNamespace(living=living, old=old, texts={}, names_of_others={})
            with mock.patch.object(m, "STAGES", stages), mock.patch.object(m, "DRAWS", 4), \
                    mock.patch.object(m, "TRIALS", 20), mock.patch.object(m, "FEW", 4):
                found = m.rates(m.Measure(m.Drawn(living, 200, random.Random(8))),
                                *m.later_stages(data, 200, random.Random(9)))
                rate[name] = m.told(found, "first", "unrelated")
        self.assertGreater(rate["its own"]["first"], 60)
        self.assertLess(rate["another"]["first"], 15)
        self.assertLess(rate["its own"]["unrelated"], 12)                       # one of 13 families by chance: 4 or so

    def test_what_is_left_out(self):
        """The family of the list, that of the text, and that of the names from elsewhere, in every trial"""
        m, rng = self.m, random.Random(5)
        living = made_up(m, 6, rng)
        words = [m.spelled(word(make(rng), rng)) for _ in range(300)]
        data = types.SimpleNamespace(living=living, texts={"the Iliad": "PePe" * 100}, old={"Old": {"name": words}},
                                     names_of_others={"Elsewhere": ("F3", words[:100]), "Related": ("F0", words[:9])})
        with mock.patch.object(m, "STAGES", {"Old": (900, "F0", ("a0",))}), mock.patch.object(m, "TRIALS", 7), \
                mock.patch.object(m, "FEW", 3):
            hits, false = m.later_stages(data, 64, rng, "name", 0.5, True)
            some, other = m.older_list(data, "Old", "name", 0.25, 64, rng)
        self.assertEqual(list(hits), [("Old", "a0")])
        self.assertEqual([x[3] for x in hits["Old", "a0"]], [frozenset(("F0", "F3"))] * 7)
        self.assertEqual(set(false), {("Old", f"F{k}") for k in (1, 2, 4, 5)})           # neither b0 nor F3's languages
        for (_, family), trials in false.items():
            self.assertEqual({x[3] for x in trials}, {frozenset(("F0", "F3", family))})
            self.assertEqual(len(trials), 2 * 3)
        self.assertEqual((len(some), other), (48 + 16, "F3"))


class WhatIsHeldAgainstWhat(Base):
    """Every kind of trial, on words and texts that carry the mark of their language: a list shows it in its words, a
    text in its letter."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        m, family = cls.m, {"A": "Indo-European", "B": "Indo-European", "C": "X", "D": "X", "E": "Y", "F": "Z"}
        words = lambda mark, n=60: [(f"{mark}{i}", mark) for i in range(n)]
        cls.living = {k: m.Living(f, k == "F", [f"{k}{i}" for i in range(500)], k * 800 if k not in "BF" else "")
                      for k, f in family.items()}
        cls.stages = {"old A": (900, "Indo-European", ("A",)), "old B": (900, "Indo-European", ("B",)),
                      "old C": (900, "X", ("C", "D")), "old few": (900, "Y", ("E",))}
        old = {s: {"word": words(s, 9 if s == "old few" else 90), "name": words(f"{s}, names", 90)} for s in cls.stages}
        cls.data = types.SimpleNamespace(
            living=cls.living, old=old, texts={x: x[-1] * 900 for x in ("the law of Gortyn", "the Iliad", "Caesar",
                                                                        "Lycian inscriptions")},
            lists={x: words(x, 500) for x, *_ in m.ANCIENT}, names_of_others={"from Z": ("Z", words("from Z")),
                                                                              "from X": ("X", words("from X"))})

    def setUp(self):
        for name, new in (("DRAWS", 3), ("TRIALS", 8), ("FEW", 2), ("STAGES", self.stages), ("both", tuple),
                          ("of_text", lambda text, cut=self.m.CUT: (text, cut)), ("misread", lambda words, rng: words)):
            patch = mock.patch.object(self.m, name, new)
            patch.start()
            self.addCleanup(patch.stop)

    @staticmethod
    def of(some_list) -> dict:
        return dict(collections.Counter(word[1] for word in some_list))

    def told(self, trials: dict) -> set:
        """{(the languages of the list, the letters of the text, the families left out)}"""
        return {(tuple(self.of(x[0])), "".join(sorted(set(x[1][0]))), tuple(sorted(x[3])))
                for some in trials.values() for x in some}

    def test_the_older_stages(self):
        hits, false = self.m.later_stages(self.data, 64, random.Random(1))
        ie = "Indo-European"
        self.assertEqual(self.told(hits), {
            (("old A",), "A", (ie,)), (("old C",), "C", ("X",)), (("old C",), "D", ("X",))})
        self.assertEqual(self.told(false), {                                 # E's list is too short, B has no real text
            (("old A",), "C", (ie, "X")), (("old A",), "D", (ie, "X")), (("old A",), "E", (ie, "Y")),
            (("old C",), "A", (ie, "X")), (("old C",), "E", ("X", "Y"))})
        self.assertEqual(({len(x) for x in hits.values()}, {len(x[0]) for y in hits.values() for x in y}), ({8}, {64}))
        self.assertEqual({k: len(x) for k, x in false.items()}, {("old A", "X"): 4, ("old A", "Y"): 2,
                                                                 ("old C", ie): 2, ("old C", "Y"): 2})
        self.assertEqual({tuple(x[1][1]) for y in hits.values() for x in y}, {tuple(self.m.CUT)})

    def test_words_of_the_dictionary_for_the_later_text(self):
        with mock.patch.object(self.m, "letters", lambda words: "".join(w[0] for w in words)):
            hits, false = self.m.later_stages(self.data, 64, random.Random(1), real=False)
        self.assertEqual({k: x[0][1][0][0] for k, x in hits.items()}, {("old A", "A"): "A", ("old B", "B"): "B",
                                                                       ("old C", "C"): "C", ("old C", "D"): "D"})
        self.assertIn(("old A", "Z"), false)                                          # F has words, but no real text

    def test_the_rows_are_what_their_names_say(self):
        for name, (kind, foreign) in self.m.KINDS.items():
            self.assertEqual((kind, foreign), ("word" if name == "words" else "name", 0.5 if "half" in name else
                                               0.25 if "quarter" in name else 0), name)

    def test_the_older_lists_are_misread_in_the_messy_state_alone(self):
        for messy, times in ((False, 0), (True, 3 * 8)):                               # eight lists of A, of C and of E
            with mock.patch.object(self.m, "misread", side_effect=lambda words, rng: words) as lists:
                self.m.later_stages(self.data, 64, random.Random(2), "name", 0.5, messy)
            self.assertEqual(lists.call_count, times)

    def test_names_from_elsewhere(self):
        """As many as the share says; never of the list's own family, and their family stays out as well."""
        for part, own, other in ((0.5, 32, 32), (0.25, 48, 16)):
            hits, false = self.m.later_stages(self.data, 64, random.Random(2), "name", part, True)
            for (stage, _), trials in [*hits.items(), *false.items()]:
                for some, (text, _), _, out in trials:
                    lists = self.of(some)
                    self.assertEqual((lists.pop(f"{stage}, names"), list(lists.values())), (own, [other]))
                    foreign, = lists
                    self.assertIn(foreign[-1], out)                                               # "from Z", "from X"
                    self.assertNotEqual(foreign[-1], self.stages[stage][1])
                    self.assertNotEqual(foreign[-1], self.living[max(text, key=text.count)].family)
                    self.assertIn("d", text)                                   # messy: the Iliad is among the letters

    def test_the_ancient_cases(self):
        cases = self.m.ancient(self.data, 64, random.Random(1))
        self.assertEqual(list(cases), list(dict.fromkeys(x[0] for x in self.m.ANCIENT)))
        seen = []
        for name, (hits, false) in cases.items():
            for (case, _), trials in hits.items():
                seen.append(case)
                self.assertEqual(self.told({case: trials}), {((name,), case[-1], ("Indo-European",))})
                self.assertEqual((len(trials), {len(x[0]) for x in trials}), (8, {64}))
            self.assertEqual(self.told(false), {((name,), k, tuple(sorted(("Indo-European", self.living[k].family))))
                                                for k in "CDE"})
        self.assertEqual(seen, list(self.m.CASES))
        self.assertEqual((len(seen), sum(map(bool, self.m.CASES.values()))), (14, 11))

    def test_whole_lists_beside_long_texts(self):
        hits, false = self.m.whole_lists(self.data, random.Random(1))
        self.assertEqual({len(x[0]) for y in [*hits.values(), *false.values()] for x in y}, {90, 9})
        self.assertEqual({tuple(x[1][1]) for y in hits.values() for x in y}, {tuple(self.m.LONG)})
        self.assertIn((("old C",), "A", ("Indo-European", "X")), self.told(false))
        self.assertNotIn(("old A", "Indo-European"), false)

    def test_the_drawn_languages(self):
        """The words of a list never stand in the text beside it; one language is told by its own list and text."""
        m = self.m
        with mock.patch.object(m, "spelled", lambda w: (w, w[0])), mock.patch.object(m, "letters", list):
            rows = m.Drawn(self.living, 382, random.Random(1), real=False)
            for lists, texts in zip(rows.lists, rows.texts):
                for some, (text, cut), name in zip(lists, texts, self.living):
                    self.assertEqual((self.of(some), {w[0] for w in text}, len(cut)), ({name: 382}, {name}, 54))
                    self.assertFalse({w[0] for w in some} & set(text))
            whole = m.Drawn(self.living, None, random.Random(1), real=False)
            self.assertEqual({(len(some), len(cut)) for y, z in zip(whole.lists, whole.texts) for some, (_, cut) in zip(
                y, z)}, {(250, 300)})
            drawn = m.Drawn(self.living, 382, random.Random(1))
        usable = [0, 2, 3, 4]
        hits, false = m.one_language(drawn, usable)
        self.assertEqual(self.told(hits), {((k,), k, (self.living[k].family,)) for k in "ACDE"})
        self.assertEqual({len(x) for x in hits.values()}, {3})
        for (one, other), trials in false.items():
            self.assertNotEqual(one, other)
            for some, (text, _), _, out in trials:
                (mark,), (letter,) = self.of(some), set(text)
                self.assertEqual((self.living[mark].family, self.living[letter].family, out),
                                 (one, other, frozenset((one, other))))
                self.assertIn(letter, "ACDE")

    def test_how_the_rows_are_measured(self):
        """Messy trials with a measure learned in the messy state, those with words of the dictionary among such words,
        the ancient cases with both kinds of weights, and all in every set-up."""
        m, seen = self.m, []

        class Measure:
            def __init__(self, drawn, **way):
                self.drawn, self.way = drawn, way

        def rates(measure, hits, false):
            (row, *_), = hits
            seen.append((row, measure.drawn, measure.way.get("weights", "sisters"), len(measure.way)))
            return {"first": {row: 5.0}, "unrelated": 1.0, "place": {row: 9.0}, "by the texts": {row: 2.0},
                    "by the lists": {row: 3.0}}
        trials = lambda name: ({(name, ""): [0, 1]}, {"": [0, 1]})
        drawn = lambda living, size, rng, greek_text="", real=True: (
            "long" if not size else "messy" if greek_text else "real" if real else "rows")
        later = lambda data, size, rng, *how, real=True: trials(f"{how}" if real else "later rows")
        with mock.patch.multiple(m, Measure=Measure, rates=rates, Drawn=drawn, later_stages=later,
                                 KINDS={k: k.split(",") for k in m.KINDS}, whole_lists=lambda *_: trials("long"),
                                 ancient=lambda *_: {"a list": trials("a case")},
                                 one_language=lambda drawn, usable: trials(f"one, {drawn}")):
            out = m.run(1, self.data)
        for row, drawn, *_ in seen:
            self.assertEqual(drawn, "long" if row == "long" else "rows" if "rows" in row else "messy" if row.endswith(
                "True)") else "real", row)
        rows = {row for row, *_ in seen}
        self.assertEqual({row for row in rows if "messy" in row}, {row for row in rows if row.endswith("True)")})
        self.assertEqual(collections.Counter(w for row, _, w, n in seen if row == "a case" and n < 4), {
            "sisters": 2, "one language": 2})
        self.assertEqual(sum(n == 4 for *_, n in seen), 2 * 24 * (len(m.KINDS) - 1 + 1))
        self.assertEqual({k: len(x) for k, x in out["382"]["24 set-ups"].items()}, {
            **{k: 2 for k in m.KINDS if k != m.HALF}, "a case": 2})
        report = json.loads(m.TRIALS_JSON.read_text(encoding="utf-8"))["runs"]["1"]
        self.assertEqual({k: list(x) for k, x in out.items()}, {k: list(x) for k, x in report.items()})
        self.assertEqual(out["64"]["ancient"]["sisters"], {"a case": {"first": 5, "unrelated": 1, "place": 9,
                                                                      "by the texts": 2, "by the lists": 3}})


class WhatIsRead(Base):
    def test_no_word_of_linear_a_and_nothing_of_eteocretan(self):
        source = Path(self.m.__file__).read_text(encoding="utf-8")
        for name in ("corpus_", "towns", "account_words", "lists_by_region", "Dreros", "Praisos", ".html"):
            self.assertNotIn(name, source)
        report = self.m.TRIALS_JSON.read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"\b[a-z]{1,2}\d?-[a-z]{1,2}\d?(-[a-z]{1,2}\d?)*\b", report))   # no word in signs
        self.assertEqual(json.loads(report)["stones"], self.m.STONES)                                 # sizes alone

    def test_a_word_of_two_archives_counts_in_both(self):
        """archives.tsv has "KN,PY" for do-e-ro."""
        lists = self.m.linear_b()
        for name in ("accounts of Knossos as they stand", "accounts of Pylos as they stand"):
            self.assertIn(("do", "e", "ro"), lists[name])
        self.assertEqual([len(x) for x in lists.values()], [466, 151, 1432, 1908])
        sizes = json.loads(self.m.TRIALS_JSON.read_text(encoding="utf-8"))["sizes"]["ancient lists"]
        self.assertEqual({k: sizes[k] for k in lists}, {k: len(x) for k, x in lists.items()})

    def test_what_is_missing_is_said(self):
        with mock.patch.dict(os.environ, {"LINA_R769_LISTS": "", "LINA_R765_LISTS": ""}), \
                self.assertRaisesRegex(SystemExit, "nothing was made. LINA_R769_LISTS has to name the folder"):
            self.m.main(["--local"])

    @unittest.skipUnless(os.environ.get("LINA_R769_LISTS") and os.environ.get("LINA_R765_LISTS"),
                         "needs LINA_R769_LISTS and LINA_R765_LISTS")
    def test_made_again_with_fewer_trials(self):
        """The lists have the sizes of the report, and a few trials give about its numbers."""
        m, d = self.m, json.loads(self.m.TRIALS_JSON.read_text(encoding="utf-8"))
        data = m.Data()
        self.assertEqual(json.loads(json.dumps(m.sizes_of(data))), d["sizes"])
        with mock.patch.object(m, "DRAWS", 6), mock.patch.object(m, "TRIALS", 30), mock.patch.object(m, "FEW", 3):
            rng = random.Random(1)
            drawn = m.Drawn(data.living, 382, rng, data.texts["the Iliad"])
            got = m.told(m.rates(m.Measure(drawn), *m.later_stages(data, 382, rng, *m.KINDS[m.AS_OURS], True)),
                         "first", "unrelated")
        want = m.together(list(d["runs"].values()))["382"][m.AS_OURS]
        self.assertLess(abs(got["first"] - statistics.fmean(want["first"])), 6)
        self.assertLess(abs(got["unrelated"] - statistics.fmean(want["unrelated"])), 2.5)


class TheReport(Base):
    """reports/r769/trials.json, what is printed of it, and what the documents say of it"""
    LAW, LYCIAN, HOMER = "> the law of Gortyn", "> Lycian inscriptions", "> the Iliad"
    QUARTER = "names, a quarter from elsewhere, messy"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.d = json.loads(cls.m.TRIALS_JSON.read_text(encoding="utf-8"))
        cls.x = cls.m.together(list(cls.d["runs"].values()))
        cls.many, cls.few = (cls.x[str(n)] for n in cls.m.SIZES.values())
        text = flat("docs/REEVALUATION_2026_09.md")
        section = text[text.index("## 65. "):]
        cls.section = section[:section.index("## 66. ")] if "## 66. " in section else section

    def first(self, name: str, *sizes, rate: str = "first") -> str:
        return self.m.span([v for y in sizes or (self.many,) for v in y[name][rate]])

    def ancient(self, some: str, later: str, y: dict, rate: str = "first", weights: str = "sisters") -> list:
        return y["ancient"][weights][f"{some} {later}"][rate]

    def line(self, name: str, y: dict) -> str:
        """At 2 false alarms by the texts, with weights learned on one language, the second of the 24 set-ups"""
        self.assertEqual(self.m.WAYS[1], {"w": True, "e": True, "last": True, "weights": "one language"})
        return self.m.span(self.m.in_ways(y["24 set-ups"][name], "by the texts")[1])

    def without_w(self, some: str, later: str) -> str:
        ways = zip(self.m.in_ways(self.many["24 set-ups"][f"{some} {later}"], "first"), self.m.WAYS)
        return self.m.span([statistics.fmean(v) for v, way in ways if not way["w"]])

    def test_the_results_file_is_the_report(self):
        self.assertEqual(self.m.text(self.d), self.m.OUT_RESULTS.read_text(encoding="utf-8"))
        self.assertEqual(self.m.as_json(self.d), self.m.TRIALS_JSON.read_text(encoding="utf-8"))
        self.assertEqual((len(self.d["runs"]), len(self.m.WAYS)), (6, 24))
        for y in (self.many, self.few):
            self.assertEqual({len(some) for x in y["24 set-ups"].values() for v in x.values() for some in v}, {24})

    def test_what_the_round_says(self):
        """The order that the texts give, whatever the exact numbers."""
        m, mean = self.m, statistics.fmean
        for y in (self.many, self.few):
            found = {k: mean(y[k]["first"]) for k in ("one language", *m.KINDS)}
            self.assertGreater(mean(y["one language, words of the dictionary"]["first"]), 2 * found["one language"])
            self.assertTrue(20 < found["one language"] < 30)                                            # a quarter
            self.assertGreater(found["one language"], 2 * found["words"])
            self.assertTrue(max(y[m.AS_OURS]["first"]) < found["names"] < 15)
            for name in m.KINDS:
                self.assertLess(max(y[name]["unrelated"]), 3)
            for some in ("common words of the tablets", "accounts of Knossos as they stand",
                         "accounts of Pylos as they stand"):
                self.assertLessEqual(max(self.ancient(some, self.LAW, y)), 3)                        # hardly ever found
            self.assertEqual(max(self.ancient("Luwian words", self.LYCIAN, y)), 0)
            # names of one language come to a third; names from elsewhere take it away
            names, messy, quarter, half = (mean(m.in_ways(y["24 set-ups"][k], "by the texts")[1]) for k in (
                "names", "names, messy", self.QUARTER, m.AS_OURS))
            self.assertTrue(names > 100 / 3 > messy > 25 and messy > 1.5 * quarter > 1.5 * half)
            after, other = m.worth(mean(y[m.AS_OURS]["first"]), mean(y[m.AS_OURS]["unrelated"]))
            self.assertTrue(65 < after < 80 and 49 <= other < 50)

    def test_worth(self):
        """Found in 6 of 100 and an unrelated one in 2: three to one after a first place."""
        self.assertEqual([round(v, 1) for v in self.m.worth(6, 2)], [75, 49])

    def test_section_65_has_the_numbers(self):
        m, a, b, first = self.m, self.many, self.few, self.first
        one, real, later, text, names, ours = ("one language, words of the dictionary", "one language",
                                               "words, beside words of the dictionary", "words", "names", m.AS_OURS)
        cells = lambda *rows: " | ".join("; ".join(first(k, y) for k in rows) for y in (a, b))
        short = lambda some: m.span(some).replace(" to ", "–")
        tablets = ("common words of the tablets", "accounts of Knossos as they stand",
                   "accounts of Pylos as they stand")
        law = " | ".join(", ".join(short(self.ancient(some, self.LAW, y)) for some in tablets) + "; " + short(
            self.ancient("Luwian words", self.LYCIAN, y)) for y in (a, b))
        now = " | ".join("; ".join(short(self.ancient(some, text_, y)) for some, text_ in (
            ("Greek words cited from Homer", self.HOMER), ("Latin words", "> Caesar"), ("Lycian words", self.LYCIAN)))
            for y in (a, b))
        stones, sizes = self.d["stones"], self.d["sizes"]
        stages, left = sizes["stages"], sizes["not related to a list"]
        years = [v["years"] for v in stages.values()]
        few = [v["names"] for v in stages.values() if v["real text"] and v["names"] >= m.ENOUGH]
        self.assertEqual((sum(bool(v["real text"]) for v in stages.values()), len(few)), (10, 5))           # ten, five
        unrelated = [v for y in (a, b) for k in (one, real, later, *m.KINDS) for v in y[k]["unrelated"]] + [
            v for y in (a, b) for case in y["ancient"]["sisters"].values() for v in case["unrelated"]]
        after = m.worth(*(statistics.fmean(a[ours][k]) for k in ("first", "unrelated")))
        long, at = self.x[m.LONG_TEXTS], lambda name: (self.line(name, a), self.line(name, b))
        messy, sure = at("names, messy"), "names surely Greek on the tablets"
        accounts = [v for some in tablets[1:] for v in self.ancient(some, self.LAW, a, "by the texts", "one language")]
        best = [f"{statistics.fmean(m.best_way(a['24 set-ups'][k])[0]):.0f}" for k in (self.QUARTER, ours)]
        for words in (
                f"The five stones have {stones['letters on the five stones']} letters ({stones['vowels']} vowels, "
                f"{stones['consonants right before a vowel']} consonants right before a vowel, "
                f"{stones['consonants before another one']} before another one; {stones['damaged letters']} damaged), "
                f"with the scraps {stones['letters with the scraps']} in {stones['stretches']} stretches of 1 to 20.",
                f"no text of {left[0]} to {left[-1]} unrelated languages",
                f"{len(stages)} older stages and what became of them {min(years)} to {max(years):,} years later. Ten",
                f"(an unrelated text: up to {max(unrelated):.0f}):",
                f"| words of a language | other words of it in a row; a real text in it | {cells(one, real)} |",
                f"| words of an older stage | words of the later one in a row; a real text | {cells(later, text)} |",
                f"| names; half of them foreign | the same real text | {cells(names, m.HALF)} |",
                f"| **half foreign, a tenth misread** | **the same, damaged, a tenth Greek** | **{first(ours, a)}** | "
                f"**{first(ours, b)}** |",
                f"| tablets: words, Knossos, Pylos; Luwian words | law of Gortyn; Lycian (800, 900 years) | {law} |",
                f"| Homer's words; Latin; Lycian | *Iliad*; Caesar; Lycian (no years) | {now} |",
                f"the later text is found in {first(ours, a, b)} of 100 trials, an unrelated one in "
                f"{first(ours, a, b, rate='unrelated')}.",
                f"would turn even odds into {after[0]:.0f} of 100, any other place into {after[1]:.0f}.",
                f"whole lists find a text of 5,700 letters in {m.span(long['first'])} (at a line that 2 of 100 "
                f"unrelated texts pass: {m.span(long['by the texts'])}).",
                f"they find the later text in {at(names)[0]} of 100 (64 names: {at(names)[1]}), misread and damaged in "
                f"{messy[0]} ({messy[1]});",
                "find Gortyn's law in {}, or in {} if the lists are ranked beside the law.".format(*(
                    m.span(self.ancient(sure, self.LAW, a, rate, "one language")) for rate in (
                        "by the texts", "by the lists"))),
                f"With a quarter of the names from elsewhere the {messy[0]} become {at(self.QUARTER)[0]} "
                f"({at(self.QUARTER)[1]}), with half {at(ours)[0]} ({at(ours)[1]});",
                f"the accounts of Knossos and Pylos find the law in {m.span(accounts)}.",
                f"picked afterwards, has {best[0]} with a quarter and {best[1]} with half.",
                f"find the *Iliad* in {self.without_w(tablets[0], self.HOMER)}, but the law in "
                f"{self.without_w(tablets[0], self.LAW)} (the accounts of Knossos in "
                f"{self.without_w(tablets[1], self.LAW)}), and Luwian words never Lycian;",
                f"The lists of names are short ({min(few)} to {max(few)}).",
                # what must stay in it, whatever the numbers
                "and not made: Eteocretan was held against nothing.",
                "five early scripts on Eteocretan, thrown out in R714, stand with their results in git's history",
                "so that it is open whether the outcome is unseen here.", "no clean hold-out",
                "*Nothing here gives a value to a sign or a meaning to a word.*"):
            self.assertIn(words, self.section)
        self.assertEqual(self.without_w("Luwian words", self.LYCIAN), "0")

    def test_the_other_documents(self):
        m, a, b, first = self.m, self.many, self.few, self.first
        self.assertIn("Nor could it tell whether later Eteocretan inscriptions continue Linear A's language.†",
                      flat("PAPER.md"))
        names, messy, quarter, half = (self.line(k, a) for k in ("names", "names, messy", self.QUARTER, m.AS_OURS))
        for words in (
                f"before 70 to 106 unrelated languages in {first('words')} of 100 trials, and in {first(m.AS_OURS)} if "
                "the list is made of names, half of them from another language,",
                f"an unrelated text then comes first in {first(m.AS_OURS, rate='unrelated')}. The accounts of Knossos "
                "and Pylos (382 words) never lead to the law of Gortyn, nor Luwian words to Lycian.",
                f"they find the later text in {names} of 100 trials, misread and damaged in {messy}; but a quarter of "
                f"names from elsewhere takes this to {quarter}, half to {half}, and in accounts such as those of"):
            self.assertIn(words, flat("STATE.md"))
        for some in ("accounts of Knossos as they stand", "accounts of Pylos as they stand"):
            self.assertEqual(max(self.ancient(some, self.LAW, a)), 0)                                            # never
        knossos = [v for y in (a, b) for v in self.ancient("accounts of Knossos as they stand", self.LAW, y)]
        self.assertIn(
            f"800 to 1,550 years later in {first('words')} of 100 trials, and in {first(m.AS_OURS, a, b)} where names "
            "from elsewhere, misreadings and damage are mixed in as we suppose them in ours (an unrelated text in "
            f"{first(m.AS_OURS, a, b, rate='unrelated')}). The accounts of Knossos lead to the law of Gortyn in "
            f"{m.span(knossos)}.", flat("FINDINGS.md"))
        readme = flat("reports/r769/README.md")
        for stage, v in self.d["sizes"]["stages"].items():
            self.assertIn(f"{v['words']:,}, {v['names']}", readme, stage)


if __name__ == "__main__":
    unittest.main()
