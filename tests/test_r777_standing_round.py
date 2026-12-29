"""R777: do words of the accounts follow one circle? (analysis/r777_standing_round.py). The measures against all circles
one by one and on cases by hand, a fresh run against the committed report, the documents against the report, and that
the program cannot give the order of Linear A's words."""
import csv
import importlib.util
import itertools
import json
import math
import random
import re
import sys
import unittest
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r777_standing_round.py"
FOLDER = ROOT / "reports" / "r777"
RESULTS = ROOT / "analysis" / "r777_standing_round_results.txt"


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


def rounds(row, circle) -> int:
    """How often one has to go round the circle to meet the words of the row one after the other"""
    return sum(circle.index(b) < circle.index(a) for a, b in zip(row, (*row[1:], row[0])))


def on_all_circles(rows: list, words: int, cost) -> int:
    """The least sum of a cost of each row, over all circles of the words 0, 1, ..., one after the other"""
    return min(sum(cost(row, (0, *rest)) for row in rows) for rest in itertools.permutations(range(1, words)))


def aside(row, circle) -> int:
    """Entries of a row that must be set aside until it goes round the circle once, either way: 0, 1, or 2 for more"""
    once = lambda r: 1 in (rounds(r, circle), rounds(r[::-1], circle))
    return 0 if once(row) else 1 if any(once(row[:k] + row[k + 1:]) for k in range(len(row))) else 2


def cases(rows: list) -> list:
    """One case, as the program takes it: for each list an array (case, place)"""
    return [np.array([row]) for row in rows]


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r777_tested", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        sys.modules["r777_tested"] = cls.m
        spec.loader.exec_module(cls.m)
        cls.report = json.loads((FOLDER / "standing_round.json").read_text(encoding="utf-8"))


class TheRules(Base):
    def test_rings_and_ties(self):
        """n words have (n - 1)! / 2 rings if read either way, and a tie takes the right one by chance."""
        m, turned = self.m, lambda r, k, way: (r[k:] + r[:k])[::way]
        for n, rings in ((3, 1), (4, 3), (5, 12), (6, 60)):
            name = lambda r: min(turned(r, k, way) for k in range(n) for way in (1, -1))
            self.assertEqual(len({name(r) for r in itertools.permutations(range(n))}), rings)
            some = {"X": "abcdef"[:n] + "x", "Y": "abcdef"[:n] + "y", "Z": "xy"}
            self.assertEqual(m.by_hand(some), Fraction(1, rings))
            self.assertEqual(m.ties(some), [("X", "Y", list("abcdef"[:n]))] if n > 3 else [])
        # two ties at one list: a product; three that close are refused; a word on one list only does not count
        some = {"X": "abcdefg", "Y": "abcd", "Z": "cdefg", "W": "abc"}
        self.assertEqual([t[:2] for t in m.ties(some)], [("X", "Y"), ("X", "Z")])
        self.assertEqual(m.by_hand(some), Fraction(1, 3 * 12))
        with self.assertRaises(ValueError):
            m.by_hand({"X": "abcd", "Y": "abcd", "Z": "abcd"})
        self.assertEqual(m.by_hand({"X": "abc", "Y": "abc"}), 1)

    def test_what_can_test_a_circle(self):
        m = self.m
        some = {"X": "abcde", "Y": "abcdf", "Z": "aefg", "W": "gh"}
        self.assertEqual(m.bearing(some, 4), {"X": frozenset("abcd"), "Y": frozenset("abcd")})    # Z has three, so none
        self.assertEqual(m.bearing(some, 3), {"X": frozenset("abcde"), "Y": frozenset("abcdf"), "Z": frozenset("aef")})
        self.assertEqual(m.shape(m.bearing(some)), [4, 7, 15])                             # h stands on one list only
        # one list holds two groups together: they can be counted apart
        some = {"X": "abcdpqrs", "Y": "abcd", "Z": "pqrs"}
        self.assertEqual(sorted(sorted(p) for p in m.pieces(some)), [["X", "Y"], ["X", "Z"]])
        self.assertEqual({p["X"] for p in m.pieces(some)}, {frozenset("abcd"), frozenset("pqrs")})
        self.assertEqual(m.pieces({"X": "abc", "Y": "abc"}), [])

    def test_a_list_read_backwards(self):
        m, place = self.m, np.argsort([[2, 0, 4, 1, 3]], axis=1)                           # the circle 2 0 4 1 3
        for row, right in (((2, 0, 4, 1, 3), True), ((4, 1, 3, 2, 0), True), ((3, 1, 4, 0, 2), True),
                           ((1, 4, 0, 2), True), ((2, 4, 1), True), ((1, 4, 2), True), ((0, 2, 4, 1, 3), False),
                           ((0, 1, 4, 3), False)):
            self.assertEqual(bool(m.fits(np.array([row]), place)[0]), right, row)
        self.assertEqual(m.extra_rounds(cases([(0, 1, 2, 3), (0, 1, 2, 3)]))[0], 0)
        self.assertEqual(m.extra_rounds(cases([(0, 1, 2, 3), (3, 2, 1, 0)]))[0], 2)        # in one direction: two more
        self.assertEqual(m.set_aside(cases([(0, 1, 2, 3), (3, 2, 1, 0)]))[0], 0)                         # either way
        self.assertEqual(m.set_aside(cases([(0, 1, 2, 3), (1, 0, 2, 3)]))[0], 1)

    def test_against_all_circles_one_by_one(self):
        rnd, one_way, either = random.Random(777), set(), set()
        for _ in range(60):
            words = rnd.choice((5, 6))
            rows = [tuple(rnd.sample(range(words), rnd.randint(3, words))) for _ in range(rnd.randint(1, 4))]
            rows.append(tuple(rnd.sample(range(words), words)))
            got = int(self.m.extra_rounds(cases(rows))[0])
            self.assertEqual(got, on_all_circles(rows, words, lambda r, c: rounds(r, c) - 1), rows)
            one_way.add(got)
            some = [r for r in rows if len(r) > 3]
            if len(some) > 1:
                got = int(self.m.set_aside(cases(some))[0])
                self.assertEqual(got, min(2, on_all_circles(some, words, aside)), some)
                either.add(got)
        self.assertTrue(one_way >= {0, 1, 2, 3} and either == {0, 1, 2}, (one_way, either))
        with self.assertRaises(ValueError):
            self.m.set_aside(cases([(0, 1, 2, 3), (1, 2, 3, 4)]))                          # no list holds all words

    def sets(self) -> list:
        corpus = json.loads(self.m.CORPUS.read_text(encoding="utf-8"))
        rule, no_86 = self.m.lists(corpus), lambda some: {k: s for k, s in some.items() if k != "HT86"}
        return [self.m.their_sides(), self.m.their_sides(one_list=True), rule, no_86(rule),
                *(no_86(self.m.lists(corpus, joined=True, every_word=x)) for x in (False, True))]

    def test_one_circle_fits_if_all_ties_agree(self):
        """No general rule; tried for the sets that the program uses, on lists of which many nearly fit."""
        rnd = random.Random(778)
        for some in self.sets():
            linked, agree = self.m.ties(some), 0
            core = self.m.bearing(some, 4)
            words, pieces = sorted({w for s in core.values() for w in s}), self.m.pieces(some)
            for _ in range(80):
                circle, order = rnd.sample(words, len(words)), {}
                for k in core:
                    order[k] = [w for w in circle if w in core[k]][::rnd.choice((1, -1))]
                    if rnd.random() < .3:
                        rnd.shuffle(order[k])
                same = all(1 in (rounds(x, y), rounds(x[::-1], y)) for x, y in (
                    ([w for w in order[k] if w in common] for k in (a, b)) for a, b, common in linked))
                fit = sum(int(self.m.set_aside([r[None] for r in self.m.numbered(p, order)])[0]) for p in pieces) == 0
                self.assertEqual(same, fit)
                agree += same
            self.assertTrue(0 < agree < 80, agree)

    def test_a_hidden_circle(self):
        """Without a slip all lists fit; if they begin anywhere, not in a straight order; all out of place: chance."""
        m, rng, rows = self.m, np.random.RandomState(1), [np.arange(6), np.array([0, 2, 3, 5]), np.array([1, 2, 4, 5])]
        for straight in (False, True):
            orders = m.hidden(rows, 300, 0, rng, straight)
            self.assertEqual([o.shape for o in orders], [(300, 6), (300, 4), (300, 4)])
            self.assertTrue(all((np.sort(o, axis=1) == r).all() for o, r in zip(orders, rows)))
            self.assertFalse(m.extra_rounds(orders).any() or m.set_aside(orders).any())
            pairs = m.same_first(orders, rows)                                             # 6 + 6 + 1 pairs in common
            self.assertEqual((int(pairs.min()), int(pairs.max())) == (13, 13), straight)
        slips = m.extra_rounds(m.hidden(rows, 3000, .1, rng))
        self.assertTrue(0 < slips.mean() < m.extra_rounds(m.hidden(rows, 3000, 1, rng)).mean())
        for orders in (m.hidden(rows, 9000, 1, rng), m.shuffled(rows, 9000, rng)):
            self.assertAlmostEqual(np.mean(m.set_aside(orders) == 0), 1 / 9, delta=.02)

    def test_pairs_and_triples_by_hand(self):
        orders, rows = cases([(3, 1, 0, 2), (0, 1, 3)]), [np.arange(4), np.array([0, 1, 3])]
        self.assertEqual(self.m.same_first(orders, rows)[0], 0)                            # 0 1, 0 3, 1 3: all turned
        self.assertEqual(self.m.same_first(cases([(3, 1, 0, 2), (3, 0, 1)]), rows)[0], 2)
        self.assertEqual(self.m.alike(tuple("abcd"), tuple("bcda")), [4, 4])
        self.assertEqual(self.m.alike(tuple("abcd"), tuple("dcba")), [0, 4])
        self.assertEqual(self.m.alike(tuple("abcx"), tuple("bacy")), [0, 1])


class NothingOfTheOrder(Base):
    def corpus(self, *sides) -> dict:
        """A made-up tablet; every row a word (or two) and a one"""
        one = "\U00010107"
        return {f"HT999{name}": {"site": "Haghia Triada", "support": "Tablet", "parsedInscription": "",
                                 "transliteratedWords": [t for row in side for t in (*row.split(), "1", "\n")],
                                 "words": [t for row in side for t in (*["x"] * len(row.split()), one, "\n")]}
                for name, side in zip("ab", sides)}

    def test_the_lists_come_by_the_alphabet(self):
        m, rows = self.m, ["PA-RO", "TA-NU", "KI-SA DA-ME", "PA-RO", "KU-RO", "SI-TU["]
        want = {"HT999": ("KI-SA", "PA-RO", "TA-NU")}
        self.assertEqual(m.lists(self.corpus(rows[:3], [*rows[3:], "KI-SA"])), want)
        for some in itertools.permutations(rows):                                       # whatever the order, the same
            self.assertEqual(m.lists(self.corpus([*some], ["KI-SA"])), want)
        self.assertEqual(m.lists(self.corpus(rows), every_word=True), {"HT999": ("DA-ME", "KI-SA", "PA-RO", "TA-NU")})
        self.assertEqual(m.lists(self.corpus(["TE-KE", "TE-TU["]), joined=True), {"HT999": ("TE-KI", "TE-TU")})

    def test_the_real_ones_too(self):
        corpus = json.loads(self.m.CORPUS.read_text(encoding="utf-8"))
        for some in (self.m.lists(corpus), self.m.lists(corpus, joined=True, every_word=True), self.m.their_sides(),
                     self.m.their_sides(one_list=True)):
            self.assertTrue(all(list(s) == sorted(set(s)) for s in some.values()))
        for args in (["--registered"], ["--order"], ["--local", "x"]):
            with self.assertRaises(SystemExit):
                self.m.main(args)

    def test_their_sides(self):
        with (FOLDER / "faces.tsv").open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader((x for x in fh if not x.startswith("#")), delimiter="\t"))
        letters = [r["words"] for r in rows]
        self.assertEqual((len(rows), len(set("".join(letters))), sum(map(len, letters))), (14, 19, 53))
        self.assertTrue(all(list(x) == sorted(x) for x in letters))
        self.assertEqual([(r["side"], len(r["set_aside"])) for r in rows if r["set_aside"]], [("HT122a", 1)])
        self.assertLessEqual({r["side"] for r in rows}, set(json.loads(self.m.CORPUS.read_text(encoding="utf-8"))))


class TheReport(Base):
    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(self.m.build(self.report["linear_b"]), self.report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(self.report)) + "\n")

    def test_what_is_counted_agrees_with_what_is_exact(self):
        for name, x in self.report["either way"].items():
            exact = 100 * float(Fraction(x["a circle fits"]))
            error = math.sqrt(exact * (100 - exact) / self.m.ASIDE)
            self.assertAlmostEqual(x["counted"], exact, delta=4 * error, msg=name)
            self.assertEqual(x["a circle fits"], str(math.prod(
                (Fraction(2, math.factorial(n - 1)) for _, _, n in x["ties"]), start=Fraction(1))))


class TheDocuments(Base):
    def test_section_73(self):
        whole = lambda x: f"{x:.0f}" if x >= 1.5 else f"{x:.1f}"
        text, d = (ROOT / "docs" / "REEVALUATION_2026_09.md").read_text(encoding="utf-8"), self.report
        lines = text[text.index("## 73. "):].partition("*Nothing here gives a value to a sign or")[0].splitlines()
        section, ways, one, b = " ".join(" ".join(lines).split()), d["either way"], d["one direction"], d["linear_b"]
        for begins, name in (("fourteen sides", "their fourteen sides"), ("whole tablets", "tablets, by the rule"),
                             ("the same, HT 85a and 85b", "their sides, HT 85a and 85b as one list"),
                             ("the same with HT 86", "the same with HT 86"),
                             ("by the rule, with joined", "by the rule, with their spellings")):
            _, pairs, *numbers, _ = next(x for x in lines if x.startswith(f"| {begins}"))[2:].split(" |")
            told, x = set(), ways[name]
            for part in pairs.split(";"):
                names, _, many = part.partition(": ")
                told |= {(f"HT{a}", f"HT{b}", {"four": 4, "five": 5}[many.split()[0]])
                         for a, b in (sorted(p) for p in re.findall(r"(\d+[ab]?)/(\d+[ab]?)", names))}
            self.assertEqual(told, {(*sorted(t[:2]), t[2]) for t in x["ties"]}, name)
            self.assertEqual([n.strip() for n in numbers], [
                x["a circle fits"], whole(x["of 100"]), whole(x["one entry set aside"])], name)
        row = lambda x: "| " + " | ".join(map(str, x["told from chance"].values())) + " |"
        words, lists = ways["tablets, by the rule"]["words that come back"][1::-1]
        self.assertFalse(ways["tablets, by the rule"]["a flawless circle is seen"])           # "cannot show at all"
        persons, sites = b["triples of persons of Pylos alike"], b["towns of Pylos"]["one direction"]
        for part in (f"{self.m.ASIDE:,} times", f"{words} words on {lists} tablets", row(one), row(d["straight order"]),
                     f"in {one['no extra round']} of 100 shuffles", f"in {whole(one['one at most'])} of 100, and",
                     "at best its p is {:.2f}".format(ways["tablets, by the rule"]["of 100"] / 100),
                     "{} of {} pairs of towns".format(*b["pairs of towns in the same straight order"]),
                     "{} tablets with {} towns".format(*sites["what can test it"]),
                     "{} of {} triples".format(*persons["all"]), "{} of {} in a land".format(*persons["En/Eo"]),
                     "{} of {} in one roster".format(*persons["Es"]), "{} of {} in the lists".format(*persons["Jn"])):
            self.assertIn(part, section)
        self.assertTrue(sites["one circle fits"] and not b["lists of Knossos that can test a circle"])        # in words

    def test_the_other_documents(self):
        ways = self.report["either way"]
        low, high = (round(ways[k]["one entry set aside"]) for k in (
            "their sides, HT 85a and 85b as one list", "their fourteen sides"))
        self.assertIn(f"in {low} to {high} of 100 cases", flat("PAPER.md"))
        for name in ("STATE.md", "FINDINGS.md"):
            self.assertIn("R777", flat(name))


if __name__ == "__main__":
    unittest.main()
