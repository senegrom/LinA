"""R771, the sign after a prefix: the count on signs whose share is known and on words worked out by hand; how the lists
are drawn and spoiled; the rates by list, branch and family; a made-up world, in which a prefix has to be found; which
files the program opens (none of Linear A); the known cases; the report, and the numbers in the documents
(analysis/r771_signs_after_a_prefix.py)."""
import builtins
import collections
import contextlib
import importlib.util
import io
import itertools
import json
import math
import os
import random
import re
import statistics
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SIGNS = [c + v for c in "ptdkqmnrswjz" for v in "aeiou"]


def load(name: str = "test_r771"):
    spec = importlib.util.spec_from_file_location(name, ROOT / "analysis/r771_signs_after_a_prefix.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()


def words(*some) -> list:
    return [tuple(w.split("-")) for w in some]


# --------------------------------------------------------------------------------------------------------- the count
def best_share(x: list, f: list, s: list, more: float = 15) -> float:
    """W worked out the long way: every hundredth is tried"""
    signs = set(x) | set(f) | set(s)
    both = {t: f.count(t) + s.count(t) + 0.5 for t in signs}
    total = sum(both.values())
    in_f = {t: (f.count(t) + more * both[t] / total) / (len(f) + more) for t in signs}
    in_s = {t: (s.count(t) + more * both[t] / total) / (len(s) + more) for t in signs}
    fit = [sum(math.log(k / 100 * in_f[t] + (1 - k / 100) * in_s[t]) for t in x) for k in range(101)]
    return next(k for k in range(101) if fit[k] > max(fit) - 1e-12) / 100


class TheCount(Base):
    OTHERS = words("ka-ra-ta", "ka-ro-to", "ta-ra-ka", "pa-i-to")

    def test_by_hand(self):
        """F has ka twice, ta and pa; S has ra twice and ro, since i is a vowel. All five signs, with a half for each,
        are 9.5: ka 2.5, ra 2.5. Of 15 signs more each heap gets 15 * 2.5 / 9.5 = 3.947 ka and as many ra. So ka has
        5.947 / 19 = 0.3130 in F and 3.947 / 18 = 0.2193 in S; ra 0.2078 and 0.3304. With ka and ra once each after a-
        the best share solves 0.0937 / (0.2193 + 0.0937 w) = 0.1226 / (0.3304 - 0.1226 w): w = 0.177."""
        scale = self.m.Scale(self.OTHERS)
        self.assertEqual(scale.first, {"ka": 2, "ta": 1, "pa": 1})
        self.assertEqual(scale.inner, {"ra": 2, "ro": 1})
        self.assertEqual(scale.one_sign(words("a-ka-ta", "a-ra-ta")), 0.18)
        self.assertEqual(scale.one_sign(words("a-ka-ta", "a-ka-to", "a-ka-ra")), 1)
        self.assertEqual(scale.one_sign(words("a-ra-ta", "a-ro-to")), 0)

    def test_vowels_and_unknown_signs_after_p_do_not_count(self):
        """a-e-ta, a-*47-ta and a-i-i say nothing."""
        scale = self.m.Scale(self.OTHERS)
        self.assertEqual(scale.one_sign(words("a-ka-ta", "a-ra-ta", "a-e-ta", "a-*47-ta", "a-i-i")), 0.18)
        self.assertEqual([self.m.consonant(s) for s in ("a", "ka", "ja", "ra2", "nwa", "au", "*47")],
                         ["", "k", "j", "r", "n", "", None])

    def test_a_sign_that_says_nothing(self):
        """ka is as frequent in the second place as in the first: every share fits as well, and W is the lowest."""
        self.assertEqual(self.m.Scale(words("ka-ta-ro", "ta-ka-ro")).one_sign(words("a-ka-ro")), 0)

    def test_the_long_way_gives_the_same(self):
        rng = random.Random(1)
        for _ in range(150):
            some = [*rng.sample(SIGNS, 12), "a", "*47"]
            of_first, of_second, of_after = ([rng.random() ** 2 for _ in some] for _ in range(3))
            others = [(rng.choices(some[:12], of_first[:12])[0], rng.choices(some, of_second)[0], "ta")
                      for _ in range(rng.randrange(20, 90))]
            after = [("a", rng.choices(some, of_after)[0], "ta") for _ in range(rng.randrange(8, 40))]
            heard = lambda heap: [w[1] for w in heap if w[1] not in ("a", "*47")]
            if heard(after):
                self.assertEqual(self.m.Scale(others).one_sign(after),
                                 best_share(heard(after), [w[0] for w in others], heard(others)))

    def test_signs_whose_share_is_known(self):
        """After p stand first signs in none, in a third, in half or in all of the words; the others are second signs.
        (The design found 0.03, 0.34, 0.51 and 0.97 on average.)"""
        rng = random.Random("r771 shares")
        first, second = ([rng.random() ** 2 for _ in SIGNS] for _ in range(2))
        got = {}
        for share in (0, 1 / 3, 1 / 2, 1):
            found = []
            for _ in range(80):
                others = zip(rng.choices(SIGNS, first, k=275), rng.choices(SIGNS, second, k=275), ["ta"] * 275)
                after = [("a", rng.choices(SIGNS, first if rng.random() < share else second)[0], "ta")
                         for _ in range(66)]
                found.append(self.m.Scale(list(others)).one_sign(after))
            got[share] = statistics.fmean(found)
        self.assertLess(got[0], 0.1)
        self.assertAlmostEqual(got[1 / 3], 1 / 3, delta=0.06)
        self.assertAlmostEqual(got[1 / 2], 1 / 2, delta=0.06)
        self.assertGreater(got[1], 0.9)

    def test_two_signs(self):
        """How likely two signs are to begin a word and to stand second and third, each worked out as two chances: that
        of the first of them in its place, and that of the other behind it. The scale goes from what the other words
        have behind their first sign, 0, to their beginnings, 1."""
        rng, m = random.Random(3), self.m
        some = [*SIGNS[:14], "a"]
        others = [(rng.choice(SIGNS[:9]), *rng.choices(some, k=rng.randrange(2, 5))) for _ in range(120)]
        after = [("a", *rng.choices(some, k=3)) for _ in range(40)] + words("a-zu-zo", "a-pa-zo")     # two new signs
        place, n = [collections.Counter(w[i] for w in others) for i in range(3)], len(others)

        def chance(i: int, s: str, t: str) -> float:
            """Of the sign s in place i of a word, and then of t"""
            ones, twos = place[0] + place[1], place[1] + place[2]
            one = (place[i][s] + 15 * (ones[s] + 0.5) / (2 * n + len(ones) / 2)) / (n + 15)
            pairs = sum(w[i:i + 2] == (s, t) for w in others)
            return one * (pairs + 3 * (twos[t] + 0.5) / (2 * n + len(twos) / 2)) / (place[i][s] + 3)

        likeness = lambda s, t: math.log(chance(0, s, t) / chance(1, s, t))
        behind = lambda heap: statistics.fmean(likeness(*w[1:3]) for w in heap if w[1] != "a")
        low, high = behind(others), statistics.fmean(likeness(*w[:2]) for w in others)
        scale = m.Scale(others)
        for pair in {w[i:i + 2] for w in others + after for i in (0, 1)}:
            self.assertAlmostEqual(scale.odds(pair), likeness(*pair))
        for got, want in zip(scale.ends, (low, high)):
            self.assertAlmostEqual(got, want)
        self.assertAlmostEqual(scale.two_signs(after), (behind(after) - low) / (high - low), delta=0.00501)
        self.assertEqual(scale.two_signs([("a", *w) for w in others]), 1)
        self.assertEqual(scale.two_signs(others), 0)


# --------------------------------------------------------------------------------------------------- drawing the lists
def marked(mark: str, sizes: dict) -> list:
    """Words that carry a mark, {number of signs: how many}"""
    return [(mark, f"{mark}{n}.{i}", *["x"] * (n - 2)) for n, k in sizes.items() for i in range(k)]


class TheDraws(Base):
    MANY = {3: 400, 4: 200, 5: 90, 6: 40, 7: 20, 8: 20}

    @staticmethod
    def marks(some) -> dict:
        return dict(collections.Counter(w[0] for w in some))

    def test_the_lengths_are_those_of_linear_a(self):
        """66 of 423 words: 37.3 of three signs, 18.1 of four, then 7.2, 2.3, 0.6 and 0.5; the last two are rounded
        up."""
        self.assertEqual(self.m.SIZE, {3: 239, 4: 116, 5: 46, 6: 15, 7: 4, 8: 3})
        self.assertEqual(self.m.lengths(66), {3: 37, 4: 18, 5: 7, 6: 2, 7: 1, 8: 1})
        self.assertEqual(self.m.lengths(275), {3: 155, 4: 75, 5: 30, 6: 10, 7: 3, 8: 2})
        some = self.m.drawn([(1, self.m.pot(marked("A", self.MANY)))], 66, random.Random(1))
        self.assertEqual(collections.Counter(map(len, some)), self.m.lengths(66))
        self.assertEqual(len(set(some)), 66)

    def test_the_shares_of_the_lists(self):
        m, rng = self.m, random.Random(2)
        a, b, c = (m.pot(marked(x, self.MANY)) for x in "ABC")
        for parts, number, want in (([(1 / 2, a), (1 / 2, b)], 66, {"A": 33, "B": 33}),
                                    ([(1 / 2, a), (1 / 2, b)], 275, {"A": 138, "B": 137}),
                                    ([(3 / 8, a), (3 / 8, b), (1 / 4, c)], 66, {"A": 25, "B": 25, "C": 16}),
                                    ([(3 / 8, a), (3 / 8, b), (1 / 4, c)], 275, {"A": 103, "B": 103, "C": 69})):
            self.assertEqual(self.marks(m.drawn(parts, number, rng)), want)
        self.assertEqual([self.marks(x) for x in m.a_list([(1 / 2, (a, b)), (1 / 2, (c, a))], rng)],
                         [{"A": 33, "C": 33}, {"B": 138, "A": 137}])

    def test_where_a_length_or_a_list_runs_out(self):
        """A has no word of seven or eight signs: other words of A take the place. B has ten words: A gives the rest,
        also in a mixture, where C, the text, keeps its quarter. If there are too few words altogether, all are taken,
        and none twice."""
        m, rng = self.m, random.Random(3)
        a, b, c = (m.pot(marked(mark, sizes)) for mark, sizes in (
            ("A", {3: 90, 4: 30, 5: 9, 6: 9}), ("B", {3: 6, 4: 4}), ("C", self.MANY)))
        for parts, want in (([(1, a)], {"A": 66}), ([(1 / 2, a), (1 / 2, b)], {"A": 56, "B": 10}),
                            ([(1 / 2, b), (1 / 2, a)], {"A": 56, "B": 10}), ([(1, b)], {"B": 10}),
                            ([(3 / 8, b), (3 / 8, a), (1 / 4, c)], {"A": 40, "B": 10, "C": 16})):
            some = m.drawn(parts, 66, rng)
            self.assertEqual((self.marks(some), len(set(some))), (want, len(some)))
        self.assertEqual({len(w) for w in m.drawn([(1, a)], 66, rng)}, {3, 4, 5, 6})

    def test_a_frequent_name_is_drawn_more_often(self):
        """Ten names of three signs, one of them eleven times in the list: it comes first in 11 of 20 draws."""
        m, some = self.m, marked("A", {3: 10})
        pot = m.pot(some + [some[0]] * 10)
        hits = sum(m.drawn([(1, pot)], 1, random.Random(i)) == [some[0]] for i in range(1000))
        self.assertAlmostEqual(hits / 1000, 11 / 20, delta=0.05)

    def test_words_that_may_not_be_drawn(self):
        m, some = self.m, marked("A", {3: 80})
        got = m.drawn([(1, m.pot(some))], 66, random.Random(1), frozenset(some[:20]))
        self.assertEqual(set(got), set(some[20:]))

    def test_signs_of_the_lists(self):
        """In Linear B's lists a special sign counts like the plain one. Georgia has no names that stand in Abkhazia's
        list. Words of one sign and of nine do not count, words of two only as what follows a made-up prefix."""
        known = object.__new__(self.m.Known)
        some = ["a-ka-ta", "ra2-ka-ta", "ka-ra", "e-ta-ka", "ka", "ka-ta-ro-ta-ka-ta-ro-ta", "-".join(["ka"] * 9)]
        known.lists = {
            "ancient": {"Linear B": {"class": "Linear B", "kind": "names", "words": some}},
            "places": {"Georgia": {"class": "suffixing", "words": ["a-ka-ta", "ka-ta-ta", "ka-ta-ta"]},
                       "Abkhazia": {"class": "with prefixes", "words": ["a-ka-ta", "sa-ta-ta"]}},
            "mixtures": {"One": {"class": "suffixing", "text": ["a-ka-ta"], "words": ["a-ta-ka"]}}}
        self.assertEqual(known.signs("places|Georgia"), words("ka-ta-ta", "ka-ta-ta"))
        self.assertEqual(known.signs("mixtures|One"), words("a-ka-ta"))
        after, others = known.pots("ancient|Linear B", "a")
        self.assertEqual((after[0], others[0]), (words("a-ka-ta"), words("ra-ka-ta", "ka-ta-ro-ta-ka-ta-ro-ta")))
        self.assertEqual({n: x for n, x in others.items() if n}, {3: words("ra-ka-ta"), 8: [others[0][1]]})
        self.assertEqual(known.pots("ancient|Linear B", "ra")[1][0], [others[0][1]])         # with another sign than ra
        self.assertEqual(known.with_p("ancient|Linear B", "a")[0], words("a-ra-ka-ta", "a-ka-ra"))
        self.assertEqual(known.with_p("places|Georgia", "a")[0], words("a-ka-ta-ta"))                  # each word once


class TheStates(Base):
    """A list of names whose signs have k, t or s, a foreign one with n, and made-up words, which go on with ma."""

    def setUp(self):
        self.p = "o"
        own, foreign = (["".join(x) for x in itertools.product(c, "aeiou")] for c in ("kts", "n"))
        every = list(itertools.product(own, repeat=3))
        self.own = [(self.p, *w) for w in every[::7]], every[::3]
        self.foreign = [(self.p, *w) for w in itertools.product(foreign, repeat=3)], list(
            itertools.product(foreign, repeat=4))
        made = [(self.p, "ma", *w) for w in every[::9]]
        pots = lambda pair: tuple(map(self.m.pot, pair))
        self.arguments = self.p, pots(self.own), [pots(self.foreign)], self.m.pot(made)

    @staticmethod
    def from_elsewhere(some) -> int:
        """How many words are foreign: n stands in the first sign, or behind p"""
        return sum("n" in w[1 if w[0] in "ou" else 0] for w in some)

    def test_what_stands_in_each_state(self):
        m, out = self.m, self.m.names_in_all_states(*self.arguments, random.Random(1))
        same = ("names", "half plain", "two languages", *m.MADE_UP, m.ALSO_ALONE)
        self.assertEqual({k: (len(out[k][0]), len(out[k][1].words)) for k in same}, dict.fromkeys(same, (66, 275)))
        got = {k: (self.from_elsewhere(after), self.from_elsewhere(scale.words)) for k, (after, scale) in out.items()}
        self.assertEqual([got[k] for k in same[:3]], [(0, 0), (33, 0), (33, 137)])
        self.assertEqual({k: sum(w[1] == "ma" for w in out[k][0]) for k in m.MADE_UP},
                         {"made up, all": 66, "made up, half": 33, "made up, a third": 22})
        self.assertIs(out["names"][1], out["made up, half"][1])                         # the same 275 words beside them
        real = set(out["names"][0])
        self.assertTrue(all(w[1] == "ma" or w in real for w in out["made up, a third"][0]))

    def test_misread_and_messy(self):
        """A misreader that turns every last sign into ze and one word into o-ka-ze: the first state gives it the names,
        the second those of two languages, with e read as i and o as u; and both are sorted by their first sign
        again."""
        seen = []

        def misreader(some, rng):
            seen.append((len(some), self.from_elsewhere(some)))
            return [(*w[:-1], "ze") for w in some[:-1]] + [(self.p, "ka", "ze")]
        with mock.patch.object(self.m.R770, "misread", misreader):
            out = self.m.names_in_all_states(*self.arguments, random.Random(1))
        self.assertEqual(seen, [(341, 0), (341, 33 + 137)])
        vowels = {}
        for state, p, last in (("misread", "o", "ze"), ("messy", "u", "zi")):
            after, scale = out[state]
            self.assertEqual((len(after), len(scale.words)), (67, 274))       # the last of the 275 begins with p now
            self.assertEqual({w[0] for w in after}, {p})
            self.assertEqual({w[-1] for w in [*after, *scale.words]}, {last})
            vowels[state] = {s[-1] for w in [*after, *scale.words] for s in w}
        self.assertEqual(vowels, {"misread": set("aeiou"), "messy": set("aiu")})

    def test_a_tenth_is_misread(self):
        """By R770's misreader: about a tenth of the signs, less those that are exchanged for themselves"""
        some = [(str(i), *pair) for i, pair in enumerate(itertools.product(SIGNS[:20], repeat=2))]
        got = self.m.R770.misread(some, random.Random(1))
        self.assertEqual(len(got), len(some))
        wrong = sum(a != b for x, y in zip(some, got) for a, b in zip(x, y))
        self.assertAlmostEqual(wrong / (3 * len(some)), 0.1, delta=0.03)

    def test_made_up_words_beside_what_they_are_made_of(self):
        """No made-up word may be p and one of the 275, but in the state that says so."""
        made = self.m.pot([(self.p, *w) for w in self.own[1]])
        out = self.m.names_in_all_states(*self.arguments[:3], made, random.Random(5))
        both = {k: len({w[1:] for w in out[k][0]} & set(out[k][1].words)) for k in ("made up, all", self.m.ALSO_ALONE)}
        self.assertEqual(both["made up, all"], 0)
        self.assertGreater(both[self.m.ALSO_ALONE], 5)

    def test_words_of_every_length_in_a_mixed_list(self):
        """Where a third of the words in p get the made-up prefix, these are as long on average as if all get it, and
        the others as long as the names are; neither comes from one end of the drawn ones."""
        m, pairs = self.m, list(itertools.product(SIGNS[:20], repeat=2))
        real = [(self.p, *["ta"] * n, *w) for n in range(4) for w in pairs]
        made = [(self.p, "ma", *["ka"] * n, *w) for n in range(4) for w in pairs]
        own = m.pot(real), self.arguments[1][1]
        length, both = collections.defaultdict(list), ("names", "made up, all")
        for i in range(12):
            out = m.names_in_all_states(self.p, own, self.arguments[2], m.pot(made), random.Random(i))
            for state in (*both, "made up, a third"):
                for w in out[state][0]:
                    length[state, w[1] == "ma"].append(len(w))
        for state, prefixed in zip(both, (False, True)):
            third = statistics.fmean(length["made up, a third", prefixed])
            self.assertAlmostEqual(third, statistics.fmean(length[state, prefixed]), delta=0.25)

    def test_a_short_list(self):
        """With 50 words in p all of them are taken, and there are no more made-up ones."""
        own = self.m.pot(self.own[0][:50]), self.arguments[1][1]
        out = self.m.names_in_all_states(self.p, own, *self.arguments[2:], random.Random(1))
        self.assertEqual({k: len(out[k][0]) for k in ("names", "half plain", *self.m.MADE_UP, self.m.ALSO_ALONE)}, {
            "names": 50, "half plain": 66, **dict.fromkeys((*self.m.MADE_UP, self.m.ALSO_ALONE), 50)})

    def test_any_of_the_foreign_lists(self):
        """Each draw takes one of them by lot."""
        foreign = [tuple(self.m.pot([(*w[:-1], last) for w in some]) for some in self.foreign) for last in ("za", "zu")]
        p, own, _, _ = self.arguments
        seen = {w[-1] for i in range(12) for w in self.m.names_in_all_states(p, own, foreign, None, random.Random(i))[
            "half plain"][0] if "n" in w[1]}
        self.assertEqual(seen, {"za", "zu"})

    def test_the_names_as_they_are_are_drawn_first(self):
        """So they are the same as in the draws for the lines, whatever else is tried."""
        for made in (None, self.arguments[3]):
            out = self.m.names_in_all_states(*self.arguments[:3], made, random.Random("one"))
            after, others = self.m.a_list([(1, self.arguments[1])], random.Random("one"))
            self.assertEqual((set(out["names"][0]), out["names"][1].words), (set(after), others))

    def test_without_a_made_up_prefix(self):
        """A list with a real prefix gets no made-up one."""
        out = self.m.names_in_all_states(*self.arguments[:3], None, random.Random(1))
        self.assertEqual(set(out), {"names", "half plain", "two languages", "misread", "messy"})


# ----------------------------------------------------------------------------------------------------------- the rates
class TheRates(Base):
    def case(self, name: str, p: str, **more):
        plain = {"label": "plain", "reason": "", "branch": "", "family": "", "half": "A"}
        return self.m.Case(**{**plain, "list": name, "p": p, **more})

    def test_lists_branches_and_families(self):
        """X1 has 10 and 30 for its two vowels, so 20; X2 has 60; both are of branch X. Y has 0 and Z 80. X and Y are
        one family, Z another. Lists: (20 + 60 + 0 + 80) / 4 = 40; branches: (40 + 0 + 80) / 3 = 40; families: (26.7 +
        80) / 2 = 53.3."""
        rows = [{"list": a, "branch": b, "family": f, "v": v} for a, b, f, v in (
            ("X1", "X", "one", 10), ("X1", "X", "one", 30), ("X2", "X", "one", 60), ("Y", "Y", "one", 0),
            ("Z", "Z", "two", 80))]
        for got, want in zip(self.m.averages(rows, lambda r: r["v"]), (40, 40, 160 / 3)):
            self.assertAlmostEqual(got, want)

    def test_the_line_itself_passes(self):
        self.assertEqual(self.m.passing([0.66, 0.67, 0.68, 0.1], 0.67), 50)
        self.assertEqual(self.m.passing([k / 100 for k in range(101)], 0.67), 100 * 34 / 101)

    def test_the_lowest_line(self):
        """Two lists of one branch and one of another, in which 12 of 100 draws have 0.50. There it is 4 for the lists,
        but 6 for the branches and the families: too many, so the line is 0.51. Four of 100 are few enough, five are
        not."""
        some = [(self.case("a", "a", branch="X", family="F"), [0.1] * 100),
                (self.case("b", "a", branch="X", family="F"), [0.2] * 100),
                (self.case("c", "a", branch="Y", family="G"), [0.5] * 12 + [0.1] * 88)]
        self.assertEqual(self.m.lowest_line(some), 0.51)
        for number, want in ((4, 0.11), (5, 0.61)):
            self.assertEqual(self.m.lowest_line([(some[0][0], [0.6] * number + [0.1] * (100 - number))]), want)
        self.assertEqual(self.m.lowest_line([(some[0][0], [1.2] * 100)]), 1.21)                # two signs can pass 1

    def test_the_highest_of_the_four_lines_counts(self):
        own = {"names": {"W": 0.6, "two signs": 0.5}, "mixed": {"W": 0.7}, "mixed, misread": {"W": 0.1},
               "words": {"W": 0.65}, "consonant signs": {"W": 0.9}}
        self.assertEqual(self.m.by_the_rule(own), {"W": 0.7, "two signs": 0.5, "consonant signs": 0.9})

    def test_what_is_kept_of_a_case(self):
        """W is 0.1 or 0.2 in thirty draws, 0.67 in twenty and 1 in fifty. Seven different other words begin with six
        signs, ka twice: the five commonest have six of the seven."""
        m = self.m
        own = m.pot(words("a-ka-ta", "a-ka-ta", "a-ra-ta")), m.pot(words(
            "ka-ta-ta", "ka-ta-ra", "ta-ta-ta", "pa-ta-ta", "ma-ta-ta", "na-ta-ta", "sa-ta-ta", "sa-ta-ta"))
        known = mock.Mock(pots=lambda name, p: own)
        found = {"names": {"W": [0.1] * 25 + [0.2] * 5 + [0.67] * 20 + [1.0] * 50,
                           "two signs": [0.53] * 7 + [0.0] * 93},
                 "misread": {"W": [0.5] * 80 + [0.2] * 20}}
        with mock.patch.object(m, "LINES", {"W": 0.67, "two signs": 0.53, "consonant signs": 0.6}):
            r = m.row(self.case("persons|One", "a", label="prefix"), known, found)
            other = m.row(self.case("persons|One", "mu"), known, {"consonant signs": {"W": [0.6] * 9 + [0.59] * 91}})
            mixed = m.row(self.case("mixtures|One", "a"), known, {"mixed": {"W": [0.7] * 100}})
        self.assertEqual(r, {
            "list": "persons|One", "p": "a", "label": "prefix", "half": "A", "branch": "", "family": "",
            "words in p": 2, "others": 7, "five commonest": 85.7, "names": [0.67, 70, 0.04, 7], "misread": [0.44, 0],
            "W 0.20 or less": 30})
        self.assertEqual((other["consonant signs"], other["label"]), ([0.59, 9], "plain"))
        self.assertEqual({k: v for k, v in mixed.items() if k not in self.m.Case._fields}, {"mixed": [0.7, 100]})

    def test_a_whole_list_has_each_word_once(self):
        """150 different words in a- are enough, 149 are not. A frequent name counts once: of the 150 words 149 go on
        like the first signs of the others, ka, and one like their second signs, ro."""
        m, others = self.m, words("ka-ro-ta", "ka-ro-to", "ka-ro-ka")
        for number, want in ((149, []), (150, [["persons|One", "a", "plain", 1]])):
            after = [("a", "ka", str(i)) for i in range(number - 1)] + words("a-ro-ta") * 500
            known = mock.Mock(part=lambda case: "names", pots=lambda name, p: (m.pot(after), m.pot(others * 9)))
            self.assertEqual(m.whole_lists(known, [self.case("persons|One", "a")]), want)

    def test_the_summary(self):
        """Made-up rows: all lists, a- alone, varied first signs, without O' in Ireland and without the three
        countries"""
        same = {"family": "F", "label": "prefix", "half plain": [0, 0, 0, 0], "messy": [0.2, 4, 0.1, 8]}
        rows = [{**same, "list": name, "branch": name, "p": p, "half": half, "names": names, "five commonest": five}
                for name, p, half, five, names in (("persons|Ireland", "o", "B", 50, [0.8, 90, 0.7, 80]),
                                                   ("places|Ghana", "a", "B", 41, [0.6, 50, 0.5, 40]),
                                                   ("places|Else", "a", "A", 40, [0.1, 10, 0.3, 0]),
                                                   ("places|Flat", "a", "A", 50, [0.3, 5, 0.4, 6]))]
        rows[-1]["label"] = "plain"
        x = self.m.summary(rows)
        rate = lambda group, label="prefix", half="both": x[group]["names"][label][half]["W"][0]
        self.assertEqual(x["all lists"]["names"]["prefix"]["both"], {
            "how many": [3, 3, 1], "W": [50, 50, 50], "mean W": [0.5] * 3, "two signs": [40] * 3,
            "mean of two signs": [0.5] * 3})
        self.assertEqual((rate("all lists", half="A"), rate("all lists", half="B")), (10, 70))
        self.assertEqual((rate("p is a-"), rate("p is a-", "plain")), (30, 5))
        self.assertEqual(rate(self.m.VARIED), 10)                                         # 40 of 100 are varied enough
        self.assertEqual((rate("without O' in Ireland"), rate("without Ireland, Ghana and Rwanda")), (30, 10))
        self.assertEqual(x["all lists"]["messy"]["prefix"]["both"]["two signs"][0], 8)
        self.assertEqual(self.m.worth(x["all lists"]["names"]), [10, 10, 10])                       # 50 beside 5
        none = {label: {"both": {"W": [rate] * 3}} for label, rate in (("prefix", 5), ("plain", 0))}
        self.assertEqual(self.m.worth(none), [math.inf] * 3)

    def test_plain_words_in_a(self):
        """If of 100 words 10 begin with a mere a-, 30.3 of the 66 words in A- have a prefix: 35.7 are a tenth of the
        other 356.7 of the 387 words."""
        self.assertEqual(self.m.could_have_it(10), 30)
        self.assertAlmostEqual(30.3 + 0.1 * (387 - 30.3), 66, delta=0.1)
        self.assertEqual([self.m.could_have_it(x) for x in (0, 100 * 66 / 387, 30)], [66, 0, 0])

    def test_the_shares_in_short(self):
        """Five modern lists with 2, 4, 5, 6 and 15 of 100 and two ancient ones with 12 and 18: the middle one of the
        modern lists has 5, that of the ancient ones 15, that of all seven 6. With 5 of 100 plain ones 49 of the 66
        words could have a prefix, (66 - 19.35) / 0.95; with 15 nine; with 6 forty-six."""
        lists = {"persons|A": 15, "places|B": 4, "persons|C": 2, "places|D": 6, "persons|E": 5, "ancient|F": 18,
                 "ancient|G": 12, "ancient|Linear B, names of H": 20, "ancient|Linear B, accounts of H": 16}
        self.assertEqual(self.m.a_in_short({name: [500, share] for name, share in lists.items()}), {
            "modern names": {"lists": 5, "quartiles": [4, 5, 6]}, "ancient names": [12, 18], "Linear B, names": [20],
            "Linear B, accounts": [16], "Linear A": 17.1, "modern and ancient names, quartiles": [4.5, 6, 13.5],
            "so many of Linear A's 66 could have a prefix": {
                "by the middle one of the modern lists": 49, "of the ancient ones": 9,
                "by the quartiles of both together": [51, 46, 16]}})


# --------------------------------------------------------------------------------- the whole program, and what it opens
def a_language(rng: random.Random, prefix: bool, number: int = 1200) -> list:
    """Words "ka-ra-ta" of a made-up language. The first sign and the later ones have weights of their own; only later
    ones can be plain vowels. One word in five begins with a-: before a free word, if a- is a prefix, or else in the
    place of the first sign"""
    inner = [*SIGNS, "a", "e", "i"]
    first, later = ([rng.random() ** 2 for _ in some] for some in (SIGNS, inner))
    out = []
    for _ in range(number):
        n = rng.choice((2, 3, 3, 3, 4, 4, 5, 6, 7))
        some = rng.choices(SIGNS, first) + rng.choices(inner, later, k=n - 1)
        out.append("-".join(some if rng.random() < 0.8 else ["a", *(some if prefix else some[1:])]))
    return out


@contextlib.contextmanager
def files_opened():
    """The paths of all files that are opened meanwhile, by open or by a method of Path"""
    seen, real = [], io.open

    def recorder(file, *arguments, **more):
        seen.append(Path(file).resolve())
        return real(file, *arguments, **more)
    with mock.patch.object(builtins, "open", recorder), mock.patch.object(io, "open", recorder):
        yield seen


class AMadeUpWorld(unittest.TestCase):
    """A folder with lists of made-up languages, in the form of R770's, and the whole program on it. In some of them a-
    is a prefix, in the others a mere first sign."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder, rng = Path(folder.name).resolve(), random.Random("r771 world")
        (cls.folder / "lists").mkdir()
        plain = lambda side="suffixing", **more: {"class": side, "words": a_language(rng, False), "family": "", **more}
        with_a = lambda: {"class": "with prefixes", "words": a_language(rng, True), "family": ""}
        lists = {
            "persons": {"First": with_a(), "Second": with_a(), "Third": with_a(), "Turkey": plain(), "Flat": plain(),
                        "Large enough": plain(), "Too small": plain()},
            "places": {"Flat": plain()}, "texts": {"Talk": plain()}, "dictionary": {}, "tablets": {},
            "ancient": {"Old names": plain("ancient", kind="names"), "Old words": plain("ancient", kind="words"),
                        "Other names": plain("ancient", kind="names"),
                        "Linear B, names": plain("Linear B", kind="names"),
                        "Linear B, words of the accounts": plain("Linear B", kind="accounts")},
            "mixtures": {"Flat": {"class": "suffixing", "persons": "Flat", "text": a_language(rng, False)}}}
        for name, number in (("Large enough", 150), ("Too small", 90)):             # different words of three signs
            some = dict.fromkeys(w for w in lists["persons"][name]["words"] if w.count("-") > 1)
            lists["persons"][name]["words"] = [*some][:number]
        lists["persons"]["Turkey"]["words"] += ["a-ka-ka"] * 300
        flat = lists["places"]["Flat"]["words"]                    # one name in a- stands there three hundred times
        head = collections.Counter(w.split("-")[0] for w in flat if w[0] != "a").most_common(1)[0][0]
        flat += [f"a-{head}-{head}"] * 300
        for name, some in lists.items():
            (cls.folder / "lists" / f"{name}.json").write_text(json.dumps(some), encoding="utf-8")
        heads = collections.Counter(w.split("-")[0] for w in lists["persons"]["Turkey"]["words"])
        cls.sign = max((s for s in heads if s != "a"), key=heads.get)
        cases = """list p label reason branch family half
            persons|First a prefix made-up one X A
            persons|Second a prefix made-up two X B
            persons|Turkey a plain made-up three Y A
            persons|Flat a plain made-up four Z B
            persons|Turkey SIGN plain made-up three Y A
            places|Flat a plain made-up four Z B
            ancient|Old_names a partly made-up five V A
            mixtures|Flat a plain made-up four Z B
            texts|Talk a plain made-up three Y A
            ancient|Old_words a plain made-up five V A
            ancient|Linear_B,_words_of_the_accounts a plain made-up six V B""".replace("SIGN", cls.sign)
        (cls.folder / "cases.tsv").write_text("".join(
            "\t".join(x.split()).replace("_", " ") + "\n" for x in cases.split("\n")), encoding="utf-8")
        with files_opened() as cls.seen:
            cls.m = load("test_r771_world")
            cls.m.CASES_TSV, cls.m.TRIALS_JSON, cls.m.OUT_RESULTS = (
                cls.folder / name for name in ("cases.tsv", "trials.json", "results.txt"))
            cls.m.DRAWS, cls.m.FOR_THE_LINES = 12, 6
            cls.printed = cls.run_with("--local")
            cls.d = json.loads(cls.m.TRIALS_JSON.read_text(encoding="utf-8"))
        with cls.lists():
            cls.known, cls.cases = cls.m.Known(), cls.m.the_cases()

    @classmethod
    def lists(cls):
        return mock.patch.dict(os.environ, {"LINA_R770_LISTS": str(cls.folder / "lists")})

    @classmethod
    def run_with(cls, *arguments) -> str:
        with cls.lists(), contextlib.redirect_stdout(io.StringIO()) as out:
            cls.m.main(list(arguments))
        return out.getvalue()

    def case(self, name: str, p: str = "a"):
        return next(x for x in self.cases if (x.list, x.p) == (name, p))

    def test_the_prefix_is_found_and_the_first_sign_is_not(self):
        rates = self.d["rates"]["all lists"]
        for count in ("W", "two signs"):
            self.assertGreater(min(rates["names"]["prefix"]["both"][count]), 80)
            self.assertLess(max(rates["names"]["plain"]["both"][count]), 10)
        mean = lambda state, label: rates[state][label]["both"]["mean W"][0]
        every, half, third = (mean(state, "plain") for state in self.m.MADE_UP)
        self.assertTrue(every > 0.8 > 0.7 > half > third + 0.05 > 0.25, (every, half, third))
        self.assertTrue(mean("names", "prefix") > 0.8 > mean("half plain", "prefix") > 0.3)

    def test_every_case_goes_among_its_trials(self):
        got = {(r["list"], r["p"]): [k for k in self.m.STATES if k in r] for r in self.d["cases"]}
        names = [k for k in self.m.STATES if k not in ("mixed", "mixed, misread", "words", "consonant signs")]
        real = [k for k in names if not k.startswith("made up")]
        want = {"persons|First": real, "persons|Second": real, "persons|Turkey": names, "persons|Flat": names,
                "places|Flat": names, "ancient|Old names": ["names"], "mixtures|Flat": ["mixed", "mixed, misread"],
                "texts|Talk": ["words"], "ancient|Old words": ["words"],
                "ancient|Linear B, words of the accounts": ["words"]}
        self.assertEqual(got.pop(("persons|Turkey", self.sign)), ["consonant signs"])
        self.assertEqual(got, {(k, "a"): v for k, v in want.items()})
        halves = {k: v["how many"] for k, v in self.d["rates"]["all lists"]["names"]["prefix"].items()}
        self.assertEqual(halves, {"A": [1, 1, 1], "B": [1, 1, 1], "both": [2, 2, 1]})
        for r in self.d["cases"]:
            self.assertEqual({k: len(r[k]) for k in self.m.STATES if k in r},
                             {k: 4 if k in self.m.WITH_TWO else 2 for k in self.m.STATES if k in r})

    def test_every_draw_has_its_own_generator(self):
        """Named after the round, the list, the sign and the number of the draw"""
        case = self.case("persons|Flat")
        draw = self.m.one_draw(case, self.known, ())
        some = [draw(random.Random(f"r771/persons|Flat/a/{i}"))["names"] for i in range(12)]
        found = self.m.tried(case, self.known)["names"]["W"]
        self.assertEqual(found, [scale.one_sign(after) for after, scale in some])
        self.assertGreater(len({tuple(after) for after, _ in some}), 11)

    def test_the_foreign_names(self):
        """They come from lists of names in which p is a mere first sign, and from another branch: Flat has Turkey's
        alone, Turkey both of Flat's lists."""
        for name, want in (("persons|Flat", ["persons|Turkey"]), ("persons|Turkey", ["persons|Flat", "places|Flat"]),
                           ("persons|First", ["persons|Turkey", "persons|Flat", "places|Flat"])):
            self.assertEqual(self.m.without_the_prefix(self.case(name), self.known, self.cases),
                             [self.known.pots(x, "a") for x in want])

    def test_the_mixture(self):
        """Persons and places half and half, or one of them alone, and a quarter of a text"""
        parts = lambda: self.m.one_draw(self.case("mixtures|Flat"), self.known, ()).args[0]
        self.assertEqual(parts(), [(share, self.known.pots(name, "a")) for share, name in (
            (3 / 8, "persons|Flat"), (3 / 8, "places|Flat"), (1 / 4, "mixtures|Flat"))])
        with mock.patch.dict(self.known.lists["mixtures"]["Flat"], {"persons": ""}):
            self.assertEqual([share for share, _ in parts()], [3 / 4, 1 / 4])
        out = self.m.mixed_list(parts(), "a", random.Random(1))
        self.assertEqual({k: (len(after), len(scale.words)) for k, (after, scale) in out.items()}["mixed"], (66, 275))
        self.assertNotEqual(out["mixed"][0], out["mixed, misread"][0])

    def test_words_in_a(self):
        """Languages that prefer endings and ancient names, if they have 100 different words of three signs; no list in
        which a- is a prefix or partly one; and Linear B's names and accounts. One word in five begins with a-."""
        got = self.d["words in a-"]
        self.assertEqual(list(got), ["persons|Turkey", "persons|Flat", "persons|Large enough", "places|Flat",
                                     "ancient|Other names", "ancient|Linear B, names",
                                     "ancient|Linear B, words of the accounts"])
        for name, x in got.items():
            kind, what = name.split("|")
            some = {w for w in words(*self.known.lists[kind][what]["words"]) if len(w) > 2}
            self.assertEqual(x, [len(some), round(100 * sum(w[0] == "a" for w in some) / len(some), 1)], name)
            self.assertTrue(12 < x[1] < 28, x)
        short, share = self.d[self.m.SHORT], {name: x[1] for name, x in got.items()}
        self.assertEqual((short["modern names"]["lists"], short["ancient names"], short["Linear B, names"],
                          short["Linear B, accounts"]), (4, [share["ancient|Other names"]], [
                              share["ancient|Linear B, names"]], [share["ancient|Linear B, words of the accounts"]]))

    def test_whole_lists(self):
        """All lists of names here have 150 words in a- or more; the case with a consonant is left out."""
        got = {(x[0], x[1]): (x[2], x[3]) for x in self.d["whole lists"]}
        self.assertEqual(set(got), {(x.list, "a") for x in self.cases if self.known.part(x) == "names"})
        for label, w in got.values():
            self.assertTrue(w > 0.85 if label == "prefix" else w < 0.15, (label, w))
        self.assertEqual(self.m.whole_lists(self.known, self.cases, 9999), [])

    def test_the_consonants_after_a(self):
        """Of the different names in Turkey's list, by a count of its own; plain vowels in the second place are left
        out."""
        some = {w for w in words(*self.known.lists["persons"]["Turkey"]["words"]) if len(w) > 2}
        after, others = ([w for w in some if (w[0] == "a") == x] for x in (True, False))
        self.assertTrue(any(len(w[1]) == 1 for w in after) and any(len(w[1]) == 1 for w in others))

        def share(heap: list, i: int, c: str) -> int:
            signs = [w[i] for w in heap if len(w[i]) > 1]
            return round(100 * sum(s[0] == c for s in signs) / len(signs))
        self.assertEqual(self.d[self.m.TURKEY], {
            c: [share(after, 1, c), share(others, 0, c), share(others, 1, c)] for c in "kr"})

    def test_the_lines(self):
        """They come from the plain lists of half A, drawn as they are: a list of names, words, and a sign with a
        consonant."""
        own = self.d[self.m.OWN]
        self.assertEqual({k: set(v) for k, v in own.items()}, {
            "names": {"W", "two signs"}, "words": {"W"}, "consonant signs": {"W"}})
        self.assertIn(f"By the rule the lines are {self.m.by_the_rule(own)}: put them into LINES", self.printed)
        with mock.patch.object(self.m, "tried", return_value={}) as asked:
            self.m.the_lines(self.known, self.cases)
        self.assertEqual([(call.args[0].list, call.kwargs) for call in asked.call_args_list], [
            (x.list, {"draws": 6}) for x in self.cases if (x.label, x.half) == ("plain", "A")])

    def test_a_report_that_is_not_whole(self):
        """One part alone is kept, but not printed; what is missing is said."""
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(self.m, "TRIALS_JSON", Path(folder) / "t.json"):
            with self.assertRaisesRegex(SystemExit, "not whole; still to be made: lines .*, whole lists, .*, names,"):
                self.run_with("--local", "words")
            self.assertEqual({k for r in json.loads(self.m.TRIALS_JSON.read_text(encoding="utf-8"))["cases"]
                              for k in self.m.STATES if k in r}, {"words"})

    def test_what_is_made_is_kept(self):
        """If a later part breaks off, the parts before it stand in the file."""
        make = self.m.part_trials
        breaks = lambda part, *more: make(part, *more) if part != "words" else self.fail("broken off")
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "t.json"
            with mock.patch.multiple(self.m, TRIALS_JSON=file, part_trials=breaks), \
                    self.assertRaisesRegex(AssertionError, "broken off"):
                self.run_with("--local", "consonant signs", "words", "names")
            kept = json.loads(file.read_text(encoding="utf-8"))["cases"]
        self.assertEqual([(r["list"], r["p"]) for r in kept], [("persons|Turkey", self.sign)])

    def test_twice_the_same_and_part_by_part(self):
        first = self.m.TRIALS_JSON.read_bytes()
        self.run_with("--local", "words", "the rest")
        self.assertEqual(self.m.TRIALS_JSON.read_bytes(), first)
        self.m.TRIALS_JSON.unlink()
        self.run_with("--local")
        self.assertEqual(self.m.TRIALS_JSON.read_bytes(), first)
        self.assertEqual(self.run_with(), self.m.OUT_RESULTS.read_text(encoding="utf-8"))
        self.assertIn(self.run_with(), self.printed)
        self.assertNotIn(b"\r", first + self.m.OUT_RESULTS.read_bytes())                       # on every system alike

    def test_no_file_of_linear_a_is_opened(self):
        """Neither while it is loaded, with R770 and what that needs, nor while it makes the trials."""
        for name in ("lists/persons.json", "cases.tsv", "trials.json", "results.txt"):      # the recorder does its work
            self.assertIn(self.folder / name, self.seen)
        for path in self.seen:
            self.assertTrue(path.is_relative_to(self.folder), path)


class WhatIsRead(Base):
    def test_the_normal_run(self):
        """It opens the report and writes the results, and nothing else."""
        with tempfile.TemporaryDirectory() as folder, files_opened() as seen, \
                contextlib.redirect_stdout(io.StringIO()) as out:
            m = load("test_r771_again")
            m.OUT_RESULTS = Path(folder).resolve() / "results.txt"
            m.main([])
            self.assertEqual(set(seen), {(ROOT / "reports/r771/trials.json").resolve(), m.OUT_RESULTS})
            self.assertEqual(m.OUT_RESULTS.read_text(encoding="utf-8"), out.getvalue())

    def test_nothing_of_linear_a_but_what_r770_printed(self):
        """The four numbers are those of R770's table of first signs. The program names no file of the texts, and
        nothing that is committed holds a word in signs."""
        m = self.m
        first = json.loads((ROOT / "reports/r770/beginnings_and_ends.json").read_text(encoding="utf-8"))["first_signs"]
        others = sorted((k for s, k in first.items() if m.consonant(s.lower())), reverse=True)
        self.assertEqual((first["A"], sum(others), sum(first.values()), round(100 * sum(others[:5]) / sum(others))),
                         (m.IN_A, m.IN_A_CONSONANT, m.ALL, m.FIVE))
        source = Path(m.__file__).read_text(encoding="utf-8")
        for name in ("corpus_20", "corpus_current", "inscriptions", "whole_words", "R761", "CORPUS", "r523"):
            self.assertNotIn(name, source)
        for path in (m.TRIALS_JSON, m.OUT_RESULTS, m.CASES_TSV):
            some = re.search(r"\b[a-z]{1,2}\d?-[a-z]{1,2}\d?(-[a-z]{1,2}\d?)+\b", path.read_text(encoding="utf-8"))
            self.assertIsNone(some, path)

    def test_what_is_missing_is_said(self):
        with mock.patch.dict(os.environ, {"LINA_R770_LISTS": ""}), \
                self.assertRaisesRegex(SystemExit, "need LINA_R770_LISTS"):
            self.m.main(["--local"])
        for wrong in (["--registered"], ["--local", "linear a"], ["names"]):
            with self.assertRaisesRegex(SystemExit, "nothing was made"):
                self.m.main(wrong)
        with tempfile.TemporaryDirectory() as folder:
            other = Path(folder) / "cases.tsv"
            other.write_text("list\tp\n", encoding="utf-8")
            with mock.patch.object(self.m, "CASES_TSV", other), self.assertRaisesRegex(SystemExit, "other columns"):
                self.m.the_cases()


# ------------------------------------------------------------------------------------------------------ the known cases
class TheCases(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.cases = cls.m.the_cases()
        cls.of = {(x.list, x.p): x for x in cls.cases}

    def test_labels_branches_and_halves(self):
        """Every case once, with a label and a reason. A list belongs to one branch, a branch to one family and one
        half."""
        self.assertEqual(len(self.of), len(self.cases))
        self.assertEqual({x.label for x in self.cases}, set(self.m.LABELS))
        self.assertEqual({x.half for x in self.cases}, {"A", "B"})
        self.assertTrue(all(x.reason and x.branch and x.family for x in self.cases))
        for small, large in (("list", "branch"), ("branch", "family"), ("branch", "half")):
            pairs = {(getattr(x, small), getattr(x, large)) for x in self.cases}
            self.assertEqual(len(pairs), len({a for a, _ in pairs}), small)

    def test_how_many_there_are(self):
        kinds = collections.Counter(
            (x.list.split("|")[0], "vowel" if len(x.p) == 1 else "consonant") for x in self.cases)
        self.assertEqual(kinds, {
            ("persons", "vowel"): 55, ("places", "vowel"): 140, ("ancient", "vowel"): 41, ("mixtures", "vowel"): 110,
            ("texts", "vowel"): 67, ("dictionary", "vowel"): 70, ("persons", "consonant"): 74,
            ("places", "consonant"): 149, ("ancient", "consonant"): 2})
        self.assertEqual((len(self.cases), len({x.branch for x in self.cases}), len({x.family for x in self.cases})),
                         (708, 52, 27))

    def test_a_mixture_has_the_label_of_its_names(self):
        """The label that its lists of persons and of places have in common, else partly; the reason names these
        lists"""
        for x in self.cases:
            if x.list.startswith("mixtures"):
                behind = [self.of[name, x.p] for name in x.reason.removeprefix("as ").split(" and ")]
                labels = {y.label for y in behind}
                self.assertEqual(x.label, labels.pop() if len(labels) == 1 else "partly", x)
                self.assertEqual({(y.branch, y.half) for y in behind}, {(x.branch, x.half)})
                for y in behind:
                    self.assertTrue(y.list.startswith("persons") or y.list == f"places|{x.list[9:]}", x)

    def test_the_corrections_of_the_review(self):
        """Turkey's names of persons in o- are partly Öz- before a free word, a first part like O'; so is its mixture.
        The places of Turkey and of Georgia in o- stay plain."""
        self.assertEqual([self.of[name, "o"].label for name in (
            "persons|Turkey", "mixtures|Turkey", "places|Turkey", "places|Georgia", "persons|Ireland")],
            ["partly", "partly", "plain", "plain", "prefix"])

    def test_no_name_of_a_person(self):
        """In the reasons for names of persons stand languages, and first parts, which end with a hyphen; and O'."""
        known = {"Akan", "Arabic", "Ateso", "Bantu", "Ewe", "Ga", "Ganda", "Kalenjin", "Kikuyu", "Luo", "Lwo", "Nkore",
                 "O'", "Sotho", "Tswana", "Yoruba", "I", "I'"}
        for x in self.cases:
            if x.list.startswith(("persons", "ancient")):
                capitals = {w for w in re.findall(r"[^\W\d_]+(?:['’-][^\W\d_]*)*", x.reason) if w[0].isupper()}
                self.assertEqual({w for w in capitals if not w.endswith("-")} - known, set(), x.list)


@unittest.skipUnless(os.environ.get("LINA_R770_LISTS"), "needs LINA_R770_LISTS")
class MadeAgain(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.known, cls.cases = cls.m.Known(), cls.m.the_cases()
        cls.d = json.loads(cls.m.TRIALS_JSON.read_text(encoding="utf-8"))

    def test_a_few_cases_come_out_again(self):
        """To the last digit, since every draw has a random generator of its own"""
        m, want = self.m, {(r["list"], r["p"]): r for r in self.d["cases"]}
        for name, p in (("persons|Ghana", "a"), ("ancient|Linear B, names of persons, Pylos", "a"),
                        ("ancient|Linear B, all words of the accounts, Pylos", "a"), ("places|Georgia", "o"),
                        ("places|Mali", "a"), ("mixtures|Ghana", "o"), ("places|Slovenia", "za")):
            case = next(x for x in self.cases if (x.list, x.p) == (name, p))
            foreign = m.without_the_prefix(case, self.known, self.cases) if "messy" in want[name, p] else ()
            got = m.row(case, self.known, m.tried(case, self.known, foreign))
            self.assertEqual(json.loads(json.dumps(got)), want[name, p])

    def test_the_small_parts_come_out_again(self):
        for part in self.m.PARTS["the rest"]:
            self.assertEqual(json.loads(json.dumps(self.m.REST[part](self.known, self.cases))), self.d[part], part)


# ----------------------------------------------------------------------------------------------------------- the report
class TheReport(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.d = json.loads(cls.m.TRIALS_JSON.read_text(encoding="utf-8"))
        cls.rates = cls.d["rates"]

    def of(self, state: str, label: str = "prefix", half: str = "both", count: str = "W", group: str = "all lists"):
        return self.rates[group][state][label][half][count]

    def span(self, *arguments, **more) -> str:
        """The lowest and the highest of the three rates"""
        some = self.of(*arguments, **more)
        low, high = f"{min(some):.0f}", f"{max(some):.0f}"
        return low if low == high else f"{low} to {high}"

    def test_the_files_come_from_the_program(self):
        m, d = self.m, self.d
        self.assertEqual(m.text(d), m.OUT_RESULTS.read_text(encoding="utf-8"))
        self.assertEqual(m.as_json(d), m.TRIALS_JSON.read_text(encoding="utf-8"))
        self.assertEqual(m.summary(d["cases"]), self.rates)
        self.assertEqual(m.a_in_short(d[m.SHARES]), d[m.SHORT])
        self.assertEqual(d["lines"], m.LINES)
        self.assertEqual(m.by_the_rule(d[m.OWN]), m.LINES)
        same = ("list", "p", "label", "branch", "family", "half")
        self.assertEqual([[r[k] for k in same] for r in d["cases"]],
                         [[getattr(x, k) for k in same] for x in m.the_cases()])

    def test_what_the_round_says(self):
        """The order that the texts give, whatever the exact numbers. Asked for had been a true prefix in two of three
        lists and a mere first vowel in fewer than one of twenty."""
        self.assertLess(max(self.of("names", half="B")), 40)
        self.assertGreater(max(self.of("names", "plain", half="B")), 5)
        self.assertLess(max(self.of("names")), 20)
        for state in ("misread", "half plain", "two languages", "messy"):
            self.assertLess(max(self.of(state)), max(self.of("names")), state)
            self.assertLess(max(self.of(state, "plain")), 10, state)
        self.assertLess(max(self.of("half plain")), 10)
        self.assertLess(max(self.of("names", group="without Ireland, Ghana and Rwanda")), 4)
        self.assertGreater(min(self.of("made up, all", "plain")), 65)
        self.assertGreater(min(self.of(self.m.ALSO_ALONE, "plain")), min(self.of("made up, all", "plain")) + 3)
        self.assertGreater(min(self.of("names", count="two signs")), min(self.of("names")))
        self.assertGreater(min(self.of("messy", "plain", count="two signs")), 8)

    def test_the_head_of_the_program(self):
        head = " ".join(self.m.__doc__.split())
        self.assertIn(f"finds a true prefix that is a plain vowel in {self.span('names')} of 100 cases, and takes a "
                      f"mere first vowel for one in {self.span('names', 'plain')}.", head)
        self.assertIn(f"is found in {self.span('made up, all', 'plain')} of 100: the count is sound,", head)
        self.assertIn(f"has the same weight ({self.m.FOR_THE_LINES} draws of each list).", head)
        self.assertIn(f"{self.m.DRAWS} trials for each case.", head)
        self.assertEqual((self.m.DRAWS, self.m.FOR_THE_LINES), (100, 500))


class TheDocuments(TheReport):
    """What they say of the round, held against trials.json and cases.tsv. A document that does not know the round yet
    is passed over."""
    test_the_files_come_from_the_program = test_what_the_round_says = test_the_head_of_the_program = None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.names = [r for r in cls.d["cases"] if "names" in r]
        cls.a = cls.d[cls.m.SHORT]
        names = cls.rates["all lists"]["names"]
        cls.number = {label: names[label]["both"]["how many"] for label in ("prefix", "plain")}

    def text(self, rel: str, start: str, end: str) -> str:
        """A part of a document in one line, if it is there"""
        text = flat(rel)
        if start not in text:
            self.skipTest(f"{rel} does not have it yet")
        return text[text.index(start):].split(end)[0]

    def all_in(self, sentences, text: str) -> None:
        for sentence in sentences:
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, text)

    def both(self, state: str, **more) -> str:
        """A row of the table of section 67"""
        return f"| {self.span(state, **more)} | {self.span(state, 'plain', **more)} |"

    def many_in_five(self, label: str) -> int:
        """In how many lists of names five signs begin more than 40 of 100 words in a consonant"""
        return sum(x > 40 for x in {r["list"]: r["five commonest"] for r in self.names if r["label"] == label}.values())

    def in_a(self, kind: str) -> str:
        """Of 100 words in a list of this kind how many begin with a-: the lowest and the highest, or the middle list"""
        some = self.a[kind]
        return f"{some[0]:.0f} to {some[-1]:.0f}" if kind != "modern names" else f"{some['quartiles'][1]:.0f}"

    def accounts(self, place: str) -> int:
        return next(r["words"][1] for r in self.d["cases"]
                    if (r["list"], r["p"]) == (f"ancient|Linear B, all words of the accounts, {place}", "a"))

    def test_section_67(self):
        m, two, varied = self.m, {"count": "two signs"}, {"group": self.m.VARIED}
        (lists, branches, _), (others, *_) = self.number["prefix"], self.number["plain"]
        k, whole = self.d[m.TURKEY]["k"], [w for *_, label, w in self.d["whole lists"] if label == "prefix"]
        mean = [x for label in ("prefix", "plain") for x in self.of("names", label, count="mean W")]
        self.assertTrue(all(0.25 < x < 0.35 for x in mean), mean)                                         # "about 0.3"
        congo = {r["branch"] for r in self.names if (r["label"], r["family"]) == ("prefix", "Niger-Congo")}
        self.assertEqual((len(congo), self.of("names", count="how many", **varied)[0]), (6, 5))            # six, five
        self.assertEqual(len(self.a["ancient names"]), 6)
        by_modern, by_ancient, _ = self.a["so many of Linear A's 66 could have a prefix"].values()
        self.all_in((
            f"A- begins {m.IN_A} of the {m.ALL} words that R770 counted.",
            f"{m.IN_A} begin with the vowel, {m.IN_A_CONSONANT} with a consonant.",
            f"From {self.d['lines']['W']:.2f} on a list passes",
            f"In {lists} lists of names a vowel is a prefix, such as *o-* in Akan names from Ghana or O' in Ireland, "
            f"in {others} a mere first sound.",
            "Two in three true prefixes should pass, and fewer than 5 of 100 mere vowels.",
            f"| names of persons and places {self.both('names')}",
            f"| the same, only the languages kept aside for the trial {self.both('names', half='B')}",
            f"| half of the words in the vowel have no prefix {self.both('half plain')}",
            "| names of two languages, a tenth of the signs misread, *e* read as *i* and *o* as *u* "
            f"{self.both('messy')}",
            f"| three quarters names, a quarter of a text {self.both('mixed')}",
            f"| words of texts and dictionaries {self.both('words')}",
            f"In {self.many_in_five('prefix')} of the {lists} lists five signs begin more than 40 of 100 words in a "
            f"consonant, in {self.many_in_five('plain')} of the {others} others (in Linear A {m.FIVE}).",
            f"In Turkish names *k* follows *a-* in {k[0]} of 100; it begins {k[1]} of 100 others and stands second in "
            f"{k[2]}.",
            f"In the accounts of Pylos a mere *a-* passes in {self.accounts('Pylos')} of 100, in those of Knossos in "
            f"{self.accounts('Knossos')}.",
            f"The middle one of {self.a['modern names']['lists']} modern lists has {self.in_a('modern names')} "
            f"of 100, six ancient ones {self.in_a('ancient names')}, Linear B's names {self.in_a('Linear B, names')}; "
            f"in Linear A A- begins {self.a['Linear A']:.0f}.",
            f"perhaps {by_modern}, or only {by_ancient} if ancient names are the measure.",
            f"of {len(whole)} prefixes in whole lists {sum(w <= 0.06 for w in whole)} have W 0.06 or less.",
            f"without them {self.span('names', group='without Ireland, Ghana and Rwanda')} of 100 are found.",
            f"after the vowel find {self.span('names', **two)} of 100 ({self.span('names', 'plain', **two)} false), in "
            f"two languages, misread, {self.span('messy', **two)} ({self.span('messy', 'plain', **two)} false).",
            f"before words of lists without one, is found in {self.span('made up, all', 'plain')}.",
            f"In the five lists whose first signs are about as varied as ours one sign finds "
            f"{self.span('names', **varied)}, two find {self.span('names', **varied, **two)} (each "
            f"{self.span('names', 'plain', **varied, **two)} false); but in names of two languages, misread, two find "
            f"{self.span('messy', **varied, **two)} ({self.span('messy', 'plain', **varied, **two)} false).",
            f"The {lists} come from {branches} branches, six of them Niger-Congo.",
            # what must stay in it, whatever the numbers
            "So we did not count which signs follow A- in Linear A.",
            "Not that A- is a prefix, and not that it is none; nor that no other count can tell.",
            "no specialist has checked them.", "How messy our list is, is a guess.",
            "No table of these signs was opened.",
            "*Nothing here gives a value to a sign or a meaning to a word.*"),
            self.text("docs/REEVALUATION_2026_09.md", "## 67. Is A- a prefix?", " ## 68. "))

    def test_what_sections_46_and_66_say_of_it(self):
        self.all_in((
            f"this finds {self.span('names')} of 100 such prefixes and takes {self.span('names', 'plain')} of 100 mere "
            "first vowels for one.",),
            self.text("docs/REEVALUATION_2026_09.md", "*Added on 2026-12-28 (R771, §67):*", " 7. *HT 8*"))
        self.all_in((
            "*The signs after A- do not decide it.*", "nothing was counted on Linear A.",
            f"was found in {self.span('names')} of 100, and a mere first vowel was taken for one in "
            f"{self.span('names', 'plain')} (in the languages kept aside for the trial in "
            f"{self.span('names', half='B')} and in {self.span('names', 'plain', half='B')}).",
            f"{self.in_a('modern names')} of 100 modern names begin with a-, and {self.in_a('ancient names')} of "
            f"100 ancient ones; in ours {self.a['Linear A']:.0f} of 100 words do.",
            f"if half of them do, this count finds {self.span('half plain')} of 100."),
            self.text("docs/REEVALUATION_2026_09.md", "One idea was left: if A- is a prefix,", "*Nothing here gives"))

    def test_the_other_documents(self):
        m, two = self.m, {"count": "two signs"}
        found, false = self.span("names"), self.span("names", "plain")
        self.all_in((
            f"({m.IN_A} words in the vowel, {m.IN_A_CONSONANT} in a consonant)",
            f"is found in {found} of 100, and a mere first vowel is taken for one in {false}; among the languages kept "
            f"aside for the trial in {self.span('names', half='B')} and in {self.span('names', 'plain', half='B')}.",
            f"{self.span('half plain')} are found, in names of two languages, misread, {self.span('messy')} "
            f"({self.span('messy', 'plain')} false).",
            f"in the accounts of Pylos a mere *a-* passes in {self.accounts('Pylos')} of 100 lists, in those of "
            f"Knossos in {self.accounts('Knossos')}.",
            f"{self.in_a('modern names')} of 100 in the middle one of {self.a['modern names']['lists']} modern "
            f"lists of names, {self.in_a('ancient names')} in six ancient ones, {self.a['Linear A']:.0f} in Linear "
            "A.",
            f"({self.span('names', **two)} found, {self.span('names', 'plain', **two)} false), but not in a messy list "
            f"({self.span('messy', **two)}, {self.span('messy', 'plain', **two)} false).",
            f"before words of lists that have none is found in {self.span('made up, all', 'plain')}."),
            self.text("STATE.md", "- **R771 — is A- a prefix?", " ## What the R410"))
        self.all_in((f"they show {found} of 100 such prefixes and take {false} of 100 mere first vowels for one",),
                    self.text("STATE.md", "Nor would the signs that follow A- decide it:", " Nor do prefixes"))
        finding = self.text("FINDINGS.md", "- **The signs that follow A- do not tell whether it is a prefix", " - **")
        self.all_in((
            f"this finds {found} of 100 true prefixes that are a plain vowel, and takes {false} of 100 mere first "
            "vowels for one.", f"it finds {self.span('half plain')}. So it was not counted in Linear A."), finding)
        self.assertLessEqual(len(finding.split()) - 1, 90)

    def test_the_readme_of_the_round(self):
        text, cases, names = flat("reports/r771/README.md"), self.m.the_cases(), self.names
        vowels, two = sum(len(x.p) == 1 for x in cases), {"count": "two signs"}
        few = [sorted(r[k] for r in names if r[k] < n) for k, n in (("words in p", 66), ("others", 275))]
        aside, every = self.m.ALSO_ALONE, "made up, all"
        self.all_in((
            f"the {len(cases)} known cases", f"a plain vowel ({vowels} cases) or, in names, a sign with a consonant "
            f"({len(cases) - vowels}).", f"on half A by {self.m.FOR_THE_LINES} draws a list.",
            f"{len(few[0])} of the {len(names)} cases of names have fewer than 66 words in *p* (the fewest "
            f"{few[0][0]}), {len(few[1])} fewer than 275 others (the fewest {few[1][0]}).",
            f"In half B {self.span('names', 'plain', half='B')} of 100 lists without a prefix pass it",
            "come from {1} branches in".format(*self.number["prefix"]),
            f"{self.span(aside, 'plain')} of 100 by one sign and {self.span(aside, 'plain', **two)} by two, instead of "
            f"{self.span(every, 'plain')} and {self.span(every, 'plain', **two)}.",
            f"the count finds {self.span('consonant signs')} of 100 prefixes and takes "
            f"{self.span('consonant signs', 'plain')} mere first signs for one."), text)
        self.assertEqual((self.number["prefix"][2], [r["list"] for r in names if (r["label"], r["family"]) == (
            "prefix", "Indo-European")]), (6, ["persons|Ireland"]))


if __name__ == "__main__":
    unittest.main()
