"""R787: pieces, entries and the five kinds of line ends by hand, the rule for two numbers in a row, what does not
count, the widths, the made-up scribe with and without a lot, F under every habit of cutting, chance, q and its range,
the label on its lines, line ends left out, Linear B and printed lists in the same form, every sentence for every
outcome, the registered run in a made-up repository, the refusals, and the registration held against program, files and
known cases (analysis/r787_entry_and_line.py).

The ban: before the registered run nobody counts on Linear A where its lines end inside the entries. No test does. All
sides here are made up; the corpus of Linear A is opened for its hash alone. Local files are not needed."""
import contextlib
import datetime
import importlib.util
import io
import itertools
import json
import math
import os
import random
import re
import shutil
import statistics
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(os.environ.get("LINA_ROOT") or Path(__file__).resolve().parents[1])
PROGRAM = Path(os.environ.get("LINA_R787_PROGRAM") or ROOT / "analysis" / "r787_entry_and_line.py")
REGISTRATION = Path(os.environ.get("LINA_R787_TEXT") or ROOT / "docs" / "R787_ENTRY_AND_LINE_REGISTRATION.md")
CORPUS = "data/corpus_2026_12_25/linear_a_2026_12_25.json"
LOST, DIVIDER, HALF, WINE = "\U0001076b", "\U00010101", "\U00010746", "\U0001064d"
HANDS = 78, 22                                             # tablets with a hand in Militello's list, and how many hands
NEVER, ALWAYS = (0.0, 0.0), (1.0, 1.0)


def load(path: Path = PROGRAM, name: str = "t787"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def glyphs(text: str) -> str:
    """'KU-RO' as two signs, '35' as thirty and five, 'VIN' as one sign, '/' half, '.' divider, '#' a lost sign"""
    if text in ("/", ".", "#", "\n", "VIN"):
        return {"/": HALF, ".": DIVIDER, "#": LOST, "\n": "\n", "VIN": WINE}[text]
    if text.isdigit():
        places = zip(reversed(range(len(text))), text)
        return "".join(chr(0x10107 + 9 * p + int(d) - 1) for p, d in places if d != "0")
    return "".join(chr(0x10600 + sum(map(ord, x)) % 60) for x in text.split("-"))


def record(words: str, clay: list, site: str = "Haghia Triada") -> dict:
    """A side from its tokens, set apart by spaces ('%' the editors' end of an entry), and the lines of the clay, each
    with the signs as they stand there: 'DA-KU' two signs, '30' one sign"""
    tokens, names = words.replace("%", "\n").split(" "), {".": DIVIDER, "#": LOST, "/": "1/2"}
    return {"words": [*map(glyphs, tokens)], "transliteratedWords": [names.get(x, x) for x in tokens],
            "transcription": "\n".join(" ".join(map(glyphs, x.split())) for x in clay), "site": site,
            "support": "Tablet"}


class EntryAndLine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()
        cls.known = json.loads(cls.m.KNOWN_JSON.read_text(encoding="utf-8"))

    def side(self, words: str, clay: list, **how):
        return self.m.side("T1a", record(words, clay), **how)

    def kinds(self, words: str, clay: list) -> str:
        s = self.side(words, clay)
        return "".join(self.m.kind(s, k) for k in sorted(s.ends))

    # ------------------------------------------------------------------------------------ pieces, entries, line ends
    def test_pieces_and_entries(self):
        """Dividers, breaks and the editors' ends are no pieces; whole number and fraction are one; an entry ends after
        an amount"""
        s = self.side("DA-KU . VIN # 35 / % KU-RO 2 %", ["DA-KU VIN 30 5 / KU-RO 2"])
        self.assertEqual(s.pieces, [(0, False), (2, False), (3, True), (6, False), (8, True)])
        self.assertEqual((s.tablet, s.entry), ("T1", [0] * 6 + [6] * 3))
        self.assertEqual((s.until, s.size), ([6] * 6 + [9] * 3, [3] * 6 + [2] * 3))
        self.assertEqual(s.first, [True, True, False, False, False, False, True, True, False])
        self.assertEqual(s.counts, [False] * 4 + [True] * 5)                    # from the first number to the last one
        self.assertEqual(s.heads, {6})                                                           # KU-RO is a total

    def test_the_five_kinds(self):
        """One line end of each kind"""
        self.assertEqual(self.kinds("DA 1 DA-KU 1 RE VIN 1 RE VIN 30 RE 12 RE 1", [
            "DA 1", "DA", "KU 1 RE", "VIN 1 RE VIN", "30 RE 10", "2 RE 1"]), "Nfsac")

    def test_what_does_not_count(self):
        """Before the first number, after the last one, beside a break, over a line that is lost; a divider at the edge
        is passed over"""
        self.assertEqual(self.kinds("DA-KU RE 1 RE 1 RE 1 DA-KU", [
            "DA-KU", "RE 1", "RE 1", "RE 1", "DA", "KU"]), "NN")
        self.assertEqual(self.kinds("DA 1 RE # 1 RE 1", ["DA 1", "RE #", "1 RE 1"]), "N")
        self.assertEqual(self.kinds("DA 1 RE 1 RE 1", ["DA 1", "# RE 1", "RE 1"]), "N")
        self.assertEqual(self.kinds("DA 1 RE 1 RE 1", ["DA 1", "", "RE 1 RE", "1"]), "a")
        self.assertEqual(self.kinds("DA 1 . RE 1", ["DA 1 .", "RE 1"]), "N")

    def test_two_numbers_in_a_row(self):
        """The second belongs to the first if it can go on from it; so a number that runs over a line end is cut"""
        for words, clay, want in (
                ("DA 35 RE 1", ["DA 30", "5 RE 1"], "c"), ("DA 30 5 RE 1", ["DA 30", "5 RE 1"], "c"),
                ("DA 30 % 5 RE 1", ["DA 30", "5 RE 1"], "c"), ("DA 5 / RE 1", ["DA 5", "/ RE 1"], "c"),
                ("DA 5 30 RE 1", ["DA 5", "30 RE 1"], "N"), ("DA 5 7 RE 1", ["DA 5", "7 RE 1"], "N"),
                ("DA 5 / 7 RE 1", ["DA 5 /", "7 RE 1"], "N"), ("DA / / RE 1", ["DA /", "/ RE 1"], "c"),
                ("DA 400 52 / RE 1", ["DA 400", "50 2 / RE 1"], "c")):
            self.assertEqual(self.kinds(words, clay), want, words)

    def test_headings(self):
        """What the editors print apart without a number: the places before and behind it, for a count beside"""
        for words in ("DA 1 % KI-RO % RE 1 % PA 1", "DA 1 % PA-DE . % RE 1 % PA 1"):
            self.assertEqual(self.side(words, [words.replace("%", "").replace(".", "")]).heads, {2, 4})

    def test_lines_and_tokens_that_differ(self):
        """A sign that only one of the two fields has: the line end beside it is not used, the others are"""
        self.assertEqual(self.kinds("DA 1 RE 1 PA 1 RE 1", ["DA 1", "RE 1 KU", "PA 1", "RE 1"]), "NN")
        self.assertEqual(self.kinds("DA 1 RE-KU 1 PA 1", ["DA 1", "RE-DE 1", "PA 1"]), "NN")      # another reading
        s = self.side("DA 1 RE 1 PA 1", ["DA 1", "RE 1", "PA 1"])
        self.assertEqual((s.ends, s.at_line, s.lines), ([2, 4], {2: 1, 4: 2}, 3))
        s = self.side("DA 1 RE 1 PA 1", ["DA 1", "RE KU KU 1", "PA 1"])             # a line is as wide as what it holds
        self.assertEqual([round(x, 3) for x in s.widths], [1.525, 3.525, 1.525])
        self.assertEqual(self.m.fullest(s), [3.75])                                # rounded up, so that this line fits
        self.assertEqual(self.m.fullest(self.m.copy(s, longest=3.5)), [3.5])

    def test_an_entry_as_wide_as_the_longest_line_fits(self):
        """A scribe with q = 1 and even lines keeps it whole there, and would not on a line that is a little narrower"""
        s, rng = self.side("DA 1 RE-KU-RO 7 PA 1", ["DA 1", "RE-KU-RO 7", "PA 1"]), random.Random(1)
        self.assertEqual((round(s.longest, 3), self.m.fullest(s)), (4.175, [4.25]))
        lines = [self.m.write(s, wide, 1.0, rng, NEVER, 1e-9) for wide in (*self.m.fullest(s), 4)]
        self.assertEqual(lines, [[2, 6], [2, 5]])

    def test_the_widths(self):
        """Signs of a word, goods, units and tens by their strokes, hundreds, fractions behind a number and a sign"""
        s = self.side("DA-KU-RO VIN 137 / RE / 1", ["DA-KU-RO VIN 100 30 7 / RE / 1"])
        steps = [round(b - a, 3) for a, b in itertools.pairwise(s.x)]
        self.assertEqual(steps, [1.0, 0.95, 0.95, 1.1, 0.8, 0.975, 1.275, 0.65, 1.0, 0.8, 0.525])
        self.assertEqual((s.longest, s.widths), (s.x[-1], [s.x[-1]]))
        self.assertEqual(self.side("DA-KU 31", ["DA-KU 30 1"], even=True).x, [0, 1, 2, 3, 4])

    # --------------------------------------------------------------------------------------------- the made-up scribe
    def test_the_scribe_by_hand(self):
        """Nine signs of width one in three entries, no spread: careless, with whole entries moved, and the other
        habits"""
        s, rng = self.side("DA-KU 1 DA-KU 1 DA-KU 1", ["DA-KU 1 DA-KU 1 DA-KU 1"], even=True), random.Random(1)
        write = lambda wide, q, cut, s=s, **how: self.m.write(s, wide, q, rng, cut, 1e-9, **how)
        self.assertEqual(write(4.5, 0.0, NEVER), [3, 6])
        self.assertEqual(write(4.5, 0.0, ALWAYS), [4, 8])
        self.assertEqual(write(5.5, 0.0, ALWAYS), [5])                                           # the amount is pushed
        self.assertEqual(write(5.5, 1.0, ALWAYS), [3, 6])                                       # its entry goes with it
        self.assertEqual(write(2.5, 1.0, ALWAYS), [2, 4, 6, 8])                # no entry fits on a line: none is moved
        self.assertEqual(write(5.5, 0.0, NEVER, squeeze=1.0), [6])                                # it is squeezed in
        self.assertEqual(write(5.5, 0.0, NEVER, along=True), [3, 6])                       # the word before it goes too
        self.assertEqual(write(5.5, 0.0, NEVER, hold=True), [4])                              # the word is cut for it
        self.assertEqual(write(20, 0.0, NEVER, self.m.copy(s, heads={6}), turn=True), [6])

    def test_reckoned_and_by_lot(self):
        """What reckon() expects is the mean of many lots, for every habit it knows"""
        row = "DA-KU-RE 12 VIN 5 KU-PA-DA-RO 3 RE-DI VIN 31 / DA 2 PA-DE-KU 20 RE 4 DI-NA-U 1 KU-RO 78 /"
        clay = row.replace("12", "10 2").replace("31", "30 1").replace("78", "70 8")
        s, rng = self.side(row, [clay]), random.Random(5)
        for q, cut, spread, wide in ((0.0, (0.5, 0.5), 0.15, 6), (0.0, (0.9, 0.1), 0.3, 4.5),
                                     (0.4, (0.3, 0.8), 0.15, 7), (1.0, (0.5, 0.5), 0.05, 6.5),
                                     (1.0, (0.5, 0.5), 0.1, 3)):                # here most entries fit on no line
            ends, first = self.m.reckon(s, wide, q, cut, spread)
            lots = [[k for k in self.m.write(s, wide, q, rng, cut, spread) if s.counts[k]] for _ in range(4000)]
            self.assertAlmostEqual(statistics.mean(map(len, lots)), ends, delta=0.06)
            self.assertAlmostEqual(statistics.mean(sum(s.first[k] for k in x) for x in lots), first, delta=0.06)

    def test_f_does_not_move_with_the_cuts(self):
        """On a hundred made-up tablets F0 stays within two points whatever is cut, and F rises with q"""
        some = self.m.sides(self.m.made_up(0.0, 3))
        level = [self.m.level(some, cut=cut) for cut in (NEVER, (0.5, 0.5), (1.0, 0.0), (0.0, 1.0), ALWAYS)]
        self.assertLess(max(level) - min(level), 0.02)
        for s in some[:10]:
            self.assertTrue(all(a <= b + 0.02 for a, b in itertools.pairwise(self.m.expected(s, self.m.fullest(s)))))

    # -------------------------------------------------------------------------------------------- the count, the label
    def test_chance_and_q(self):
        want = sum(math.comb(10, k) for k in range(7, 11)) / 1024
        self.assertAlmostEqual(self.m.chance(7, [0.5] * 10), want, 12)
        each = (0.1, 0.9, 0.5)
        want = sum(math.prod(p if x else 1 - p for p, x in zip(each, some))
                   for some in itertools.product((0, 1), repeat=3) if sum(some) >= 2)
        self.assertAlmostEqual(self.m.chance(2, each), want, 12)
        of = [10, 20, 30, 35, 40]
        self.assertEqual([self.m.q_of(x, of) for x in (5, 10, 15, 30, 32.5, 40, 50)], [0, 0, 0.125, 0.5, 0.625, 1, 1])

    def test_the_label_on_its_lines(self):
        d = {"p": 0.001, "p of so few": 0.999, "low": 0.3, "high": 0.6, "W": 0.7, "F0": 0.5, "first pieces cut": 0.2}
        none = {"p": 0.995, "low": 0.0, "high": 0.1}
        for other, want in (({}, "KEPT_WHOLE"), ({"low": 0.25}, "OPEN"), ({"p": 0.01}, "OPEN"), ({"W": 0.5}, "OPEN"),
                            ({"first pieces cut": 0.201}, "OPEN"),
                            ({"low": 0.0, "high": 0.2499}, "CARELESS"), ({"low": 0.0, "high": 0.25}, "OPEN"),
                            (none | {"p of so few": 0.0101}, "CARELESS"), (none | {"p of so few": 0.0099}, "PARTED")):
            self.assertEqual(self.m.label(d | other), want, other)

    def test_the_count_by_hand(self):
        """Two tablets of one row each; F, W and the kinds as counted by eye"""
        words = "DA-KU 1 DA-KU 1 DA-KU 1"
        some = self.m.sides({"T1a": record(words, ["DA-KU 1", "DA", "KU 1 DA-KU", "1"]),
                             "T2": record(words, ["DA-KU 1", "DA-KU 1", "DA-KU 1"])})
        d = self.m.count(some, random.Random(1), 99)
        self.assertEqual((d["line ends"], d["tablets"], d["lots"], d["sides"], d["F"], d["W"]), (5, 2, 2, 2, 0.8, 0.6))
        self.assertEqual(d["first pieces cut"], 0.2)
        self.assertEqual([d.get(k, 0) for k in self.m.KINDS.values()], [3, 1, 0, 1, 0])
        each = [self.m.expected(s, self.m.fullest(s))[0] for s in some for _ in s.ends]
        self.assertAlmostEqual(d["F0"], sum(each) / 5, 12)
        self.assertAlmostEqual(d["p"], self.m.chance(4, each), 12)
        self.assertAlmostEqual(d["p of so few"], 1 - math.prod(each), 12)                        # all but five of five
        self.assertTrue(d["low"] <= d["q"] <= d["high"])
        less = self.m.count(some, random.Random(1), 99, leave=lambda s, k: s.name == "T2")
        self.assertEqual((less["line ends"], less["sides"]), (3, 1))
        self.assertEqual(self.m.count([], random.Random(1), 9), {"line ends": 0})
        words_alone = self.m.count(some, random.Random(1), 9, leave=self.m.at_an_amount)             # the second count
        self.assertEqual((words_alone["line ends"], words_alone["F"]), (4, 1.0))
        self.assertEqual(self.m.both(some, random.Random(1), 9)["p without the amounts"], words_alone["p"])

    def test_other_widths_and_other_readings(self):
        """A made-up scribe may write signs of other widths than we think (the lines follow these), and amounts may be
        misread (the entries follow the reader); we count with our widths"""
        m, corpus = self.m, self.m.made_up(0.0, 13, 20)
        some, even = m.sides(corpus), m.sides(corpus, even=True)
        poor = [m.misread(s, 0.5, random.Random(1)) for s in some]
        a, b, c = (m.world(some, random.Random(2), **how) for how in ({}, {"as_": even}, {"read": poor}))
        self.assertNotEqual([s.ends for s in a], [s.ends for s in b])
        self.assertEqual([s.x for s in b], [s.x for s in some])
        self.assertEqual([s.first for s in c], [s.first for s in poor])
        self.assertNotEqual([s.first for s in c], [s.first for s in some])

    def test_hands_are_drawn_whole(self):
        """Tablets of one hand are one lot; a tablet without a hand is its own; the estimate does not change by it"""
        m, corpus = self.m, self.m.made_up(0.5, 11, 40)
        one, all_ = m.sides(corpus), m.sides(corpus, {f"T{i}": f"hand {i % 3}" for i in range(1, 31)})
        self.assertEqual(([s.lot for s in one], len({s.lot for s in all_})), ([s.tablet for s in one], 13))
        a, b = (m.count(x, random.Random(1), 499) for x in (one, all_))
        self.assertEqual((a["lots"], b["lots"], a["tablets"], b["tablets"]), (40, 13, 40, 40))
        self.assertEqual([a[k] for k in ("F", "F0", "q", "p")], [b[k] for k in ("F", "F0", "q", "p")])
        self.assertNotEqual((a["low"], a["high"]), (b["low"], b["high"]))
        of = m.hands()
        self.assertTrue(all(re.fullmatch(r"HT\d+.*", k) and re.fullmatch(r"hand \d+", v) for k, v in of.items()))
        self.assertEqual((len(of), len({*of.values()}), of["HT13"], "HT6" in of), (HANDS[0], HANDS[1], "hand 8", False))

    def test_a_form_that_parts_entries(self):
        """Every amount on a line of its own behind its words, as on the tablets Ab of Pylos: PARTED, not careless"""
        corpus = self.m.made_up(0.0, 12)
        for r in corpus.values():
            clay = "".join("\n" * self.m.number(x[0]) + x for x in r["words"] if x != "\n")
            r["transcription"] = clay
        d = self.m.count(self.m.sides(corpus), random.Random(1), 199)
        self.assertEqual((d["label"], d["q"]), ("PARTED", 0))
        self.assertLess(d["p of so few"], 1e-6)

    def test_known_scribes(self):
        """A hundred made-up tablets by scribes with q = 0, 0.5 and 1, read and counted from end to end"""
        for q, seed, want in ((0.0, 1, "CARELESS"), (0.5, 2, "KEPT_WHOLE"), (1.0, 3, "KEPT_WHOLE")):
            d = self.m.count(self.m.sides(self.m.made_up(q, seed)), random.Random(1), 999)
            self.assertEqual(d["label"], want, q)
            self.assertAlmostEqual(d["q"], q, delta=0.1)

    def test_made_up_lines_are_read_as_written(self):
        """The reader finds every line end that the made-up scribe has made in the list"""
        corpus = self.m.made_up(0.3, 9, 30)
        for s in self.m.sides(corpus):
            cuts = [*itertools.accumulate(map(len, corpus[s.name]["transcription"].split("\n")[:-1]))]
            self.assertEqual(s.ends, [k for k in cuts if s.counts[k]])

    def test_a_misread_amount(self):
        """An amount that is taken for something else ends no entry any more"""
        s, rng = self.side("DA 1 RE 1 PA 1 KU 1", ["DA 1", "RE 1", "PA 1", "KU 1"]), random.Random(1)
        self.assertEqual("".join(self.m.kind(s, k) for k in s.ends), "NNN")
        none = self.m.misread(s, 1.0, rng)
        self.assertEqual((any(none.amount), any(none.counts)), (False, False))
        self.assertEqual(self.m.misread(s, 0.0, rng).pieces, s.pieces)

    # ------------------------------------------------------------------------------ Linear B, books, the known cases
    def test_linear_b_in_the_same_form(self):
        """Syllables, goods, measures with their numbers, breaks, an amount over a line end"""
        r = self.m.in_the_form_of_linear_a([
            ["a-ko-ra", "GRA", "12", "T", "3", "[", "]"], ["vac."], ["ke-re", "35"],
            ["V", "2", "pa-ro", "/", "OLE+A"], ["1"]], "Pylos")
        self.assertEqual([len(x) for x in r["words"]], [3, 1, 4, 1, 1, 2, 4, 2, 1, 1])
        s = self.m.side("x", r)
        self.assertEqual([x for _, x in s.pieces], [False, False, True, False, True, False, False, True])
        self.assertEqual([self.m.kind(s, k) for k in s.ends], ["c", "a"])                   # 35 V 2 is one amount, cut
        self.assertEqual(self.m.signs_of("10305"), glyphs("10000") + glyphs("300") + glyphs("5"))
        self.assertEqual(self.m.signs_of("0"), "")
        self.assertRaisesRegex(SystemExit, "must name a file", self.m.local, "LINA_R787_NOTHING", "a file")

    def test_printed_lists(self):
        """A list that runs on in a book: one line end cuts a word, one parts a number from its words; the row begins
        with the line, the words before the list do not count"""
        text = ("Di queste greggi si contano nei magazzini del palazzo anche i capi che nessuno\n"
                "ha mai visto: ovini in gran numero 12, caprini 24, suini di razza 7, bovini ma-\n"
                "schi 9, asini del palazzo di sotto 14, cavalli 3, oche e anatre e tante galline\n"
                "15, piccioni 22, conigli 8, api in arnie di terracotta 31, pesci di mare poco 4\n"
                "e di fiume 5.\n")
        with tempfile.TemporaryDirectory() as name, mock.patch.dict(os.environ, {"LINA_R787_BOOKS": name}):
            Path(name, "a.txt").write_text(text, encoding="utf-8")
            some = self.m.printed()
        self.assertEqual([[self.m.kind(s, k) for k in s.ends] for s in some], [["c", "a"]])
        self.assertEqual(round(some[0].longest * 4), 79)
        self.assertEqual(some[0].counts.index(True), len("ha mai visto: ovini in gran numero 12, caprini 2"))

    def test_cut_down(self):
        """As many sides and line ends as asked for, each side a tablet of its own"""
        few = self.m.cut_down(self.m.sides(self.m.made_up(1.0, 4, 20)), [1, 2, 3, 3], random.Random(1))
        self.assertEqual(([len(s.ends) for s in few], [s.tablet for s in few]), ([1, 2, 3, 3], [0, 1, 2, 3]))

    def test_the_file_of_the_known_cases(self):
        """Every part is there, rates add up to 100, labels are those of the rule; the level of chance hardly moves;
        nobody who is careless is called careful, but for two habits that keep amounts beside what they count, and of
        these the second count says so"""
        m, known = self.m, self.known
        self.assertEqual([*known], [*m.PARTS, m.REVIEW])
        cut = [x for k in m.ARCHIVES.values() for a, x in known[k].items() if a != "whole"]
        for x in [known[k] for k in m.STATES] + cut:
            self.assertAlmostEqual(sum(x[k] for k in m.LABELS), 100, delta=0.21)
        self.assertEqual({known[k]["sets"] for k in m.STATES}, {m.WORLDS})
        for k in (*m.ARCHIVES.values(), m.PRINTED):
            x = known[k].get("whole", known[k])
            self.assertEqual(x["label"], m.label(x), k)
            self.assertEqual(x["label"], "CARELESS" if k == m.PRINTED else "KEPT_WHOLE", k)
        self.assertEqual((known[m.AB]["label"], m.label(known[m.AB])), ("PARTED",) * 2)
        self.assertEqual(m.as_json(known), m.KNOWN_JSON.read_text(encoding="utf-8"))                 # as it is written
        level = {k: x for k, x in known[m.LEVELS].items() if isinstance(x, float) and k != m.BETWEEN}
        main, even = level["lines as wide as the longest of the side"], level.pop("every sign as wide as any other")
        self.assertLess(max(level.values()) - min(level.values()), 0.03)                      # the stop rule asks 0.05
        self.assertLess(abs(main - even), 0.05)
        amounts = {k for k in m.STATES if "up to a sign wide" in k or "takes the piece before it" in k}
        self.assertEqual(len(amounts), 2)
        for k in (k for k in m.STATES if k.startswith("q = 0,")):
            self.assertTrue(known[k]["KEPT_WHOLE"] <= 3 or k in amounts, k)
            self.assertTrue(known[k]["without the amounts, p < 0.01"] <= 5 or known[k]["KEPT_WHOLE"] == 0, k)

    def test_the_known_cases_are_made_part_by_part(self):
        """A part is made, the others stay"""
        m, parts = self.m, ["q = 1", "q = 0, all signs equally wide"]
        with tempfile.TemporaryDirectory() as name, contextlib.redirect_stdout(io.StringIO()), mock.patch.multiple(
                m, FOLDER=Path(name), KNOWN_JSON=Path(name) / "known.json", CORPUS=Path(name) / "a.json", WORLDS=3):
            m.CORPUS.write_text(json.dumps(m.made_up(0.0, 5, 40)), encoding="utf-8")
            m.KNOWN_JSON.write_text(json.dumps({m.LEVELS: {"old": 1}}), encoding="utf-8")
            m.known_case(parts)
            found = json.loads(m.KNOWN_JSON.read_text("utf-8"))
        self.assertEqual([*found], [m.LEVELS, *parts])
        self.assertEqual((found[m.LEVELS], found["q = 1"]["sets"], found["q = 1"]["KEPT_WHOLE"]), ({"old": 1}, 3, 100))

    def test_the_known_cases_do_not_see_where_the_lines_end(self):
        """Every line end of a side moved elsewhere, as many as before: the made-up sets and F0 come out the same"""
        some = self.m.sides(self.m.made_up(0.5, 6, 30))
        places = lambda s: [k for k, x in enumerate(s.counts) if x]
        other = [self.m.copy(s, ends=places(s)[:len(s.ends)], memo={}) for s in some]
        one = lambda z, q: self.m.rates([self.m.both(self.m.world(z, random.Random(1), q), random.Random(2), 9)])
        for q in (0.0, 0.5):
            self.assertEqual(one(some, q), one(other, q))
        few = [self.m.copy(s, ends=s.ends[:2]) for s in some]                # as many line ends as can be read, no more
        self.assertLessEqual({len(s.ends) for s in self.m.world(few, random.Random(1))}, {0, 1, 2})
        self.assertEqual(self.m.level(some), self.m.level(other))

    # ------------------------------------------------------------------------------------------------------- the texts
    def outcomes(self):
        """(the ending, a count that has it, its sentences)"""
        d = {"W": 0.63, "F": 0.76, "F0": 0.572, "q": 0.46, "low": 0.31, "high": 0.6, "p": 0.00001, "p of so few": 1.0,
             "first pieces cut": 0.13, "p without the amounts": 0.001}
        low = {"W": 0.43, "F": 0.58, "q": 0.02, "low": 0.0, "high": 0.17, "p": 0.4, "p of so few": 0.6}
        for want, other in (
                ("KEPT_WHOLE", {}), ("KEPT_WHOLE", {"p without the amounts": 0.01}), ("CARELESS", low),
                ("PARTED", low | {"F": 0.4, "W": 0.3, "q": 0.0, "p": 0.9999, "p of so few": 0.00002}),
                ("more than small numbers", {"W": 0.5, "F": 0.65, "q": 0.22, "low": 0.1, "high": 0.37, "p": 0.005}),
                ("more than luck", {"W": 0.5, "F": 0.65, "q": 0.22, "low": 0.1, "high": 0.37, "p": 0.005,
                                    "p without the amounts": 0.01}),
                ("nothing", {"W": 0.47, "F": 0.61, "q": 0.11, "low": 0.0, "high": 0.27, "p": 0.1})):
            x = d | other
            x["label"] = self.m.label(x)
            yield want, x, self.m.texts(x, self.known)

    def test_every_sentence_for_every_outcome(self):
        """At most 90 and 35 words, no gap, and the ending that belongs to the label; q stands nowhere if there is none,
        and the short paper has a sentence for a clear answer alone"""
        length = lambda t: sum(bool(re.search(r"\w", x)) for x in t.split())
        self.assertEqual([x[0] for x in self.outcomes()][1:], [*self.m.ENDS])
        for want, d, x in self.outcomes():
            long, short, label = x["for_the_record"], x["in_the_paper"], d["label"]
            self.assertEqual(label, want if want in self.m.LABELS else "OPEN")
            what = self.m.WHAT[d["p without the amounts"] >= 0.01]
            self.assertEqual((what in long, what in short), (label == "KEPT_WHOLE",) * 2)
            self.assertTrue(length(long) <= 90 and length(short) <= 35, (want, length(long), length(short)))
            self.assertNotRegex(long + short, r"[{}]|\bnan\b|\u2014|\bNone\b")
            self.assertTrue(long.endswith(self.m.ENDS[want].format(
                what=what, p="p below 0.0001" if label == "PARTED" else "p = 0.0050")), want)
            self.assertIn(f"At {self.m.of_100(d['W'])} of 100 line ends", long)
            self.assertIn(f"would have {self.m.of_100(d['F0'] - d['F'] + d['W'])}.", long)
            range_ = f"95%: {self.m.of_100(d['low'])} to {self.m.of_100(d['high'])}"
            self.assertEqual(range_ in long, label != "PARTED")
            self.assertEqual(f"{range_}; Linear B " in short, label in ("KEPT_WHOLE", "CARELESS"))
            self.assertEqual(short == self.m.NOT_IN_THE_PAPER, label in ("OPEN", "PARTED"))

    # ---------------------------------------------------------------------------------------------- the registered run
    def made_up_repository(self, folder: Path, q: float):
        """The program with what it needs in another folder, a made-up corpus in the place of Linear A's, the list of
        sixty line ends and a copy with the answers, and a registration with the hashes of all files but the answers"""
        here = {"analysis/r787_entry_and_line.py": PROGRAM, "tests/test_r787_entry_and_line.py": Path(__file__),
                "reports/r787/known_cases.json": self.m.KNOWN_JSON}
        for name in self.m.PINNED:
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            if name != CORPUS:
                shutil.copy(here.get(name, ROOT / name), folder / name)
        corpus = self.m.made_up(q, 8, 120)
        for r in corpus.values():
            r |= {"imageRightsURL": "papers/none.pdf#page=1", "facsimileImages": ["images/none.jpg"]}
        (folder / CORPUS).write_bytes(json.dumps(corpus).encode("utf-8"))
        with mock.patch.dict(os.environ, {"LINA_ROOT": str(folder)}):
            os.environ.pop("LINA_R787_FOLDER", None)
            m = load(folder / "analysis" / "r787_entry_and_line.py", "t787_made_up")
        m.main(["--draw-line-ends"])
        head, *rows = m.CHECK.read_text("utf-8").split("\n")
        m.CHECKED.write_bytes("\n".join([head, *(x.replace("\t\t", "\tright\t") for x in rows)]).encode("utf-8"))
        (folder / "docs").mkdir()
        pins = "\n".join(f"| `{f}` | `{m.sha(folder / f)}` |" for f in m.PINNED)
        m.REGISTRATION.write_bytes(f"| file | sha256 |\n|---|---|\n{pins}\n".encode("utf-8"))
        return m

    def test_the_registered_run_from_end_to_end(self):
        """In a made-up repository: the report, begin and end; no second run; none before its time, with a changed file,
        without the registration, without the check against the edition or with four wrong line ends"""
        refused = lambda why: self.assertRaisesRegex(SystemExit, why + ".*nothing was counted")
        with tempfile.TemporaryDirectory() as name, contextlib.redirect_stdout(io.StringIO()) as out, mock.patch.dict(
                os.environ):
            folder = Path(name)
            m = self.made_up_repository(folder, 0.6)
            for variable in ("LINA_ROOT", "LINA_R787_FOLDER"):
                with mock.patch.dict(os.environ, {variable: name}), refused("for trials elsewhere"):
                    m.main(["--registered"])
            os.environ.pop("LINA_ROOT", None)
            for seconds in (1, 86_400, 86_400 * 365):
                early = str(datetime.datetime.fromisoformat(m.NOT_BEFORE) - datetime.timedelta(seconds=seconds))
                with mock.patch.object(m, "utc", lambda now=early: now), refused(f"before {m.NOT_BEFORE}"):
                    m.main(["--registered"])
            with mock.patch.object(m, "utc", lambda: m.NOT_BEFORE + ":01"), mock.patch.object(
                    m, "all_counts", side_effect=lambda corpus, real=m.all_counts: real(corpus, 99)) as counted:
                for file in (folder / f for f in m.PINNED):
                    before = file.read_bytes()
                    file.write_bytes(before + b" ")
                    with refused(f"not the registered files: {re.escape(file.relative_to(folder).as_posix())};"):
                        m.main(["--registered"])
                    file.write_bytes(before)
                with mock.patch.object(m, "REGISTRATION", folder / "none"), refused("not the registered files"):
                    m.main(["--registered"])
                with mock.patch.object(m, "selftest", return_value=False), refused("the self-test failed"):
                    m.main(["--registered"])
                good = m.CHECKED.read_bytes()
                m.CHECKED.unlink()
                with refused("line_ends_checked.tsv does not say right or wrong"):
                    m.main(["--registered"])
                for bad, why in ((good.replace(b"\tright\t", b"\t\t", 1), "does not say right or wrong"),
                                 (good.replace(b"\tright\t", b"\tRight\t", 1), "does not say right or wrong"),
                                 (good.replace(b"none.jpg", b"some.jpg", 1), "does not say right or wrong"),
                                 (good.replace(b"\tright\t", b"\twrong\t", 4), "4 of the sixty line ends are wrong"),
                                 (b"\n".join(good.split(b"\n")[:-3]), "does not say right or wrong")):
                    m.CHECKED.write_bytes(bad)
                    with refused(why):
                        m.main(["--registered"])
                self.assertFalse(counted.called or m.OUT_JSON.exists())
                m.CHECKED.write_bytes(good.replace(b"\tright\t", b"\twrong\tit ends with another sign", 3).replace(
                    b"\n", b"\r\n"))                                         # written on a machine with other line ends
                answers = m.sha(m.CHECKED)
                m.main(["--registered"])
                first = m.OUT_JSON.read_bytes()
                with refused("the one run has been made"):
                    m.main(["--registered"])
                self.assertEqual(m.OUT_JSON.read_bytes(), first)
            d, text = json.loads(first), m.OUT_RESULTS.read_text(encoding="utf-8")
            numbers = sorted(len(s.ends) for s in m.sides(json.loads(m.CORPUS.read_text("utf-8"))))
        x = d["decides"]
        self.assertEqual((d["round"], d["registered"], d["wrong"], x["label"]), ("r787", True, 3, "KEPT_WHOLE"))
        self.assertEqual((d["line_ends_checked_sha256"], x["p without the amounts"]), (
            answers, d["beside it"]["without line ends at an amount"]["p"]))
        self.assertEqual((x["line ends"], x["sides"]), (sum(numbers), len(numbers)))
        self.assertEqual(sum(x.get(k, 0) for k in m.KINDS.values()), x["line ends"])
        self.assertEqual(sorted(map(len, d["the line ends of each side"].values())), numbers)
        self.assertIn(text, out.getvalue())
        self.assertEqual(text, "\n".join(self.m.results_lines(d, self.known)) + "\n")
        self.assertNotRegex(text, r"\bnan\b|\binf\b|None|[{}]")
        for part in ("WHAT DECIDES: KEPT_WHOLE", d["for_the_record"], d["in_the_paper"], "Zakros", "Pylos",
                     "printed books", "without line ends beside a heading or before a total",
                     "tablets drawn in the place of hands", "the tablets Ab of Pylos",
                     "entries of three pieces or more"):
            self.assertIn(part, text)

    def test_linear_a_is_refused(self):
        """Without --registered nothing is counted, and only the one run counts the line ends of the corpus"""
        jobs = dict.fromkeys(("registered", "known_case", "selftest"), mock.DEFAULT)
        with mock.patch.multiple(self.m, **jobs) as run:
            for argv in ([], ["--register"], ["registered"], ["--registered", "--selftest"], ["--known-case", "all"],
                         [CORPUS]):
                with self.assertRaisesRegex(SystemExit, "nothing was counted.*the one registered run alone"):
                    self.m.main(argv)
            self.assertFalse(any(x.called for x in run.values()))
        source = PROGRAM.read_text(encoding="utf-8")
        only = source[source.index("def registered("):source.index("def main(")]
        self.assertEqual((source.count("all_counts(corpus)"), only.count("all_counts(corpus)")), (1, 1))

    # ------------------------------------------------------------------------------------------------ the registration
    def test_the_sixty_line_ends(self):
        """The list for the check against the edition: sixty different line ends of Haghia Triada, nothing of what
        stands there, and no answer, since these come in a file of their own"""
        head, *rows = [x.split("\t") for x in self.m.CHECK.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(head, ["side", "line that ends there", "page", "drawing", "right or wrong",
                                "what the edition has"])
        self.assertEqual((len(rows), len({(x[0], x[1]) for x in rows})), (60, 60))
        for x in rows:
            self.assertRegex("\t".join(x[:4]), r"^HT[^\t]+\t\d+\t(papers/[^\t]+)?\timages/[^\t]+$")
            self.assertEqual(x[4:], ["", ""])

    def test_the_registered_files(self):
        """The hashes in the registration are those of the files: else the run would be refused on its day"""
        text = REGISTRATION.read_text(encoding="utf-8")
        want = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", text, re.M))
        self.assertEqual(want, {f: self.m.sha(ROOT / f) for f in self.m.PINNED})

    def test_the_registration(self):
        """Every sentence of the program stands there, and every number of the known cases is that of the file"""
        text, m, two = REGISTRATION.read_text(encoding="utf-8"), self.m, lambda x: f"{x:.2f}"
        flat, level = re.sub(r"\s+", " ", text), self.known[m.LEVELS]
        for sentence in (m.SPLIT, m.AS_IF, *m.ENDS.values(), *m.WHAT, m.PAPER, *m.CLAUSE.values()):
            self.assertIn(sentence, flat)
        rows = dict(x.strip("| ").split(" | ", 1) for x in text.split("\n") if x.startswith("| "))
        shown = lambda x: "<1" if 0 < x < 0.5 else str(int(x + 0.5))
        self.assertEqual(sorted(x for x in rows if x.startswith(("q = ", "half"))), sorted(m.SHOWN))
        for k in m.SHOWN:
            x = self.known[k]
            cells = ("/".join(shown(x[y]) for y in ("KEPT_WHOLE", "OPEN", "CARELESS")), shown(x["p < 0.01"]),
                     two(x["q"]), shown(x["without the amounts, p < 0.01"]))
            self.assertEqual(rows[k], " | ".join(cells), k)
        for k in (*m.ARCHIVES.values(), m.AB, m.PRINTED):
            x = self.known[k].get("whole", self.known[k])
            self.assertEqual(rows[k], f"{x['line ends']:,} | {two(x['F'])} | {two(x['F0'])} | {two(x['q'])} "
                                      f"({two(x['low'])} to {two(x['high'])}) | {x['label']}", k)
        old, printer = [self.known[k] for k in m.ARCHIVES.values()], self.known[m.PRINTED]
        ways = [x for k, x in level.items() if isinstance(x, float) and "any other" not in k and k != m.BETWEEN]
        luck = [self.known[f"q = 0, {k}"]["W"] for k in ("careless", "only words are cut", "only amounts are cut",
                                                         "nothing is cut")]
        cut = self.known["q = 0.5, all is cut that fits in part"]
        other = {k: self.known[k] for k in m.STATES if "equally wide" in k}            # the widths are not as we think
        habits = {k for k in m.STATES if re.search("squeezed|along|goes with|new line", k)}
        plain = [self.known[k] for k in m.STATES if k not in habits and k not in other]
        whole = lambda x: int(x + 0.5)
        for part in (
                f"F0 is {two(level['lines as wide as the longest of the side'])}**: {two(min(ways))} to "
                f"{two(max(ways))} whatever", f"{two(level['every sign as wide as any other'])} if every sign",
                f"before {m.NOT_BEFORE} UTC", f"by luck it is {two(min(luck))} to {two(max(luck))}.",
                f"{level['line ends']} line ends on {level['sides']} sides of {level['tablets']} tablets",
                f"at most {whole(100 * (cut['first pieces cut'] + cut['later pieces cut']))} are cut",
                f"begin at {two(min(x['whole']['low'] for x in old))} or higher",
                f"printer's ends at {two(printer['high'])}.", f"who breaks lists {two(printer['q'])}.",
                f"archives have {two(min(x['whole']['q'] for x in old))} to 1,",
                f"comes in {whole(max(self.known[k]['PARTED'] for k in m.STATES if k not in other))} of 100 sets at",
                f"(all signs equally wide: {whole(max(x['PARTED'] for x in other.values()))})",
                f"holds the true *q* in {whole(min(x['the range holds q'] for x in plain))} to 100,",
                f"at Zakros's size in {whole(min(x['as few as Zakros']['KEPT_WHOLE'] for x in old))} to 100.",
                f"gives {self.known[m.REVIEW]['tablets with a hand']} of the {level['tablets']} a hand",
                "({} of {}; on sides without a break {} of {})".format(
                    *self.known[m.REVIEW]["line ends that cut a word or a number, of all"],
                    *self.known[m.REVIEW]["the same on sides without a break"])):
            self.assertIn(part, flat)
        for x in old:
            self.assertEqual([y["KEPT_WHOLE"] for k, y in x.items() if k.startswith("as few as Hagh")], [100, 100])
        self.assertLessEqual(max(len(x) for x in text.split("\n") if not x.startswith("|")), 120)
        self.assertLessEqual(len(text.split()), 2000)
        self.assertNotIn("\u2014", text)

    def test_the_self_test(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(self.m.selftest())
        self.assertNotIn("WRONG", out.getvalue())

    def test_the_program_needs_nothing_else(self):
        """The standard library alone; no path of a machine, no line above 120 characters, line ends LF"""
        for path in (PROGRAM, Path(__file__)):
            text = path.read_text(encoding="utf-8")
            used = set(re.findall(r"^(?:import|from) (\w+)", text, re.M))
            self.assertLessEqual(used, set(sys.stdlib_module_names) | {"__future__"})
            self.assertEqual([i for i, x in enumerate(text.split("\n"), 1) if len(x) > 120], [], path.name)
            self.assertNotRegex(text, r"\b[A-Z]:[/\\]\w")
            self.assertNotIn(b"\r", path.read_bytes())


if __name__ == "__main__":
    unittest.main()
