"""R770: the rules of reading on made-up texts, the count and its two lines on cases worked out by hand, the sentences
for every outcome, the whole run on a made-up corpus, the refusals, and the registration held against the files and the
known cases (analysis/r770_beginnings_and_ends.py).

The ban: before the registered run nobody computes how varied Linear A's first and last signs are, and no file of the
round holds a number of it. For all tests the program has a made-up corpus in the place of the real one, and its count
refuses a corpus as large as the real one. The real one is read for the number of its words alone, and while it is,
nothing that leads to the outcome can be called. After the run the last test makes the report again, if it is a report
on this very corpus."""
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
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
REAL_CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
REAL_SHA = "0267c034c34b6fbc376af305d82f40dba05f58b5eeabb826441539bd9c38bc85"
REPORT = ROOT / "reports" / "r770" / "beginnings_and_ends.json"
RESULTS = ROOT / "analysis" / "r770_beginnings_and_ends_results.txt"
NOT_RUN = """R770 -- DO LINEAR A'S WORDS BEGIN WITH FEWER DIFFERENT SIGNS THAN THEY END WITH? (registered)

Not run yet. The design is registered in docs/R770_BEGINNINGS_AND_ENDS_REGISTRATION.md; the known cases stand in
reports/r770/known_cases.txt. The run on Linear A writes its result into this file.
"""
LEAD_TO_THE_OUTCOME = ("with_a_vowel", "variety", "edges", "without_vowels", "interval", "one_vote_each", "pairs",
                       "by_chance", "measure", "table_of", "count", "numbers", "sentence", "in_the_paper", "build")
LOST = "\U0001076b"
HT = "Haghia Triada"
MINUS = "\N{MINUS SIGN}"


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"t770_{name}", ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def record(text: str, support="Tablet", site=HT) -> dict:
    """A record from rows parted by '/'. '~' is a lost sign that only the line of text has."""
    tokens, line = [], ""
    for i, row in enumerate(text.split("/")):
        if i:
            tokens, line = tokens + ["\n"], line + "\n"
        for t in row.split():
            line += LOST if t == "~" else t
            tokens += [] if t == "~" else [t]
    return {"support": support, "site": site, "transliteratedWords": tokens, "words": list(tokens),
            "parsedInscription": line}


def split(*words) -> list:
    return [tuple(w.split("-")) for w in words]


def on_the_line(vowels: str = "") -> list:
    """Eight words with four first signs, two of each, and six last signs, two, two and four times one: the varieties
    are 2 and 2.5 bits. `vowels`: four plain vowels in the place of the four first signs."""
    first = vowels or ("ka", "mi", "tu", "re")
    return [(first[i // 2], "pa", last) for i, last in enumerate(("na", "ti", "na", "ti", "su", "we", "ko", "ze"))]


class BeginningsAndEnds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = m = load("r770_beginnings_and_ends")
        cls.known = json.loads(m.KNOWN_JSON.read_text(encoding="utf-8"))
        cls.names = m.names_of_linear_b("Knossos")
        folder, count = tempfile.TemporaryDirectory(), m.count
        cls.addClassCleanup(folder.cleanup)
        cls.paths = m.CORPUS, m.OUT_JSON, m.OUT_RESULTS                            # as the registered run has them
        m.CORPUS = Path(folder.name) / "made_up_corpus.json"
        m.CORPUS.write_text(json.dumps(m.R761.in_the_form_of_linear_a(cls.names), ensure_ascii=False), encoding="utf-8")

        def count_no_real_corpus(corpus: dict, *rest) -> dict:
            if len(corpus) > 1000:
                raise AssertionError("no test counts the first and the last signs of Linear A")
            return count(corpus, *rest)

        m.count = count_no_real_corpus

    def words(self, *texts, aside=None, accounts=False, **named) -> dict:
        found = self.m.whole_words({**{f"X {i}": t for i, t in enumerate(texts)}, **named}, aside, accounts)
        return {"-".join(w): at for w, at in found.items()}

    # ------------------------------------------------------------------------------------------ the words of Linear A
    def test_which_words_are_read(self):
        text = ("DI-NA-U 3 / KA-RA[ 2 / ]TA-NA-RE 1 / A-[?]-RA 1 / KU-RO 7 / KI-RO 1 / SA-RA₂ 2 / PO-TO-KU-RO 9 / TA "
                "4 / PU-VIN 1 / A-AROM-TE 2 / GRA 5 / DA-U-*49 1 / KA-RA-*21F 2 / TA₂-RA₂-WA 1 / PA₃-RE 1 / AU-TA-RE 1")
        self.assertEqual(self.words(record(text)), {w: {HT} for w in (
            "di-na-u", "da-u-*49", "ka-ra-qi", "ta-ra-wa", "pa-re", "a-ta-re")})

    def test_a_lost_sign_beside_a_word(self):
        for text in ("~ A-RA-MI 1", "A-RA-MI ~", "3 / ~ A-RA-MI 1", "TA-NA 1 A-RA-MI ~ / 3"):
            self.assertNotIn("a-ra-mi", self.words(record(text)), text)
        for text in ("A-RA-MI 1 ~", "~ / A-RA-MI 1", "A-RA-MI / ~", "~ 2 A-RA-MI 3", "A-RA-MI ~ / A-RA-MI 2"):
            self.assertIn("a-ra-mi", self.words(record(text)), text)

    def test_texts_of_every_kind(self):
        """The accounts are tablets, bars and lames; the count that decides takes every text."""
        for support in ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)"):
            self.assertEqual(len(self.words(record("A-MI 1", support=support), accounts=True)), 1, support)
        for support in ("Nodule", "Roundel", "Stone vessel", "Clay vessel", "Metal object"):
            self.assertEqual(self.words(record("A-MI 1", support=support)), {"a-mi": {HT}}, support)
            self.assertEqual(self.words(record("A-MI 1", support=support), accounts=True), {}, support)

    def test_every_word_counts_once(self):
        """Words alike but for the last sign all count, unlike in R767; a word with a special sign is that with the
        plain one."""
        found = self.words(HT1a=record("KA-RU-NO 1 / KA-RU-NO 2"), HT1b=record("KA-RU-NO 3 / RA₂-TI-NA 1"),
                           KH1=record("KA-RU-NA 1 / RA-TI-NA 4", site="Khania"))
        self.assertEqual(found, {"ka-ru-no": {HT}, "ka-ru-na": {"Khania"}, "ra-ti-na": {HT, "Khania"}})

    def test_long_groups_of_signs_are_no_words(self):
        ten, eleven = "-".join(["TA-RA"] * 5), "-".join(["TA-RA"] * 5 + ["TA"])
        self.assertEqual(self.words(record(f"{ten} 1 / {eleven} 1")), {ten.lower(): {HT}})

    def test_doubtful_words(self):
        one = record("A-RA-MI 1 / KA-RU-NO 2")
        self.assertEqual(set(self.words(one)), {"a-ra-mi", "ka-ru-no"})
        self.assertEqual(set(self.words(one, aside={"X 0": {0}})), {"ka-ru-no"})

    # ------------------------------------------------------------------------------------------- the count, by hand
    def test_which_words_count(self):
        m = self.m
        self.assertEqual([m.counts(w) for w in split("ka-ra", "ka-ra-ta", "*301-ra-ta", "ka-ra-*118", "ka-*301-ta",
                                                     "a-ra-ta-ma")], [False, True, False, False, True, True])
        self.assertEqual([m.with_a_vowel(w) for w in split("a-ra-ta", "u-ra-ta", "ka-a-ta", "*301-ra-ta", "ja-ra-ta")],
                         [True, True, False, False, False])

    def test_the_variety_by_hand(self):
        for votes, want in (({"a": 1}, 0), ({"a": 7}, 0), ({"a": 1, "b": 1}, 1), (dict.fromkeys("abcdefgh", 3), 3),
                            ({"a": 2, "b": 1, "c": 1}, 1.5), ({"a": .5, "b": .25, "c": .25}, 1.5)):
            self.assertAlmostEqual(self.m.variety(votes), want, places=12, msg=votes)

    def test_the_two_lines_by_hand(self):
        """Exactly on a line is on it; one word more or less is not."""
        m, words = self.m, on_the_line()
        self.assertEqual((m.edges(words), m.without_vowels(words)), (.5, .5))
        self.assertEqual(m.label(m.edges(words), m.without_vowels(words)), m.BEGINNINGS)
        turned = [w[::-1] for w in words]
        self.assertEqual((m.edges(turned), m.label(m.edges(turned), 0)), (-.5, m.ENDS))
        more = words + split("wa-pa-na")
        self.assertTrue(.1 < m.edges(more) < .2)
        self.assertEqual({m.label(m.edges(some), m.without_vowels(some)) for some in (more, [w[::-1] for w in more])},
                         {m.OPEN})
        # the same eight words with plain vowels in front, and beside them eight others that are as varied at both ends
        level = [(a, "pa", b) for a, b in zip(("qe", "ju", "do", "si"), ("ma", "ro", "ta", "di"))]
        both = on_the_line("aeiu") + level
        self.assertEqual((m.without_vowels(both), m.without_vowels(on_the_line("aeiu"))), (0, 0))
        self.assertEqual([m.label(m.edges(on_the_line("aeiu")), x) for x in (0, .5)], [m.VOWELS, m.BEGINNINGS])
        # a second way: the shares themselves
        for some in (words, more, both):
            share = lambda place: [k / len(some) for k in collections.Counter(w[place] for w in some).values()]
            h = lambda place: -sum(p * math.log2(p) for p in share(place))
            self.assertAlmostEqual(m.edges(some), h(-1) - h(0), places=9)

    def test_the_lines_of_the_label(self):
        m = self.m
        self.assertEqual([m.label(*x) for x in ((.5, .5), (.5, .499999), (.499999, .9), (2, .5), (.5, -2), (-.5, .9),
                                                (-.499999, -.9), (0, 0), (-3, 3))],
                         [m.BEGINNINGS, m.VOWELS, m.OPEN, m.BEGINNINGS, m.VOWELS, m.ENDS, m.OPEN, m.OPEN, m.ENDS])
        self.assertEqual(m.LABELS, ("FEW_BEGINNINGS", "VOWELS_FIRST", "OPEN", "FEW_ENDS"))
        self.assertEqual([m.shown(x) for x in (.5, .4996, .5004, -.5, -.4996, .2249, -.034, .004, -.004, 1.2)],
                         ["+0.50", "+0.4996", "+0.5004", f"{MINUS}0.50", f"{MINUS}0.4996", "+0.22", f"{MINUS}0.03",
                          "0.00", "0.00", "+1.20"])
        self.assertEqual([m.form(*x) for x in ((.5, .5), (.5, .4), (.499, .9), (.005001, 0), (.004, 0), (-.004, 0),
                                               (-.0051, 0), (-.4999, 1), (-.5, 1))],
                         [m.BEGINNINGS, m.VOWELS, "above", "above", "level", "level", "below", "below", m.ENDS])

    def test_the_interval(self):
        """Of 400 draws of the words ten lie below it and ten above."""
        m = self.m
        words = [w for w in m.as_signs(self.names, True) if m.counts(w)]
        low, high = m.interval(words, random.Random(3), 400)
        rng = random.Random(3)
        found = [m.edges(rng.choices(words, k=len(words))) for _ in range(400)]
        self.assertEqual((sum(e < low for e in found), sum(e > high for e in found)), (10, 10))
        self.assertTrue(low < m.edges(words) < high)

    def test_a_family_has_one_vote(self):
        """a-ra-ta goes with a-ra-to (another last sign), ka-ra-ta (another first one) and pu-a-ra-ta (one more),
        du-ni-ka with none. First signs: a 2/4, ka 1/4, pu 1/4, du 1, of 2 votes; last signs: ta 3/4, to 1/4, ka 1."""
        m, words = self.m, split("a-ra-ta", "a-ra-to", "ka-ra-ta", "pu-a-ra-ta", "du-ni-ka")
        votes, families = m.one_vote_each(words)
        self.assertEqual((families, [votes[w] for w in words]), (2, [.25, .25, .25, .25, 1]))
        first, last = .25 * 2 + 2 * .125 * 3 + .5, .375 * math.log2(8 / 3) + .125 * 3 + .5
        self.assertAlmostEqual(m.edges(words, votes), last - first, places=8)
        self.assertEqual(m.one_vote_each(split("a-ra-ta", "ra-ta-ni", "a-ni-ta", "ta-ra-a"))[1], 4)

    def test_the_pairs(self):
        m, words = self.m, split("pa-ra-ne", "a-pa-ra-ne", "pa-ra-ne-ti", "i-a-pa-ra-ne", "ra-ne", "ta-pa", "ta-pa-ra")
        self.assertEqual(m.pairs(words), ([tuple(split("a-pa-ra-ne", "pa-ra-ne")),
                                           tuple(split("i-a-pa-ra-ne", "a-pa-ra-ne"))],
                                          [tuple(split("pa-ra-ne-ti", "pa-ra-ne"))]))
        # two words of four signs, two of three; the shares of the second to fourth sign meet those of the first to
        # third: 2 x 2 x (1/2 x 1) x (1 x 1/2) x (1 x 1) = 1
        self.assertAlmostEqual(m.by_chance(split("a-pa-ra-ne", "i-ta-ra-ne", "pa-ra-ne", "pa-ti-ne")), 1)
        # as many as when every word is made that the signs of each place allow
        some = split("a-pa-ra-ne", "a-ta-ra-ti", "u-pa-mi-ne", "pa-ra-ne", "ta-ra-ti", "pa-mi-ti")
        long, short = [list(zip(*[w for w in some if len(w) == n])) for n in (4, 3)]
        alike = sum(a[1:] == b for a in itertools.product(*long) for b in itertools.product(*short))
        self.assertAlmostEqual(m.by_chance(some), 3 * 3 * alike / (3 ** 4 * 3 ** 3))
        self.assertEqual([m.above_chance(*x) for x in ((4, .5), (3, .5), (0, .1), (10, 4), (9, 4))],
                         [True, False, False, True, False])

    # ------------------------------------------------------------------------------------------------ the known cases
    def test_the_known_numbers_of_linear_b_again(self):
        """The names of persons, read by Linear A's rules; and the same by a count of its own."""
        m, rows = self.m, self.m.ancient(self.known, "names", "Linear B")
        for site, name in m.PERSONS.items():
            words = {m.plain(w) for w in m.names_of_linear_b(site)}
            got = m.measure(sorted(words))
            self.assertEqual({k: round(got[k], 3) for k in rows[name]["whole"]}, rows[name]["whole"], site)
            ends = [(w[0], w[-1]) for w in words if len(w) > 2 and all(s[0] != "*" for s in (w[0], w[-1]))]
            shares = [[k / len(ends) for k in collections.Counter(x).values()] for x in zip(*ends)]
            first, last = (-sum(p * math.log2(p) for p in some) for some in shares)
            whole = rows[name]["whole"]
            self.assertEqual((len(ends), round(last - first, 3)), (whole["words"], whole["E"]))

    def test_the_rows_of_the_known_cases(self):
        """What a row says of its draws follows from the draws themselves."""
        m = self.m
        self.assertEqual(list(self.known), list(m.PARTS))
        number = {part: (len(self.known[part]), sum(r["draws"] > 0 for r in self.known[part])) for part in m.PARTS[:6]}
        self.assertEqual(number, {"persons": (47, 45), "places": (63, 59), "mixtures": (86, 86), "texts": (117, 108),
                                  "dictionary": (92, 88), "ancient": (30, 27)})
        for part in m.PARTS[:6]:
            for r in self.known[part]:
                self.assertEqual({"each", "whole", "low"} & set(r) >= ({"low"} if r["draws"] else set()), True)
                if r["draws"] and part in ("persons", "places", "mixtures"):
                    e, front, end = (m.each(r, k) for k in ("E", "front", "end"))
                    share = lambda hits: 100 * sum(hits) / r["draws"]
                    self.assertEqual({len(e), len(front), len(end)}, {r["draws"]})
                    self.assertAlmostEqual(statistics.mean(e) / 1000, r["E"], delta=.0011)
                    self.assertAlmostEqual(statistics.mean(front), r["front"], delta=.006)
                    self.assertAlmostEqual(statistics.mean(end), r["end"], delta=.006)
                    self.assertAlmostEqual(share(v >= 500 for v in e), r[m.BEGINNINGS] + r[m.VOWELS], delta=2.1)
                    self.assertAlmostEqual(share(v <= -500 for v in e), r[m.ENDS], delta=2.1)
                    self.assertAlmostEqual(share(a >= b and a + b >= 5 for a, b in zip(front, end)),
                                           r["as many at the front"], delta=.06)
                    self.assertEqual(sum(5 <= a <= 8 for a in front), r["5 to 8 at the front"])

    def test_how_many_words_begin_with_a_vowel(self):
        """The share in a list, by hand; and the lists that have about Linear A's, by another way through the rows"""
        m, known = self.m, self.known
        self.assertEqual(m.measure(split("a-ra", "e-ta", "ka-ra-ta", "i-ra-ta-ma", "*301-ra-ta"))["vowels"], 60)
        found = m.with_as_many_vowels(known)
        for side in m.SIDES:
            rows = [r for part in ("persons", "places", "mixtures") for r in known[part] if r["draws"] and r[
                "class"] == side and r["kind"] != "misread" and not r.get("double") and 18 <= r["vowels"] <= 32]
            self.assertEqual(found[side]["lists"], len(rows))
            for name in (m.BEGINNINGS, m.VOWELS, m.ENDS):
                self.assertAlmostEqual(found[side][name], sum(r[name] for r in rows) / len(rows))
        self.assertEqual((found[m.WITHOUT][m.BEGINNINGS], 0 < found[m.WITHOUT][m.VOWELS] < 1), (0, True))

    def test_what_two_known_numbers_foretell(self):
        """The older measure by hand, the rank correlation, and what the file says"""
        m = self.m
        # last signs: after ra comes ta or ti (1 bit, two of three words), after na always ta; first signs: before ra
        # stands ka twice (0 bits), before na ka too
        words = split("ka-ra-ta", "ka-ra-ti", "ka-na-ta")
        self.assertAlmostEqual(m.like_measure(words), 2 / 3)
        self.assertAlmostEqual(m.like_measure([w[::-1] for w in words]), -2 / 3)
        self.assertEqual([m.ranks_together([1, 2, 3, 4], x) for x in ([2, 4, 6, 8], [9, 7, 5, 1])], [1, -1])
        x = self.known["foreseen"]
        self.assertGreater(x["rank correlation with E"], .8)
        self.assertEqual({side: v[m.ENDS] for side, v in x["by class"].items()}, dict.fromkeys(x["by class"], 0))
        self.assertEqual([x["by class"][side][m.BEGINNINGS] for side in (m.WITHOUT, "ancient")], [0, 0])
        # "in one list alone (names in Hausa)"
        self.assertEqual({side: v["lists"] for side, v in x["by class"].items() if v[m.VOWELS]}, {m.LITTLE: 1})
        hausa = next(r for r in self.known["ancient"] if r["list"] == "Hausa, names in Wiktionary")
        self.assertEqual((hausa["class"], hausa[m.VOWELS], 18 <= hausa["vowels"] <= 32), (m.LITTLE, 100, True))

    def test_the_known_cases_in_words(self):
        """The text of the known cases is made from the file that the registration holds."""
        self.assertEqual("\n".join(self.m.known_lines(self.known)) + "\n", self.m.KNOWN_TXT.read_text(encoding="utf-8"))

    def test_the_lists_are_drawn_as_long_as_linear_a(self):
        m, rng = self.m, random.Random(2)
        words = [w for w in m.as_signs(m.names_of_linear_b("Knossos") + m.names_of_linear_b("Pylos"), True)]
        got = m.by_lot(words * 2, rng)
        have, n = collections.Counter(map(len, set(words))), collections.Counter(map(len, got))
        self.assertEqual(n, {k: min(v, have[k]) for k, v in m.SIZE.items() if have[k]})
        self.assertEqual((len(set(got)), sum(m.SIZE.values())), (len(got), 576))
        tablets = [words[i::90] for i in range(90)]
        self.assertEqual(collections.Counter(map(len, m.by_tablets(tablets, rng))), n)
        long = [(a, b, c) for a in "abcdefghijk" for b in "abcdefghijk" for c in "abcdefghijk"]
        some = [[(x, *w) for w in long] for x in "xyz"]                   # words of four signs, told apart by the first
        mixed = m.mixture(*some, rng)
        self.assertEqual(collections.Counter(w[0] for w in mixed), {"x": 43, "y": 44, "z": 29})
        self.assertEqual(collections.Counter(w[0] for w in m.mixture([], some[1], some[2], rng)), {"y": 87, "z": 29})
        wrong = m.misread(some[0], random.Random(5))
        self.assertAlmostEqual(sum(w[0] != "x" for w in wrong) / len(wrong), .1 * 3 / 4, delta=.03)
        self.assertEqual([m.enough(some[0][:k] + long[:k]) for k in (39, 40)], [False, True])

    def test_the_known_cases_say_what_they_need(self):
        before = self.m.KNOWN_JSON.read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "persons.json").write_text("{}", encoding="utf-8")
            for value in (None, "", folder):
                env = {k: v for k, v in os.environ.items() if k != "LINA_R770_LISTS"}
                env.update({} if value is None else {"LINA_R770_LISTS": value})
                with mock.patch.dict(os.environ, env, clear=True):
                    for argv in (["--known-case"], ["--known-case", "interval"]):
                        with self.assertRaisesRegex(SystemExit, "LINA_R770_LISTS.*Missing: (persons.json, )?places.json"
                                                                ".*Nothing was written") as told:
                            self.m.main(argv)
                        self.assertEqual("persons.json" in str(told.exception), value != folder)
        self.assertEqual(self.m.KNOWN_JSON.read_bytes(), before)

    def test_the_known_cases_from_a_folder_of_lists(self):
        """--known-case from end to end on a few small lists, all at once and some parts again with the same result"""
        m, rng = self.m, random.Random(9)
        # a list whose words take one of three prefixes, one whose words take one of three endings
        body = lambda: "-".join(rng.choice("kmnprst") + rng.choice("aeiou") for _ in range(rng.choice((2, 2, 3))))
        few = [f"{rng.choice(('mu', 'ba', 'ki'))}-{body()}" for _ in range(220)]
        ends = [f"{body()}-{rng.choice(('se', 'ti', 'no'))}" for _ in range(220)]
        row = lambda words, side: {"seed": "x", "class": side, "wals": "P" if side == m.WITH else "S", "family": side,
                                   "seen": True, "words": words}
        two = {"One": row(few, m.WITH), "Two": row(ends, m.WITHOUT), "Three": row(few[:20], m.LITTLE)}
        lists = {**dict.fromkeys(("persons", "places", "texts", "dictionary"), two),
                 "ancient": {"Four": {**row(ends, "ancient"), "kind": "names"}},
                 "tablets": {"Knossos": {"seed": "K", "tablets": [ends[i::40] for i in range(40)]}},
                 "mixtures": {"One": {**row([], m.WITH), "persons": "One", "text": few}}}
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            for name, some in lists.items():
                (Path(folder) / f"{name}.json").write_text(json.dumps(some), encoding="utf-8")
            out = Path(folder) / "out"
            files = dict(FOLDER=out, KNOWN_JSON=out / "known.json", KNOWN_TXT=out / "known.txt")
            with mock.patch.dict(os.environ, {"LINA_R770_LISTS": folder}), mock.patch.multiple(m, **files), \
                    mock.patch.object(m, "known_lines", return_value=["in words"]), mock.patch.object(
                        m, "part_foreseen", lambda lists: {"lists": len(lists["persons"])}):
                m.main(["--known-case"])
                first = files["KNOWN_JSON"].read_bytes()
                files["KNOWN_TXT"].unlink()
                m.main(["--known-case", "texts"])
                self.assertEqual((files["KNOWN_JSON"].read_bytes(), files["KNOWN_TXT"].read_text(encoding="utf-8")),
                                 (first, "in words\n"))
        found = json.loads(first)
        rows = {(part, r["list"], r["kind"]): r for part in m.PARTS[:6] for r in found[part]}
        self.assertEqual(rows["persons", "One", "persons"][m.BEGINNINGS], 100)
        self.assertEqual(rows["places", "Two", "places"][m.ENDS], 100)
        self.assertEqual(rows["places", "Three", "places"]["draws"], 0)
        self.assertEqual(rows["mixtures", "One", "misread"][m.BEGINNINGS], 100)
        self.assertEqual((rows["ancient", "Four", "names"][m.ENDS], rows[
            "ancient", "Linear B, whole tablets of Knossos", "accounts"][m.ENDS]), (100, 100))
        self.assertEqual((found["foreseen"], found["interval"]["lists"]), ({"lists": 3}, 3))
        self.assertEqual(found["made_up"]["persons, a- before 40%"][m.BEGINNINGS], 0)
        like = [v for k, v in found["made_up"].items() if k.startswith("both, as many vowels as Linear A, ")]
        self.assertTrue(like and all(0 < v["draws"] < 40 * v["lists"] for v in like))
        self.assertGreater(found["made_up"]["persons, a- before 40%"]["E"], rows["persons", "Two", "persons"]["E"] + .5)

    # ---------------------------------------------------------------------------------------- labels and sentences
    def outcome(self, e: float, without: float, front: int = 6, end: int = 4) -> dict:
        return {"decides": {"words": 387, "E": e, "interval": [e - .17, e + .18], "label": self.m.label(e, without),
                            "without_vowels": {"words": 290, "E": without}}, "pairs": {"front": front, "end": end},
                "beside_it": {"the accounts alone": {"words": 274, "E": -.08}}}

    def test_every_sentence_is_plain_prose(self):
        """All that the program can write: no label of the program, no gap, each text under its own condition only, the
        short one never above forty-four words."""
        m, seen, long = self.m, collections.Counter(), {}
        clearly = " Linear A's words begin clearly more alike than they end (R770, fixed beforehand), "
        begins = {m.BEGINNINGS: clearly + "as hardly ever in such names; prefixes other than A-,",
                  m.VOWELS: clearly + "but not without those that begin with vowels; prefixes such as A- and I- could",
                  m.ENDS: " Linear A's words end clearly more alike than they begin (R770, fixed beforehand), as often",
                  "above": " Linear A's words begin more alike than they end;",
                  "below": " Linear A's words end more alike than they begin;",
                  "level": " Linear A's words begin as alike as they end (R770, fixed beforehand: open);"}
        values = (-3, -.5, -.4999, -.3, -.0051, -.004, 0, .0049, .06, .19, .4417, .45, .4999, .5, .9, 3)
        for e, without in itertools.product(values, (-.7, .5)):
            x = self.outcome(e, without)
            text, short, which = m.sentence(x, self.known), m.in_the_paper(x, self.known), m.form(e, without)
            seen[which] += 1
            for some in (text, short):
                bare = re.sub(r"A-PA-RA-NE|PA-RA-NE|R770", "x", some)
                self.assertNotRegex(bare, r"[A-Z]{2,}|_|[{}<>]|  |\.\.|\?|\bnan\b")
                self.assertTrue(some.endswith("."))
            self.assertLessEqual(len(short.removeprefix("; ").split()), 44, short)
            self.assertTrue(short.startswith("; no proof, since modern names from languages that prefer endings give "
                                             "as many. "))
            self.assertNotIn("suffixing", short)
            self.assertEqual("open" in short, which in ("above", "below", "level"))
            self.assertEqual([k for k, v in begins.items() if v in short], [which])
            self.assertEqual(["begin more alike than they end, by the line" in text,
                              "end more alike than they begin, by the line" in text,
                              "So all words together reach the line" in text, "this decides nothing" in text],
                             [which == m.BEGINNINGS, which == m.ENDS, which == m.VOWELS, which in ("above", "below",
                                                                                                   "level")])
            self.assertEqual("leans towards prefixes of this kind; it does not prove them" in text, which == m.VOWELS)
            self.assertEqual("Prefixes other than A- and I- would explain this" in text, which == m.BEGINNINGS)
            self.assertNotIn("fewer different signs", (text + short).lower())
            some = ["Linear A has 6 such pairs", "and 4 with one added at the end; of 100 modern lists 6 to 11 have",
                    "and 6 to 10 in suffixing ones", "14 have about as many prefixes", "in the 387 words",
                    f"The value is {m.shown(e)} (95% {m.shown(e - .17)} to {m.shown(e + .18)}), and {m.shown(without)} "
                    "without", f"In the words of the accounts alone the value is {MINUS}0.08 (274 words)."]
            self.assertEqual(sorted(some, key=text.index), some)
            long[e, without] = text
        self.assertEqual(set(seen), {*m.LABELS, "above", "below", "level"} - {m.OPEN})
        self.assertEqual((set(m.SENTENCES), set(m.SHORT_SENTENCES)), (set(m.LABELS), set(seen)))
        self.assertIn("none of them have a value as high or higher", long[.45, -.7])
        self.assertIn("one of them has a value as high or higher", long[.4417, -.7])

    def test_the_numbers_of_the_open_sentences(self):
        """Where a value stands, counted from the draws by another way"""
        m, known = self.m, self.known
        for e in (-.32, .0, .2, .37):
            x = m.numbers(self.outcome(e, 0), known)
            rates = {}
            for side, better in ((m.WITHOUT, lambda v: v >= 1000 * e), (m.WITH, lambda v: v <= 1000 * e)):
                rates[side] = []
                for part, kind in (("persons", "persons"), ("places", "places"), ("mixtures", "mixed"),
                                   ("mixtures", "misread")):
                    of = [[better(int(v)) for v in r["each"]["E"].split()] for r in known[part] if r["kind"] == kind
                          and r["class"] == side and r["draws"] and r["list"] not in (m.DOUBLES if part == "persons"
                                                                                      else ())]
                    rates[side].append(100 * statistics.mean(sum(v) / len(v) for v in of))
            ends = lambda some: [f"{min(some):.0f}", f"{max(some):.0f}"]
            self.assertEqual(x["as_high"].split(" to "), ends(rates[m.WITHOUT]), e)
            self.assertEqual(x["as_low"].split(" to "), ends(rates[m.WITH]), e)
            self.assertEqual((x["per_cent_as_high"], x["per_cent_as_low"]), (x["as_high"] + "%", x["as_low"] + "%"))
            old = [r["E"] for r in known["ancient"] if r["class"] == "ancient" and r["kind"] == "names"]
            self.assertEqual((len(old), x["ancient_as_high"]), (7, m.IN_WORDS[sum(v >= e for v in old)]))
        self.assertEqual([m.per_cent(x) for x in ("none", "fewer than 1", "0 to 12", "7")],
                         ["none", "under 1%", "0 to 12%", "7%"])

    def test_what_the_sentences_say_in_words(self):
        """The words between the numbers, held against the known cases"""
        m, known, old = self.m, self.known, self.m.ancient(self.known)
        row = lambda part, name: next(r for r in known[part] if r["list"] == name)
        mean = lambda kind, side, key: m.of_rows(m.lists_of(known, kind, side), lambda r: r[key])
        for kind in ("persons", "places"):                                               # "in about half of our lists"
            self.assertTrue(40 < mean(kind, m.WITHOUT, "as many at the front") < 60)
            self.assertGreater(mean(kind, m.WITHOUT, "front"), mean(kind, m.WITH, "front"))                # "as many"
        self.assertEqual((len(old), all(r["end"] > r["front"] for r in old.values())), (7, True))    # "more at the end"
        self.assertTrue(all(r["end"] > 2 * r["front"] for r in m.ancient(known, "accounts", "Linear B").values()))
        for kind in m.FOUR:                                                              # "and none in suffixing ones"
            self.assertEqual({r[m.BEGINNINGS] for r in m.lists_of(known, kind, m.WITHOUT)}, {0})
            self.assertLess(mean(kind, m.WITH, m.ENDS), 1)
            self.assertLess(mean(kind, m.WITHOUT, m.VOWELS), 1)                   # "and fewer than 1 in suffixing ones"
            self.assertLessEqual({r["list"] for r in m.lists_of(known, kind, m.WITH) if r[m.VOWELS]}, {"Ghana"})
        self.assertEqual({r[m.BEGINNINGS] + r[m.VOWELS] for r in old.values()}, {0})               # "None of the seven"
        self.assertEqual(sorted(old, key=lambda k: max(old[k]["E"], old[k]["whole"]["E"]))[-2:],
                         ["Lycian names", "Akkadian names of persons"])
        for name in ("Madagascar", "Fiji"):
            self.assertGreater(row("places", name)[m.BEGINNINGS], 90)
        for name in m.PERSONS.values():                                                                   # "do so too"
            self.assertEqual(m.ancient(known, "names", "Linear B")[name][m.ENDS], 100)
        self.assertGreater(row("persons", "Ghana")[m.VOWELS], 0)                                    # "all from Ghana"
        hausa = row("ancient", "Hausa, names in Wiktionary")
        self.assertEqual((hausa[m.VOWELS], hausa["E"] >= .5 > hausa["without"]), (100, True))     # "only by such words"
        x = m.quoted(known)                                                      # "in running text such pairs do tell"
        families = collections.defaultdict(list)
        for r in known["texts"]:
            if r["class"] == m.WITH and r["draws"]:
                families[r["family"]].append(r["as many at the front"])
        self.assertEqual([x["texts_with"], x["texts_with_families"], x["texts_without"]], [f"{v:.0f}" for v in (
            statistics.mean(v for some in families.values() for v in some),
            statistics.mean(map(statistics.mean, families.values())),
            mean("texts", m.WITHOUT, "as many at the front"))])
        self.assertEqual((x["vowels_with"], x["vowels_without"]), ("0 to 8", "fewer than 1"))
        made = known["made_up"]                                                 # "never FEW_BEGINNINGS": a- and i-
        self.assertEqual((len(made), {v[m.BEGINNINGS] for v in made.values()}), (22, {0}))
        self.assertGreater(made["places, a- before 40%"][m.VOWELS], 90)                              # "would give this"

    def found(self, words) -> dict:
        """The registered count on a made-up corpus of these words, with its sentences"""
        d = self.m.count(self.m.R761.in_the_form_of_linear_a(words), {}, 200)
        return {**d, "sentence": self.m.sentence(d, self.known), "in_the_paper": self.m.in_the_paper(d, self.known)}

    def test_every_label_on_lists_with_a_known_answer(self):
        m, turned = self.m, ["-".join(reversed(w.split("-"))) for w in self.names]
        for words, which in ((self.names, m.ENDS), (turned, m.BEGINNINGS),
                             (["a-" + w if i % 5 else w for i, w in enumerate(self.names)], m.VOWELS)):
            d = self.found(words)
            x = d["decides"]
            self.assertEqual((x["label"], m.form(x["E"], x["without_vowels"]["E"])), (which, which))
            fill = m.numbers(d, self.known)
            self.assertEqual(d["sentence"], (m.PAIRS + m.TEST + m.SENTENCES[which] + m.ACCOUNTS).format(**fill))
            self.assertEqual(d["in_the_paper"], (m.SHORT + m.SHORT_SENTENCES[which]).format(**fill))
        self.assertAlmostEqual(self.found(turned)["decides"]["E"], -self.found(self.names)["decides"]["E"], places=9)

    def test_the_report_of_a_known_list(self):
        """The names of persons at Knossos in the place of Linear A: every number of the report by another way"""
        m, d = self.m, self.found(self.names)
        words = list(dict.fromkeys(map(m.plain, self.names)))
        three = [w for w in words if len(w) > 2]
        tested = [w for w in three if w[0][0] != "*" and w[-1][0] != "*"]
        self.assertEqual(d["words"], {"all": len(words), "of three signs or more": len(three), "tested": len(tested)})
        known = m.ancient(self.known, "names", "Linear B")[m.PERSONS["Knossos"]]["whole"]
        x, beside = d["decides"], d["beside_it"]
        self.assertEqual((x["words"], round(x["E"], 3), round(x["without_vowels"]["E"], 3), d["pairs"]["front"],
                          d["pairs"]["end"]), tuple(known[k] for k in ("words", "E", "without", "front", "end")))
        self.assertEqual(list(beside), ["the accounts alone", "Haghia Triada", "found only elsewhere",
                                        "clear readings alone", "every sign, also without a known sound",
                                        "each family of words once"])
        self.assertEqual(beside["the accounts alone"], {"words": len(tested), "E": x["E"]})
        self.assertEqual(beside["clear readings alone"], {"words": len(tested), "E": x["E"]})
        self.assertEqual(beside["Haghia Triada"]["words"] + beside["found only elsewhere"]["words"], len(tested))
        self.assertEqual(beside["every sign, also without a known sound"]["words"], len(three))
        self.assertNotIn("label", {k for v in beside.values() for k in v})                  # no label for a side count
        self.assertNotIn("label", d["pairs"])
        for table, place in (("first_signs", 0), ("last_signs", -1)):
            self.assertEqual(d[table], collections.Counter(w[place].upper() for w in tested))
        # and the printed report says the same, the two tables of signs last
        lines = m.results_lines(d, self.known)
        text = "\n".join(lines)
        self.assertIn(f"THE COUNT THAT DECIDES: FEW_ENDS\n   E {m.shown(x['E'])}, 95% ", text)
        self.assertIn(f"   {len(d['pairs']['the_front_pairs'])} with the sign at the front (", text)
        self.assertEqual(lines[lines.index("THE SENTENCE") + 1], d["sentence"])
        self.assertEqual(lines[lines.index("IN THE PAPER") + 1], d["in_the_paper"])
        self.assertEqual((lines[-4], lines[-2]), (f"THE FIRST SIGNS of the {len(tested)} words", "THE LAST SIGNS"))
        for line, table in ((lines[-3], "first_signs"), (lines[-1], "last_signs")):
            self.assertEqual({s: int(k) for s, k in re.findall(r"(\S+) (\d+)", line)}, d[table])
        for kind in m.FOUR:                                       # where it stands, and the pairs: a row for each kind
            self.assertEqual(sum(line.startswith(f"   {m.KINDS[kind]:44s}") for line in lines), 2)

    def test_words_at_two_places(self):
        """Haghia Triada takes what stands there, the other part what is found only elsewhere, the accounts no
        vessel."""
        corpus = {"HT1": record("KA-RA-TA 1 / TI-RI-NA 1"), "KH1": record("KA-RA-TA 1 / PU-SA-NA 1", site="Khania"),
                  "PK1": record("DU-RU-NA / A-NA-*301 / A-NA", "Stone vessel", "Palaikastro")}
        got = self.m.count(corpus, {"HT1": {3}}, 5)
        self.assertEqual({k: v["words"] for k, v in got["beside_it"].items()}, {
            "the accounts alone": 3, "Haghia Triada": 2, "found only elsewhere": 2, "clear readings alone": 3,
            "every sign, also without a known sound": 5, "each family of words once": 4})
        self.assertEqual(got["words"], {"all": 6, "of three signs or more": 5, "tested": 4})

    def test_the_self_test(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(self.m.selftest(), out.getvalue())

    # ---------------------------------------------------------------------------------------- the refusals and the run
    def test_no_test_can_count_linear_a(self):
        self.assertNotEqual(self.m.CORPUS.resolve(), REAL_CORPUS)
        with self.assertRaisesRegex(AssertionError, "no test counts the first and the last signs of Linear A"):
            self.m.count(dict.fromkeys(range(1001)), {})

    def test_which_files_the_run_reads_and_writes(self):
        self.assertEqual(self.paths, (REAL_CORPUS, REPORT, RESULTS))
        self.assertIn(REAL_CORPUS.relative_to(ROOT).as_posix(), self.m.PINNED)

    def test_nothing_is_counted_without_an_argument(self):
        with mock.patch.multiple(self.m, build=mock.DEFAULT, known_case=mock.DEFAULT, count=mock.DEFAULT) as run:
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
                for change in ({self.m.PINNED[4]: "0" * 64}, {self.m.PINNED[0]: None}, {self.m.PINNED[-1]: "f" * 64}):
                    kept = {f: h for f, h in {**pins, **change}.items() if h}
                    other.write_text("".join(f"| `{f}` | `{h}` |\n" for f, h in kept.items()), encoding="utf-8")
                    with self.assertRaisesRegex(SystemExit, f"not the registered files: {re.escape(*change)}; nothing"):
                        self.m.main(["--registered"])

    def test_the_run_stops_if_linear_b_gives_other_numbers(self):
        """The control comes before the corpus is opened."""
        with mock.patch.object(self.m, "names_of_linear_b", return_value=self.names[1:]), mock.patch.object(
                self.m, "CORPUS", Path("no such file")):
            with self.assertRaisesRegex(SystemExit, "known numbers; nothing was counted"):
                self.m.build()

    def test_the_whole_run_on_a_made_up_corpus(self):
        """--registered from end to end; the corpus is the made-up one, one of its words is marked as doubtful, and the
        files go into a folder of their own. A second run is refused; a second count gives the same report."""
        m, count = self.m, self.m.count
        record, at, marked = next((k, i, w) for k, rec in json.loads(m.CORPUS.read_text(encoding="utf-8")).items()
                                  for i, w in enumerate(rec["words"]) if m.counts(m.plain(m.R761.spelled(w))))
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out:
            report, results, marks = (Path(folder) / name for name in ("report.json", "results.txt", "marks.tsv"))
            marks.write_text(f"doc_id\ttok_index\tkind\tnorm\n{record}\t{at}\tWORD\t{marked}\n", encoding="utf-8")
            with mock.patch.multiple(m, OUT_JSON=report, OUT_RESULTS=results, count=lambda *x: count(*x, 200), pins=(
                    lambda: {f: m.sha(ROOT / f) for f in m.PINNED})), mock.patch.object(m.R761, "MARKS", marks):
                m.main(["--registered"])
                first = report.read_bytes(), results.read_bytes()
                with self.assertRaisesRegex(SystemExit, "the one run has been made.*nothing was counted"):
                    m.main(["--registered"])
                self.assertEqual((report.read_bytes(), results.read_bytes()), first)
                d, text = json.loads(first[0]), first[1].decode("utf-8")
                self.assertEqual(m.build(), d)
        self.assertEqual((d["round"], d["registered"], d["corpus_sha256"]), ("r770", True, m.sha(m.CORPUS)))
        clear = d["beside_it"]["clear readings alone"]["words"]
        self.assertEqual((d["decides"]["label"], d["decides"]["words"], clear), (m.ENDS, 508, 507))
        self.assertEqual((d["sentence"], d["in_the_paper"]), (m.sentence(d, self.known), m.in_the_paper(d, self.known)))
        self.assertEqual(text, "\n".join(m.results_lines(d, self.known)) + "\n")
        self.assertIn(text, out.getvalue())

    def test_the_ban(self):
        """Before the run the results say that there are none, and the folder of the round holds no report. After it
        both are there, and the last test holds them against a second count."""
        text = RESULTS.read_text(encoding="utf-8")
        files = {p.name for p in REPORT.parent.iterdir()}
        if REPORT.exists():
            self.assertTrue(text.startswith(NOT_RUN.split("\n")[0]) and "\nTHE COUNT THAT DECIDES: " in text)
        else:
            self.assertEqual((text, files), (NOT_RUN, {"README.md", "known_cases.json", "known_cases.txt"}))
            for word in ("THE COUNT THAT DECIDES", "THE FIRST SIGNS of the", "THE LAST SIGNS"):
                for path in (self.m.REGISTRATION, self.m.KNOWN_TXT, REPORT.parent / "README.md"):
                    self.assertNotIn(word, path.read_text(encoding="utf-8"), path.name)

    # ---------------------------------------------------------------------------------- the files and the registration
    def registration(self) -> str:
        return " ".join(self.m.REGISTRATION.read_text(encoding="utf-8").replace("\n> ", "\n").split())

    @unittest.skipUnless(REAL_CORPUS.is_file() and hashlib.sha256(REAL_CORPUS.read_bytes().replace(
        b"\r\n", b"\n")).hexdigest() == REAL_SHA, "another corpus stands in the place of the registered one")
    def test_the_sizes_of_linear_a(self):
        """Numbers of words alone; nothing here leads to a sign or to the outcome."""
        m, corpus = self.m, json.loads(REAL_CORPUS.read_text(encoding="utf-8"))
        never = mock.Mock(side_effect=AssertionError("no test counts the first and the last signs of Linear A"))
        doubtful, _ = load("r758_clear_readings_alone").align(corpus, m.R761.table(m.R761.MARKS))
        with mock.patch.multiple(m, **dict.fromkeys(LEAD_TO_THE_OUTCOME, never)):
            every, accounts = m.whole_words(corpus), m.whole_words(corpus, None, True)
            clear = m.whole_words(corpus, doubtful)
            tested = [HT in at for w, at in every.items() if m.counts(w)]
            sizes = [len(every), sum(len(w) > 2 for w in every), len(tested), sum(map(m.counts, accounts)), sum(tested),
                     len(tested) - sum(tested), sum(map(m.counts, clear))]
        del every, accounts, clear
        self.assertGreater(len(corpus), 1000)                                 # so that count_no_real_corpus knows it
        self.assertEqual(sizes, [575, 423, 387, 274, 190, 197, 319])
        texts = {k: {**rec, "support": "Tablet"} for k, rec in corpus.items()}             # special signs not yet plain
        apart = collections.Counter(w.count("-") + 1 for w in m.R761.account_words(texts))
        self.assertEqual({k: n for k, n in sorted(apart.items()) if k <= m.R767.LONGEST}, m.SIZE)
        for phrase in ("That leaves 575 words, 423 of them of three signs or more. **The test takes the 387 of these",
                       "Of the 387, 274 stand in the accounts, 190 at Haghia Triada and 197 only elsewhere; 319 are"):
            self.assertIn(phrase, self.registration())

    def test_what_the_registration_holds(self):
        want = {"analysis": ("r758_clear_readings_alone.py", "r761_words_and_towns.py", "r767_two_consonants.py",
                             "r770_beginnings_and_ends.py"),
                "data": ("corpus_2026_12_25/linear_a_2026_12_25.json", "external/zolden/underdots.tsv"),
                "reports": ("r761/linear_b_lists.tsv", "r770/known_cases.json"),
                "tests": ("test_r770_beginnings_and_ends.py",)}
        want = {f"{folder}/{name}" for folder, some in want.items() for name in some}
        self.assertEqual((set(self.m.PINNED), set(self.m.pins())), (want, want))

    def test_the_hashes_in_the_registration(self):
        pins = self.m.pins()
        self.assertEqual({f: self.m.sha(ROOT / f) for f in pins}, pins)

    def test_the_expectation_of_the_lead(self):
        """It names every label, and the cases are a hundred"""
        text = self.registration().partition("## The lead's expectation ")[2].partition(" ## ")[0]
        found = {name: int(n) for name, n in re.findall(r"([A-Z]+(?:_[A-Z]+)?),? in (\d+)", text)}
        self.assertEqual((set(found), sum(found.values())), (set(self.m.LABELS), 100))

    def test_the_sentences_in_the_registration(self):
        text, m = self.registration(), self.m
        run = {k: f"{{{k}}}" for k in ("front", "end", "near_with", "near_without", "E", "low", "high", "without",
                                       "as_high", "as_low", "ancient_as_high", "accounts", "per_cent_as_high",
                                       "per_cent_as_low")}
        say = lambda some: some.format(**{**m.quoted(self.known), **run, "words": 387, "accounts_words": 274,
                                          "has": "have"}).strip()
        for some in (m.PAIRS, m.TEST, m.ACCOUNTS, m.SHORT):
            self.assertIn(f'"{say(some)}"', text)
        self.assertIn("**The short text**, at most 44 words,", text)
        when = {**{name: name for name in m.LABELS}, "above": "OPEN, E is above zero", "below": "OPEN, E is below zero",
                "level": "OPEN, E is printed as 0.00"}
        for name, some in (*m.SENTENCES.items(), *m.SHORT_SENTENCES.items()):
            self.assertIn(f'**{when[name]}:** "{say(some)}"', text)
        self.assertEqual((m.UP, m.DOWN, m.SEED, m.DRAWS, m.R767.LONGEST), (.5, -.5, 770, 2000, 10))
        for row in ("| FEW_BEGINNINGS | E is +0.50 or more with all these words, and also without those that begin "
                    "with a plain vowel |", "| VOWELS_FIRST | E is +0.50 or more with all these words, but not without "
                    "those that begin with a plain vowel |",
                    f"| FEW_ENDS | E is {MINUS}0.50 or less with all these words |"):
            self.assertIn(row, text)

    def test_the_tables_in_the_registration(self):
        """Line for line those that the program makes from the known cases"""
        lines = self.m.REGISTRATION.read_text(encoding="utf-8").split("\n")
        for some in (self.m.table_lines(self.known), self.m.scale_lines(self.known)):
            at = lines.index(some[0])
            self.assertEqual(lines[at:at + len(some)], some)
            self.assertEqual((lines[at - 1], lines[at + len(some)]), ("", ""))

    def test_the_numbers_in_the_registration(self):
        text, m, known = self.registration(), self.m, self.known
        rows, whole = lambda kind, side: m.lists_of(known, kind, side), lambda x: f"{x:.0f}"
        mean = lambda kind, side, key, families=False: m.of_rows(rows(kind, side), lambda r: r[key], families)
        row = lambda part, name: next(r for r in known[part] if r["list"] == name)
        front, made = "as many at the front", known["made_up"]
        four = lambda kind: "{}, {}, {} and {}".format(*(
            whole(made[f"{kind}, a- before {k}%"][m.VOWELS]) for k in (10, 20, 30, 40)))
        like = lambda what: "{} and {}".format(*(whole(made[f"both, as many vowels as Linear A, {what} before {k}%"][
            m.VOWELS]) for k in (10, 20)))
        new = lambda kind, side, name=m.BEGINNINGS: whole(statistics.mean(r[name] for r in rows(kind, side)
                                                                          if not r["seen"]))
        looked = lambda part, seen: sum(r["seen"] == seen and r["draws"] > 0 for r in known[part])
        one = lambda kind, side: [sum(r[k] for r in rows(kind, side)) for k in ("one sign in two thirds",
                                                                                "5 to 8 at the front")]
        steep = lambda r: m.of_draws(r, lambda v, f, b: f >= 10 and f >= 2 * b)
        country = [statistics.mean(r[front] for r in some) for some in (
            [r for r in rows("persons", m.WITH) if "surnames" not in r["list"]],
            [r for r in known["persons"] if r.get("double")])]
        niger = [sum(r["family"] == "Niger-Congo" for r in rows(kind, m.WITH)) for kind in ("persons", "places")]
        akkadian, near = m.ancient(known)["Akkadian names of persons"]["whole"], m.near(6, 4, known)
        with_, without, few = m.WITH, m.WITHOUT, [mean(k, m.WITH, m.BEGINNINGS, True) for k in m.FOUR]
        p0 = {r["list"]: r[front] for r in known["texts"] if r.get("wals") == "P0" and r["draws"]}
        chance = lambda side: [whole(mean(k, side, "front above chance")) for k in ("persons", "places", "texts",
                                                                                    "dictionary")]
        a, b, c, d = one("persons", without), one("places", without), one("persons", with_), one("places", with_)
        tablets, fore = m.ancient(known, "accounts", "Linear B"), known["foreseen"]
        vowels = m.with_as_many_vowels(known)
        for phrase in (
                f"mean of a list in {known['interval']['held in']:.0f} of 100 trials)",
                "over {} known lists of names and mixtures the rank correlation is {:.2f}. Among their draws {} "
                "are".format(fore["lists"], fore["rank correlation with E"], fore["draws like Linear A"]),
                "Their E lies between {} and {} in 80 of 100 cases; of those from languages with prefixes ({} lists) "
                "{:.0f} of 100 get the label FEW_BEGINNINGS, of the suffixing ({}) and the ancient ones ({}) "
                "none. VOWELS_FIRST comes in one list alone".format(
                    *map(m.shown, fore["E, 10 to 90 of 100"]), fore["by class"][with_]["lists"],
                    fore["by class"][with_][m.BEGINNINGS], fore["by class"][without]["lists"],
                    fore["by class"]["ancient"]["lists"]),
                f"Looked at before were {looked('persons', True)} lists of persons, {looked('places', True)} of places",
                f"Tried once afterwards: {looked('persons', False)} lists of surnames, nine of places",
                f"came in {new('places', with_)} of 100 lists of places with prefixes, in {new('texts', with_)} of "
                f"texts and {new('dictionary', with_)} of dictionaries with prefixes",
                "VOWELS_FIRST came in {} of texts and {} of dictionaries with prefixes, in {} and {} of the suffixing "
                "ones, and in none of the surnames, of the nine lists of places and of the ancient names".format(
                    *(new(kind, side, m.VOWELS) for side in (with_, without) for kind in ("texts", "dictionary"))),
                f"VOWELS_FIRST comes in {four('persons')} of 100 lists of persons and in {four('places')} of places",
                f"have {m.shown(row('persons', 'Ghana')['E'])} with all words and "
                f"{m.shown(row('persons', 'Ghana')['without'])} without those in a vowel, and get VOWELS_FIRST in "
                f"every draw. But of 100 of their words {row('persons', 'Ghana')['vowels']:.0f} begin with a vowel",
                f"gives the label in {like('a-')} of 100 draws only, a- and i- in {like('a- and i-')}.",
                "as in Linear A ({} lists), {} of 100 draws get it, and {} FEW_BEGINNINGS. Of those with prefixes ({} "
                "lists) it is {} and {}.".format(*(x for side in (without, with_) for x in (
                    vowels[side]["lists"], *(m.R767.of_100(vowels[side][k]) for k in (m.VOWELS, m.BEGINNINGS))))),
                f"None of 40 suffixing languages (or countries) with names gets FEW_BEGINNINGS; so the true share can "
                f"still be as "
                f"high as {100 * (1 - .05 ** (1 / 40)):.0f} of 100 (95%)",
                "at {} on average against {} for persons and {} for places".format(*map(m.shown, (
                    statistics.mean(r["E"] for r in m.ancient(known).values()), mean("persons", without, "E"),
                    mean("places", without, "E")))),
                "Lycian has +0.44 (+0.35 without plain vowels), and all {} Akkadian names of persons together have {} "
                "and {}.".format(akkadian["words"], m.shown(akkadian["E"]), m.shown(akkadian["without"])),
                f"{niger[0]} of 13 lists of persons, {niger[1]} of 29 of places",
                f"FEW_BEGINNINGS is found in {min(few):.0f} to {max(few):.0f} of 100",
                "Hebrew words get it in {:.0f} of 100 cases, a Greenlandic text in {:.0f} and a dictionary of Ossetic "
                "in {:.0f}".format(*(row(*name)[m.BEGINNINGS] for name in (
                    ("ancient", "Hebrew words"), ("texts", "Greenlandic (West)"), (
                        "dictionary", "Ossetian, NorthEuraLex")))),
                f"it does so in {tablets[m.TABLETS['Knossos']][m.ENDS]:.0f} of 100 at Knossos and in none at Pylos",
                f"{whole(mean('places', with_, front))} of 100 lists with prefixes have it and "
                f"{whole(mean('places', without, front))} of 100 suffixing ones, in names of persons "
                f"{whole(mean('persons', with_, front))} and {whole(mean('persons', without, front))}.",
                "it is {:.0f} and {:.0f}, the latter from four countries".format(*(v + 1e-9 for v in country)),
                "({} and {}), but with every family counted once it is the other way round ({} and {})".format(*(
                    whole(mean("mixed", side, front, once)) for once in (False, True) for side in (with_, without))),
                "its names of persons at Knossos have more at the front, but only {:.1f} : {:.1f}.".format(*(
                    m.ancient(known, "names", "Linear B")[m.PERSONS["Knossos"]][k] for k in ("front", "end"))),
                "have as many at the front in {:.0f} of 100 draws and Sumerian ones in {:.0f}".format(*(
                    row("ancient", name)[front] for name in ("Akkadian words of letters and accounts",
                                                             "Sumerian words"))),
                "in the mixtures it is {} with prefixes and {} suffixing".format(*(
                    whole(mean("mixed", side, "front above chance")) for side in (with_, without))),
                f"in {whole(mean('texts', with_, front))} of 100 lists with prefixes "
                f"({whole(mean('texts', with_, front, True))} if every family counts once) and in "
                f"{whole(mean('texts', without, front))} of 100 suffixing ones",
                "They are found in {} of 100 suffixing lists of persons, {} of places, {} of texts and {} of "
                "dictionaries, and in {}, {}, {} and {} of those with prefixes.".format(
                    *chance(without), *chance(with_)),
                f"are found in {m.one_of(near, with_)} of 100 modern lists with prefixes and in "
                f"{m.one_of(near, without)} of 100 suffixing ones",
                "found in {} of 100 mixtures with prefixes and in {} of 100 suffixing ones, though in names of persons "
                "in {} and {}.".format(*(whole(m.of_rows(rows(kind, side), steep)) for kind in ("mixed", "persons")
                                      for side in (with_, without))),
                f"in {a[0] + b[0]} of {a[1] + b[1]:,} suffixing ones, but with prefixes it is rare as well "
                f"({100 * d[0] / d[1]:.0f} to {100 * c[0] / c[1]:.0f} of 100)",
                f"now {m.quoted(known)['up_with']})",
                f"have {m.quoted(known)['names_kn']} and {m.quoted(known)['names_py']} instead of"):
            self.assertIn(phrase, text)
        # words that stand for numbers
        self.assertEqual((looked("places", False), len(p0), sum(not v for v in p0.values())), (9, 10, 6))
        self.assertEqual([p0[k] for k in ("Ndonga", "Temne", "Pipil", "Toba")], [100, 100, 100, 27])
        # "it is the other way round"
        self.assertLess(mean("mixed", with_, front, True), mean("mixed", without, front, True))
        self.assertTrue(.33 < 1 - .05 ** (1 / 7) < .36)                                                     # "a third"
        for name in ("Yoruba", "Tagalog", "Khasi", "Minangkabau"):                                             # "pass"
            self.assertEqual((row("texts", name)[m.BEGINNINGS], row("texts", name)["class"]), (100, m.LITTLE))
        for kind in ("texts", "dictionary"):                                                            # "fewer than 1"
            self.assertLess(statistics.mean(r[m.BEGINNINGS] for r in rows(kind, without) if not r["seen"]), 1)
        self.assertEqual({r[m.BEGINNINGS] + r[m.VOWELS] for r in known["persons"] if r["draws"] and not r["seen"]}, {0})
        self.assertEqual({r[m.VOWELS] for r in known["places"] if r["draws"] and not r["seen"]}, {0})  # "of the nine"
        self.assertEqual(row("persons", "Ghana")[m.VOWELS], 100)                                      # "in every draw"
        self.assertEqual(row("texts", "Campa (Axininca)")[m.VOWELS], 100)                              # "in all draws"
        self.assertTrue(95 < row("dictionary", "Ossetian, NorthEuraLex")[m.VOWELS] < 100)              # "in nearly all"
        for name in ("Hausa", "Yoruba"):                                      # "and so do names in Yoruba and in Hausa"
            some = row("ancient", f"{name}, names in Wiktionary")
            self.assertEqual((some[m.VOWELS], some["class"]), (100, m.LITTLE))
        self.assertEqual({r[m.BEGINNINGS] for r in known["persons"] if r.get("double")}, {0})           # "no such list"
        self.assertEqual(sum(0 < r["E"] < .5 for r in m.ancient(known).values()), 4)            # "Four of the seven"
        country = {"Turkey": "Turkish", "Estonia": "Estonian", "Hungary": "Hungarian", "Armenia": "Armenian",
                   "Japan": "Japanese", "Greece": "Greek", "Lithuania": "Lithuanian", "Poland": "Polish",
                   "Slovenia": "Slovene", "Italy": "Italian", "Romania": "Romanian", "Georgia": "Georgian"}
        self.assertEqual(len({r["list"].removesuffix(", surnames") for r in rows("persons", without)}
                             | {country.get(r["list"], r["list"]) for r in rows("places", without)}), 40)

    # ------------------------------------------------------------------------------------------------- after the run
    @unittest.skipUnless(REPORT.exists(), "before the registered run")
    def test_a_fresh_count_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        # a report on another corpus, such as a made-up one, is no leave to count this one
        self.assertEqual(report["corpus_sha256"], self.m.sha(REAL_CORPUS))
        m = load("r770_beginnings_and_ends")                                          # as it is, with the real corpus
        self.assertEqual(m.build(), report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(m.results_lines(report, self.known)) + "\n")


if __name__ == "__main__":
    unittest.main()
