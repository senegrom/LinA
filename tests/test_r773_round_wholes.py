"""R773: the reader of amounts on made-up tablets, both counts against all deals of small cases, the dealing, every
label on its line, the sentences for every outcome, the whole run on tablets drawn by lot, the refusals, and the
registration held against the files and the known cases (analysis/r773_round_wholes.py).

The ban: before the registered run nobody counts, lists or looks at how round the amounts of single tablets of Linear
A are, or whether a list adds up to a multiple of ten, and no file of the round holds a number of it. For all tests the
program has a made-up corpus in the place of the real one, and its reader refuses a corpus as large as the real one
that has not gone through by_lot(), which draws another last digit for every number. After the run the last test makes
the report again, if it is a report on this very corpus."""
import collections
import contextlib
import hashlib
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
from fractions import Fraction
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "analysis" / "r773_round_wholes.py"
REAL_CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
REAL_SHA = "0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85"
REPORT = ROOT / "reports" / "r773" / "round_wholes.json"
RESULTS = ROOT / "analysis" / "r773_round_wholes_results.txt"
NOT_RUN = """R773 -- WERE ROUND WHOLES DIVIDED, AND DO ROUND AMOUNTS STAND TOGETHER? (registered)

Not run yet. The design is registered in docs/R773_ROUND_WHOLES_REGISTRATION.md; the known cases stand in
reports/r773/known_cases.json. The run on Linear A writes its result into this file.
"""
HT, LOST = "Haghia Triada", "\U0001076b"
real = unittest.skipUnless(REAL_CORPUS.is_file() and hashlib.sha256(REAL_CORPUS.read_bytes().replace(
    b"\r\n", b"\n")).hexdigest() == REAL_SHA, "another corpus stands in the place of the registered one")


def load():
    spec = importlib.util.spec_from_file_location("t773", PROGRAM)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["t773"] = mod
    spec.loader.exec_module(mod)
    return mod


class RoundWholes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = m = load()
        cls.known = json.loads(m.KNOWN_JSON.read_text(encoding="utf-8"))
        cls.line = {int(n): most for n, most in cls.known["line"].items()}
        folder, read = tempfile.TemporaryDirectory(), m.read
        cls.addClassCleanup(folder.cleanup)
        cls.paths = m.CORPUS, m.OUT_JSON, m.OUT_RESULTS                            # as the registered run has them
        m.CORPUS = Path(folder.name) / "made_up_corpus.json"
        m.CORPUS.write_text(json.dumps(m.made_up_corpus(random.Random(1), m.World(wholes=1))), encoding="utf-8")

        def read_no_true_amounts(corpus: dict, registered: bool = False) -> dict:
            if len(corpus) > 1000 and not isinstance(corpus, m.ByLot):
                raise AssertionError("no test counts the amounts of Linear A")
            return read(corpus, registered)

        m.read, cls.read_as_it_is = read_no_true_amounts, staticmethod(read)
        # the tablets of the corpus that stands here with every last digit drawn by lot, before anything is counted
        cls.lot = m.by_lot(json.loads(REAL_CORPUS.read_text(encoding="utf-8")), random.Random(5))
        cls.sides = m.read(cls.lot)

    # ------------------------------------------------------------------------------- the reader of rows and amounts
    def rows(self, text: str) -> tuple:
        return self.m.read({"HT900": self.m.record(text)})["HT900"].rows

    def test_breaks_beside_a_number(self):
        """A number is damaged if a sign is lost in it or directly before or behind it, not by a broken word."""
        for text, want in (
                ("GRA 12", (12, "", True)), ("GRA ~12", (12, "", False)), ("GRA 12~", (12, "", False)),
                ("GRA ~ 12", (12, "", False)), ("GRA 12 ~", (12, "", False)), ("GRA [ 12", (12, "", False)),
                ("GRA 12 ]KA", (12, "", False)), ("KA-PA[ 12", (12, "", True)), ("KA-PA ~ GRA 12", (12, "", True)),
                ("GRA 12 1/2", (12, "1/2", True)), ("GRA 1/2", (0, "1/2", True)), ("GRA 12 1/2 ~", (12, "1/2", True)),
                ("GRA 12~ 1/2", (12, "1/2", False)), ("12", (12, "", True))):
            (row,) = self.rows(text)
            (n, part, whole), = row.amounts
            self.assertEqual((row.kind, n, bool(part), whole), ("entry", want[0], bool(want[1]), want[2]), text)
        for glyphs, whole in ((LOST + "KA", False), ("KA" + LOST, True)):            # the next word begins with a loss
            some = self.m.record("GRA 12 KA")
            some["words"][2] = glyphs
            self.assertEqual(self.m.read({"HT900": some})["HT900"].rows[0].amounts, ((12, "", whole),))

    def test_what_each_row_is(self):
        """Entries, totals and what goes on with one, KI-RO, rows without their number, lost lines, ruled lines"""
        kinds = lambda text: [(row.kind, row.goods) for row in self.rows(text)]
        entry, none = ("entry", "no known sign"), ("torn", None)
        for text, want in (
                ("KA-PA 12", [entry]), ("KA-PA GRA 12", [("entry", "grain")]), ("KU-RO 20", [("total", "KU-RO")]),
                ("PO-TO-KU-RO 20", [("total", "PO-TO-KU-RO")]), ("KU-RO[ 20", [("total", "KU-RO")]),
                ("KU-RO GRA 20 / OLE 5 / DA-RE 4", [("total", "KU-RO"), ("total", None), entry]),
                ("KI-RO 5", [("rest", None)]), ("*188 KI-RO 5", [("rest", None)]), ("KU-RA 20", [("total", "KU-RA")]),
                ("KA-PA", []), ("KA-PA ~", [none]), ("KA-PA[", [none]),
                ("KA-PA GRA ~", [("torn", "grain")]), ("KA-PA ~ / DA-RE 5", [none, entry]),
                ("KA-PA ~ / 5", [entry]), ("KA-PA GRA ~ / 5", [("entry", "grain")]), ("KA-PA ~ / = / 5", [
                    none, ("line", None), entry]), ("~ / KA-PA 5 / ~", [("lost", None), entry, ("lost", None)])):
            self.assertEqual(kinds(text), want, text)

    def test_goods_in_a_heading(self):
        """A heading gives its goods to the rows below it, until another or other goods come; a broken one does not."""
        goods = lambda text: [row.goods for row in self.rows(text) if row.kind == "entry"]
        for text, want in (("KA-PA GRA / DA-RE 5 / TA-NA 12", ["grain"] * 2), ("GRA / DA-RE 5 / OLE 3 / TA-NA 4", [
                "grain", "oil", "no known sign"]), ("GRA KA-PA[ / DA-RE 5", ["no known sign"]), (
                "GRA / DA-RE 5 / = / TA-NA 4", ["grain", "no known sign"]), ("NI 3 / *21F 4 / VIR+KA 5 / *304 6", [
                "figs", "animals", "people", "no known sign"])):
            self.assertEqual(goods(text), want, text)

    def lists(self, rule=None, **sides) -> dict:
        m = self.m
        found = m.lists_of(m.read({name: m.record(text) for name, text in sides.items()}), m.MAIN if rule is None else
                           rule)
        return {f"{side} {goods}": v for (side, goods), v in found.items()}

    def test_which_lists_pass(self):
        m, two = self.m, "GRA 13 / GRA 5"
        self.assertEqual(self.lists(HT1=two), {"HT1 grain": [13, 5]})
        for text in ("GRA 13", "GRA 4 / GRA 5", "GRA 13 / GRA 5 1/2", "GRA 13 / GRA 1/2", "GRA 13 / GRA 5 ~",
                     "GRA ~13 / GRA 5", "GRA 13 / GRA 5 / KU-RO 18", "GRA 13 / KI-RO GRA 5", "GRA 13 / OLE 5",
                     two + " / KA-PA ~", two + " / GRA ~"):
            self.assertEqual(self.lists(HT1=text), {}, text)
        for more in ("OLE ~", "KI-RO 7", "KA-PA ~ / 4", "~", "OLE 5 1/2", "KA-PA 5 ~"):       # what does not harm it
            self.assertEqual(self.lists(HT1=f"{two} / {more}"), {"HT1 grain": [13, 5]}, more)
        # an amount that comes twice counts twice, and tens belong to the list
        self.assertEqual(self.lists(HT1="GRA 15 / GRA 15 / GRA 20"), {"HT1 grain": [15, 15, 20]})
        # each side by itself; KU-RO on another side of the tablet, but not on another tablet, keeps a list out
        self.assertEqual(set(self.lists(HT1a=two, HT1b=two, HT2="KU-RO 20")), {"HT1a grain", "HT1b grain"})
        for total in ("KU-RO 20", "PO-TO-KU-RO 20", "KU-RO[ ~", "KA-PA KU-RO 3", "KU-RA 20"):
            self.assertEqual(self.lists(HT1a=two, HT1b=total), {}, total)
        # and so does a tablet known before, but by the rule of the design
        self.assertEqual([len(self.lists(rule, HT86a=two, HT95=two)) for rule in m.RULES], [2, 0, 0, 0])
        self.assertEqual(set(self.lists(HT154a=two, HT154b="KU-RO 20")), {"HT154a grain"})
        # the other rules
        for rule, some in ((m.AS_DESIGNED, 5), (m.NO_TOTAL, 4), (m.MAIN, 3), (m.STRICT, 2)):
            self.assertEqual(len(self.lists(rule, HT1a=two, HT1b="KU-RO 20", HT2=two + " / KA-PA ~", HT3=two + " / ~",
                                            HT4=two, HT5=two + " / OLE ~")), some, rule)
        whole = m.lists_of(m.read({"HT1": m.record("GRA 13 / OLE 5"), "HT2": m.record("GRA 13 / OLE 5 / FAR ~"),
                                   "HT3": m.record("GRA 13 / OLE 5 1/2")}), whole_side=True)
        self.assertEqual(whole, {("HT1", "all goods"): [13, 5]})

    def test_the_irregular_amounts(self):
        """No multiples of ten, two at least, not fives alone"""
        for numbers, some, with_fives in (([13, 5], [13, 5], [13, 5]), ([13, 20], None, None), ([20, 30], None, None),
                                          ([15, 25, 30], None, [15, 25]), ([15, 24, 30], [15, 24], [15, 24]),
                                          ([5, 5], None, [5, 5]), ([1, 1], [1, 1], [1, 1])):
            self.assertEqual([self.m.irregular(numbers, fives) for fives in (False, True)], [some, with_fives], numbers)

    def test_which_amounts_stand_on_a_tablet(self):
        m = self.m
        sides = m.read({"HT1a": m.record("GRA 12 / OLE 20 / NI 12 / KA 9 / VIN 30 1/2 / VIN 40~ / VIN 30"),
                        "HT1b": m.record("GRA 20 / GRA 150 / KI-RO 70 / KU-RO 80"), "HT2": m.record("GRA 12 / OLE 5"),
                        "KH3": m.record("GRA 15 / DA-RE 60", site="Khania")})
        marks = lambda some: {t: [(m_.number[0], m_.round, m_.size, m_.goods) for m_ in v] for t, v in some.items()}
        one = [(12, False, "10-19", "grain"), (20, True, "20-49", "oil"), (30, True, "20-49", "wine"),
               (150, True, "100+", "grain")]                           # 12 and 20 count once, with their first goods
        three = [(15, False, "10-19", "grain"), (60, True, "50-99", "no known sign")]
        self.assertEqual(marks(m.tablets_of(sides)), {"HT1": one, "KH3": three})
        self.assertEqual({x.place for x in m.tablets_of(sides)["KH3"]}, {"Khania"})
        with_fractions = marks(m.tablets_of(sides, fractions=True))["HT1"]
        self.assertEqual(sorted(with_fractions), sorted([*one, (30, False, "20-49", "wine")]))
        self.assertEqual([x[1] for x in marks(m.tablets_of(sides, step=5))["KH3"]], [True, True])
        self.assertEqual(marks(m.tablets_of(sides, keep=lambda side, row: row.goods == "grain")),
                         {"HT1": [(12, False, "10-19", "grain"), (20, True, "20-49", "grain"), one[3]]})
        self.assertEqual((m.with_totals(sides), m.seen_before(m.read({k: m.record("KA 5") for k in (
            "HT31", "HT310", "HT123+124a", "HT12", "HT1a")}))), ({"HT1"}, {"HT31", "HT123+124"}))

    def test_the_classes_of_size(self):
        names = [self.m.size_class(n) for n in (1, 9, 10, 19, 20, 49, 50, 99, 100, 3000)]
        self.assertEqual(names, [x for x in ("under 10", "10-19", "20-49", "50-99", "100+") for _ in "12"])

    # --------------------------------------------------------------- the first count, against all deals of small cases
    @staticmethod
    def every_deal_of_sums(lists: list) -> list:
        """In how many lists the amounts add up to a multiple of ten, for every way to deal them, those under ten and
        the others by themselves, that makes no list of fives alone"""
        size = lambda n: n > 9
        slots = [(i, size(n)) for i, v in enumerate(lists) for n in v]
        pools = [[n for v in lists for n in v if size(n) == k] for k in (False, True)]
        out = []
        for ways in itertools.product(*(itertools.permutations(p) for p in pools)):
            taken, new = [iter(w) for w in ways], [[] for _ in lists]
            for i, k in slots:
                new[i].append(next(taken[k]))
            if all(any(n % 5 for n in v) for v in new):
                out.append(sum(sum(v) % 10 == 0 for v in new))
        return out

    def test_the_sums_by_hand(self):
        """13 + 17 and 12 + 14: one of three ways to pair four amounts gives a sum, 30; so by chance 1/3, and p 1/3"""
        m = self.m
        self.assertEqual(statistics.mean(self.every_deal_of_sums([[13, 17], [12, 14]])), 1 / 3)
        for lists in ([[13, 17], [12, 14]], [[13, 7], [16, 4], [11, 8]], [[13, 5, 2], [25, 32], [35, 28]],
                      [[15, 26], [15, 14], [15, 11]], [[7, 3, 124], [16, 7], [21, 9, 8]]):
            every, x = self.every_deal_of_sums(lists), m.adding_up(lists, random.Random(3), 9999)
            seen = sum(sum(v) % 10 == 0 for v in lists)
            self.assertEqual((x["lists"], x["tens"]), (len(lists), seen))
            self.assertAlmostEqual(x["by_chance"], statistics.mean(every), delta=.03)
            self.assertAlmostEqual(x["p"], sum(s >= seen for s in every) / len(every), delta=.02)

    def test_what_does_not_count_for_the_sums(self):
        """Tens, lists with one irregular amount and lists of fives alone; without lists there is no p."""
        m, rng = self.m, random.Random(1)
        same = lambda lists: {k: m.adding_up(lists, random.Random(2), 199)[k] for k in ("lists", "tens", "p")}
        self.assertEqual(same([[13, 17], [12, 14]]), same([[13, 17, 40], [60, 12, 14], [50, 13], [15, 25], [20, 30]]))
        self.assertEqual(m.adding_up([[15, 25]], rng, 9), {"lists": 0, "tens": 0, "by_chance": 0.0, "p": 1.0})
        fives = m.adding_up([[15, 25], [15, 24]], rng, 999, fives=True)
        self.assertEqual((fives["lists"], fives["tens"]), (2, 1))
        for digits in m.dealt_among([[15, 24], [25, 13], [5, 6, 5]], rng, 300):            # no deal makes fives alone
            self.assertTrue(all(set(v) != {5} for v in digits))

    def test_the_written_totals(self):
        """KU-RO's number counts with the entries above it, back to a ruled line or another total."""
        m = self.m
        sides = m.read({"HT1": m.record("GRA 13 / GRA 7 / KU-RO 20 / OLE 5 / KU-RO 15"),           # two totals
                        "HT2": m.record("GRA 48 / = / GRA 12 / KI-RO 4 / KU-RO 12"), "HT3": m.record("KU-RO 30"),
                        "HT4": m.record("GRA 11 / KU-RO 30~"), "HT5": m.record("GRA 11 / KU-RO 30 1/2"),
                        "HT6": m.record("GRA 5 / KU-RO 5"), "HT7": m.record("GRA 11 / PO-TO-KU-RO 40")})
        x = m.written_totals(sides, random.Random(1), 999)
        self.assertEqual((x["totals"], x["tens"]), (3, 1))
        # 13 7 | 5 | 12: 7 and 5 change places in half of the deals, 13 and 12 too; 13 + 7 alone is a multiple of ten
        self.assertAlmostEqual(x["by_chance"], .25, delta=.05)
        # here the five classes stay: 10 and 13 change places, 20 does not
        sides = m.read({"HT1": m.record("GRA 20 / GRA 10 / KU-RO 30"), "HT2": m.record("GRA 13 / GRA 4 / KU-RO 17")})
        self.assertAlmostEqual(m.written_totals(sides, random.Random(1), 999)["by_chance"], .5, delta=.05)

    # -------------------------------------------------------------- the second count, against all deals of small cases
    def marks(self, *numbers, goods: str = "", place: str = HT) -> list:
        """The amounts of a tablet; goods: one letter for each"""
        m = self.m
        return [m.Mark((n, ""), n % 10 == 0, m.size_class(n), place, g) for n, g in zip(numbers, goods or "x" * 9)]

    @staticmethod
    def alike(tablets: list, weight=lambda k: Fraction(1, k - 1)) -> Fraction:
        """W by looking at every pair: `weight` for each pair of a tablet with k amounts"""
        some = whole = Fraction(0)
        for numbers in tablets:
            for a, b in itertools.permutations(numbers, 2):
                some += weight(len(numbers)) * ((a % 10 == 0) == (b % 10 == 0))
                whole += weight(len(numbers))
        return some / whole

    def every_deal(self, tablets: list, goods: bool, weight) -> list:
        """W for every way to deal the numbers inside the places and classes (and goods) that puts none twice on a
        tablet"""
        group = lambda x: (x.place, x.size, x.goods if goods else "")
        slots, pools = [(t, group(x)) for t, v in enumerate(tablets) for x in v], collections.defaultdict(list)
        for v in tablets:
            for x in v:
                pools[group(x)].append(x.number[0])
        out = []
        for ways in itertools.product(*(itertools.permutations(p) for p in pools.values())):
            taken, new = {k: iter(w) for k, w in zip(pools, ways)}, [[] for _ in tablets]
            for t, k in slots:
                new[t].append(next(taken[k]))
            if all(len(set(v)) == len(v) for v in new):
                out.append(self.alike(new, weight))
        return out

    def test_the_likeness_by_hand(self):
        """20 30 | 21 23 | 40 25: four of the six amounts are like the other one of their tablet, W = 2/3. Among six
        amounts, three of them tens, two are alike in 2 of 5 cases: C = 2/5, E = (2/3 - 2/5) / (3/5) = 4/9."""
        m, mark = self.m, self.marks
        x = m.together([mark(20, 30), mark(21, 23), mark(40, 25)], random.Random(1), 9999)
        self.assertAlmostEqual(x["W"], 2 / 3, places=8)
        self.assertAlmostEqual(x["C"], 2 / 5, delta=.01)
        self.assertAlmostEqual(x["E"], 4 / 9, delta=.02)
        self.assertEqual((x["tablets"], x["amounts"], x["round"]), (3, 6, 3))

    def test_the_likeness_against_all_deals(self):
        """W exactly, C and p against every deal that puts no number twice on a tablet; dealt inside the goods too;
        and with every pair, or every tablet, weighing the same"""
        m, mark = self.m, self.marks
        cases = ([mark(10, 20, goods="ab"), mark(10, 14, 30, goods="aab"), mark(12, 23, goods="ab")],
                 [mark(10, 11, goods="aa"), mark(10, 12, goods="ab"), mark(13, 20, 30, goods="abb")],
                 [mark(10, 50, 60, goods="abb"), mark(17, 18, goods="aa"), mark(10, 55, goods="ab")],
                 [mark(10, 20, goods="ab", place="A"), mark(14, 30, goods="ab", place="A"),
                  mark(12, 23, goods="ab", place="B"), mark(15, 40, goods="ab", place="B")])
        weights = lambda k: Fraction(1, k - 1), lambda k: 1, lambda k: Fraction(1, k * (k - 1))
        for tablets, goods in itertools.product(cases, (False, True)):
            x = m.together(tablets, random.Random(4), 9999, goods, others=True)
            numbers = [[y.number[0] for y in v] for v in tablets]
            for weight, got in zip(weights, (x, *x["other_weights"].values())):
                every, seen = self.every_deal(tablets, goods, weight), self.alike(numbers, weight)
                self.assertAlmostEqual(got["W"], float(seen), places=8)
                self.assertAlmostEqual(got["C"], float(sum(every) / len(every)), delta=.02)
                self.assertAlmostEqual(got["p"], sum(w >= seen for w in every) / len(every), delta=.025)
        self.assertEqual(list(x["other_weights"]), ["every pair of amounts", "every tablet"])

    def test_no_number_twice_on_a_tablet(self):
        """Every deal keeps the numbers of each class, moves them, and puts none twice on a tablet."""
        m, tablets = self.m, list(self.m.tablets_of(self.sides).values())
        at = [t for t, v in enumerate(tablets) for _ in v]
        numbers = [x.number[0] for v in tablets for x in v]
        groups = collections.defaultdict(list)
        for i, x in enumerate(x for v in tablets for x in v):
            groups[x.size, x.place].append(i)
        moved = 0
        for now in m.dealt_by_exchange(numbers, at, list(groups.values()), random.Random(2), 60):
            self.assertEqual(len(set(zip(at, now))), len(now))
            for g in groups.values():
                self.assertEqual(sorted(now[i] for i in g), sorted(numbers[i] for i in g))
            moved += sum(a != b for a, b in zip(now, numbers))
        self.assertGreater(moved / 60, .6 * len(numbers))

    def test_a_count_without_an_answer(self):
        m = self.m
        for tablets in ([], [self.marks(10, 21)], [self.marks(20, 30), self.marks(40, 50)]):
            x = m.together(tablets, random.Random(1), 99, others=True)
            self.assertEqual((x["p"], x["E"]), (1, 0))

    def test_the_quick_count_says_the_same(self):
        """It stops after 199 deals or later if p cannot fall below the line; W is the same, and p on the same side."""
        m, rng, made = self.m, random.Random(8), []

        def deals(*given, as_it_is=m.dealt_by_exchange):
            made.append(0)
            for now in as_it_is(*given):
                made[-1] += 1
                yield now

        with mock.patch.object(m, "dealt_by_exchange", deals):
            for ten, rest in ((.5, .5), (.05, .5), (.05, .95)):
                numbers = [{m.drawn("20-49", rng, ten if i % 2 else rest) for _ in range(3)} for i in range(40)]
                some = [self.marks(*v) for v in numbers if len(v) > 1]
                full, quick = (m.together(some, random.Random(3), 499, enough=x) for x in (None, m.LINE))
                self.assertEqual((full["W"], full["p"] < m.LINE), (quick["W"], quick["p"] < m.LINE))
        self.assertEqual((made[0::2], made[1], made[5]), ([499] * 3, 199, 499))

    def test_the_level(self):
        """If there is nothing to be found, p falls below 0.05 in about 5 of 100 archives, in neither count much more"""
        m, rng = self.m, random.Random(6)
        low = collections.Counter()
        for _ in range(150):
            some = [self.marks(*{m.drawn(size, rng, .5) for size in ("10-19", "10-19", "20-49")}) for _ in range(20)]
            low["pairs"] += m.together([v for v in some if len(v) > 1], rng, 99)["p"] < .05
            low["sums"] += m.adding_up([m.a_list(["10-19", "20-49", "under 10"], rng, .3) for _ in range(25)], rng,
                                       99)["p"] < .05
        self.assertTrue(1 <= low["pairs"] <= 16, low)
        self.assertLessEqual(low["sums"], 16, low)

    # -------------------------------------------------------------------------------------------------- the labels
    def test_every_label_on_its_line(self):
        """Exactly on a line is on it; a hair less is not."""
        m = self.m
        one = lambda p, lists, tens: m.first_label({"p": p, "lists": lists, "tens": tens}, {4: 0, 10: 2})
        for x, want in (((.0099, 10, 5), m.ROUND_WHOLES), ((.0099, 10, 0), m.ROUND_WHOLES), ((.01, 10, 2),
                                                                                           m.NOT_THE_RULE),
                        ((.01, 10, 3), m.OPEN), ((1, 4, 0), m.NOT_THE_RULE), ((1, 4, 1), m.OPEN), ((1, 3, 0), m.OPEN),
                        ((1, 0, 0), m.OPEN), ((1, 11, 0), m.OPEN)):
            self.assertEqual(one(*x), want, x)
        two = lambda p, e, goods, rest: m.second_label({"p": p, "E": e}, {"p": goods}, {"p": rest})
        for x, want in (((.0099, .3, .0099, .0499), m.TOGETHER), ((.0099, .3, .0099, .05), m.OPEN),
                        ((.0099, .3, .01, .0499), m.BY_GOODS), ((.0099, .3, .01, .05), m.OPEN),
                        ((.01, .1499999, .5, .5), m.NOT_SEEN), ((.01, .15, .001, .001), m.OPEN),
                        ((.9, -.2, .001, .001), m.NOT_SEEN), ((.0099, .01, .001, .001), m.TOGETHER)):
            self.assertEqual(two(*x), want, x)
        self.assertEqual((m.LINE, m.LOOSE, m.SMALL, m.DEALS), (.01, .05, .15, 9999))
        self.assertEqual((m.FIRST, m.SECOND), (("ROUND_WHOLES", "NOT_THE_RULE", "OPEN"), (
            "TOGETHER", "TOGETHER_OR_BY_GOODS", "NOT_SEEN", "OPEN")))

    def test_the_quick_labels(self):
        """All tablets, then those not known before, then inside the goods, as far as the label needs it"""
        m = self.m
        for values, want in (((.01,), m.OPEN), ((.001, .05), m.OPEN), ((.001, .04, .01), m.BY_GOODS),
                             ((.001, .04, .001), m.TOGETHER)):
            left = iter(values)
            with mock.patch.object(m, "together", lambda *given, **more: {"p": next(left), "E": .3}):
                self.assertEqual(m.quick_labels([], [1], [1], {}, None)["second"], want)
            self.assertEqual(list(left), [])

    def test_every_outcome_has_one_label(self):
        """The conditions as the registration has them, on grids of outcomes: never two at once; OPEN is the rest."""
        m, seen, p = self.m, collections.Counter(), (.0001, .0099, .01, .0499, .05, .4, 1)
        for x, lists in itertools.product(p, range(20)):
            for tens in range(lists + 1):
                low = tens <= self.line.get(lists, -1)
                when = {m.ROUND_WHOLES: x < .01, m.NOT_THE_RULE: x >= .01 and low, m.OPEN: x >= .01 and not low}
                (want,) = [k for k, v in when.items() if v]
                self.assertEqual(m.first_label({"p": x, "lists": lists, "tens": tens}, self.line), want)
                seen["first", want] += 1
        for x, goods, rest, e in itertools.product(p, p, p, (-.3, 0, .1499, .15, .6, 1)):
            when = {m.TOGETHER: x < .01 and goods < .01 and rest < .05,
                    m.BY_GOODS: x < .01 and goods >= .01 and rest < .05, m.NOT_SEEN: x >= .01 and e < .15}
            want = [k for k, v in when.items() if v] or [m.OPEN]
            self.assertEqual(want, [m.second_label({"p": x, "E": e}, {"p": goods}, {"p": rest})], (x, goods, rest, e))
            seen["second", want[0]] += 1
        self.assertEqual(set(seen), {*(("first", k) for k in m.FIRST), *(("second", k) for k in m.SECOND)})

    def test_the_line_against_the_formula(self):
        """Lists of two amounts under ten. Of the 81 pairs of 1 to 9 one is of fives alone; of the other 80 eight add
        up to ten. A list that is part of a whole is one of nine pairs, one of them fives alone. So of the lists that
        count a share q adds up, and their number has the binomial distribution."""
        m, rounds = self.m, 20000
        whole, other = Fraction(8, 9), Fraction(80, 81)
        q = float((whole + other / 10) / (whole + other))
        line, both = m.line_of([["under 10"] * 2] * 14, random.Random(1), rounds), 0
        for n in range(1, 15):
            as_few = list(itertools.accumulate(math.comb(n, k) * q ** k * (1 - q) ** (n - k) for k in range(n + 1)))
            if min(abs(x - .05) for x in as_few) > .006:                       # clear of the luck of the draw
                self.assertEqual(line.get(n, -1), sum(x <= .05 for x in as_few) - 1, n)
                both += 1
        self.assertGreater(both, 8)

    # ------------------------------------------------------------------------------------------------ the sentences
    def outcome(self, one: str, two: str, **other) -> dict:
        """A report with these labels: made-up numbers"""
        count = lambda w, c, e, p: {"tablets": 62, "amounts": 186, "round": 90, "W": w, "C": c, "E": e, "p": p}
        x = {"s": 3, "n": 11, "c": 1.234, "p1": .0321, "w": .5678, "chance": .4912, "p2": .2345, **other}
        p = .0002 if two in (self.m.TOGETHER, self.m.BY_GOODS, self.m.STILL_OPEN) else x["p2"]
        return {"first": {"lists_that_pass": 19, "lists": x["n"], "tens": x["s"], "by_chance": x["c"], "p": x["p1"],
                          "label": one},
                "second": {"label": self.m.OPEN if two == self.m.STILL_OPEN else two,
                           "all": count(x["w"], x["chance"], .15, p), "inside_goods": count(.6, .5, .1, .0456),
                           "not_known_before": count(.5555, .4777, .15, .0789)}}

    def test_every_sentence_is_plain_prose(self):
        """All that the program can write: no word of the program, no gap, no pronoun of gender, not too long; the
        numbers of the outcome in each; ten or more where it is meant"""
        m = self.m
        longest = dict(s=10, n=19, c=12.34, p1=1, w=1, chance=.996, p2=1)
        second = (*m.SECOND, m.STILL_OPEN)
        for one, two, given in itertools.product(m.FIRST, second, ({}, longest)):
            d = self.outcome(one, two, **given)
            said = m.texts(d, self.known)
            self.assertEqual(list(said), ["first", "first_in_the_paper", "second", "second_in_the_paper"])
            for which, text in said.items():
                self.assertNotRegex(text.replace("KU-RO", "x"), r"[A-Z]{2,}|_|[{}<>\[\]]|  |\.\.|\bnan\b", which)
                self.assertNotRegex(text.lower(), r"\b(he|she|his|her|hers|him|himself|herself)\b")
                self.assertLessEqual(len(text.split()), 40 if "paper" in which else 160, (which, one, two, text))
                self.assertTrue(text.endswith(".") and "Linear A" in text, text)
            s, n, w, c = (d["first"]["tens"], d["first"]["lists"], d["second"]["all"]["W"], d["second"]["all"]["C"])
            for which in ("first", "first_in_the_paper"):
                self.assertRegex(said[which], rf"\bin {s} of {n}\b".replace("in", "[Ii]n", 1))
                self.assertIn("multiple of ten", said[which])
                self.assertIn(f"in {m.about(d['first']['by_chance'])}", said[which])
                self.assertIn("flocks of Knossos", said[which])
            for which in ("second", "second_in_the_paper"):
                self.assertRegex(said[which], rf"in {100 * w:.0f} of 100 cases")
                self.assertRegex(said[which], rf"(it is|by chance in) {100 * c:.0f}\b")
                self.assertIn("ten or more", said[which])
                self.assertIn("multiples of ten", said[which])
        self.assertEqual((set(m.FIRST_SENTENCES), set(m.FIRST_SHORT)), (set(m.FIRST), set(m.FIRST)))
        self.assertEqual((set(m.SECOND_SENTENCES), set(m.SECOND_SHORT)), (set(second), set(second)))

    def test_the_numbers_of_the_sentences(self):
        m, b = self.m, self.known["linear_b"]
        rows = {r["case"]: r for p in ("made_up", "second_b") for r in self.known[p]["rows"]}
        said = m.texts(self.outcome(m.NOT_THE_RULE, m.NOT_SEEN), self.known)
        flocks, other = b["the flocks of Knossos"], b["all other lists"]
        self.assertIn(f"on {flocks['tens']} of {flocks['lists']} tablets, by chance on {flocks['by_chance']:.0f}; in "
                      f"all lists of Knossos and Pylos but those of sheep at Knossos it is {other['tens']} of "
                      f"{other['lists']}, by chance {m.about(other['by_chance'])}.", said["first"])
        self.assertIn("In 3 of 11 lists of Linear A (one kind of goods on one side, undamaged, no fraction, no written "
                      "total, two irregular amounts or more) these add up to a multiple of ten. Dealt anew they do so "
                      "in 1.2, and as many or more come in 321 of 10,000 trials.", said["first"])
        self.assertIn("in 57 of 100 cases. Dealt anew among the tablets of each place, inside classes of size, it is "
                      "49, and as much or more comes in 2,345 of 10,000 trials (62 tablets, 186 amounts;", said[
                          "second"])
        kn, py = rows["Knossos without the flocks"], rows["Pylos"]
        two = rows["Pylos without both"]
        self.assertIn(f"At Knossos, without the flocks, it is {100 * kn['W']:.0f} and {100 * kn['C']:.0f}, at Pylos "
                      f"{100 * py['W']:.0f} and {100 * py['C']:.0f}, without two of its scribes "
                      f"{100 * two['W']:.0f} and {100 * two['C']:.0f}. ", said["second"])
        weak = rows["half of the tablets 75 of 100 tens, half 30"]["second"]["NOT_SEEN"]
        self.assertIn(f"would still come in {weak:.0f} of 100 archives", said["second"])
        goods = m.texts(self.outcome(m.OPEN, m.BY_GOODS), self.known)["second"]
        self.assertIn("also without the tablets known before. Dealt inside one kind of goods too, as much or more "
                      "comes in 456 of 10,000 trials, and under 100 was needed", goods)
        still = m.texts(self.outcome(m.OPEN, m.STILL_OPEN), self.known)
        self.assertIn("before it is 56 and 48, and as much or more comes in 789 of 10,000 trials, where under 500",
                      still["second"])
        self.assertIn("not surely without tablets known before", still["second_in_the_paper"])
        self.assertEqual([m.about(x) for x in (.04, 1.25, 9.94, 9.96, 12.4)], ["0.0", "1.2", "9.9", "10", "12"])
        self.assertEqual([m.shown(x) for x in (.15, .1499, .1451, -.004, -.123, 1)],
                         ["0.15", "0.1499", "0.145", "0.00", "\N{MINUS SIGN}0.12", "1.00"])

    # -------------------------------------------------------------------------------- the known cases: drawing by lot
    def test_drawn_by_lot(self):
        """Every last digit is drawn anew; tens and hundreds, breaks, fractions and which amounts of a tablet are the
        same stay; nothing of the record is left but what is read"""
        m, digits, small = self.m, collections.Counter(), set()
        text = "GRA 153 / GRA 153 / OLE 157 / KA ~38 1/2 / NI 7 / NI 7 / NI 3 / ~ / KU-RO 40"
        for seed in range(300):
            some = m.by_lot({"HT1a": {**m.record(text), "parsedInscription": text}, "HT1b": m.record("GRA 153"),
                             "HT2": m.record("GRA 153")}, random.Random(seed))
            self.assertIsInstance(some, m.ByLot)
            self.assertEqual(set(some["HT1a"]), {"site", "support", "transliteratedWords", "words"})
            a, b, c, d, e, f, g, h = (int(t) for t in some["HT1a"]["transliteratedWords"] if t.isdigit())
            self.assertEqual((a, a // 10, c // 10, d // 10, h // 10, e), (b, 15, 15, 3, 4, f))
            self.assertTrue(a != c and e != g and 0 < e < 10 and 0 < g < 10)
            self.assertIn(str(a), some["HT1b"]["transliteratedWords"])
            digits.update([a % 10, h % 10])
            small.add(e)
            keep = lambda x: [t for t in x["transliteratedWords"] if not t.isdigit()]
            self.assertEqual(keep(some["HT1a"]), keep(m.record(text)))
        self.assertEqual((set(digits), small), (set(range(10)), set(range(1, 10))))
        self.assertGreater(min(digits.values()), 30)                                  # each digit in some 60 of 600

    def test_a_made_up_list(self):
        """Sizes are kept; tens come as often as asked; a whole is one; fives are fives."""
        m, rng, sizes = self.m, random.Random(4), ["under 10", "10-19", "20-49", "50-99", "100+"]
        ten = five = 0
        for _ in range(2000):
            some = m.a_list(sizes, rng, .3)
            self.assertEqual([m.size_class(n) for n in some], sizes)
            ten += sum(n % 10 == 0 for n in some)
            whole = m.a_list(sizes, rng, .3, whole=True)
            self.assertEqual([m.size_class(n) for n in whole], sizes)
            self.assertTrue(sum(whole) % 10 == 0 or sum(n % 10 > 0 for n in whole) == 1)
            fives = m.a_list(sizes, rng, .3, five=True)
            self.assertFalse(any(n % 5 for n in fives))
            five += sum(n % 10 == 0 for n in fives)
        self.assertAlmostEqual(ten / 8000, .3, delta=.02)
        self.assertAlmostEqual(five / 8000, .5, delta=.02)

    def test_made_up_lists(self):
        """For the first question the tablets keep goods, breaks, sizes and fractions, and each kind of archive is what
        its name says."""
        m, sides, rng = self.m, self.sides, random.Random(3)
        new = lambda world, some=sides: m.made_up(some, world, world.kinds(rng), rng)
        form = lambda some: {k: (s.tablet, s.total, [(r.kind, r.goods, [(m.size_class(a.n), a.part, a.whole)
                                                                       for a in r.amounts if a.n]) for r in s.rows])
                             for k, s in some.items()}
        plain = {k: s for k, s in sides.items() if all(a.n for r in s.rows for a in r.amounts)}
        self.assertEqual(form(new(m.World(), plain)), form(plain))
        entries = lambda some, keep=lambda r: True: [a.n for s in some.values() for r in s.rows if r.kind == "entry"
                                                     and keep(r) for a in r.amounts if a.n > 9]
        share = lambda numbers: sum(n % 10 == 0 for n in numbers) / len(numbers)
        self.assertAlmostEqual(share(entries(new(m.World()))), .5, delta=.08)
        whole = m.lists_of(new(m.World(wholes=1)))
        self.assertTrue(all(sum(v) % 10 == 0 for n in whole.values() if (v := m.irregular(n))))
        beside = {k for k, s in sides.items() if any(r.kind == "lost" for r in s.rows)}
        sums = [(k in beside, sum(v) % 10 == 0) for _ in range(30) for (k, _), n in
                m.lists_of(new(m.World(wholes=1, lost=True))).items() if (v := m.irregular(n))]
        self.assertTrue(all(up for lost, up in sums if not lost))
        self.assertLess(statistics.mean(up for lost, up in sums if lost), .4)
        self.assertFalse(any(n % 5 for n in entries(new(m.World(fives=1)))))
        many = new(m.WORLDS["only the goods differ, those that we can read"])
        of = lambda goods: share(entries(many, lambda r: r.goods == goods))
        self.assertGreater(of("grain"), .5)
        self.assertLess(of("people"), .4)
        some, half = (len(m.lists_of(new(m.World(fractions=x)))) for x in (0, .5))
        self.assertLess(half, .8 * some)

    def test_made_up_tablets(self):
        """For the second question each tablet has as many different amounts of each size as in Linear A, of the same
        goods, and none twice; which of them are round is as the kind of archive says."""
        m, tablets, rng = self.m, self.m.tablets_of(self.sides), random.Random(3)
        new = lambda world: m.new_numbers(tablets, world, world.kinds(rng), rng)
        some = new(m.World())
        form = lambda marks: collections.Counter((x.size, x.place, x.goods) for x in marks)
        self.assertEqual({t: form(v) for t, v in some.items()}, {t: form(v) for t, v in tablets.items()})
        for v in some.values():
            self.assertEqual(len({x.number[0] for x in v}), len(v))
            self.assertTrue(all(x.round == (x.number[0] % 10 == 0) and x.size == m.size_class(x.number[0]) for x in v))
        e = lambda world: statistics.mean(m.together(list(new(world).values()), rng, 99)["E"] for _ in range(5))
        self.assertGreater(e(m.two_kinds(.5, .6, .95, .05)), .45)
        self.assertAlmostEqual(e(m.World()), 0, delta=.12)
        self.assertAlmostEqual(len(new(m.World(fractions=.5))), len(tablets) / 2, delta=16)

    def test_the_share_of_round_tablets(self):
        """A tablet and its kind are drawn again if a number comes twice, and round ones oftener: two of 10 to 19 are
        never both 10. As many round ones are left as the name of the row says."""
        m, tablets, rng = self.m, list(self.m.tablets_of(self.sides).values()), random.Random(5)
        for case, share, high in (
                ("half of the tablets round (85 of 100 tens), half not (25)", 1 / 2, .85), (m.WEAK, 1 / 2, .75),
                ("a third round (85), the others not (25)", 1 / 3, .85),
                ("a fifth of the tablets 95 of 100 tens, the others 40", 1 / 5, .95)):
            tablet, left = m.WORLDS[case].kinds(rng), []
            self.assertAlmostEqual(statistics.mean(tablet(False)("") == high for _ in range(4000)), share, delta=.03)
            for marks in tablets * 40:
                numbers = []
                while len(set(numbers)) < len(marks):
                    rate = tablet(True)("")
                    numbers = [m.drawn(x.size, rng, rate) for x in marks]
                left.append(rate == high)
            self.assertAlmostEqual(statistics.mean(left), share, delta=.05, msg=case)

    def test_some_rows_again(self):
        """Two rows of the known cases with few archives, from the tablets of the corpus that stands here"""
        m, before, tablets = self.m, self.m.seen_before(self.sides), self.m.tablets_of(self.sides)
        rows = {r["case"]: r for r in self.known["made_up"]["rows"]}

        def draw(world):
            def one(rng: random.Random) -> tuple:
                tablet = world.kinds(rng)
                some = m.new_numbers(tablets, world, tablet, rng)
                return (list(m.lists_of(m.made_up(self.sides, world, tablet, rng)).values()), list(some.values()),
                        [v for t, v in some.items() if t not in before])
            return one

        for name, second in ((m.NOTHING, m.NOT_SEEN), ("half of the tablets round (85 of 100 tens), half not (25)",
                                                       m.TOGETHER)):
            got = m.rates("a test, " + name, draw(m.WORLDS[name]), self.line, 10)
            self.assertEqual(list(got), list(rows[name]))
            self.assertAlmostEqual(got["W"], rows[name]["W"], delta=.07)
            self.assertGreater(got["second"][second], 30)
            self.assertLess(got["first"][m.ROUND_WHOLES], 20)

    # ---------------------------------------------------------------------------------- the known cases: Linear B
    def test_the_reader_of_linear_b(self):
        """Goods, breaks, smaller measures, erasures, words for totals, and rows that have lost their number"""
        m = self.m
        read = lambda *lines: m.entries_of_b([x.split() for x in lines])
        short = lambda e: (e["goods"], e["n"], len(e["parts"]), e["small"], e["broken"])
        yes, no = True, False                                            # goods, number, parts, small, broken
        for line, want in (
                ("ko-no-so / OVIS:m 80 OVIS:f 20 x o OVIS:m 5", [("sheep", n, 0, no, no) for n in (80, 20, 5)]),
                ("GRA 5 T 3 V 2", [("grain", 5, 2, no, no)]), ("OLE S 1", [("oil", 1, 0, yes, no)]),
                ("*146 28 RI M 28 KE M 8", [("cloth", 28, 0, no, no), ("RI", 28, 0, yes, no), ("KE", 8, 0, yes, no)]),
                ("VIR 12 [", [("people", 12, 0, no, yes)]), ("VIR ] 12", [("people", 12, 0, no, yes)]),
                ("GRA 5 T 3 [", [("grain", 5, 1, no, yes)]),
                ("GRA 5 [ T 3", [("grain", 5, 0, no, yes), ("grain", 3, 0, yes, no)]),
                ("\u27e6 VIR 9 \u27e7 VIR 7", [("people", 9, 0, no, yes), ("people", 7, 0, no, no)])):
            self.assertEqual([short(e) for e in read(line)[0]], want, line)
        for line, want in (("OVIS:m [", {"sheep"}), ("OVIS:m [ ] 5", set()), ("OVIS:m [ OVIS:f 5", {"sheep"}),
                           ("ko-no-so [", {None}), ("ko-no-so [ OVIS:m 5", set()), ("OVIS:m 5 [", set()),
                           ("GRA [ ko-no-so OLE 5", {"grain"}), ("[ ] 5", set())):
            self.assertEqual(read(line)[1], want, line)
        self.assertEqual(read("to-so VIR 12")[0][0]["words"], ["to-so"])

    def made_up_archives(self, folder: Path) -> dict:
        """A text in the form of linearb.xyz and search results in the form of DAMOS: flocks that add up to a hundred,
        tablets of round and of irregular amounts, armour and coast tablets"""
        rng, text, hits = random.Random(9), [], {"KN_D": [], "PY_A": []}
        series = [("KN", "Db", "OVIS:m {} OVIS:f {}")] * 60 + [("KN", "Fh", "OLE {} GRA {} VIN {}")] * 70 + [
            ("PY", s, "VIR {} MUL {} NI {}") for s in ("Aa", "Cn", "Sh", "An")] * 25
        for number, (site, name, form) in enumerate(series, 500):
            many, k = rng.random() < .5, form.count("{}")
            some = [10 * rng.randint(2, 9) if many else rng.choice((21, 32, 43, 54, 65, 76, 87)) for _ in range(k)]
            some = [n := rng.randint(51, 89), 100 - n] if name == "Db" else some
            label = f"{site} {name}({rng.randint(1, 9)}) {number}"
            tokens = form.format(*some).split() + ("GRA 7 GRA 5 GRA 12".split() if site == "KN" else [])
            text.append([str(number), {"label": label, "transliteratedWords": tokens}])
            for i, n in enumerate(t for t in tokens if t.isdigit()):
                hits["KN_D" if site == "KN" else "PY_A"].append({
                    "itemid": number, "itemheading": label, "wordtype": "number", "wordcontent": n, "pwid": i})
        file = folder / "LinearBInscriptions.js"
        file.write_text(f"var inscriptions = new Map(\n{json.dumps(text)[:-1]},]\n);", encoding="utf-8")
        for name, some in hits.items():
            (folder / f"{name}.json").write_text(json.dumps({"hits": some}), encoding="utf-8")
        return {"LINA_LINEARB_JS": str(file), "LINA_R772_DAMOS": str(folder)}

    def test_two_sources_of_linear_b(self):
        """Doubtful digits come from the second source if both have the same numbers."""
        m = self.m
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            words = lambda text: text.split(" ")
            (folder / "text.js").write_text("x = new Map([%s,]);" % ",".join(json.dumps([str(i), {
                "label": label, "transliteratedWords": words(text)}]) for i, (label, text) in enumerate((
                    ("KN Db(1) 500 (117)", "OVIS:m 73 OVIS:f 27"), ("KN Db(1) 501", "OVIS:m 80 OVIS:f 20"),
                    ("PY Aa 502", "to-so MUL 30 \n MUL 21 MUL 14"), ("MY Au 503", "VIR 30")))), encoding="utf-8")
            hit = lambda item, heading, i, word: {"itemid": item, "itemheading": heading, "wordtype": "number",
                                                  "pwid": i, "wordcontent": word}
            (folder / "KN_D.json").write_text(json.dumps({"hits": [
                hit(1, "KN Db(1) 500 (117)", 2, "2\u03237"), hit(1, "KN Db(1) 500 (117)", 1, "73"),
                hit(2, "KN Db(1) 501", 1, "8\u03230"), hit(2, "KN Db(1) 501", 2, "30")]}), encoding="utf-8")
            some = m.linear_b(folder / "text.js", folder)
        self.assertEqual([(d.site, d.series, d.number, d.total) for d in some], [
            ("KN", "Db", 500, False), ("KN", "Db", 501, False), ("PY", "Aa", 502, True)])
        self.assertEqual([[(a.n, a.whole) for _, a, _ in d.amounts] for d in some], [
            [(73, True), (27, False)], [(80, True), (20, True)], [(21, True), (14, True)]])
        self.assertEqual([(d.number, v) for d, _, v in m.lists_of_b(some)], [(501, [80, 20])])
        self.assertEqual([(d.number, [x.number[0] for x in v]) for d, v in m.tablets_of_b(some)],
                         [(501, [80, 20]), (502, [21, 14])])

    def test_samples_like_linear_a(self):
        """As many tablets, each as long as the one for which it stands, no tablet twice"""
        m, rng = self.m, random.Random(2)
        pool = [[(i, j) for j in range(n)] for i, n in enumerate([2] * 20 + [3] * 15 + [5] * 10 + [9] * 5)]
        shape = [(2, False)] * 9 + [(2, True)] * 3 + [(3, False)] * 5 + [(6, True)] * 2 + [(12, False)]
        for _ in range(50):
            some, unseen = m.like_linear_a(pool, shape, rng)
            self.assertEqual(sorted(map(len, some)), [2] * 12 + [3] * 5 + [6] * 2 + [9])
            self.assertEqual((len(unseen), len({v[0][0] for v in some})), (15, 20))
            for v in some:
                self.assertEqual([j for _, j in v], list(range(v[0][1], v[0][1] + len(v))))

    def test_the_known_cases_from_local_copies(self):
        """--known-case from end to end on made-up copies: all parts at once, then a row again with the same result"""
        m = self.m
        with tempfile.TemporaryDirectory() as name, contextlib.redirect_stdout(io.StringIO()):
            env, out = self.made_up_archives(Path(name)), Path(name) / "r773" / "known.json"
            with mock.patch.dict(os.environ, env), mock.patch.multiple(
                    m, FOLDER=out.parent, KNOWN_JSON=out, ROUNDS=400, DEALS=99, FEW=199, QUICK=99, rates=(
                        lambda case, draw, line, rates=m.rates: rates(case, draw, line, 3))):
                m.main(["--known-case"])
                first = out.read_bytes()
                m.main(["--known-case", "second_b:3", "first_b:1", "made_up:16"])
                self.assertEqual(out.read_bytes(), first)
        found = json.loads(first)
        self.assertEqual(list(found), list(self.known))
        for part in m.CASES:
            self.assertEqual([list(r) for r in found[part]["rows"]], [list(r) for r in self.known[part]["rows"]])
            self.assertEqual([r["case"] for r in found[part]["rows"]], [r["case"] for r in self.known[part]["rows"]])
        flocks = found["linear_b"]["the flocks of Knossos"]
        self.assertTrue(flocks["tens"] == flocks["lists"] > 40, flocks)
        self.assertEqual({r["case"]: r["first"]["ROUND_WHOLES"] for r in found["first_b"]["rows"]}[
            "the flocks of Knossos"], 100)

    def test_the_known_cases_say_what_they_need(self):
        before = self.m.KNOWN_JSON.read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            for given in ({}, {"LINA_R772_DAMOS": folder}, {"LINA_LINEARB_JS": folder},
                          {"LINA_LINEARB_JS": folder + "/no"}):
                env = {k: v for k, v in os.environ.items() if k not in ("LINA_R772_DAMOS", "LINA_LINEARB_JS")}
                with mock.patch.dict(os.environ, {**env, **given}, clear=True):
                    for asked in ([], ["second_b:1"], ["made_up", "shape"]):
                        with self.assertRaisesRegex(SystemExit, "R773: missing: .*Nothing was made") as told:
                            self.m.main(["--known-case", *asked])
                        for name in ("LINA_R772_DAMOS", "LINA_LINEARB_JS"):
                            there = Path(given.get(name, "nothing")).exists()
                            self.assertEqual(name in str(told.exception), not there)
        self.assertEqual(self.m.KNOWN_JSON.read_bytes(), before)

    def test_the_file_of_the_known_cases(self):
        """What it holds, and nothing of single tablets"""
        m, known = self.m, self.known
        self.assertEqual(list(known), ["linear_a", "line", "linear_b", *m.CASES])
        self.assertEqual([[r["case"] for r in known[p]["rows"]] for p in m.CASES], list(m.CASES.values()))
        for part in m.CASES:
            for r in known[part]["rows"]:
                self.assertGreaterEqual(r["samples"], 400)
                for which, labels in (("first", m.FIRST), ("second", m.SECOND)):
                    if which in r:
                        self.assertEqual(tuple(r[which]), labels)
                        self.assertAlmostEqual(sum(r[which].values()), 100, delta=.3)
                if "E" in r:
                    self.assertEqual(r["E"], sorted(r["E"]))
                lists_alone = part == "first_b" or part == "made_up" and (w := m.WORLDS[r["case"]]).wholes + w.fives > 0
                self.assertEqual(("first" in r, "second" in r), (part != "second_b", not lists_alone))
        left = known["linear_a"]
        self.assertEqual(list(left["lists_that_pass"]), list(m.RULES.values()))
        self.assertEqual((len(left["amounts_in_its_lists"]), sorted(left["lists_that_pass"].values())[::-1]),
                         (left["lists_that_pass"][m.RULES[m.MAIN]], list(left["lists_that_pass"].values())))
        self.assertEqual(m.as_json(known), m.KNOWN_JSON.read_text(encoding="utf-8"))
        self.assertNotRegex(m.KNOWN_JSON.read_text(encoding="utf-8"), r"\b(HT|KH|ZA|KN|PY) ?\(?[A-Z]?[a-z]?\)? ?\d")
        self.assertEqual((m.SAMPLES, m.QUICK, m.FEW, m.ROUNDS), (500, 499, 999, 100000))
        line = [self.line.get(n, -1) for n in range(1, left["lists_that_pass"][m.RULES[m.MAIN]] + 1)]
        self.assertEqual((line, line[:3]), (sorted(line), [-1] * 3))

    @real
    def test_what_is_left_of_linear_a(self):
        """The counts of lists, tablets and amounts in the known cases, from the corpus with every last digit by
        lot"""
        m, left = self.m, self.known["linear_a"]
        passed = {name: len(m.lists_of(self.sides, rule)) for rule, name in m.RULES.items()}
        self.assertEqual(passed, left["lists_that_pass"])
        size = lambda some: {"tablets": len(some), "amounts": sum(map(len, some.values()))}
        tablets, before = m.tablets_of(self.sides), m.seen_before(self.sides)
        self.assertEqual((size(tablets), size({t: v for t, v in tablets.items() if t not in before}),
                          size(m.tablets_of(self.sides, fractions=True))),
                         (left["second_count"], left["not_known_before"], left["with_fractions"]))

    # ----------------------------------------------------------------------------------------- the report of the run
    def test_the_report_by_another_way(self):
        """Every number of a report on tablets drawn by lot, counted again from the rows"""
        m, sides = self.m, self.sides
        with mock.patch.object(m, "SIDE_DEALS", 60):
            d = m.count_all(self.lot, self.line, deals=199)
        entries = [(name, s, r, a) for name, s in sides.items() for r in s.rows if r.kind == "entry"
                   for a in r.amounts]
        totals = {s.tablet for s in sides.values() if s.total}
        good = [(s.tablet, s.place, r.goods, a.n) for _, s, r, a in entries if a.n >= 10 and a.whole and not a.part]

        def w(keep=lambda *x: True, step: int = 10) -> tuple:
            """(tablets, amounts, W) of the different amounts that pass"""
            on = collections.defaultdict(set)
            for x in good:
                if keep(*x):
                    on[x[0]].add(x[3])
            some = [v for v in on.values() if len(v) > 1]
            alike = lambda a, b: (a % step == 0) == (b % step == 0)
            shares = [statistics.mean(alike(a, b) for b in v if b != a) for v in some for a in v]
            return len(some), len(shares), round(statistics.mean(shares), 6) if shares else 0

        short = lambda x: (x["tablets"], x["amounts"], round(x["W"], 6))
        many = {t for t, n in collections.Counter(t for t, _ in {(t, n) for t, _, _, n in good}).items() if n > 1}
        known = lambda t: t in totals or re.fullmatch(r"HT(11|31|37|86|95|118|123\+124|146)", t)
        y = d["second"]
        self.assertEqual((short(y["all"]), short(y["inside_goods"])), (w(), w()))
        self.assertNotEqual(y["all"]["C"], y["inside_goods"]["C"])
        self.assertEqual(short(y["not_known_before"]), w(lambda t, *_: not known(t)))
        beside = d["beside_the_second"]
        self.assertEqual({k: short(v) for k, v in beside.items() if "fractions" not in k}, {
            "without the tablets with KU-RO": w(lambda t, *_: t not in totals),
            "Haghia Triada alone": w(lambda t, place, *_: place == HT),
            "multiples of five instead of ten": w(step=5),
            "where no known sign stands": w(lambda t, p, goods, n: goods == "no known sign")})
        self.assertGreater(beside["with fractions, which are not round"]["amounts"], y["all"]["amounts"])
        left = {who: w(lambda t, *_: t not in some) for who, some in m.hands().items() if some & many}
        self.assertGreater(len(left), 20)
        for which in ("lowest", "highest"):
            x = d["each_hand_left_out"][which]
            hand, place, who = re.fullmatch(r"hand (\S+) \((.+); (.+)\)", x["without"]).groups()
            self.assertEqual(short(x), left[who, place, hand])
        self.assertLessEqual(d["each_hand_left_out"]["lowest"]["E"], d["each_hand_left_out"]["highest"]["E"])
        self.assertEqual(y["label"], m.second_label(y["all"], y["inside_goods"], y["not_known_before"]))
        # the sums, list by list
        by, torn = collections.defaultdict(list), collections.defaultdict(set)
        for name, s, r, a in entries:
            by[name, r.goods].append(a)
        for name, s in sides.items():
            torn[name] = {r.goods for r in s.rows if r.kind == "torn"}
        lists = {k: [a.n for a in v if a.n % 10] for k, v in by.items() if len(v) > 1 and max(a.n for a in v) >= 10
                 and all(a.whole and not a.part for a in v) and not known(sides[k[0]].tablet)
                 and not torn[k[0]] & {None, k[1]}}
        self.assertEqual(d["first"]["lists_that_pass"], len(lists))
        counted = {f"{side} ({goods})": v for (side, goods), v in lists.items()
                   if len(v) > 1 and any(n % 5 for n in v)}
        self.assertEqual((d["lists"], d["first"]["lists"], d["first"]["tens"]), (counted, len(counted), sum(
            sum(v) % 10 == 0 for v in counted.values())))
        self.assertEqual(d["first"]["label"], m.first_label(d["first"], self.line))
        self.assertEqual(list(d["beside_the_first"]), [m.RULES[0], m.RULES[1], m.RULES[3],
                                                       "a whole side, whatever the goods"])
        self.assertGreaterEqual(d["beside_the_first"][m.RULES[0]]["lists"], d["first"]["lists"])
        self.assertFalse({"label"} & {k for part in ("beside_the_first", "beside_the_second")
                                      for v in d[part].values() for k in v})             # no label for a side count
        on = {t: {n for x, _, _, n in good if x == t} for t in many}
        rounds = {t: [sum(n % 10 == 0 for n in v), len(v)] for t, v in on.items()}
        self.assertEqual(d["tablets"], {t: v for t, v in rounds.items() if v[1] > 2})
        # and the printed report says the same, the lists and tablets by name last
        d = {**d, "texts": m.texts(d, self.known)}
        lines = m.results_lines(d, self.known)
        text = "\n".join(lines)
        self.assertIn(f"on one tablet: {y['label']}\n", text)
        self.assertIn(f"of a list: {d['first']['label']}\n   a multiple of ten: {d['first']['tens']} of ", text)
        self.assertIn(f"   dealt inside size and place: W {100 * y['all']['W']:.0f}, C {100 * y['all']['C']:.0f}, E ",
                      text)
        for some in d["texts"].values():
            self.assertIn(some, lines)
        names = text.index("THE LISTS whose irregular amounts add up")
        for part in ("FIRST QUESTION", "SECOND QUESTION", "HOW OFTEN", "THE SENTENCES", "IN THE PAPER",
                     "BESIDE THE FIRST", "BESIDE THE SECOND"):
            self.assertLess(text.index(part), names)
        for name, v in counted.items():
            self.assertEqual(text.count(f"   {name}: {' + '.join(map(str, v))} = {sum(v)}"), 1)
        for t, (r, n) in d["tablets"].items():
            where = lines[-3 if 4 * r >= 3 * n else -2 if 3 * r <= n else -1]
            self.assertRegex(where, rf" {re.escape(t)} \({r} of {n}\)")

    def test_the_self_test(self):
        m = self.m
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(m.selftest(), out.getvalue())
        with mock.patch.object(m, "count_all", return_value=self.outcome(m.OPEN, m.OPEN)):                  # one wrong
            self.assertFalse(m.selftest(say=lambda line: None))

    # --------------------------------------------------------------------------------------- the refusals and the run
    def test_no_test_can_count_linear_a(self):
        self.assertNotEqual(self.m.CORPUS.resolve(), REAL_CORPUS)
        with self.assertRaisesRegex(AssertionError, "no test counts the amounts of Linear A"):
            self.m.count_all(dict.fromkeys(range(1001)), {}, registered=True)

    def test_the_program_refuses_the_real_corpus(self):
        """Without the word `registered` a corpus of its size is not read, whatever calls for it, unless by lot."""
        with self.assertRaisesRegex(SystemExit, "nobody counts how round .*nothing was counted"):
            self.read_as_it_is(dict.fromkeys(range(1001)))
        text = PROGRAM.read_text(encoding="utf-8")
        self.assertEqual((text.count("registered=True"), text.count("by_lot(json")), (1, 1))     # build, known_case
        self.assertEqual(text.count("CORPUS.read_text"), 2)

    def test_which_files_the_run_reads_and_writes(self):
        self.assertEqual(self.paths, (REAL_CORPUS, REPORT, RESULTS))
        self.assertIn(REAL_CORPUS.relative_to(ROOT).as_posix(), self.m.PINNED)

    def test_nothing_is_counted_without_an_argument(self):
        with mock.patch.multiple(self.m, build=mock.DEFAULT, known_case=mock.DEFAULT, count_all=mock.DEFAULT) as run:
            for argv in ([], ["--register"], ["registered"], ["--registered", "--selftest"], ["--known-case", "a"],
                         ["--known-case", "made_up:17"], ["--known-case", "shape:1"]):
                with self.assertRaisesRegex(SystemExit, "nothing was counted.*--registered"):
                    self.m.main(argv)
            self.assertFalse(any(x.called for x in run.values()))

    def test_the_run_stops_if_a_file_has_changed(self):
        m = self.m
        pins = {f: m.sha(ROOT / f) for f in m.PINNED}
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(m, "build", side_effect=AssertionError), \
                mock.patch.object(m, "OUT_JSON", Path(folder) / "report.json"):
            other = Path(folder) / "registration.md"
            with mock.patch.object(m, "REGISTRATION", other):
                with self.assertRaisesRegex(SystemExit, "registration is missing.*nothing was counted"):
                    m.main(["--registered"])
                for change in ({m.PINNED[1]: "0" * 64}, {m.PINNED[0]: None}, {m.PINNED[-1]: "f" * 64}):
                    kept = {f: h for f, h in {**pins, **change}.items() if h}
                    other.write_text("".join(f"| `{f}` | `{h}` |\n" for f, h in kept.items()), encoding="utf-8")
                    told = f"not the registered files: {re.escape(*change)}; nothing"
                    with self.assertRaisesRegex(SystemExit, told):
                        m.main(["--registered"])
                other.write_text("".join(f"| `{f}` | `{h}` |\n" for f, h in pins.items()), encoding="utf-8")
                with mock.patch.object(m, "selftest", return_value=False):
                    with self.assertRaisesRegex(SystemExit, "self-test failed; nothing was counted"):
                        m.main(["--registered"])

    def test_the_whole_run_on_tablets_drawn_by_lot(self):
        """--registered from end to end; the corpus is one whose last digits were drawn by lot, and the files go into
        a folder of their own. A second run is refused; a second count gives the same report."""
        m = self.m
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out:
            corpus, report, results = (Path(folder) / x for x in ("corpus.json", "report.json", "results.txt"))
            corpus.write_text(json.dumps(self.lot), encoding="utf-8")
            count = m.count_all
            with mock.patch.multiple(
                    m, CORPUS=corpus, OUT_JSON=report, OUT_RESULTS=results, SIDE_DEALS=20, selftest=lambda say: True,
                    count_all=lambda some, line, registered: count(m.ByLot(some), line, registered, 99),
                    pins=lambda: {f: m.sha(ROOT / f) for f in m.PINNED}):
                m.main(["--registered"])
                first = report.read_bytes(), results.read_bytes()
                with self.assertRaisesRegex(SystemExit, "the one run has been made.*nothing was counted"):
                    m.main(["--registered"])
                self.assertEqual((report.read_bytes(), results.read_bytes()), first)
                d, text = json.loads(first[0]), first[1].decode("utf-8")
                self.assertEqual(m.build(), d)
                self.assertEqual(d["corpus_sha256"], m.sha(corpus))
        self.assertEqual((d["round"], d["registered"]), ("r773", True))
        self.assertEqual(d["texts"], m.texts(d, self.known))
        self.assertEqual(text, "\n".join(m.results_lines(d, self.known)) + "\n")
        self.assertIn(text, out.getvalue())
        self.assertEqual(d["second"]["all"]["tablets"], len(m.tablets_of(self.sides)))

    # -------------------------------------------------------------------------------------------------------- the ban
    def test_the_ban(self):
        """Before the run the results say that there are none, and no file of the round holds a report or an amount of
        a tablet of Linear A. After it both are there, and the last test holds them against a second count."""
        text, files = RESULTS.read_text(encoding="utf-8"), {p.name for p in REPORT.parent.iterdir()}
        if REPORT.exists():
            self.assertTrue(text.startswith(NOT_RUN.split("\n")[0]) and "\nFIRST QUESTION, the sums" in text)
            return
        self.assertEqual((text, files), (NOT_RUN, {"README.md", "known_cases.json"}))
        for path in (self.m.REGISTRATION, REPORT.parent / "README.md", self.m.KNOWN_JSON):
            some = path.read_text(encoding="utf-8")
            for word in ("FIRST QUESTION, the sums of", "THE LISTS whose", "beside_the_first", "written_totals"):
                self.assertNotIn(word, some, path.name)

    def test_the_program_needs_nothing_else(self):
        """The standard library alone, no path of a machine, no line above 120 characters"""
        for path in (PROGRAM, Path(__file__)):
            text = path.read_text(encoding="utf-8")
            self.assertLessEqual(set(re.findall(r"^(?:import|from) (\w+)", text, re.M)), set(sys.stdlib_module_names))
            self.assertLessEqual(max(map(len, text.split("\n"))), 120, path.name)
            self.assertNotRegex(text, r"\b[A-Z]:[/\\]\w")

    # ------------------------------------------------------------------------------------------------ the registration
    def registration(self) -> str:
        return " ".join(self.m.REGISTRATION.read_text(encoding="utf-8").replace("\n> ", "\n").split())

    def test_the_hashes_in_the_registration(self):
        """All files until the run; after it those of the round, the corpus and the table of hands. The readers belong
        to other rounds and may grow: then the last test shows that they still give the same report."""
        m, pins = self.m, self.m.pins()
        self.assertEqual(set(m.PINNED), set(pins))
        self.assertEqual(set(pins), {
            "analysis/r773_round_wholes.py", "tests/test_r773_round_wholes.py", "reports/r773/known_cases.json",
            "data/corpus_2026_12_25/linear_a_2026_12_25.json", "reports/r772/hands.tsv",
            "analysis/r750_short_paper_numbers.py", "analysis/r755_counted_or_measured.py",
            "analysis/r490_decipherment_scorecard.py", "analysis/r747_headline_claims_reread.py"})
        some = [f for f in pins if not (REPORT.exists() and f in m.READERS)]
        self.assertEqual({f: m.sha(ROOT / f) for f in some}, {f: pins[f] for f in some})

    def test_the_tables_in_the_registration(self):
        """Line for line those that the program makes from the known cases"""
        m, lines = self.m, self.m.REGISTRATION.read_text(encoding="utf-8").split("\n")
        for some in (*(m.table_lines(self.known, which) for which in ("first", "second")), m.line_table(self.known)):
            at = lines.index(some[0])
            self.assertEqual(lines[at:at + len(some)], some)
            self.assertEqual((lines[at - 1], lines[at + len(some)]), ("", ""))
        self.assertLessEqual(len(lines), 331)
        self.assertLessEqual(max(len(x) for x in lines if not x.startswith("|")), 119)

    def test_the_sentences_in_the_registration(self):
        """Word for word those of the program; the numbers of the run stand as gaps, those of the known cases are
        filled in."""
        text, m = self.registration(), self.m
        gaps = {k: f"{{{k}}}" for k in "s n c p W C tablets amounts p_goods W_unseen C_unseen p_unseen".split()}
        say = lambda some: some.format(**{**m.quoted(self.known), **gaps}).strip()
        for some in (m.LONG_FIRST, m.LONG_SECOND):
            self.assertIn(f'"{say(some)}"', text)
        for longer, short in ((m.FIRST_SENTENCES, m.FIRST_SHORT), (m.SECOND_SENTENCES, m.SECOND_SHORT)):
            for name, some in longer.items():
                self.assertIn(f'**{name}:** "{say(some)}" Short: "{say(short[name])}"', text)
        for name, when in ((m.ROUND_WHOLES, "p < 0.01"),
                           (m.NOT_THE_RULE, "p ≥ 0.01, and s not above the line for so many lists (table below)"),
                           (m.TOGETHER, "p < 0.01 in both dealings, and p < 0.05 without the tablets known before"),
                           (m.BY_GOODS, "p < 0.01 in the first dealing alone, and p < 0.05 without the tablets known "
                                        "before"),
                           (m.NOT_SEEN, "p ≥ 0.01 in the first dealing, and E < 0.15"), (m.OPEN, "the rest")):
            self.assertIn(f"| {name} | {when} |", text)

    def test_the_numbers_in_the_registration(self):
        """Those in its text that come from the known cases"""
        text, m, left = self.registration(), self.m, self.known["linear_a"]
        rows = {(p, r["case"]): r for p in m.CASES for r in self.known[p]["rows"]}
        made = lambda case, which, label: f"{rows['made_up', case][which][label]:.0f}"
        passed, b = list(left["lists_that_pass"].values()), self.known["linear_b"]
        pylos = lambda case: f"{rows['second_b', case]['second'][m.TOGETHER]:.0f}"
        for phrase in (
                f"leaves {passed[0]} lists", f"leaves {passed[1]}", f"leaves **{passed[2]}**", f"leaves {passed[3]}",
                f"{left['second_count']['tablets']} tablets with {left['second_count']['amounts']} amounts",
                f"{left['not_known_before']['tablets']} tablets with {left['not_known_before']['amounts']} amounts",
                f"{left['of_the_main_rule_beside_a_lost_line']} of the {passed[2]} lists",
                *(f"{b[k]['tens']} of {b[k]['lists']}" for k in b),
                f"{pylos('Pylos')} of 100 samples", f"{pylos('Pylos without the armour tablets')} without the armour",
                f"{pylos('Pylos without the coast tablets')} without the coast",
                f"{pylos('Pylos without both')} without both"):
            self.assertIn(phrase, text)
        some = [r["first"] for (p, case), r in rows.items() if p == "made_up" and "second" in r and case != m.NOTHING]
        whole, no = ([r[label] for r in some] for label in (m.ROUND_WHOLES, m.NOT_THE_RULE))
        self.assertIn(f"in at most {max(whole):.0f} of 100 and NOT_THE_RULE in {min(no):.0f} to {max(no):.0f}.", text)
        half = "half of them are, but one beside a lost line is not complete"
        self.assertIn(f"in {made(half, 'first', m.NOT_THE_RULE)} of 100 instead of "
                      f"{made('half of the lists are', 'first', m.NOT_THE_RULE)}", text)

    def test_the_expectation_of_the_lead(self):
        """It names every label of both questions, and the cases of each are a hundred."""
        text = self.registration().partition("## The lead's expectation ")[2].partition(" ## ")[0]
        if "[LEAD]" in text:
            self.skipTest("the lead's expectation is still a gap in the registration")
        first, _, second = text.partition("Second question")
        for some, labels in ((first, self.m.FIRST), (second, self.m.SECOND)):
            found = {name: int(n) for name, n in re.findall(r"([A-Z]+(?:_[A-Z]+)*),? in (\d+)", some)}
            self.assertEqual((set(found), sum(found.values())), (set(labels), 100))

    # ------------------------------------------------------------------------------------------------- after the run
    @unittest.skipUnless(REPORT.exists(), "before the registered run")
    def test_a_fresh_count_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        # a report on another corpus, such as one by lot, is no leave to count this one
        self.assertEqual(report["corpus_sha256"], self.m.sha(REAL_CORPUS))
        m = load()                                                                # as it is, with the real corpus
        self.assertEqual(m.build(), report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(m.results_lines(report, self.known)) + "\n")


if __name__ == "__main__":
    unittest.main()
