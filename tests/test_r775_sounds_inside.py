"""R775: G and the five tables by hand, the fitted table without its diagonal, the weights, the shuffle inside its row,
the rule for words that differ in the last sign, the labels on their lines, every sentence for every outcome, a made-up
language with habits and the same with its sounds shuffled, the whole registered run in a made-up repository, the
refusals, and the registration held against the files and the known cases (analysis/r775_sounds_inside.py).

The ban: before the registered run nobody makes this count, or a part of it, on Linear A. No test does. Where the
program needs words, it gets made-up ones; the corpus of Linear A is opened for its hash alone. Local lists are not
needed."""
import collections
import contextlib
import functools
import importlib.util
import io
import itertools
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "analysis" / "r775_sounds_inside.py"
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
REPORT = ROOT / "reports" / "r775" / "sounds_inside.json"
RESULTS = ROOT / "analysis" / "r775_sounds_inside_results.txt"
NOT_RUN = """\
R775 -- DO THE SOUNDS THAT LINEAR B GIVES THE SIGNS HOLD INSIDE LINEAR A? (registered)

Not run yet. The design is registered in docs/R775_SOUNDS_INSIDE_REGISTRATION.md; the known cases stand in
reports/r775/known_cases.json. The one run on Linear A, not before 30 December 2026, 08:00 UTC, writes its result into
this file.
"""
VOWELS, CONSONANTS, LOST = "aeiou", "djkmnpqrstwz", "\U0001076b"
SOUND = {**{c + v: (c, v) for c in CONSONANTS for v in VOWELS}, **{v: ("", v) for v in VOWELS},
         "ra2": ("r", "a"), "pa3": ("p", "a"), "ta2": ("t", "a"), "pu2": ("p", "u"), "nwa": ("n", "a"), "au": ("", "a")}
FIRST, SECOND, LIKE_A = "as they are", "second set", "like Linear A"


def load(path: Path = PROGRAM, name: str = "t775"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ----------------------------------------------------------- the count once more, with plain loops, from the text alone
def g_by_hand(table: list) -> float:
    """2 sum O ln(O / E), cell by cell"""
    rows, columns, of_all = [sum(r) for r in table], [sum(c) for c in zip(*table)], sum(map(sum, table))
    return 2 * sum(o * math.log(o * of_all / rows[i] / columns[j]) for i, r in enumerate(table)
                   for j, o in enumerate(r) if o)


def without_diagonal(table: list, rounds: int = 12) -> float:
    """The same for a table without its diagonal: E = a b, fitted in turn"""
    n = range(len(table))
    o = [[0 if i == j else table[i][j] for j in n] for i in n]
    rows, columns = [sum(r) for r in o], [sum(c) for c in zip(*o)]
    b, part = columns, lambda x, y: x / y if y else 0
    for _ in range(rounds):
        a = [part(rows[i], sum(b[j] for j in n if j != i)) for i in n]
        b = [part(columns[j], sum(a[i] for i in n if i != j)) for j in n]
    return 2 * sum(o[i][j] * math.log(o[i][j] / a[i] / b[j]) for i in n for j in n if o[i][j])


def g_of_all(words: list) -> dict:
    """{question: G of its tables} for words as rows of signs, step by step as the registration has it"""
    fronts, n, cells = collections.defaultdict(set), collections.Counter(), {
        t: collections.Counter() for t in ("next", "place", "kind")}
    for w in words:
        if len(w) > 1:
            fronts[len(w) > 2, w[:-1] if len(w) > 2 else w].add(w)
    for (_, front), some in fronts.items():
        long, counts = len(max(some)), max(some) if len(some) == 1 else front
        for i, s in enumerate(counts):
            if SOUND.get(s, ("",))[0]:
                n[s] += 1
                cells["place"][s, "first" if i == 0 else "last" if i == long - 1 else "inner"] += 1
                t = counts[i + 1] if i + 1 < len(counts) else None
                if t in SOUND:
                    c = SOUND[t][0]
                    cells["next"][s, t] += bool(c)
                    cells["kind"][s, "a plain vowel" if not c else c if c in "jw" else "another"] += 1
    out = {}
    for q, k, letters, damp in (("vowels", 1, VOWELS, 100), ("consonants", 0, CONSONANTS, 50)):
        d, sums = {s: 1 / (1 + n[s] / damp) for s in n}, collections.Counter()
        for (s, t), m in cells["next"].items():
            sums["next", SOUND[s][k], SOUND[t][k]] += m * d[s] * d[t] if m else 0
        for name in ("place", "kind"):
            for (s, column), m in cells[name].items():
                sums[name, SOUND[s][k], column] += m * d[s]
        table = lambda name, columns: [[sums[name, one, c] for c in columns] for one in letters]
        out[q] = [g_by_hand(table("next", VOWELS)), g_by_hand(table("place", ("first", "inner"))),
                  g_by_hand(table("kind", ("j", "w", "a plain vowel", "another")))] if k else [
            without_diagonal(table("next", CONSONANTS)), g_by_hand(table("place", ("first", "inner", "last")))]
    return out


def words_by_lot(seed: int, many: int = 400) -> list:
    """Words of one to six signs, many with the same beginning; plain vowels, special signs and unknown ones too"""
    rng = random.Random(seed)
    signs = [s for s in SOUND if s not in ("wu", "ji", "do")] + ["*301", "*47"]
    often = [rng.paretovariate(0.9) for _ in signs]
    out = [tuple(rng.choices(signs, often, k=rng.choice((1, 2, 2, 3, 3, 3, 4, 5, 6)))) for _ in range(many)]
    return out + [w[:-1] + (rng.choice(signs),) for w in rng.sample(out, many // 5) if len(w) > 2]


def made_up_language(lengths: dict, seed: int = 1) -> list:
    """Words of a language that does not exist, as many of each length as `lengths` says: its vowels and its consonants
    like to follow each other, and to stand in one place of the word, more or less"""
    rng, away = random.Random(seed), {"wu", "ji", "wo", "zi", "do", "mo", "no", "so", "zo", "jo"}
    signs, like, out = [c + v for c in CONSONANTS for v in VOWELS if c + v not in away], {}, []
    often = {s: rng.paretovariate(2) for s in signs}
    for k, letters in ((0, CONSONANTS), (1, VOWELS)):
        like |= {(k, a, b): rng.choice((0.3, 1, 3)) for a in letters for b in (*letters, 0, 1, 2)}
    for length, many in lengths.items():
        some = {}
        while len(some) < many:
            w = []
            for i in range(length):
                place = 0 if i == 0 else 2 if i == length - 1 else 1
                w += rng.choices(signs, [often[s] * math.prod(like[k, s[k], place] * (
                    like[k, w[-1][k], s[k]] if w else 1) for k in (0, 1)) for s in signs])
            some.setdefault(tuple(w[:-1] if length > 2 else w), tuple(w))
        out += some.values()
    return out


def as_records(m, words) -> dict:
    """Words in the form of Linear A's records"""
    return m.r767().R761.in_the_form_of_linear_a(["-".join(w) for w in words])


def numbers(m) -> dict:
    """What the program gives on made-up words: everything that is counted, and the known cases"""
    words, rng = made_up_language(m.LENGTHS), np.random.default_rng(5)
    signs = m.tally(words)
    made = {"count": m.count(as_records(m, words), {}, younger=words_by_lot(1), deals=99), "nonsense": m.nonsense(rng),
            "wrong": [x.tolist() for y in m.in_every_state(signs, rng).values() for x in (y.vowel, y.consonant)],
            "spoiled": [f(words, rng) for f in (m.merged, m.cut_wrongly, m.with_a_formula, m.misread, m.with_families)],
            "by rank": [m.by_rank(words, rng, order)(s) for order in (m.ORDER, m.FIFTY) for s in signs.names],
            "drawn": m.draw(words * 2, random.Random(3)), "facts": m.facts(words, signs)}
    with mock.patch.multiple(m, lists=lambda which: {"one": [words], "two": [words[::-1]]}, LIKE=("one",)):
        for part, kinds in (("three", (FIRST, LIKE_A)), ("fifty", [FIRST]), ("without", [SECOND]), ("facts", [SECOND])):
            made[f"part {part}"] = m.rates_of(m.ADDED[part](samples=dict.fromkeys(kinds, 1)))
        made["part nonsense"] = m.rates_of(m.found_nonsense({(m.NONSENSE, "1")}, 1))
    return json.loads(json.dumps(made))


class SoundsInside(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plain = mock.patch.dict(os.environ, {"LINA_R774_PLAIN": "1"})        # R774's program reads pages; without numba
        plain.start()
        cls.addClassCleanup(plain.stop)
        cls.m = m = load()
        cls.known = json.loads(m.KNOWN_JSON.read_text(encoding="utf-8"))
        cls.words = made_up_language(m.LENGTHS)

    # ------------------------------------------------------------------------------------------------------- the count
    def test_g_of_a_small_table(self):
        """Rows 3 1 and 1 3: two are expected in every cell, so G = 12 ln 3/2 + 4 ln 1/2 = 2.09. Rows that go together
        entirely have 2 N ln 2, a table without a pattern has 0"""
        g = lambda table: float(self.m.g(np.array(table, float)))
        self.assertAlmostEqual(g([[3, 1], [1, 3]]), 12 * math.log(1.5) + 4 * math.log(0.5))
        self.assertAlmostEqual(g([[3, 1], [1, 3]]), 2.093, places=3)
        self.assertAlmostEqual(g([[5, 0], [0, 5]]), 20 * math.log(2))
        self.assertAlmostEqual(g([[2, 4, 6], [1, 2, 3], [0, 0, 0]]), 0)

    def test_the_table_without_its_diagonal(self):
        """What is on the diagonal does not count. A table that is a number for its row times one for its column has no
        pattern; in the second one 3.5 are expected everywhere; and any other, step by step in twelve rounds"""
        of = lambda table: float(self.m.g_apart(np.array(table, float)))
        a, b = (1, 2, 3, 5), (4, 5, 6, 1)
        product = [[x * y if i != j else 77 * i for j, y in enumerate(b)] for i, x in enumerate(a)]
        self.assertAlmostEqual(of(product), 0, places=6)
        self.assertGreater(float(self.m.g(np.array(product, float))), 50)
        self.assertAlmostEqual(of([[9, 6, 1], [1, 9, 6], [6, 1, 9]]), 2 * (18 * math.log(6 / 3.5) - 3 * math.log(3.5)))
        rng = random.Random(2)
        for _ in range(20):
            table = [[rng.choice((0, 1, 2, 7)) + rng.random() for _ in range(6)] for _ in range(6)]
            table[3] = [0] * 6
            self.assertAlmostEqual(of(table), without_diagonal(table))

    def test_the_five_tables_by_hand(self):
        """Words by lot, with unknown signs, special signs, plain vowels and many words that differ in the last sign"""
        for seed in range(6):
            words = words_by_lot(seed)
            signs, want = self.m.tally(words), g_of_all(words)
            for q in ("vowels", "consonants"):
                got = self.m.test(signs, q, 3)["tables"]
                self.assertEqual(([*got], len(want[q])), ([*self.m.QUESTIONS[q]], len(got)))
                for t, x in zip(got, want[q]):
                    self.assertAlmostEqual(got[t]["G"], x, places=8, msg=(seed, q, t))

    def test_the_weights(self):
        """A sign in 100 places has half a vote for the vowels, a third for the consonants"""
        signs = self.m.tally([("ka", c + v) for c in "dt" for v in VOWELS] + [
            (f"*{i}", "ka", f"*{i + 1}") for i in range(90)])
        k = signs.names.index("ka")
        self.assertEqual(signs.often[k], 100)
        for q, share in (("vowels", 1 / 2), ("consonants", 1 / 3)):
            t = self.m.damped(signs, self.m.DAMP[q])
            self.assertAlmostEqual(t["place"][k].sum(), 100 * share)
            self.assertAlmostEqual(t["next"][k].sum(), 10 * share / (1 + 1 / self.m.DAMP[q]))
            self.assertAlmostEqual(t["kind"][k].sum(), 10 * share)
        self.assertEqual((self.m.DAMP, self.m.DEALS, self.m.SEED), ({"vowels": 100, "consonants": 50}, 9999, 775))

    def test_words_that_differ_in_the_last_sign(self):
        """What they share counts once, their last signs not at all; a word of two signs is no beginning of others"""
        some = ["ka-ra-te", "ka-ra-ti", "ka-ra", "ka-ra", "ka-ro", "a-ja-ku-ne", "te"]
        self.assertEqual(self.m.shared(some), [
            (("ka", "ra", "te"), False), (("ka", "ra"), True), (("ka", "ro"), True), (("a", "ja", "ku", "ne"), True)])
        x = self.m.tally(some)
        places = {s: row.astype(int).tolist() for s, row in zip(x.names, x.place)}
        self.assertEqual(places, {"ka": [3, 0, 0], "ra": [0, 1, 1], "ro": [0, 0, 1], "ja": [0, 1, 0], "ku": [0, 1, 0],
                                  "ne": [0, 0, 1]})
        self.assertEqual(x.next[x.names.index("ka"), x.names.index("ra")], 2)
        self.assertEqual(self.m.tally(some[::-1]).place.tolist(), x.place.tolist())         # in any order of the words

    def test_the_shuffle_stays_inside_its_row(self):
        labels, rows = np.array([0, 1, 2, 3, 4, 0, 1, 2, 7]), np.array([0, 0, 0, 1, 1, 1, 1, 2, 3])
        got = self.m.deal(labels, rows, 20000, np.random.default_rng(1))
        self.assertEqual(got.shape, (20000, 9))
        for row in range(4):
            seen = collections.Counter(map(tuple, got[:, rows == row].tolist()))
            self.assertEqual(set(seen), set(itertools.permutations(labels[rows == row].tolist())))   # every order comes
            self.assertLess(max(seen.values()), 1.4 * min(seen.values()))                           # and equally often
        common = self.m.halves(self.m.Signs([*"abcdefg"], None, None, None, np.array(
            [[9, 0, 0], [1, 1, 0], [5, 0, 0], [2, 0, 0], [0, 0, 1], [4, 4, 0], [0, 3, 0]], float), None),
            np.array([0, 0, 0, 0, 0, 1, 1]))
        self.assertEqual(common.tolist(), [0, 0, 0, 1, 1, 2, 3])               # the three commonest of five, one of two

    def test_p_against_all_ways_to_shuffle(self):
        """Six signs of two consonants and three vowels: all 36 ways to deal the vowels, one by one"""
        m, words = self.m, [w for w in words_by_lot(3, 900) if len(w) > 1 and set(w) <= {
            "ka", "ke", "ki", "ta", "te", "ti", "a", "*301"}]
        signs = m.tally(words + [("ka", "ti"), ("ti", "ke"), ("ta", "ki", "te"), ("ki", "ka", "ta"), ("te", "ka")])
        self.assertEqual(len(signs.names), 6)
        rows, every = [np.flatnonzero(signs.consonant == c) for c in np.unique(signs.consonant)], []
        for one, two in itertools.product(*(itertools.permutations(signs.vowel[r]) for r in rows)):
            new = signs.vowel.copy()
            new[rows[0]], new[rows[1]] = one, two
            every.append(new)
        x = m.values(m.damped(signs, 100), np.array(every), "vowels")
        sums = ((x - x.mean(0)) / np.where(x.std(0) > 1e-9, x.std(0), 1)).sum(1)
        own = next(i for i, new in enumerate(every) if (new == signs.vowel).all())
        self.assertEqual(len(every), 36)
        self.assertAlmostEqual(m.test(signs, "vowels")["p"], np.mean(sums >= sums[own] - 1e-9), delta=0.03)

    def test_the_sum_over_the_tables(self):
        """Each table in units of its own spread before they are added up, however large its G: p by hand from the same
        99 shuffles"""
        m, words, other = self.m, words_by_lot(5), 0
        signs = m.tally(words)
        for k, (q, own, row) in enumerate((("vowels", signs.vowel, signs.consonant),
                                           ("consonants", signs.consonant, signs.vowel))):
            shuffled = m.deal(own, row, 99, np.random.default_rng([m.SEED, k]))
            x = m.values(m.damped(signs, m.DAMP[q]), np.vstack([own[None], shuffled]), q)
            z = (x - x.mean(0)) / x.std(0)
            share = lambda sums: np.mean(sums >= sums[0] - 1e-9)
            got = m.test(signs, q, 99)
            self.assertAlmostEqual(got["p"], share(z.sum(1)))
            self.assertAlmostEqual(got["sum"], z[0].sum())
            self.assertEqual([round(t["p"], 9) for t in got["tables"].values()], [round(share(c), 9) for c in x.T])
            other += share(z.sum(1)) != share(x.sum(1))
        self.assertGreater(other, 0)                                      # to add up G itself would give something else

    def test_the_side_counts(self):
        """Each of them once more from the words it is about; the signs have changed places by lot, so that p is not
        always the smallest, and two are special ones"""
        m, signs, special = self.m, sorted({s for w in self.words for s in w}), {"ra2": "ra", "nwa": "na"}
        other = {s: {"wi": "ra2", "we": "nwa"}.get(t, t) for s, t in zip(signs, random.Random(4).sample(signs, 50))}
        corpus = as_records(m, [[other[s] for s in w] for w in self.words])
        for i, record in enumerate(corpus.values()):
            record["support"] = ("Tablet", "Stone vessel", "Nodule")[i % 3]
        rows, sites = [x["transliteratedWords"][::3] for x in corpus.values()], [x["site"] for x in corpus.values()]
        some = lambda keep: [w.lower().replace("₂", "2") for i, row in enumerate(rows) if keep(i) for w in row]
        every, one = some(lambda i: True), {}
        doubtful, marked = (some(lambda i, k=k: i == k)[0] for k in (0, 1))             # the first words of two records
        d = m.count(corpus, {"T0": {0}}, missing=[marked], younger=self.words[:99], deals=99)
        for name, words, how in (
                (m.SIMILAR, every, {"strict": True}), ("without weights", every, {"damp": None}),
                ("Haghia Triada", some(lambda i: sites[i] == "Haghia Triada"), {}),
                ("found only elsewhere", some(lambda i: sites[i] != "Haghia Triada"), {}),
                ("tablets and sealings", some(lambda i: i % 3 != 1), {}), (
                    "without doubtful readings", [w for w in every if w not in (doubtful, marked)], {}),
                ("with the last place and pairs of one consonant", every, {"everything": True}),
                ("special signs written as the plain ones", [
                    "-".join(special.get(s, s) for s in w.split("-")) for w in every], {}),
                ("J. Younger's list, pieces of words too", self.words[:99], {})):
            one[name] = {q: m.test(m.tally(words), q, 99, **how)["p"] for q in m.QUESTIONS}
            self.assertEqual({q: d["beside_it"][name][q] for q in m.QUESTIONS}, one[name], name)
        for name, out in (("without the signs with e", lambda s: "e" in s), ("without special signs", special.get),
                          ("without the signs with k", lambda s: "k" in s), ("without JU, ZU and PA3", {
                              "ju": 1, "zu": 1}.get)):
            left = m.tally(every, lambda s: None if out(s) else SOUND[s])
            self.assertEqual({q: d["beside_it"][name][q] for q in m.QUESTIONS},
                             {q: m.test(left, q, 99)["p"] for q in m.QUESTIONS}, name)
        three = m.tally(every, lambda s: (SOUND[s][0], {"e": "i", "o": "u"}.get(SOUND[s][1], SOUND[s][1])))
        self.assertEqual(d["beside_it"][m.COUNTED_AS_THREE]["vowels"], m.test(three, "vowels", 99)["p"])
        self.assertEqual(len({tuple(x.values()) for x in one.values()}), len(one))                    # no two are alike

    def test_the_labels_on_their_lines(self):
        m = self.m
        self.assertEqual([m.label(p) for p in (0.0001, 0.0099999, 0.01, 0.0499999, 0.05, 1.0)],
                         [m.HOLD, m.HOLD, m.OPEN, m.OPEN, m.NOT_SEEN, m.NOT_SEEN])
        self.assertEqual([m.chance(p) for p in (0.0001, 0.0099, 0.01, 0.0124, 0.0499, 0.05, 0.0996, 0.2814, 1.0)],
                         ["0.0001", "0.0099", "0.010", "0.012", "0.0499", "0.050", "0.100", "0.28", "1.00"])

    def test_a_language_with_habits_holds(self):
        """And the same words, with the sounds of one kind dealt anew among their signs, do not"""
        m, signs, rng = self.m, self.m.tally(self.words), np.random.default_rng(3)
        for q in m.QUESTIONS:
            self.assertEqual(m.test(signs, q, 999)["label"], m.HOLD, q)
            self.assertEqual(m.test(signs, q, 999, strict=True)["label"], m.HOLD, q)
            luck = [m.test(m.dealt(signs, q, rng), q, 199, rng) for _ in range(12)]
            again = m.dealt(signs, q, rng)
            self.assertEqual(sorted(zip(again.vowel, again.consonant)), sorted(zip(signs.vowel, signs.consonant)))
            self.assertLessEqual(sum(x["label"] == m.HOLD for x in luck), 1, q)
            self.assertGreaterEqual(sum(x["label"] == m.NOT_SEEN for x in luck), 8, q)
        self.assertEqual(m.test(m.as_three(signs), "vowels", 199)["signs"], 50)
        self.assertEqual({m.VOWELS[a]: m.VOWELS[b] for a, b in zip(signs.vowel, m.as_three(signs).vowel)},
                         {"a": "a", "e": "i", "i": "i", "o": "u", "u": "u"})
        self.assertEqual(m.test(signs, "vowels", 99), m.test(signs, "vowels", 99))                 # the same each time

    def test_the_words_of_a_corpus(self):
        """Texts of every kind; no broken word, no word of account, none of more than ten signs"""
        m, text = self.m, ["KU-RO", "1", "\n", "TA-NA-*21F", "\n", "A-[?]-RA", "\n", "KA-RA₂", "\n", "DA-DI", LOST]
        record = lambda kind, some: {"support": kind, "site": "Khania", "transliteratedWords": some, "words": some,
                                     "parsedInscription": "".join(some)}
        corpus = {"X 1": record("Tablet", text),
                  "X 2": record("Stone vessel", ["A-SA-SA", "\n", "-".join(["TA"] * 11), "\n", "-".join(["TA"] * 10)])}
        ten = "-".join(["ta"] * 10)
        self.assertEqual(sorted(m.words_of(corpus)), ["a-sa-sa", "ka-ra2", "ta-na-qi", ten])
        self.assertEqual(sorted(m.words_of(corpus, kinds=m.OFFICE)), ["ka-ra2", "ta-na-qi"])
        self.assertEqual(sorted(m.words_of(corpus, {"X 1": {3}})), ["a-sa-sa", "ka-ra2", ten])
        self.assertEqual(m.LENGTHS, m.r767().LENGTHS)

    # ------------------------------------------------------------------------------------------------- the known cases
    def test_the_sizes_of_linear_a(self):
        """How often each sign occurs, special signs with the plain ones and apart; nothing else is known of it here"""
        m = self.m
        self.assertEqual((sum(m.LENGTHS.values()), len(m.SIGNS), len(m.ORDER), len(m.FIFTY)), (541, 101, 45, 50))
        self.assertEqual(sum(m.OFTEN.values()) + sum(m.UNKNOWN), sum(m.SIGNS.values()))
        self.assertEqual([m.SIGNS["ra"], m.SIGNS["ra2"], m.OFTEN["ra"], m.ORDER[0], m.FIFTY[0], m.FIFTY[-1]],
                         [51, 12, 63, "ta", "na", "nwa"])
        self.assertEqual({s: SOUND.get(s) for s in m.SIGNS}, {s: m.sound(s) for s in m.SIGNS})

    def test_wrong_sounds(self):
        """A tenth, a third, all: so many signs have the sounds of another, which has theirs; nearly always another
        consonant and another vowel. By rank: the commonest sign has the sounds of the commonest"""
        m, signs, rng = self.m, self.m.tally(self.words), np.random.default_rng(4)
        for share in (0.1, 1 / 3, 1.0):
            x = m.exchanged(signs, share, rng)
            other = (x.vowel != signs.vowel) | (x.consonant != signs.consonant)
            both = (x.vowel != signs.vowel) & (x.consonant != signs.consonant)
            self.assertEqual(sorted(zip(x.vowel, x.consonant)), sorted(zip(signs.vowel, signs.consonant)))
            self.assertEqual(other.sum(), 2 * round(share * 25))
            self.assertGreaterEqual(both.sum(), other.sum() - 2)
        value, n = m.by_rank(self.words, rng, m.FIFTY), collections.Counter(s for w in self.words for s in w)
        ranked, times = sorted(n, key=lambda s: -n[s]), collections.Counter(n.values())
        self.assertEqual([value(s) for s in ranked if times[n[s]] == 1],
                         [m.sound(m.FIFTY[k]) for k, s in enumerate(ranked) if times[n[s]] == 1])
        self.assertEqual((value("a"), value("*301")), (("", "a"), None))
        self.assertEqual(sorted(value(s) for s in n), sorted(map(m.sound, m.FIFTY)))
        self.assertEqual(collections.Counter(min(6, len(w)) for w, _ in m.shared(m.nonsense(rng))), m.LENGTHS)

    def test_rates_by_hand(self):
        """Two languages count alike, however many lists they have; a row of pairs, of single p, of yes and no"""
        m = self.m
        got = m.rates_of({"x": {"a": [(0.001, 0.2), (0.02, 0.2)], "b": [(0.5, 0.009)]}, "y: without e": {
            "a": [0.001, 0.02], "b": [0.5]}, "z": {"a": [True, False, False, False], "b": [True]}})
        self.assertEqual((got["x"]["languages"], got["x"]["lists"]), (2, 3))
        self.assertEqual([got["x"]["vowels"][k][0] for k in m.LABELS], [25, 25, 50])
        self.assertEqual([got["x"]["consonants"][k][0] for k in m.LABELS], [50, 0, 50])
        self.assertEqual(got["x"]["both"], [[0, 0, 25], [0, 0, 25], [50, 0, 0]])
        self.assertEqual(got["y: without e"], {"languages": 2, "lists": 3, "HOLD lost": 75, "NOT_SEEN": 50})
        self.assertEqual(got["z"], {"languages": 2, "lists": 5, "both facts": 62.5})

    def test_the_file_of_the_known_cases(self):
        """One row to a line; every part, with as many languages and lists as the registration says; no word"""
        m, known = self.m, self.known
        text = m.KNOWN_JSON.read_text(encoding="utf-8")
        self.assertEqual(m.as_json(known), text)
        self.assertEqual([*known], [*m.PARTS])
        sets = collections.defaultdict(list)
        for r in m.r767().R761.table(m.LANGUAGES_TSV):
            sets[r["set"]].append(r["language"])
        self.assertEqual((len(sets["1"]), len(sets["2"]), set(m.LIKE) <= set(sets["1"])), (22, 77, True))
        first, lots = [m.LINEAR_B, *sets["1"]], [str(k) for k in range(1, 21)]
        for part, row, some, many in (
                ("values", f"{FIRST}: a third wrong", first, 920), ("second", "a third wrong", sets["2"], 1540),
                ("values", f"{LIKE_A}: a third wrong", m.LIKE, 480), ("three", f"{FIRST}: {m.THREE}", first, 920),
                ("three", f"{SECOND}: {m.THREE_TENTH}", sets["2"], 1540), ("nonsense", m.NONSENSE, lots, 4000),
                ("three", f"{LIKE_A}: {m.THREE_TENTH}", m.LIKE, 480), ("fifty", f"{FIRST}: {m.FREQUENCY}", first, 1840),
                ("fifty", f"{SECOND}: {m.FREQUENCY}", sets["2"], 1540)):
            x = known[part][row]
            self.assertEqual((sorted(x["each"]), x["lists"]), (sorted(some), many), (part, row))
        for row, x in ((row, x) for part in known.values() for row, x in part.items() if "both" in x):
            self.assertAlmostEqual(sum(map(sum, x["both"])), 100, delta=0.05, msg=row)
            self.assertEqual(x["languages"], len(x["each"]), row)
        self.assertNotRegex(text, r"NaN|Infinity|\b[a-z]{1,2}-[a-z]{1,2}-[a-z]{1,2}\b")

    # --------------------------------------------------------------------------------------------------- the sentences
    def outcomes(self):
        """(what the consonants are, what the vowels are, p of both, the two texts): the nine pairs of labels with p on
        their lines, a HOLD with and without a likeness among similarly common signs"""
        m, p = self.m, {}
        p[m.HOLD] = p[m.ONLY] = (0.0001, 0.0099)
        p[m.OPEN], p[m.NOT_SEEN] = (0.01, 0.0124, 0.0499), (0.05, 0.2814, 1.0)
        for (c, v), i in itertools.product(itertools.product(p, repeat=2), range(3)):
            x = {"consonants": p[c][i % len(p[c])], "vowels": p[v][-1 - i % len(p[v])]}
            d = {"decides": {q: {"p": x[q]} for q in x}, "beside_it": {m.SIMILAR: {
                q: 0.01 if some == m.ONLY else 0.0098 for q, some in (("consonants", c), ("vowels", v))}}}
            yield c, v, x, m.for_the_record(d, self.known), m.in_the_paper(d, self.known)

    def test_every_sentence_is_plain_prose(self):
        """No gap, no word of the program, no pronoun of gender, within its limit"""
        m, seen, longest = self.m, collections.Counter(), collections.Counter()
        for c, v, _, long, short in self.outcomes():
            seen[c, v] += 1
            for text, most in ((long, 120), (short, 45)):
                longest[most] = max(longest[most], m.length(text))
                self.assertLessEqual(m.length(text), most, text)
                self.assertNotRegex(text, r"[A-Z]{2,}|_|[{}<>\[\]]|  |\.\.|;\.|\bnan\b|None")
                self.assertNotRegex(text.lower(), r"\b(he|she|his|her|hers|him|himself|herself|prove)\b|\u2014")
                self.assertTrue(text[0].isupper() and text.endswith("."))
            self.assertEqual((long.count("R775"), short.count("R775")), (0, 1))
        self.assertEqual((len(seen), set(seen.values())), (16, {3}))
        self.assertGreater(min(longest[120] - 75, longest[45]), 40)
        self.assertEqual(m.length("Signs behave alike (p = 0.0037), as 97 of 100 do."), 10)

    def test_the_words_go_by_the_labels(self):
        """No text says more than its labels: seen, open and not seen for each kind of sound, and whether a HOLD stands
        among similarly common signs"""
        m, hold = self.m, (self.m.HOLD, self.m.ONLY)
        rank = {m.HOLD: 0, m.ONLY: 0, m.OPEN: 1, m.NOT_SEEN: 2}
        for c, v, p, long, short in self.outcomes():
            self.assertIn(f"Shuffled consonants do as well as Linear B's in {round(p['consonants'] * 1e4):,} of 10,000 "
                          f"trials, shuffled vowels in {round(p['vowels'] * 1e4):,}.", long)
            self.assertIn(f"(p = {m.chance(p['consonants'])})", short)
            self.assertRegex(short, rf"\(p = {re.escape(m.chance(p['vowels']))}(; R775)?\)")
            for q, x, start in (("consonant", c, str.capitalize), ("vowel", v, str)):
                for text, when in ((f"{start('signs')} that share a {q} do", x in hold),
                                   (f"{start('for')} a shared {q} it stays open", x == m.OPEN),
                                   (f"{start('for')} a shared {q} it is not seen", x == m.NOT_SEEN)):
                    self.assertEqual(text in long, when, (text, long))
            for text, when in (
                    ("(Open: 100 to 499.)", m.OPEN in (c, v)), ("No single sign is proven.", c in hold or v in hold),
                    ("A shared sound is the simplest reason.", c in hold and v in hold),
                    ("may be wrong", m.NOT_SEEN in (c, v)), ("or the language has fewer", v == m.NOT_SEEN),
                    ("Some vowels may", v == m.NOT_SEEN != c), ("Some consonants may", c == m.NOT_SEEN != v),
                    ("Some sounds may", c == v == m.NOT_SEEN), ("though others found it", c not in hold),
                    ("as others found", c == m.HOLD), ("as most others found", v == m.NOT_SEEN),
                    ("most others did not find this", v in hold),
                    ("with three vowels and a tenth wrong", c in hold and v not in hold),
                    ("if a third are wrong", not (c in hold and v not in hold)),
                    ("if only the consonants are right", rank[c] < rank[v]),
                    ("if only the vowels are right", rank[c] > rank[v]), ("if no sound is right", rank[c] == rank[v])):
                self.assertEqual(text in long, when, (text, long))
            for text, when in (
                    ("Signs that share a consonant in Linear B behave alike", c in hold),
                    ("Signs that share a vowel do", v in hold), ("stays open", m.OPEN in (c, v)),
                    ("Others found that signs sharing a consonant in Linear B behave alike", c not in hold),
                    ("; here it stays open", c == m.OPEN), ("vowel it stays open", v == m.OPEN),
                    ("; we did not (p = ", c == m.NOT_SEEN), ("That proves no single sign.", c in hold and v in hold),
                    ("as others found", c == m.HOLD), ("with three vowels", v == m.NOT_SEEN != c),
                    ("with three vowels, one sound in ten wrong", v == m.NOT_SEEN and c == m.HOLD),
                    ("A shared vowel does not show", v == m.NOT_SEEN != c),
                    ("nor for a shared vowel", c == v == m.NOT_SEEN)):
                self.assertEqual(text in short, when, (text, short))
            for text in (long, short):                             # not as if others had not found it, or found it open
                self.assertNotRegex(text, "as others found,? (is|it|stays)")
            also, not_there = ("also among similarly common signs", "though not among similarly common signs")
            self.assertEqual((long.count(also), long.count(not_there), short.count(also), short.count(not_there)),
                             ((c, v).count(m.HOLD), (c, v).count(m.ONLY), 0, (c, v).count(m.ONLY)))

    def test_the_rates_of_the_sentences(self):
        """The rates are those of the known cases: every language of both sets with the same weight"""
        m, known, place = self.m, self.known, {self.m.HOLD: 0, self.m.ONLY: 0, self.m.OPEN: 1, self.m.NOT_SEEN: 2}
        of = lambda one, two, v, c: (23 * one["both"][v][c] + 77 * two["both"][v][c]) / 100
        old = lambda state, v, c: of(known["values"][f"{FIRST}: {state}"], known["second"][state], v, c)
        new = lambda v, c: of(*(known["three"][f"{kind}: {m.THREE_TENTH}"] for kind in (FIRST, SECOND)), v, c)
        number = lambda x: "none" if x == 0 else "fewer than 1" if x < 1 else str(math.floor(x + 0.5))
        shows = [number(sum(old(m.RIGHT, *k) for k in some)) for some in (((0, 0), (1, 0), (2, 0)), (
            (0, 0), (0, 1), (0, 2)))]
        for c, v, _, long, short in self.outcomes():
            i, j = place[v], place[c]
            better = "consonants" if j < i else "vowels"
            second = f"{number(new(i, j))} with three vowels and a tenth wrong" if j == 0 < i else (
                f"{number(old('a third wrong', i, j))} if a third are wrong")
            last = f"{number(old('all wrong', i, j))} if no sound is right" if i == j else (
                f"{number(old(m.ALONE[better], i, j))} if only the {better} are right")
            right = number(old(m.RIGHT, i, j))
            self.assertIn(f"Of 100 lists in known languages, {right} give{'s' * (right == '1')} this answer if all "
                          f"sounds are right, {second}, {last}.", long)
            show, few = "of 100 lists in known languages show it", number(sum(new(0, k) for k in range(3)))
            if i == j == 2:
                self.assertIn(f"{shows[0]} and {shows[1]} {show}", short)
            elif i == 2:
                self.assertIn(f"{shows[1]} {show}, {few if c == m.HOLD else 'fewer'} with three vowels", short)
            self.assertEqual(f"though {shows[0]} {show}" in short, j == 2 != i)
        self.assertLess(m.of_all(known, m.THREE)[0].sum(), m.of_all(known, m.RIGHT)[0].sum() - 10)          # "fewer"

    # ------------------------------------------------------------------------------------- the whole run, made-up words
    def made_up_repository(self, folder: Path) -> tuple:
        """The program with what it needs in another folder, a made-up corpus in the place of Linear A's, made-up pages
        in the place of J. Younger's, and a registration with the hashes of all of them"""
        for name in ("docs", "data/corpus_2026_12_25", "pages/younger_pages"):
            (folder / name).mkdir(parents=True)
        for name in load().PINNED:
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            if name != CORPUS.relative_to(ROOT).as_posix():
                shutil.copy(ROOT / name, folder / name)
        m = load(folder / "analysis" / "r775_sounds_inside.py", "t775_made_up")
        m.OUT_RESULTS.write_bytes(NOT_RUN.encode("utf-8"))
        (m.FOLDER / "README.md").write_bytes(b"made up\n")
        m.CORPUS.write_bytes(json.dumps(as_records(m, self.words), ensure_ascii=False).encode("utf-8"))
        pages = folder / "pages" / "younger_pages"
        for page in m.r774().YOUNGER_PAGES:
            (pages / page).write_bytes("".join(f"<P>{'-'.join(w).upper()} 3</P>\n" for w in self.words[:300]).encode())
        rows = [f"| `{f}` | `{m.sha(folder / f)}` |" for f in (*m.PINNED, *m.UNTIL_THE_RUN)]
        rows += [f"| `{page}`, local | `{m.sha(pages / page)}` |" for page in m.r774().YOUNGER_PAGES]
        m.REGISTRATION.write_bytes(("| file | sha256 |\n|---|---|\n" + "\n".join(rows) + "\n").encode("utf-8"))
        return m, mock.patch.multiple(m, count=functools.partial(m.count, deals=199), selftest=lambda say: True,
                                      utc=lambda: "2026-12-30 08:00:00")

    def test_the_registered_run_from_end_to_end(self):
        """In a made-up repository: the report and its words, begin and end; a second run is refused; so is one before
        its time, with a changed file, without the registration, or after a self-test that fails"""
        refused = lambda why: self.assertRaisesRegex(SystemExit, why + ".*nothing was counted")
        with tempfile.TemporaryDirectory() as name, contextlib.redirect_stdout(io.StringIO()) as out, mock.patch.dict(
                os.environ, {"LINA_R736_INPUTS": str(Path(name) / "pages")}):
            folder = Path(name)
            m, quick = self.made_up_repository(folder)
            with quick:
                with mock.patch.object(m, "count", side_effect=AssertionError):
                    with mock.patch.object(m, "utc", lambda: "2026-12-30 07:59:59"), refused("before 2026-12-30 08:00"):
                        m.main(["--registered"])
                    with mock.patch.object(m, "selftest", return_value=False), refused("the self-test failed"):
                        m.main(["--registered"])
                    for file in (m.CORPUS, m.KNOWN_JSON, m.OUT_RESULTS, folder / m.PINNED[-1],
                                 folder / "pages" / "younger_pages" / m.r774().YOUNGER_PAGES[1]):
                        before, name = file.read_bytes(), file.relative_to(folder).as_posix().removeprefix(
                            "pages/younger_pages/")
                        file.write_bytes(before + b" ")
                        with refused(f"not the registered files: {re.escape(name)};"):
                            m.main(["--registered"])
                        file.write_bytes(before)
                    with mock.patch.object(m, "REGISTRATION", Path("none")), refused("the registration is missing"):
                        m.main(["--registered"])
                    with mock.patch.dict(os.environ, {"LINA_R736_INPUTS": ""}), refused("missing: LINA_R736_INPUTS"):
                        m.main(["--registered"])
                self.assertFalse(m.OUT_JSON.exists())
                m.main(["--registered"])
                first = m.OUT_JSON.read_bytes()
                with refused("the one run has been made"):
                    m.main(["--registered"])
                self.assertEqual(m.OUT_JSON.read_bytes(), first)
            d, text = json.loads(first), m.OUT_RESULTS.read_text(encoding="utf-8")
            self.assertEqual((d["round"], d["registered"], d["corpus_sha256"], d["words"], d["signs"]),
                             ("r775", True, m.sha(m.CORPUS), 541, 50))
        self.assertEqual({q: x["label"] for q, x in d["decides"].items()}, dict.fromkeys(self.m.QUESTIONS, self.m.HOLD))
        self.assertEqual((d["begin"], d["end"]), ("2026-12-30 08:00:00",) * 2)
        self.assertIn("begin 2026-12-30 08:00:00 UTC", out.getvalue())
        self.assertIn(text, out.getvalue())
        self.report_is_whole(d, text)
        self.assertEqual((text.count(": it stands there too\n"), text.count(": it does not stand there\n")), (2, 0))
        d["beside_it"][self.m.SIMILAR]["vowels"] = 0.02
        self.assertIn("signs p 0.020: it does not stand there\n", "\n".join(self.m.results_lines(d, self.known)))

    def report_is_whole(self, d: dict, text: str) -> None:
        """The words are those of the numbers, and every side count that the registration names is there"""
        m = self.m
        self.assertEqual(text, "\n".join(m.results_lines(d, self.known)) + "\n")
        self.assertEqual((d["for_the_record"], d["in_the_paper"]), (m.for_the_record(d, self.known),
                                                                    m.in_the_paper(d, self.known)))
        self.assertNotRegex(text, r"\bnan\b|\binf\b|None|[{}]")
        for q in m.QUESTIONS:
            self.assertEqual(d["decides"][q]["label"], m.label(d["decides"][q]["p"]))
            self.assertIn(f"\n   {q}: {d['decides'][q]['label']}, p {m.chance(d['decides'][q]['p'])}; ", text)
            self.assertEqual(len(d["single_signs"][q]), d["signs"])
        want = {m.SIMILAR, m.COUNTED_AS_THREE, "Haghia Triada", "found only elsewhere", "tablets and sealings",
                "without doubtful readings", "with the last place and pairs of one consonant", "without weights",
                "special signs written as the plain ones", "without special signs", "without JU, ZU and PA3",
                "without the signs in which two words differ", "J. Younger's list, pieces of words too"}
        letters = {f"without the signs with {x}" for x in m.VOWELS + m.CONSONANTS}
        self.assertEqual(set(d["beside_it"]), want | letters)
        self.assertEqual([k for k in want if f"\n   {k} " not in text], [])
        for x in d["beside_it"].values():
            self.assertTrue(all(0 < x[q] <= 1 for q in m.QUESTIONS if q in x))
        row = lambda name: next(x for x in text.split("\n") if x.startswith(f"   {name}  ")).split()  # rows by hand
        x, of = d["beside_it"][m.SIMILAR], self.known["sizes"][f"dealt among signs of like frequency: {m.RIGHT}"]
        self.assertEqual(row(m.SIMILAR)[-4:], [f"{x[q]:.4f}" for q in ("consonants", "vowels")] + [
            f"{of[q]['HOLD'][0]:.0f}" for q in ("consonants", "vowels")])
        x = d["beside_it"][m.COUNTED_AS_THREE]["vowels"]                             # the vowels in the second column
        self.assertIn(f"\n   {m.COUNTED_AS_THREE:50}  541  50          {x:.4f}\n", text)
        three = f"{m.THREE_TENTH}; vowels with five vowels | counted as three"
        both = sum(n * np.array(self.known["three"][f"{kind}: {three}"]["both"]) for n, kind in (
            (0.23, FIRST), (0.77, SECOND)))
        self.assertEqual(row(f"   {m.THREE_TENTH}")[-2:], [f"{both[:, 0].sum():.1f}", f"{both[2, 0]:.1f}"])

    # -------------------------------------------------------------------------------------------- the refusals, the ban
    def test_linear_a_is_refused(self):
        """Without --registered nothing is counted; a corpus as large as Linear A's is refused whoever asks for it"""
        m, jobs = self.m, dict.fromkeys(("registered", "known_case", "selftest"), mock.DEFAULT)
        with mock.patch.multiple(m, **jobs) as run:
            for argv in ([], ["--register"], ["registered"], ["--registered", "--selftest"], ["--known-case", "all"],
                         ["--selftest", "--registered"], ["linear_a_2026_12_25.json"]):
                with self.assertRaisesRegex(SystemExit, "nothing was counted.*the one registered run alone"):
                    m.main(argv)
            self.assertFalse(any(x.called for x in run.values()))
        large = as_records(m, [("ka", "ra", s, t) for s in m.FIFTY for t in m.FIFTY] * 2)
        self.assertGreater(len(large), 1000)
        with mock.patch.object(m, "tally", side_effect=AssertionError):
            for ask in (m.words_of, lambda corpus: m.count(corpus, {})):
                with self.assertRaisesRegex(SystemExit, "nothing was counted.*the one registered run alone"):
                    ask(large)
            with self.assertRaisesRegex(SystemExit, "not the words of the registration"):
                m.count(large, {}, registered=True)
        source = PROGRAM.read_text(encoding="utf-8")
        only = source[source.index("def registered("):source.index("def main(")]
        for word in ("registered=True", "CORPUS.read_text"):
            self.assertEqual((source.count(word), only.count(word)), (1, 1), word)

    def test_missing_local_lists_are_named(self):
        """All of them at once, before anything is counted"""
        names = ("LINA_R770_LISTS", "LINA_R775_SOUNDS", "LINA_R774_DECLARATION", "LINA_LINEARB_JS")
        with mock.patch.dict(os.environ), mock.patch.dict(self.m.PARTS, dict.fromkeys(self.m.PARTS, None)):
            for name in names:
                os.environ.pop(name, None)
            with self.assertRaises(SystemExit) as stopped:
                self.m.main(["--known-case"])
        self.assertEqual([x for x in names if x not in str(stopped.exception)], [])
        self.assertIn("reports/r775/README.md", str(stopped.exception))

    def test_the_ban(self):
        """Before the run no file of the round holds a number of Linear A but its sizes and what is in print. After it
        the last tests hold the report against a second reckoning"""
        text, files = RESULTS.read_text(encoding="utf-8"), {p.name for p in REPORT.parent.iterdir()}
        if REPORT.exists():
            self.assertTrue(text.startswith(NOT_RUN.split("\n")[0] + "\n\nCounted from 2027-"))  # see KEPT
            return
        self.assertEqual((text, files), (NOT_RUN, {"README.md", "languages.tsv", "known_cases.json"}))
        for path in (self.m.REGISTRATION, REPORT.parent / "README.md", self.m.KNOWN_JSON):
            some = path.read_text(encoding="utf-8")
            for word in ("THE COUNT THAT DECIDES", "THE TABLES AS COUNTED", "BESIDE IT,", "single_signs", "by_chance"):
                self.assertNotIn(word, some, path.name)
        self.assertNotRegex(self.registration(), r"\(p = 0\.\d|in [\d,]+ of 10,000 trials")

    def test_the_self_test(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(self.m.selftest())
            self.assertNotIn("WRONG", out.getvalue())
            with mock.patch.object(self.m, "count", side_effect=lambda *_, **__: 1 / 0), mock.patch.object(
                    self.m, "label", return_value=self.m.OPEN), self.assertRaises(ZeroDivisionError):
                self.m.selftest()
            self.assertIn("WRONG: the labels on their lines", out.getvalue())

    def test_the_same_numbers_in_every_process(self):
        """Python goes through a set of words in another order in every process; no number may hang on that"""
        env = {**os.environ, "PYTHONHASHSEED": "2" if os.environ.get("PYTHONHASHSEED") == "1" else "1"}
        there = subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, "--numbers"], env=env, check=True,
                               capture_output=True, encoding="utf-8")
        here = numbers(self.m)
        self.assertEqual({k: v for k, v in json.loads(there.stdout).items() if v != here[k]}, {})
        self.assertFalse([k for k, v in here.items() if not v])

    def test_the_program_needs_nothing_else(self):
        """The standard library and numpy; no path of a machine, no line above 120 characters"""
        for path in (PROGRAM, Path(__file__)):
            text = path.read_text(encoding="utf-8")
            used = set(re.findall(r"^(?:import|from) (\w+)", text, re.M))
            self.assertLessEqual(used - {"numpy"}, set(sys.stdlib_module_names) | {"__future__"})
            self.assertLessEqual(max(map(len, text.split("\n"))), 120, path.name)
            self.assertNotRegex(text, r"\b[A-Z]:[/\\]\w")

    # ------------------------------------------------------------------------------------------------- the registration
    def registration(self) -> str:
        return " ".join(self.m.REGISTRATION.read_text(encoding="utf-8").split())

    def test_the_tables_in_the_registration(self):
        """Line for line those that the program makes from the known cases"""
        lines = self.m.REGISTRATION.read_text(encoding="utf-8").split("\n")
        for name, some in self.m.tables(self.known).items():
            at = lines.index(some[0])
            self.assertEqual((lines[at:at + len(some)], lines[at - 1], lines[at + len(some)]), (some, "", ""), name)
        self.assertLessEqual(len(lines) - 1, 320)
        self.assertLessEqual(max(len(x) for x in lines if not x.startswith("|")), 119)
        for word in ("\u2014", "[LEAD]", "{{"):
            self.assertNotIn(word, "\n".join(lines))

    def test_the_cells_of_the_tables(self):
        """Some cells once more, by hand from the file"""
        known, text = self.known, self.m.REGISTRATION.read_text(encoding="utf-8")
        shown = lambda x: "<1" if 0 < x < 1 else str(math.floor(x + 0.5))
        rates = lambda x, q: "{} ({:.0f}-{:.0f}) {} {}".format(shown(x[q]["HOLD"][0]), *x[q]["HOLD"][1:], shown(
            x[q]["OPEN"][0]), shown(x[q]["NOT_SEEN"][0]))
        for name, rows in (
                *((name, (known["values"][f"{FIRST}: {state}"], known["second"][state])) for name, state in (
                    ("all sounds right", "all values right"), ("a third wrong", "a third wrong"))),
                ("three vowels in the language, a tenth wrong", [
                    known["three"][f"{kind}: three vowels, a tenth wrong"] for kind in (FIRST, SECOND)])):
            cells = " | ".join(rates(x, q) for x in rows for q in ("vowels", "consonants"))
            self.assertIn(f"\n| {name} | {cells} |\n", text)
        both = [known[a][b]["both"] for a, b in (("values", f"{FIRST}: a third wrong"), ("second", "a third wrong"),
                                                 ("values", f"{LIKE_A}: a third wrong"))]
        row = next(x for x in text.split("\n") if x.startswith("| HOLD, NOT_SEEN |")).split(" | ")
        self.assertEqual(row[4], f"{shown((23 * both[0][2][0] + 77 * both[1][2][0]) / 100)} / {shown(both[2][2][0])}")
        x = known["nonsense"]["nonsense words"]
        self.assertIn("\n| nonsense words from Linear A's own sign frequencies | " + " | ".join(
            "{:.1f} ({:.0f}-{:.0f})".format(*x[q]["HOLD"]) for q in ("vowels", "consonants")) + " | ", text)

    def test_the_sentences_in_the_registration(self):
        """Word for word those of the program, every part under its label; the numbers stand as gaps"""
        m, text = self.m, self.registration()
        record, paper = text.split("**For the record**")[1].split("**For the short paper**")
        for some, parts in ((record, m.SAID), (paper, m.SHORT)):
            for q in ("consonants", "vowels"):
                where = some[some.index(f"*{q.capitalize()}.*"):]
                for name in (m.HOLD, m.OPEN, m.NOT_SEEN):
                    self.assertIn(f'{name}: "{parts[q, name]}"', where)
                start, tail = parts[q, m.ONLY].split("though not among")              # a HOLD that does not stand there
                self.assertTrue(parts[q, m.HOLD].startswith(start.rstrip(", ").removesuffix(" (p = {c})")), start)
                self.assertRegex(where, rf'\(or "…[^"]*, though not among{re.escape(tail)}"')
        for part in (m.QUESTION, m.WORTH.replace("{give}", "give"), m.WITH_THREE, m.A_THIRD, m.NONE_RIGHT, m.LINES,
                     m.ALONE_RIGHT.replace("{what}", "consonants"), *m.MAY_BE.values(), m.SIMPLEST, m.NO_PROOF):
            self.assertIn(f'"{part}"', record)
        for part in (m.SHORTER, m.NEITHER, m.BOTH):
            self.assertIn(f'"{part}"', paper)

    def test_the_count_in_the_registration(self):
        """The lines, the weights, the shuffles and the sizes are those of the program"""
        m, text = self.m, self.registration()
        for phrase in (f"**HOLD** if *p* < {m.YES}:", f"**NOT_SEEN** if *p* ≥ {m.NO}:", "**OPEN** else: neither.",
                       f"{m.DEALS:,} times (numpy, seed {m.SEED})", f"{m.KNOWN_DEALS} shuffles",
                       "1 + *n*/{vowels} for the vowels, by 1 + *n*/{consonants} for the consonants".format(**m.DAMP),
                       "{} are left ({} of two signs, {} of three, {} of four, {} of five, {} of more)".format(
                           sum(m.LENGTHS.values()), *m.LENGTHS.values()), f"{len(m.FIFTY)} signs in 1,426 places",
                       f"Linear A's {len(m.SIGNS)} signs", "then 12 times *a*",
                       "The one run is made on 30 December, not before 08:00 UTC."):
            self.assertIn(phrase, text)
        self.assertEqual(m.NOT_BEFORE, "2026-12-30 08:00")
        expected = text.split("## The lead's expectation")[1].split(" ## ")[0]
        self.assertEqual([x for x in m.LABELS if x not in expected], [])

    def test_the_numbers_in_the_registration(self):
        """Those in its text that come from the known cases"""
        m, text, known = self.m, self.registration(), self.known
        whole = lambda x: "none" if x == 0 else "fewer than 1" if x < 1 else str(math.floor(x + 0.5))
        span = lambda some: whole(min(some)) if whole(min(some)) == whole(max(some)) else (
            f"{whole(min(some))} to {whole(max(some))}")
        alike = lambda one, two: (23 * np.array(one["both"]) + 77 * np.array(two["both"])) / 100
        three = lambda state, tail: alike(*(known["three"][f"{kind}: {state}; {tail}"] for kind in (FIRST, SECOND)))
        stand = {q: f"{q} shuffled among all | among similarly common signs" for q in m.QUESTIONS}
        as_three = "vowels with five vowels | counted as three"
        share = lambda x: whole(100 * x[0][0] / sum(x[0]))
        right, tenth, third, luck = m.RIGHT, m.THREE_TENTH, "a third wrong", m.BY_LUCK
        like = known["values"]
        facts = lambda state: "{} / {}".format(*map(whole, ((23 * known["facts"][f"{FIRST}: {state}"]["both facts"] + (
            77 * known["facts"][f"{SECOND}: {state}"]["both facts"])) / 100, known["facts"][f"{LIKE_A}: {state}"][
                "both facts"])))
        most = lambda q, kind: known["without"][f"{kind}, {q}: without the one that matters most"]["NOT_SEEN"]
        among = lambda state, k: span([known["facts"][f"{kind}: {state}; with both"]["vowels"][k][0] for kind in (
            FIRST, SECOND, LIKE_A)])
        for phrase in (
                f"HOLD with right sounds in {whole(like[f'{LIKE_A}: {right}']['vowels']['HOLD'][0])} (",
                f"a third wrong in {whole(like[f'{LIKE_A}: {third}']['vowels']['HOLD'][0])} and "
                f"{whole(like[f'{LIKE_A}: {third}']['consonants']['HOLD'][0])}, all wrong in",
                f"({known['nonsense'][m.NONSENSE]['lists']:,} lists)",
                "a HOLD in {:.1f} (first set) and {:.1f} (second) of 100".format(
                    *(known[a][m.FREQUENCY]["vowels"]["HOLD"][0] for a in ("nothing", "second"))),
                "{} (vowels) and {} (consonants) stand there too".format(
                    *(share(three(right, stand[q])) for q in m.QUESTIONS)),
                "of those like Linear A {} and {}".format(*(share(known["three"][f"{LIKE_A}: {right}; {stand[q]}"][
                    "both"]) for q in m.QUESTIONS)),
                f"{whole(three(m.THREE, as_three)[2][0])} of 100 lists with three vowels do this if all sounds are "
                f"right, {whole(three(tenth, as_three)[2][0])} if a tenth are wrong, of the lists with five vowels "
                f"{span([three(state, as_three)[2][0] for state in (right, third, luck)])}.",
                f"of 100 lists with three vowels and a tenth wrong {whole(three(tenth, as_three)[:, 2].sum())} do",
                f"come together in {facts(right)} of 100 lists with right sounds, in {facts(tenth)} with three vowels "
                f"and a tenth wrong, in {facts(third)} with a third wrong, in {facts('all wrong')} with all wrong",
                f"in {among(right, 'HOLD')} of 100 with right sounds, in {among(tenth, 'HOLD')} with three vowels "
                f"and a tenth wrong (NOT_SEEN in {among(tenth, 'NOT_SEEN')}), in {among(third, 'HOLD')} with a third "
                f"wrong, in {among('all wrong', 'HOLD')} with all wrong",
                f"a third wrong gives it in {whole(m.of_all(known, third)[0][0])} of 100",
                "Of 100 right lists with a HOLD of the vowels {} (like Linear A {}) are NOT_SEEN without the one vowel "
                "that matters most to them, of the consonants {} ({}) without one consonant".format(
                    *(whole(x) for q in m.QUESTIONS for x in ((23 * most(q, FIRST) + 77 * most(q, SECOND)) / 100,
                                                              most(q, LIKE_A)))),
                "beside " + span([most(q, kind) for q in m.QUESTIONS for kind in (FIRST, SECOND, LIKE_A)]) + " of 100"):
            self.assertIn(phrase, text)

    def test_more_numbers_in_the_registration(self):
        """Those of its text that were typed by hand: the weak spots, the languages, the ways of writing"""
        m, text, known = self.m, self.registration(), self.known
        whole = lambda x: str(math.floor(x + 0.5))
        span = lambda some: f"{whole(min(some))} to {whole(max(some))}"
        hold = lambda part, row: [known[part][row][q]["HOLD"][0] for q in m.QUESTIONS]
        fifth = [hold(*x) for x in (("values", f"{FIRST}: a fifth wrong"), ("values", f"{LIKE_A}: a fifth wrong"),
                                    ("second", "a fifth wrong"))]
        ways = [hold("ways", f"{way}, {kind}: {m.RIGHT}") for way in m.r767().WAYS for kind in (FIRST, LIKE_A)]
        taken = [hold("causes", row)[1] for row in known["causes"] if "taken for one another" in row]
        part = lambda share: whole(m.of_all(known, f"consonants right, {share} of the vowels wrong")[2, 0])
        each = {**known["values"][f"{FIRST}: {m.RIGHT}"]["each"], **known["second"][m.RIGHT]["each"]}
        wrong, ancient = known["second"]["all wrong"]["each"], [
            r["language"] for r in m.r767().R761.table(m.LANGUAGES_TSV) if r["kind"] == "words"]
        other, forms = "e and o given to the signs of a second language's words", "four signs in two forms each"
        self.assertEqual((len(each), len(ways), len(taken), len(ancient)), (100, 18, 4, 4))
        for phrase in (
                "in {} of 100 lists for the vowels, in {} for the consonants. **NOT_SEEN".format(
                    *map(span, zip(*fifth))),
                f"in {whole(hold('causes', other)[0])} of 100 lists with no sound right",
                f"in {whole(hold('causes', forms)[1])}, signs taken for one another in {span(taken)}.",
                f"gives it in {part('a third')} of 100, half in {part('half')})",
                f"HOLD in {wrong['Northern Selkup'][0]} of 100 lists in Northern Selkup, "
                f"{whole(np.mean([wrong[x][0] for x in ancient]))} in the four ancient languages",
                "The vowels: Malagasy (none of 100 lists), " + ", ".join(
                    f"{x} ({each[x][0]})" for x in ("Japanese", "Navajo", "Aleut")) + ", and",
                f"Fijian ({each['Fijian'][1]}), Akkadian ({each['Akkadian'][1]}), Ossetian, Navajo, Kinyarwanda, Ewe, "
                "Arabic and Japanese (40 to 60)"):
            self.assertIn(phrase, text)
        told = re.search("HOLD in ([0-9]+) to ([0-9]+) of 100 lists for the vowels, in ([0-9]+) to ([0-9]+)", text)
        for got, want in zip(told.groups(), (end for some in zip(*ways) for end in (min(some), max(some)))):
            self.assertAlmostEqual(int(got), want, delta=0.55)
        self.assertEqual({x for x, y in each.items() if y[0] < 80}, {"Malagasy", "Japanese", "Navajo", "Aleut"})
        self.assertEqual({x for x, y in each.items() if y[1] <= 60}, {
            "Chukchi", "Northern Selkup", "Fijian", "Akkadian", "Ossetian", "Navajo", "Kinyarwanda", "Ewe", "Arabic",
            "Japanese"})
        self.assertEqual(sorted(y[1] for y in each.values())[:2] + [each["Malagasy"][0]], [0, 0, 0])
        for x in ("Ossetian", "Navajo", "Kinyarwanda", "Ewe", "Arabic", "Japanese"):
            self.assertTrue(40 <= each[x][1] <= 60, x)

    def test_the_hashes_in_the_registration(self):
        m = self.m
        pins, fixed = m.pins(), [*m.PINNED, *(() if REPORT.exists() else m.UNTIL_THE_RUN)]
        self.assertEqual(set(pins), {*m.PINNED, *m.UNTIL_THE_RUN, *m.r774().YOUNGER_PAGES})
        # KEPT: the run came two days late, in 2027, and this file said 2026. So it was changed here and in test_the_ban;
        # as it was registered it stands in reports/r775 (tests/test_registered_files.py holds the two against each other)
        kept = {"tests/test_r775_sounds_inside.py": "reports/r775/test_as_registered.txt"}
        self.assertEqual({f: m.sha(ROOT / kept.get(f, f)) for f in fixed}, {f: pins[f] for f in fixed})

    # --------------------------------------------------------------------------------------------------- after the run
    @unittest.skipUnless(REPORT.exists(), "before the registered run")
    def test_the_report_says_what_was_counted(self):
        d = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual((d["corpus_sha256"], d["words"], d["signs"]), (self.m.sha(CORPUS), 541, 50))
        self.assertGreaterEqual(d["begin"], self.m.NOT_BEFORE)
        self.report_is_whole(d, RESULTS.read_text(encoding="utf-8"))

    @unittest.skipUnless(REPORT.exists(), "before the registered run")
    def test_the_count_that_decides_once_more(self):
        """The five G from the corpus again, by the loops of this file"""
        m, d = self.m, json.loads(REPORT.read_text(encoding="utf-8"))
        words = m.words_of(json.loads(CORPUS.read_text(encoding="utf-8")), registered=True)
        for q, want in g_of_all([tuple(w.split("-")) for w in words]).items():
            for x, g in zip(d["decides"][q]["tables"].values(), want):
                self.assertAlmostEqual(x["G"], g, places=6)


if __name__ == "__main__":
    if sys.argv[1:] == ["--numbers"]:
        sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps(numbers(load())))
    else:
        unittest.main()
