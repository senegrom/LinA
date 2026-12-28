"""R772: the reader of goods on made-up tablets, the count on cases worked out by hand, every label on its line, the
sentences for every outcome, the whole run on a made-up corpus, the refusals, and the registration held against the
files and the known cases (analysis/r772_scribes_and_goods.py).

The ban: before the registered run nobody counts, lists or looks at which goods stand on the tablets of which hand of
Linear A, and no file of the round holds a number of it. For all tests the program has a made-up corpus in the place of
the real one, and its reader of tablets with a hand refuses a corpus as large as the real one. The real one is opened
for two things alone: for names, hands and places, with every text taken away, and for the goods of the tablets WITHOUT
a hand, while the others are sealed: a touch of their text fails the test. After the run the last test makes the report
again, if it is a report on this very corpus."""
import collections
import contextlib
import hashlib
import importlib.util
import io
import itertools
import json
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
PROGRAM = ROOT / "analysis" / "r772_scribes_and_goods.py"
REAL_CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
REAL_SHA = "0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85"
REPORT = ROOT / "reports" / "r772" / "scribes_and_goods.json"
RESULTS = ROOT / "analysis" / "r772_scribes_and_goods_results.txt"
NOT_RUN = """R772 -- DID THE SCRIBES OF HAGHIA TRIADA HAVE FIELDS OF THEIR OWN? (registered)

Not run yet. The design is registered in docs/R772_SCRIBES_AND_GOODS_REGISTRATION.md; the known cases stand in
reports/r772/known_cases.json. The run on Linear A writes its result into this file.
"""
TEXT = ("transliteratedWords", "words", "parsedInscription", "transcription", "translatedWords")
SHAPE = [10, 7, 4, 4, 4, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1]
LOST, SHEEP, OX, PIG, WOOL, JAR = "\U0001076b", "\U0001060f", "\U00010615", "\U00010644", "\U000106e2", "\U000106a0"
HT = "Haghia Triada"
MINUS = "\N{MINUS SIGN}"
real = unittest.skipUnless(REAL_CORPUS.is_file() and hashlib.sha256(REAL_CORPUS.read_bytes().replace(
    b"\r\n", b"\n")).hexdigest() == REAL_SHA, "another corpus stands in the place of the registered one")


def load():
    spec = importlib.util.spec_from_file_location("t772", PROGRAM)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def side(text: str, glyphs: dict | None = None) -> dict:
    """One side from rows parted by '/'. '~' is a lost sign by itself, '=' a ruled line; a number gets the glyph of a
    number, a token named in `glyphs` that glyph, every other one itself."""
    tokens, signs = [], []
    for n, row in enumerate(text.split("/")):
        for t in (["\n"] if n else []) + row.split():
            tokens.append({"~": LOST, "=": "\N{EM DASH}"}.get(t, t))
            signs.append((glyphs or {}).get(t) or ("\U00010107" if t.isdigit() else tokens[-1]))
    return {"support": "Tablet", "site": HT, "scribe": "", "transliteratedWords": tokens, "words": signs}


def named(*kinds) -> list:
    """The goods of tablets, each written as one letter for each kind: 'ab' names two"""
    return [frozenset(k) for k in kinds]


class Sealed(dict):
    """A record whose text nobody may touch"""

    def __getitem__(self, key):
        if key in TEXT:
            raise AssertionError("the text of a tablet with a hand was touched")
        return super().__getitem__(key)

    get = None


class ScribesAndGoods(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = m = load()
        cls.known, cls.rows = json.loads(m.KNOWN_JSON.read_text(encoding="utf-8")), m.table(m.HANDS_TSV)
        folder, with_goods = tempfile.TemporaryDirectory(), m.with_goods
        cls.addClassCleanup(folder.cleanup)
        cls.paths = m.CORPUS, m.OUT_JSON, m.OUT_RESULTS                            # as the registered run has them
        m.CORPUS = Path(folder.name) / "made_up_corpus.json"
        m.CORPUS.write_text(json.dumps(m.made_up_corpus(cls.rows, cls.own_matter)), encoding="utf-8")

        def with_goods_of_no_real_corpus(corpus: dict, *rest, **more) -> dict:
            if len(corpus) > 1000:
                raise AssertionError("no test reads goods beside the hands of Linear A")
            return with_goods(corpus, *rest, **more)

        m.with_goods = with_goods_of_no_real_corpus

    # ----------------------------------------------------------------------------------------------- made-up offices
    KIND = ("grain", "oil", "wine", "olives", "figs", "spices", "people", "animals")

    @staticmethod
    def number_of(row: dict) -> int:
        """A number for the hand of a row; two tablets have the same if both lists give them one hand"""
        return 31 * int(re.sub(r"\D", "", row["militello"]) or 0) + 7 * int(re.sub(r"\D", "", row["gorila5"]) or 0)

    @classmethod
    def own_matter(cls, tablet: str, row: dict) -> list:
        return [cls.KIND[cls.number_of(row) % 8]]

    def found(self, goods_for, deals: int = 499) -> dict:
        """The registered count on a made-up corpus, with its sentences"""
        m = self.m
        d = m.count_all(m.made_up_corpus(self.rows, goods_for), self.rows, deals=deals)
        return {**d, "sentence": m.sentence(d, self.known), "in_the_paper": m.in_the_paper(d, self.known)}

    # ----------------------------------------------------------------------------------------- the reader of the goods
    def goods(self, *texts, **glyphs) -> str:
        return " ".join(sorted(self.m.goods_of([side(t, glyphs) for t in texts])))

    def test_figs_by_themselves(self):
        """NI counts in a row with a number or as the heading of rows with numbers, never in a word."""
        for text, want in (
                ("NI 5", "figs"), ("KA-PA NI 5", "figs"), ("GRA 2 NI 5", "figs grain"), ("MI-NI 4", ""),
                ("NI-MI 4", ""), ("NI", ""), ("NI / KA-PA 3", "figs"), ("NI KA-PA / DA-RE 3 / TA 1", "figs"),
                ("NI / OLIV 3 / KA-PA 2", "olives"), ("NI / KU-RO 7", ""), ("NI / = / KA-PA 3", ""),
                ("KU-RO NI 7", "figs"), ("NI / KI-RO / KA-PA 3", ""), ("NI 2 / KA-PA 5", "figs"), ("~ NI 3", "figs"),
                ("NI[ 3", ""), ("NI / DA-RE / KA-PA 3", "")):
            self.assertEqual(self.goods(text), want, text)
        self.assertEqual(self.goods("NI 3", NI=LOST + "\U0001061d"), "figs")                      # beside a lost sign

    def test_a_heading_that_breaks_off(self):
        """It holds for a number that stands by itself in the next row, and for nothing else."""
        for text, want in (("NI KA-PA[ / 5", "figs"), ("NI KA-PA[ / DA-RE 5", ""),
                           ("NI KA-PA[ / 5 / DA-RE 5", "figs"), ("NI KA-PA[ / DA-RE 5 / 5", "")):
            self.assertEqual(self.goods(text), want, text)
        self.assertEqual(self.goods("NI KA-PA / DA-RE 5", **{"KA-PA": "KA-PA" + LOST}), "")

    def test_signs_that_are_no_syllables(self):
        """They count wherever they stand: with a number and without, in a '+', beside a break."""
        for text, want in (
                ("GRA", "grain"), ("KA-PA / VIN", "wine"), ("OLE+KI 2", "oil"), ("ME+VIN 1", "wine"),
                ("QE+GRA+PA 2", "grain"), ("*21F 3", "animals"), ("*21F[ 3", "animals"), ("]GRA 5", "grain"),
                ("]CYP[", "spices"), ("GRA+[?] 3", "grain"), ("VIR+[?]+[ ] 2", "people"), ("*131B 2", "wine"),
                ("*OLIV+TU 2", "olives"), ("HIDE+[?]+[ ]", "hides"), ("KI+*559 1", "cloth"), ("TELA+KU", "cloth"),
                ("MUL 1", "people"), ("VIR+[?]-*329 2", "people"), ("VIN-MI 1", "wine"), ("*21F-JA-DU 1", ""),
                ("TA-I-AROM 1", ""), ("PA-OLE+MI 1", ""), ("*301 5", ""), ("DA-ME 3", ""), ("KU-RO GRA 9", "grain"),
                ("*412-VS 1", "vessels"), ("*415-VS-SU-PU 1", "vessels"), ("TI+*412VAS 1", "vessels")):
            self.assertEqual(self.goods(text), want, text)
        self.assertEqual(self.goods("*401 1", **{"*401": JAR}), "vessels")
        self.assertEqual(self.goods("*559 1", **{"*559": WOOL}), "cloth")

    def test_animals_that_are_syllables_too(self):
        """QI, MU and AU, told by their glyph: with a number, by themselves, not beside a break and not in a word"""
        for token, glyph in (("QI", SHEEP), ("MU", OX), ("AU", PIG)):
            for text, want in ((f"{token} 2", "animals"), (token, ""), (f"{token} / KA-PA 2", "animals")):
                self.assertEqual(self.goods(text, **{token: glyph}), want, text)
            for torn in (f"{token}[", f"]{token}"):
                self.assertEqual(self.goods(f"{torn} 2", **{torn: glyph}), "", torn)
            self.assertEqual(self.goods(f"KA-{token} 2", **{f"KA-{token}": "\U00010601" + glyph}), "")

    def test_a_list_of_ones_is_about_people(self):
        ones = " / ".join(["DA-ME 1"] * 5)
        for text, want in ((ones, "people"), (ones[:-10], ""), (ones + " / KA 2", ""), (ones + " / GRA 1", "grain"),
                           (ones + " / KU-RO 5", "people"), (ones + " / = / KA 2 / KA 7", "people"),
                           ("DA 1 / DA 1 / DA 1 / = / DA 1 / DA 1 / DA 1", ""), ("KA 3 / KI-RO / " + ones, "people"),
                           (ones + " / KI-RO / DA 4", "people"), (ones.replace("1", "1 1"), "")):
            self.assertEqual(self.goods(text), want, text)

    def test_the_order_of_the_sides_is_no_matter(self):
        """Each side is read by itself: a list of ones is about people, whatever the other side names."""
        ones = " / ".join(["DA-ME 1"] * 6)
        for other, want in (("GRA 5", "grain people"), ("DA-ME 3", "people"), ("VIR+KA 2", "people"),
                            ("NI 1", "figs people")):
            self.assertEqual((self.goods(ones, other), self.goods(other, ones)), (want, want), other)

    def test_what_is_one_tablet(self):
        m = self.m
        for record, tablet in (("HT9a", "HT9"), ("HT9b", "HT9"), ("HT9", "HT9"), ("HT123+124b", "HT123+124"),
                               ("HT154a", "HT154a"), ("HT154ja", "HT154ja"), ("ZA10a", "ZA10"), ("KH7a", "KH7")):
            self.assertEqual(m.tablet_of(record), tablet)
        corpus = {"HT9a": side("GRA 5"), "HT9b": side("NI 2"), "HT8": side("VIN 1"),
                  "HTWa1": {**side("OLE 1"), "support": "Nodule"}, "ZA1": {**side("CYP 1"), "support": "4-sided bar"}}
        self.assertEqual({t: len(x) for t, x in m.sides_of(corpus, lambda t: t != "HT8").items()}, {"HT9": 2, "ZA1": 1})

    # -------------------------------------------------------------------------------------------- the count, by hand
    @staticmethod
    def w_by_hand(hands: list, goods: list) -> float:
        """The mean, over the tablets of hands with two or more, of the share of the hand's others that have a good in
        common"""
        out = []
        for i, h in enumerate(hands):
            others = [j for j, x in enumerate(hands) if x == h and j != i]
            if others:
                out.append(sum(bool(goods[i] & goods[j]) for j in others) / len(others))
        return sum(out) / len(out)

    @staticmethod
    def c_by_hand(hands: list, goods: list, places: list) -> float:
        """The same mean, if each of two tablets becomes any tablet of the place where it lies"""
        out, n = [], range(len(hands))
        for i, h in enumerate(hands):
            others = [j for j in n if hands[j] == h and j != i]
            if others:
                out.append(statistics.mean(statistics.mean(
                    bool(goods[a] & goods[b]) for a in n for b in n if a != b and places[a] == places[i] and
                    places[b] == places[j]) for j in others))
        return statistics.mean(out)

    def test_five_tablets(self):
        """a a b b b with oil, oil, wine, wine, figs: W = (1 + 1 + 1/2 + 1/2 + 0) / 5; of the ten pairs two share a
        good, so C = 2/10 and E = (0.6 - 0.2) / 0.8. Of the 120 orders 24 give as much, all in which a has a pair."""
        goods, hands = named("o", "o", "w", "w", "f"), list("aabbb")
        x = self.m.count(list(zip(hands, goods)), ["villa"] * 5, random.Random(5), 9999)
        self.assertEqual((x["W"], x["C"], x["E"], x["tablets"], x["hands"], x["hands_of_two"]), (.6, .2, .5, 5, 2, 2))
        as_much = [self.w_by_hand(hands, list(p)) >= .6 - 1e-9 for p in itertools.permutations(goods)]
        self.assertEqual(sum(as_much), 24)
        self.assertAlmostEqual(x["p"], .2, delta=.015)

    def test_dealt_inside_the_buildings(self):
        """C is the mean of W over all deals, here each of the 4! x 3! orders of two buildings, and p their share; one
        hand has tablets in both buildings, one only one tablet."""
        hands, places = list("aabbabc"), list("VVVVCCC")
        for goods in (named("o", "o", "w", "wo", "o", "f", "w"), named("ow", "f", "f", "w", "o", "ofw", "f")):
            x = self.m.count(list(zip(hands, goods)), places, random.Random(3), 9999)
            every = [self.w_by_hand(hands, [*a, *b]) for a in itertools.permutations(goods[:4])
                     for b in itertools.permutations(goods[4:])]
            seen = self.w_by_hand(hands, goods)
            self.assertAlmostEqual(x["W"], seen, places=8)
            self.assertAlmostEqual(x["C"], statistics.mean(every), places=8)
            self.assertAlmostEqual(x["C"], self.c_by_hand(hands, goods, places), places=8)
            self.assertAlmostEqual(x["E"], (seen - x["C"]) / (1 - x["C"]), places=7)
            self.assertAlmostEqual(x["p"], sum(w >= seen - 1e-9 for w in every) / len(every), delta=.015)
            among_all = self.m.count(list(zip(hands, goods)), ["all"] * 7, random.Random(3), 99)
            pairs = [bool(a & b) for a, b in itertools.combinations(goods, 2)]
            self.assertAlmostEqual(among_all["C"], sum(pairs) / 21, places=8)

    def test_a_good_drawn_from_each(self):
        """Two tablets with two goods and one: the same is drawn in 1/2; with two goods each, one in common, in 1/4."""
        m = self.m
        for a, b, want in (("ow", "o", .5), ("ow", "of", .25), ("o", "o", 1), ("o", "f", 0), ("ow", "ow", .5)):
            self.assertEqual(m.drawn(*named(a, b)), want)
        x = m.count(list(zip("aab", named("ow", "o", "f"))), ["V"] * 3, random.Random(1), 99, how=m.drawn)
        self.assertAlmostEqual(x["W"], .5)
        self.assertAlmostEqual(x["C"], .5 / 3)

    def test_counts_without_an_answer(self):
        m = self.m
        none = m.count(list(zip("abc", named("o", "o", "o"))), ["V"] * 3, random.Random(1), 9)
        self.assertEqual((none["E"], none["p"], none["hands_of_two"]), (0, 1, 0))
        alike = m.count(list(zip("aabb", named(*"oooo"))), ["V"] * 4, random.Random(1), 99)     # all share one good
        self.assertEqual((alike["W"], alike["C"], alike["E"], alike["p"]), (1, 1, 0, 1))
        self.assertEqual(m.count([], [], random.Random(1), 9)["E"], 0)

    def test_the_quick_count_says_the_same(self):
        """It stops the dealing early; W, C and E are the same, and p is below the line or not as in the full count."""
        m, rng = self.m, random.Random(8)
        for part in (0, .4, .7, 1):
            goods = [frozenset({h if rng.random() < part else rng.choice("abcdef")}) for h in "aaaabbbccddeeff"]
            full, quick = (m.count(list(zip("aaaabbbccddeeff", goods)), ["V"] * 15, random.Random(2), 499, quick=q)
                           for q in (False, True))
            self.assertEqual([full[k] for k in "WCE"], [quick[k] for k in "WCE"])
            self.assertEqual(full["p"] < m.LINE, quick["p"] < m.LINE)

    # -------------------------------------------------------------------------------------------------- the labels
    def test_every_label_on_its_line(self):
        """Exactly on a line is on it; a hair less is not."""
        m, x = self.m, lambda e, p: {"E": e, "p": p}
        for one, two, four, want in (
                ((.55, .0099), (.55, .0099), .55, m.ONE_MATTER), ((.55, .0001), (.55, .0099), .5499, m.ONE_DAY),
                ((.549999999, .0001), (.9, .0001), 1, m.LESS), ((.9, .0001), (.549999999, .0001), 1, m.LESS),
                ((.12, .0001), (.05, .0099), 0, m.LESS), ((.9, .0099), (.9, .01), 1, m.TWO_HANDS),
                ((.099999999, .01), (.099999999, .5), 1, m.NO_MORE), ((-.3, .99), (-.2, .9), 0, m.NO_MORE),
                ((.1, .01), (0, .5), 0, m.OPEN), ((0, .5), (.1, .2), 0, m.OPEN),
                ((.05, .3), (.05, .009), 0, m.OPEN), ((.9, .01), (.9, .01), 1, m.OPEN)):
            self.assertEqual(m.label(x(*one), x(*two), four), want, (one, two, four))
        self.assertEqual((m.HIGH, m.NOUGHT, m.LINE, m.FOUR, m.KNOWN_BEFORE), (.55, .1, .01, 4, ("9/9", "6/6")))
        self.assertEqual(m.LABELS, ("ONE_MATTER", "ONE_MATTER_OR_ONE_DAY", "LESS_THAN_AT_KNOSSOS", "HANGS_ON_TWO_HANDS",
                                    "NO_MORE_THAN_CHANCE", "OPEN"))

    def test_every_outcome_has_one_label(self):
        """The conditions as the registration has them, on a grid of outcomes: never two at once; OPEN is the rest."""
        m, seen = self.m, collections.Counter()
        p, e = (.0001, .0099, .01, .4, 1), (-.2, 0, .0999, .1, .3, .5499, .55, .8, 1)
        for p1, p2, e1, e2, four in itertools.product(p, p, e, e, (-.1, .5499, .55, 1)):
            both = p1 < .01 and p2 < .01
            when = {m.ONE_MATTER: both and e1 >= .55 and e2 >= .55 and four >= .55,
                    m.ONE_DAY: both and e1 >= .55 and e2 >= .55 and four < .55,
                    m.LESS: both and (e1 < .55 or e2 < .55), m.TWO_HANDS: p1 < .01 and p2 >= .01,
                    m.NO_MORE: p1 >= .01 and p2 >= .01 and e1 < .1 and e2 < .1}
            true = [k for k, v in when.items() if v] or [m.OPEN]
            self.assertEqual(true, [m.label({"E": e1, "p": p1}, {"E": e2, "p": p2}, four)], (p1, p2, e1, e2, four))
            seen[true[0]] += 1
        self.assertEqual(set(seen), set(m.LABELS))

    def test_every_label_on_made_up_offices(self):
        """The whole count on made-up tablets with the true hands: which label comes when the answer is known"""
        m, lot, turn = self.m, random.Random(11), collections.Counter()
        many = collections.Counter(m.agreed(self.rows).values())
        hand = lambda r: f"{r['militello'].rstrip('?')}/{r['gorila5'].rstrip('?')}"
        anything = lambda n=5: [lot.choice(self.KIND[:n])]

        def by_turns(t: str, r: dict) -> list:                           # the large hands write about two, turn by turn
            turn[hand(r)] += 1
            return [self.KIND[turn[hand(r)] % 2]] if many[hand(r)] > 3 else self.own_matter(t, r)

        def mostly(t: str, r: dict) -> list:
            return self.own_matter(t, r) if lot.random() < .67 else anything(8)

        def only_two(t: str, r: dict) -> list:
            return ["people"] if hand(r) in ("9/9", "6/6") else anything()

        for name, goods_for, want in (
                ("a matter of their own", self.own_matter, m.ONE_MATTER),
                ("only the hands with fewer than four tablets", by_turns, m.ONE_DAY),
                ("in two thirds of the tablets", mostly, m.LESS), ("hands 9 and 6 alone", only_two, m.TWO_HANDS),
                ("nobody", lambda t, r: anything(), m.NO_MORE)):
            self.assertEqual(self.found(goods_for)["decides"]["label"], want, name)

    # ------------------------------------------------------------------------------------------------ the sentences
    def outcome(self, label: str, w=.4567, c=.3333, e=.185, p=.0321, **other) -> dict:
        count = lambda w, c, e, p: {"tablets": 47, "hands": 18, "hands_of_two": 14, "W": w, "C": c, "E": e, "p": p}
        return {"decides": {"label": label, "all": count(w, c, e, p),
                            "without_two": count(.4112, .3811, .0486, .2345),
                            "four_or_more": count(.5, .4, other.get("four", .1667), .05)},
                "beside_it": {"without people": count(.3951, .2999, .136, .04)}}

    def test_every_sentence_is_plain_prose(self):
        """All that the program can write: no word of the program, no gap, no pronoun of gender, not too long; W and C
        always those of all agreed hands."""
        m, longest = self.m, dict(w=1, c=.9949, e=.549996, p=1, four=-.123)
        for name, given in itertools.product(m.LABELS, ({}, longest, dict(w=.05, c=.0449, e=.0999, p=.0001))):
            x, w, c = self.outcome(name, **given), given.get("w", .4567), given.get("c", .3333)
            text, short = m.sentence(x, self.known), m.in_the_paper(x, self.known)
            for some, most in ((text, 200), (short, 40)):
                self.assertNotRegex(some.replace("GORILA V", "x"), r"[A-Z]{2,}|_|[{}<>\[\]]|  |\.\.|\bnan\b")
                self.assertNotRegex(some.lower(), r"\b(he|she|his|her|hers|him|himself|herself)\b")
                self.assertLessEqual(len(some.split()), most, (name, some))
                self.assertTrue(some.endswith(".") and "Godart" in some and "Militello" in some and HT in some)
                self.assertRegex(some, rf"\b{100 * w:.0f} (of 100 cases|and {100 * c:.0f} of 100)")
                self.assertRegex(some, rf"\bin {100 * c:.0f}\b|and {100 * c:.0f} of 100")
            for phrase in ("call each a hand", "Montecchi", "(2019, 81 and 92)", "no specialised professionals",
                           "L. Godart (GORILA V) and P. Militello (1989)", "On tablets of three lines or more",
                           "Of training and profession the count says nothing", "Half of the tablets have no hand",
                           "judgements of editors who knew the contents"):
                self.assertEqual(text.count(phrase), 1, phrase)
            self.assertEqual("made-up offices" in text, name == m.OPEN)
            self.assertEqual("ithout people it is 40 and 30." in text, name in (m.ONE_MATTER, m.ONE_DAY, m.LESS))
            self.assertEqual("Without them it is 41 and 38, and dealing gives as much in 2,345 of 10,000" in text,
                             name == m.TWO_HANDS)
        self.assertEqual((set(m.SENTENCES), set(m.SHORT_SENTENCES)), (set(m.LABELS), set(m.LABELS)))

    def test_the_numbers_of_the_sentences(self):
        m, long = self.m, {r["case"]: r for r in self.known["long_tablets"]["rows"]}
        kn, py = (long[f"{site}, tablets of three lines or more"] for site in ("Knossos", "Pylos"))
        text, short = (say(self.outcome(m.LESS), self.known) for say in (m.sentence, m.in_the_paper))
        of = lambda r: f"{100 * r['W']:.0f} and {100 * r['C']:.0f}"
        self.assertIn("in 46 of 100 cases, and in 33 if the hands are dealt anew among the tablets of each building "
                      "(47 tablets; E = 0.18, where 0 is chance and 1 always; dealing gives as much in 321 of 10,000 "
                      f"trials). On tablets of three lines or more it is {of(kn)} at Knossos, {of(py)} at Pylos.", text)
        self.assertIn(f"in 46 of 100 cases at Haghia Triada, by chance in 33 (Knossos: {of(kn)}, Pylos: {of(py)})",
                      short)
        offices = {r["case"]: r["labels"]["OPEN"] for r in self.known["offices"]["rows"]}
        none, some = (offices[case] for case in ("everybody writes about everything", "in half"))
        self.assertIn(f"in {none:.0f} of 100 made-up offices in which everybody writes about everything, and in "
                      f"{some:.0f} of 100 in which each scribe keeps to one matter in half of the tablets.",
                      m.sentence(self.outcome(m.OPEN), self.known))
        self.assertEqual([m.shown(e) for e in (.55, .5499, .5451, .0999, .1, -.004, -.123, 1, .0951)],
                         ["0.55", "0.5499", "0.545", "0.0999", "0.10", "0.00", f"{MINUS}0.12", "1.00", "0.095"])

    # ------------------------------------------------------------------------------------------- the table of hands
    def test_the_table_of_hands(self):
        """It holds names, places and numbers of hands and nothing else, and as many as the registration says."""
        m, rows = self.m, self.rows
        hand = r"-|\d{1,2}(bis|ter)?\??|17\+18"
        shape = {"tablet": r"(HT|KH|ZA|ARKH)\d+[a-z]*(\+\d+)?", "site": "Haghia Triada|Khania|Zakros|Arkhanes",
                 "building": "villa|casa|-", "room": r"-|(villa|casa)( \d+(, \d+)*|, north road)?\??|villa or casa",
                 "militello": hand, "gorila5": hand, "montecchi": hand, "corpus": hand}
        self.assertEqual(list(rows[0]), list(shape))
        for r in rows:
            for column, pattern in shape.items():
                self.assertRegex(r[column], f"^(?:{pattern})$", r)
            self.assertTrue(any(r[who] != "-" for who in m.LISTS), r)
        self.assertEqual(collections.Counter(r["site"] for r in rows),
                         {HT: 84, "Khania": 43, "Zakros": 16, "Arkhanes": 3})
        self.assertEqual(len({r["tablet"] for r in rows}), len(rows))
        for r in rows:                                            # at the other places the corpus has GORILA V's hands
            if r["site"] != HT:
                self.assertEqual((r["militello"], r["gorila5"].rstrip("?"), r["montecchi"]), ("-", r["corpus"], "-"))
        lists = {who: m.hands_of(rows, who) for who in ("militello", "gorila5", "montecchi")}
        self.assertEqual({who: (len(x), len(set(x.values()))) for who, x in lists.items()},
                         {"militello": (78, 22), "gorila5": (62, 16), "montecchi": (59, 20)})
        two = {r["tablet"]: [r[who] for who in m.LISTS] for r in rows if any("+" in r[who] for who in m.LISTS)}
        self.assertEqual(two, {"HT6": ["-", "17+18", "17+18", "-"]})
        lost = {r["tablet"]: r["militello"] for r in rows if r["site"] == HT and r["militello"] != "-" and
                r["militello"].rstrip("?") != r["corpus"]}
        self.assertEqual(lost, {"HT61": "23", "HT116": "20"})
        ours, theirs = ({(s, t) for s, t in itertools.combinations(sorted(x), 2) if x[s] == x[t]}
                        for x in (lists["militello"], lists["gorila5"]))
        self.assertEqual((len(ours), len(theirs), len(ours & theirs)), (148, 173, 102))

    def test_the_agreed_hands(self):
        m, ours = self.m, self.m.agreed(self.rows)
        size, place = collections.Counter(ours.values()), {r["tablet"]: r["building"] for r in self.rows}
        self.assertEqual((sorted(size.values(), reverse=True), m.sizes_of_ours(self.rows)), (SHAPE, SHAPE))
        self.assertEqual((len(ours), sum(n > 1 for n in size.values()), sum(n * (n - 1) // 2 for n in size.values())),
                         (57, 17, 102))
        self.assertEqual(collections.Counter(place[t] for t in ours), {"casa": 35, "villa": 22})
        self.assertEqual((m.large(ours), {h: size[h] for h in m.KNOWN_BEFORE}),
                         ({"9/9", "2/2", "1/1", "5/5", "8/8"}, {"9/9": 10, "6/6": 3}))
        # two tablets are of one hand if both lists say so, and only then
        a, b = m.hands_of(self.rows, "militello"), m.hands_of(self.rows, "gorila5")
        for s, t in itertools.combinations(sorted(a.keys() & b.keys()), 2):
            self.assertEqual(ours[s] == ours[t], a[s] == a[t] and b[s] == b[t], (s, t))
        self.assertNotIn("HT6", ours)
        self.assertEqual((ours["HT116"], "HT61" in ours), ("20/9", False))

    @real
    def test_the_table_against_the_corpus(self):
        """Hands and places alone: every text is taken away before anything is compared."""
        corpus = {k: {f: r[f] for f in ("site", "support", "findspot", "scribe")} for k, r in json.loads(
            REAL_CORPUS.read_text(encoding="utf-8")).items()}
        m, hands, place = self.m, collections.defaultdict(set), {}
        for k, r in corpus.items():
            if r["support"] in m.SUPPORTS:
                hands[m.tablet_of(k)] |= {r["scribe"].split()[-1]} if r["scribe"] else set()
                place[m.tablet_of(k)] = "villa" if re.search("Villa|Portico|Corridor", r["findspot"]) else (
                    "casa" if "Casa" in r["findspot"] else "-")
        table = {r["tablet"]: r for r in self.rows}
        self.assertEqual({t: {r["corpus"]} for t, r in table.items() if r["corpus"] != "-"},
                         {t: h for t, h in hands.items() if h})
        self.assertEqual({t: r["building"] for t, r in table.items() if r["site"] == HT},
                         {t: place[t] for t, r in table.items() if r["site"] == HT})
        for r in self.rows:                                                # Montecchi's rooms lie in the same buildings
            if r["room"][:5] in ("villa", "casa ") and r["room"] != "villa or casa":
                self.assertEqual(r["room"][:4], r["building"][:4], r["tablet"])

    # ------------------------------------------------------------------------------------------------ the known cases
    def test_the_file_of_the_known_cases(self):
        m, known = self.m, self.known
        self.assertEqual(list(known), ["archives", *m.PARTS])
        self.assertEqual([r["case"] for r in known["offices"]["rows"]], list(m.OFFICES))
        self.assertEqual({p: len(known[p]["rows"]) for p in m.PARTS}, dict(zip(m.PARTS, (15, 6, 6, 2, 2, 6, 6, 3))))
        self.assertEqual({name: tuple(x.values()) for name, x in known["archives"].items()}, {
            "KN": (1411, 74, 112), "PY": (576, 34, 144), "TH": (98, 17, 24), "KN ones": (1419, 76, 120),
            "PY ones": (577, 35, 145)})
        for r in (r for p in m.PARTS for r in known[p]["rows"]):
            self.assertEqual((list(r["labels"]), r["samples"]), (list(m.LABELS), 500))
            self.assertAlmostEqual(sum(r["labels"].values()), 100, delta=.4)
            self.assertEqual((r["E"], r["E_four"]), (sorted(r["E"]), sorted(r["E_four"])))
            self.assertTrue(0 <= r["C"] <= r["W"] <= 1, r)
        self.assertEqual(m.as_json(known), m.KNOWN_JSON.read_text(encoding="utf-8"))
        self.assertEqual((m.SAMPLES, m.QUICK_DEALS, m.KEPT), (500, 499, 62 / 76))

    def test_the_offices_again(self):
        """Some rows once more with fewer samples; and what each office is"""
        m, rows = self.m, self.rows
        pool = m.Pool([frozenset(k.split()) for k in ("grain", "grain", "oil", "wine figs", "people", "oil people")])
        self.assertEqual((pool.kinds, pool.often), (["figs", "grain", "oil", "people", "wine"], [1, 2, 2, 2, 1]))
        truth, rng = m.hands_of(rows, "militello"), random.Random(4)
        one_matter = lambda goods, some: bool(frozenset.intersection(*(goods[t] for t in some)))
        of = lambda h: sorted((t for t in truth if truth[t] == h), key=m.by_number)
        whole, batches = m.fields(pool, truth, rng), m.batches(pool, truth, rng, 3)
        self.assertTrue(all(one_matter(whole, of(h)) for h in truth.values()))
        self.assertTrue(all(one_matter(batches, of("9")[n:n + 3]) for n in range(0, 9, 3)))
        two = [m.fields(pool, truth, rng, who=("9", "6")) for _ in range(40)]
        alike = [statistics.mean(one_matter(x, of(h)) for x in two) for h in ("9", "6", "2")]
        self.assertEqual((alike[:2], alike[2] < .2), ([1, 1], True))
        lists = m.documents(pool, truth, rng)
        for h in truth.values():                                                    # only lists of people, or not one
            self.assertEqual(len({lists[t] == {"people"} for t in of(h)}), 1)
            self.assertEqual(len({"people" in lists[t] for t in of(h)}), 1)
        for name, label, low in (("in all tablets", m.ONE_MATTER, 90),
                                 ("everybody writes about everything", m.NO_MORE, 55)):
            got = m.rates("a test, " + name, m.of_an_office(name, rows, pool), 40)
            self.assertGreaterEqual(got["labels"][label], low, got)
            self.assertAlmostEqual(got["tablets"], 57 * 62 / 76, delta=3)

    def test_the_samples_of_linear_b(self):
        """They have the shape of ours: as many tablets a hand, each hand once, the first for hand 9, one of three
        tablets for hand 6, five of four tablets or more."""
        m, rng = self.m, random.Random(6)
        hands = {n: [{"goods": frozenset({n}), "place": "x"}] * n for n in range(2, 40)}
        with mock.patch.object(m, "KEPT", 1.1):
            tablets, places, out, big = m.drawn_like_ours(hands, SHAPE, rng)
        self.assertEqual(sorted(collections.Counter(h for h, _ in tablets).values(), reverse=True), SHAPE)
        self.assertEqual((out, big, set(places)), ((0, 5), {0, 1, 2, 3, 4}, {"x"}))
        self.assertEqual(len({goods for _, goods in tablets}), len(SHAPE))                         # no hand comes twice
        kept = [len(m.drawn_like_ours(hands, SHAPE, rng)[0]) for _ in range(200)]
        self.assertAlmostEqual(statistics.mean(kept), 57 * 62 / 76, delta=1)
        rooms = {n: [{"goods": frozenset({n}), "place": "xyz"[i % 3]} for i in range(3 * n)] for n in range(2, 40)}
        for only, want in ((("x", "y"), {"x", "y"}), (None, {"all"})):
            self.assertEqual({place for _ in range(20) for place in m.of_linear_b(rooms, SHAPE, only)(rng)[1]}, want)
        for site, some in m.HALF_A.items():
            self.assertEqual(len(some), len(set(some)))
            hands = {h: [1] for h in [*some, "another"]}
            self.assertEqual((set(m.half(hands, site, "A")), set(m.half(hands, site, "B"))), (set(some), {"another"}))

    def test_the_reader_of_linear_b(self):
        m = self.m
        for sign, want in (("GRA", "grain"), ("OVIS:m", "animals"), ("[OLE+PA", "oil"), ("*146", "cloth"),
                           ("*155VAS", "vessels"), ("VIṚ", "people"), ("BIG", None), ("*161+TELA", "cloth"),
                           ("WI", "hides"), ("KO", "spices"), ("*166+WE", "cloth"), ("*220VAS", "vessels"),
                           ("NI", "figs"), ("SA", None), ("*163", None)):
            self.assertEqual(m.good_of_b(sign), want, sign)
        for site, area, want in (("PY", "PY, Archives Complex, Room 7", "Room 7"), ("PY", "PY, Room 7 + Room 8", "-"),
                                 ("PY", "PY, Chasm (Room 7)", "Chasm"), ("KN", "KN, I3: NEP", "I3: NEP"),
                                 ("KN", "-", "-")):
            self.assertEqual(m.place_of_b(site, area), want, area)

    def made_up_archives(self, folder: Path) -> dict:
        """Search results in the form of DAMOS and a text in the form of linearb.xyz: hands 1 to 24, each with a good of
        its own, twelve tablets each, in two rooms"""
        signs, text = ("GRA", "OLE", "VIN", "VIR", "OVIS:m", "TELA"), []
        area = {"KN": ("KN, I3: NEP", "KN, C"), "PY": ("PY, Room 7", "PY, Room 8"),
                "TH": ("TH, Odos Pelopidou", "TH, Odos Oidipodos")}
        for site, rooms in area.items():
            hits = []
            for hand, n in itertools.product(range(1, 25), range(12)):
                number, sign = 100 * hand + n, signs[hand % 6]
                item = {"itemid": number, "itemheading": f"{site} Xa {number}", "writers": str(hand) + "?" * (n % 2),
                        "findarea": rooms[n % 2]}
                for line in range(1 + hand % 4):
                    for kind, word in (("logogram", sign), ("number", "1"), ("measure unit", "T")):
                        hits.append({**item, "lineid": f"{number}.{line}", "wordtype": kind, "wordcontent": word})
                if site == "KN":
                    text.append([f"KNXa{number}", {"site": "Knossos", "scribe": f"Scribe {hand}",
                                                  "transliteratedWords": [sign.split(":")[0], "1"]}])
            (folder / f"{site}_X.json").write_text(json.dumps({"hits": hits}), encoding="utf-8")
        file = folder / "LinearBInscriptions.js"
        file.write_text(f"var inscriptions = new Map(\n{json.dumps(text)[:-1]},]\n);", encoding="utf-8")
        return {"LINA_R772_DAMOS": str(folder), "LINA_LINEARB_JS": str(file)}

    def test_the_known_cases_from_local_copies(self):
        """--known-case from end to end on made-up archives, all at once and one part again with the same result"""
        m = self.m
        with tempfile.TemporaryDirectory() as name, contextlib.redirect_stdout(io.StringIO()):
            env, out = self.made_up_archives(Path(name)), Path(name) / "known.json"
            halves = {site: [str(h) for h in range(1, 13)] for site in ("KN", "PY")}
            with mock.patch.dict(os.environ, env), mock.patch.multiple(m, KNOWN_JSON=out, HALF_A=halves, rates=(
                    lambda case, draw, rates=m.rates: rates(case, draw, 6))), mock.patch.object(
                        m, "without_a_hand", return_value=named("ab", "a", "c", "d")):
                m.main(["--known-case"])
                first = out.read_bytes()
                m.main(["--known-case", "thebes"])
                self.assertEqual(out.read_bytes(), first)
        found = json.loads(first)
        self.assertEqual((list(found), list(found["offices"])), (list(self.known), list(self.known["offices"])))
        for part in m.PARTS:
            self.assertEqual([r["case"] for r in found[part]["rows"]], [r["case"] for r in self.known[part]["rows"]])
        self.assertEqual(found["archives"]["TH"], {"tablets": 288, "hands": 24, "three_lines": 144})
        for r in (*found["knossos"]["rows"], *found["thebes"]["rows"], found["other_readings"]["rows"][-1]):
            self.assertEqual((r["W"], r["labels"][m.ONE_MATTER] > 60), (1, True), r)

    def test_the_known_cases_say_what_they_need(self):
        before = self.m.KNOWN_JSON.read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            for given in ({}, {"LINA_R772_DAMOS": folder}, {"LINA_LINEARB_JS": folder},
                          {"LINA_R772_DAMOS": folder + "/no"}):
                env = {k: v for k, v in os.environ.items() if k not in ("LINA_R772_DAMOS", "LINA_LINEARB_JS")}
                with mock.patch.dict(os.environ, {**env, **given}, clear=True):
                    for argv in (["--known-case"], ["--known-case", "pylos"]):
                        with self.assertRaisesRegex(SystemExit, "R772: missing: .*Nothing was made") as told:
                            self.m.main(argv)
                        for name in ("LINA_R772_DAMOS", "LINA_LINEARB_JS"):
                            self.assertEqual(name in str(told.exception), not Path(given.get(name, "nothing")).exists())
        self.assertEqual(self.m.KNOWN_JSON.read_bytes(), before)

    # ----------------------------------------------------------------------------------------- the report of the run
    def test_the_report_of_a_made_up_office(self):
        """Every number of the report by another way"""
        m, lot = self.m, random.Random(21)
        plan = {r["tablet"]: lot.sample(self.KIND, lot.choice((0, 1, 1, 1, 2, 3))) for r in self.rows}
        d = self.found(lambda t, r: plan[t])
        ours, place = m.agreed(self.rows), {r["tablet"]: r["building"] for r in self.rows}
        goods = {t: frozenset(g) for t, g in plan.items() if g}
        with_ = lambda hands, keep=lambda t: True: [t for t in hands if t in goods and keep(t)]
        x, beside = d["decides"], d["beside_it"]
        mine = with_(ours)
        self.assertAlmostEqual(x["all"]["W"], self.w_by_hand([ours[t] for t in mine], [goods[t] for t in mine]),
                               places=8)
        self.assertEqual([x[k]["tablets"] for k in ("all", "without_two", "four_or_more")], [
            len(mine), len(with_(ours, lambda t: ours[t] not in ("9/9", "6/6"))),
            len(with_(ours, lambda t: ours[t] in ("9/9", "2/2", "1/1", "5/5", "8/8")))])
        self.assertEqual(x["label"], m.label(x["all"], x["without_two"], x["four_or_more"]["E"]))
        want = {"the hands of Militello": with_(m.hands_of(self.rows, "militello")),
                "the hands of GORILA V": with_(m.hands_of(self.rows, "gorila5")),
                "the hands of Montecchi": with_(m.hands_of(self.rows, "montecchi")), "dealt among all tablets": mine,
                "dealt inside the rooms": mine, "without people": with_(ours, lambda t: goods[t] - {"people"}),
                "tablets with one good only": with_(ours, lambda t: len(goods[t]) == 1),
                "one good drawn from each tablet": mine, "the villa alone": with_(ours, lambda t: place[t] == "villa"),
                "the Casa del Lebete alone": with_(ours, lambda t: place[t] == "casa"),
                "Khania": with_(m.hands_of(self.rows, "gorila5", "Khania")),
                "Zakros": with_(m.hands_of(self.rows, "gorila5", "Zakros"))}
        self.assertEqual({k: v["tablets"] for k, v in beside.items()}, {k: len(v) for k, v in want.items()})
        room, seen = {r["tablet"]: r["room"].rstrip("?") for r in self.rows}, set()
        for part, where in ((x["all"], place.get), (beside["dealt among all tablets"], lambda t: "all"),
                            (beside["dealt inside the rooms"], room.get)):
            self.assertEqual(part["W"], x["all"]["W"])
            self.assertAlmostEqual(part["C"], self.c_by_hand([ours[t] for t in mine], [goods[t] for t in mine],
                                                             list(map(where, mine))), places=8)
            seen.add(part["C"])
        self.assertEqual(len(seen), 3)                                               # three ways to deal, three values
        some = want["without people"]
        self.assertAlmostEqual(beside["without people"]["W"], self.w_by_hand(
            [ours[t] for t in some], [goods[t] - {"people"} for t in some]), places=8)
        self.assertFalse({"label"} & {k for v in beside.values() for k in v})                # no label for a side count
        many = [h for h, n in collections.Counter(map(ours.get, mine)).items() if n > 1]
        left = {h: [t for t in mine if ours[t] != h] for h in many}
        again = lambda ts: m.count([(ours[t], goods[t]) for t in ts], [place[t] for t in ts], random.Random(1), 9)["E"]
        e = {h: again(ts) for h, ts in left.items()}
        for which, best in (("lowest", min), ("highest", max)):
            self.assertAlmostEqual(d["each_hand_left_out"][which]["E"], best(e.values()), places=8)
            self.assertAlmostEqual(e[d["each_hand_left_out"][which]["without"]], best(e.values()), places=8)
        table = {t: (h, v[0], set(v[1:])) for h, x in d["hands_and_goods"].items() for t, v in x["tablets"].items()}
        self.assertEqual(table, {t: (ours[t], place[t], set(goods[t])) for t in mine})
        for h, v in d["hands_and_goods"].items():
            both = [goods[a] & goods[b] for a, b in itertools.combinations([t for t in mine if ours[t] == h], 2)]
            self.assertEqual((v["pairs"], v["that_share"]), (len(both), sum(map(bool, both))))
        self.assertEqual({t: set(v["goods"]) for t, v in d["other_tablets"].items()},
                         {t: set(g) for t, g in goods.items() if t not in ours})
        # and the printed report says the same, the table last
        lines = m.results_lines(d, self.known)
        text = "\n".join(lines)
        self.assertIn(f"THE COUNT THAT DECIDES: {x['label']}\n   all agreed hands: W {100 * x['all']['W']:.0f}, C ",
                      text)
        self.assertEqual((lines[lines.index("THE SENTENCE") + 1], lines[lines.index("IN THE PAPER") + 1]),
                         (d["sentence"], d["in_the_paper"]))
        at = text.index("THE HANDS AND THEIR GOODS")
        for part in ("HOW OFTEN THIS LABEL", "BESIDE IT", "THE SENTENCE", "IN THE PAPER"):
            self.assertLess(text.index(part), at)
        for name in m.LABELS:                                                     # one label in it, that of the count
            self.assertEqual(len(re.findall(rf"\b{name}\b", text)), int(name == x["label"]), name)

    def test_the_self_test(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(self.m.selftest(), out.getvalue())
        with mock.patch.object(self.m, "HIGH", 1.1):
            self.assertFalse(self.m.selftest(say=lambda line: None))

    # ---------------------------------------------------------------------------------------- the refusals and the run
    def test_no_test_can_count_linear_a(self):
        self.assertNotEqual(self.m.CORPUS.resolve(), REAL_CORPUS)
        with self.assertRaisesRegex(AssertionError, "no test reads goods beside the hands of Linear A"):
            self.m.count_all(dict.fromkeys(range(1001)), self.rows, registered=True)

    def test_the_program_refuses_the_real_corpus(self):
        """Without the word `registered` a corpus of its size is not read, whatever calls for it."""
        m = load()
        with self.assertRaisesRegex(SystemExit, "nobody reads goods beside the hands .*nothing was counted"):
            m.with_goods(dict.fromkeys(range(1001)), self.rows)
        self.assertEqual(PROGRAM.read_text(encoding="utf-8").count("registered=True"), 1)            # in build() alone

    def test_which_files_the_run_reads_and_writes(self):
        self.assertEqual(self.paths, (REAL_CORPUS, REPORT, RESULTS))
        self.assertIn(REAL_CORPUS.relative_to(ROOT).as_posix(), self.m.PINNED)

    def test_nothing_is_counted_without_an_argument(self):
        with mock.patch.multiple(self.m, build=mock.DEFAULT, known_case=mock.DEFAULT, count_all=mock.DEFAULT) as run:
            for argv in ([], ["--register"], ["registered"], ["--registered", "--selftest"], ["--known-case", "a"]):
                with self.assertRaisesRegex(SystemExit, "nothing was counted.*--registered"):
                    self.m.main(argv)
            self.assertFalse(any(x.called for x in run.values()))

    def test_the_run_stops_if_a_file_has_changed(self):
        pins = {f: self.m.sha(ROOT / f) for f in self.m.PINNED}
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(self.m, "build", side_effect=AssertionError), \
                mock.patch.object(self.m, "OUT_JSON", Path(folder) / "report.json"):
            other = Path(folder) / "registration.md"
            with mock.patch.object(self.m, "REGISTRATION", other):
                with self.assertRaisesRegex(SystemExit, "registration is missing.*nothing was counted"):
                    self.m.main(["--registered"])
                for change in ({self.m.PINNED[1]: "0" * 64}, {self.m.PINNED[0]: None}, {self.m.PINNED[-1]: "f" * 64}):
                    kept = {f: h for f, h in {**pins, **change}.items() if h}
                    other.write_text("".join(f"| `{f}` | `{h}` |\n" for f, h in kept.items()), encoding="utf-8")
                    with self.assertRaisesRegex(SystemExit, f"not the registered files: {re.escape(*change)}; nothing"):
                        self.m.main(["--registered"])
                other.write_text("".join(f"| `{f}` | `{h}` |\n" for f, h in pins.items()), encoding="utf-8")
                with mock.patch.object(self.m, "selftest", return_value=False):
                    with self.assertRaisesRegex(SystemExit, "self-test failed; nothing was counted"):
                        self.m.main(["--registered"])

    def test_the_whole_run_on_a_made_up_corpus(self):
        """--registered from end to end; the corpus is the made-up one, and the files go into a folder of their own. A
        second run is refused; a second count gives the same report."""
        m, count = self.m, self.m.count_all
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out:
            report, results = Path(folder) / "report.json", Path(folder) / "results.txt"
            with mock.patch.multiple(m, OUT_JSON=report, OUT_RESULTS=results, count_all=lambda *x, **more: count(
                    *x, **{"deals": 199, **more}), pins=lambda: {f: m.sha(ROOT / f) for f in m.PINNED}):
                m.main(["--registered"])
                first = report.read_bytes(), results.read_bytes()
                with self.assertRaisesRegex(SystemExit, "the one run has been made.*nothing was counted"):
                    m.main(["--registered"])
                self.assertEqual((report.read_bytes(), results.read_bytes()), first)
                d, text = json.loads(first[0]), first[1].decode("utf-8")
                self.assertEqual(m.build(), d)
        self.assertEqual((d["round"], d["registered"], d["corpus_sha256"]), ("r772", True, m.sha(m.CORPUS)))
        x = d["decides"]
        self.assertEqual((x["label"], x["all"]["tablets"], x["all"]["W"]), (m.ONE_MATTER, 57, 1))
        self.assertEqual((d["sentence"], d["in_the_paper"]), (m.sentence(d, self.known), m.in_the_paper(d, self.known)))
        self.assertEqual(text, "\n".join(m.results_lines(d, self.known)) + "\n")
        self.assertIn(text, out.getvalue())

    # -------------------------------------------------------------------------------------------------------- the ban
    def test_the_ban(self):
        """Before the run the results say that there are none, and no file of the round holds a report. After it both
        are there, and the last test holds them against a second count."""
        text, files = RESULTS.read_text(encoding="utf-8"), {p.name for p in REPORT.parent.iterdir()}
        if REPORT.exists():
            self.assertTrue(text.startswith(NOT_RUN.split("\n")[0]) and "\nTHE COUNT THAT DECIDES: " in text)
        else:
            self.assertEqual((text, files), (NOT_RUN, {"README.md", "hands.tsv", "known_cases.json"}))
            for path in (self.m.REGISTRATION, REPORT.parent / "README.md", self.m.HANDS_TSV, self.m.KNOWN_JSON):
                for word in ("THE COUNT THAT DECIDES", "THE HANDS AND THEIR GOODS", "hands_and_goods", "decides"):
                    self.assertNotIn(word, path.read_text(encoding="utf-8"), path.name)

    def test_a_hand_in_any_list_keeps_a_tablet_out(self):
        """On made-up records: HT 6 has a hand in GORILA V and with Montecchi alone, HT 61 with Militello alone, HT 999
        only in the corpus itself, on its other side; none of them is opened. HT 2 and HT 154b have no hand anywhere."""
        corpus = {"HT6a": Sealed(side("GRA 5")), "HT61": Sealed(side("OLE 1")), "HT999a": Sealed(side("VIN 1")),
                  "HT999b": Sealed({**side("NI 1"), "scribe": "HT Scribe 7"}), "HT2": side("CYP 1 / VIN 3"),
                  "HT154b": side("*21F[ 3"), "HT3": side("DA-ME 3"), "KH1": {**side("GRA 1"), "site": "Khania"}}
        found = self.m.without_a_hand(corpus, self.rows)
        self.assertEqual(sorted(map(sorted, found)), [["animals"], ["spices", "wine"]])

    @real
    def test_the_known_cases_read_no_tablet_with_a_hand(self):
        """The offices take goods from the tablets of Haghia Triada without a hand in any list. The records of all
        others are sealed, so that a touch of their text would fail; the numbers are those of the known cases."""
        m, corpus = self.m, json.loads(REAL_CORPUS.read_text(encoding="utf-8"))
        listed = {r["tablet"] for r in self.rows}
        sealed = {k: Sealed(r) if m.tablet_of(k) in listed or r["scribe"] else r for k, r in corpus.items()}
        self.assertGreater(len(corpus), 1000)                                     # so that the refusal knows it
        with self.assertRaisesRegex(AssertionError, "was touched"):
            m.goods_of([next(r for r in sealed.values() if isinstance(r, Sealed))])
        pool = m.Pool(m.without_a_hand(sealed, self.rows))
        said = self.known["offices"]
        self.assertEqual((len(pool.goods), dict(zip(pool.kinds, pool.often))),
                         (said["tablets_without_a_hand"], said["kinds"]))

    def test_the_program_needs_nothing_else(self):
        """The standard library alone, no path of a machine, no line above 120 characters"""
        for path in (PROGRAM, Path(__file__)):
            text = path.read_text(encoding="utf-8")
            self.assertLessEqual(set(re.findall(r"^(?:import|from) (\w+)", text, re.M)), set(sys.stdlib_module_names))
            self.assertLessEqual(max(map(len, text.split("\n"))), 120, path.name)
            self.assertNotRegex(text, r"\b[A-Z]:[/\\]\w")

    # ------------------------------------------------------------------------------------------------- the registration
    def registration(self) -> str:
        return " ".join(self.m.REGISTRATION.read_text(encoding="utf-8").replace("\n> ", "\n").split())

    def test_the_hashes_in_the_registration(self):
        want = {"analysis/r772_scribes_and_goods.py", "tests/test_r772_scribes_and_goods.py", "reports/r772/hands.tsv",
                "reports/r772/known_cases.json", "data/corpus_2026_12_25/linear_a_2026_12_25.json"}
        pins = self.m.pins()
        self.assertEqual((set(self.m.PINNED), set(pins)), (want, want))
        self.assertEqual({f: self.m.sha(ROOT / f) for f in pins}, pins)

    def test_the_table_in_the_registration(self):
        """Line for line the one that the program makes from the known cases"""
        lines, some = self.m.REGISTRATION.read_text(encoding="utf-8").split("\n"), self.m.table_lines(self.known)
        at = lines.index(some[0])
        self.assertEqual(lines[at:at + len(some)], some)
        self.assertEqual((lines[at - 1], lines[at + len(some)]), ("", ""))
        self.assertLessEqual(len(lines), 321)

    def test_the_sentences_in_the_registration(self):
        """Word for word those of the program; the numbers of the run stand as gaps, those of the known cases are filled
        in."""
        text, m = self.registration(), self.m
        gaps = {k: f"{{{k}}}" for k in "tablets W C E p E_four W_two C_two p_two W_plain C_plain".split()}
        say = lambda some: some.format(**{**m.quoted(self.known), **gaps}).strip()
        for some in (m.BEGINNING, m.END):
            self.assertIn(f'"{say(some)}"', text)
        for name, some in (*m.SENTENCES.items(), *m.SHORT_SENTENCES.items()):
            self.assertIn(f'**{name}:** "{say(some)}"', text)
        for name, when in ((m.ONE_MATTER, "p < 0.01 and E ≥ 0.55 in both counts, and E ≥ 0.55 for the hands with four "
                                          "tablets or more"),
                           (m.ONE_DAY, "the same, but the hands with four tablets or more fall short of 0.55"),
                           (m.LESS, "p < 0.01 in both counts, and E < 0.55 in one of them or in both"),
                           (m.TWO_HANDS, "p < 0.01 with all hands, but not without hands 9 and 6"),
                           (m.NO_MORE, "p ≥ 0.01 and E < 0.10 in both counts"), (m.OPEN, "everything else")):
            self.assertIn(f"| {name} | {when} |", text)

    def test_the_numbers_in_the_registration(self):
        """Those in its text that come from the known cases"""
        text, m = self.registration(), self.m
        rows = {r["case"]: r for p in m.PARTS for r in self.known[p]["rows"]}
        of = lambda case, *names: f"{sum(rows[case]['labels'][n] for n in names):.0f}"
        dealt = lambda which, how: of(f"{which}, dealt {how}", m.ONE_MATTER, m.ONE_DAY)
        alone = "Knossos, foods and people alone, half A, dealt inside a room"
        for phrase in (
                f"of the {self.known['offices']['tablets_without_a_hand']} of them that name a known good",
                f"in {dealt('Knossos, half A', 'among all')} and {dealt('Pylos, half A', 'among all')} of 100 samples",
                f"inside a room in {dealt('Knossos, half A', 'inside a room')} and "
                f"{dealt('Pylos, half A', 'inside a room')}",
                f"comes in {of('three tablets in a row', m.ONE_MATTER)} of 100 such offices, the second in "
                f"{of('three tablets in a row', m.ONE_DAY)}",
                f"in {of('in two thirds', m.TWO_HANDS)} of 100 offices in which every scribe keeps to a matter in two "
                "thirds of the tablets",
                f"in {of('hands 9 and 6 in all, the others in none', m.TWO_HANDS)} of 100 in which only these two "
                "hands do",
                f"in {of(alone, m.NO_MORE)} of 100 samples of the foods and people of Knossos, half A, inside a room"):
            self.assertIn(phrase, text)
        # "no office with fields in all tablets gets it, whoever has the true hands"
        self.assertEqual({r["labels"][m.NO_MORE] for case, r in rows.items() if case.startswith("in all")}, {0})
        # "and hardly anywhere else" in Linear B
        self.assertLess(max(r["labels"][m.NO_MORE] for case, r in rows.items() if case not in m.OFFICES and
                            case != alone), 1)

    def test_the_expectation_of_the_lead(self):
        """It names every label, and the cases are a hundred."""
        text = self.registration().partition("## The lead's expectation ")[2].partition(" ## ")[0]
        if "[LEAD]" in text:
            self.skipTest("the lead's expectation is still a gap in the registration")
        found = {name: int(n) for name, n in re.findall(r"([A-Z]+(?:_[A-Z]+)*),? in (\d+)", text)}
        self.assertEqual((set(found), sum(found.values())), (set(self.m.LABELS), 100))

    # ------------------------------------------------------------------------------------------------- after the run
    @unittest.skipUnless(REPORT.exists(), "before the registered run")
    def test_a_fresh_count_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        # a report on another corpus, such as a made-up one, is no leave to count this one
        self.assertEqual(report["corpus_sha256"], self.m.sha(REAL_CORPUS))
        m = load()                                                                # as it is, with the real corpus
        self.assertEqual(m.build(), report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(m.results_lines(report, self.known)) + "\n")


if __name__ == "__main__":
    unittest.main()
