"""R761: the rules of reading on made-up tablets, the distance on a case worked out by hand, the labels and sentences on
made-up lists whose answer is known, the refusals, and the registration held against the files and the known cases
(analysis/r761_words_and_towns.py).

No test can count the words of Linear A before the registered run, not even on a faulty copy of the program: for all
tests the program has a made-up corpus in the place of the real one, and its count refuses a corpus as large as the real
one. The real one is read for the number and the lengths of its words alone, and while it is, nothing that leads to a
distance can be called. After the run the last test makes the report again, if it is a report on this very corpus."""
import contextlib
import importlib.util
import io
import itertools
import json
import math
import os
import random
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
REAL_CORPUS = ROOT / "data" / "corpus_current" / "linear_a_current.json"
REPORT = ROOT / "reports" / "r761" / "words_and_towns.json"
LEAD_TO_A_DISTANCE = ("tally", "misfit", "distance", "held", "halves", "as_near", "count", "sentence", "build")
LOST = "\U0001076b"
HT = "Haghia Triada"


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"t761_{name}", ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tablet(text: str, support="Tablet", site=HT, glyphs=None) -> dict:
    """A record from rows parted by '/'. A token stands for its own glyphs unless `glyphs` says else; '~' is a lost sign
    that only the line of text has."""
    tokens, written, line = [], [], ""
    for i, row in enumerate(text.split("/")):
        if i:
            tokens, written, line = tokens + ["\n"], written + ["\n"], line + "\n"
        for t in row.split():
            g = LOST if t == "~" else (glyphs or {}).get(t, t)
            line += g
            if t != "~":
                tokens, written = tokens + [t], written + [g]
    return {"support": support, "site": site, "transliteratedWords": tokens, "words": written,
            "parsedInscription": line}


class WordsAndTowns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = m = load("r761_words_and_towns")
        cls.lists = m.linear_b()
        cls.known = json.loads(m.KNOWN_JSON.read_text(encoding="utf-8"))
        folder, count = tempfile.TemporaryDirectory(), m.count
        cls.addClassCleanup(folder.cleanup)
        made_up = m.in_the_form_of_linear_a(m.recombined(cls.lists["towns"], random.Random(7)))
        m.CURRENT = Path(folder.name) / "made_up_corpus.json"
        m.CURRENT.write_text(json.dumps(made_up, ensure_ascii=False), encoding="utf-8")

        def count_no_real_corpus(corpus: dict, *rest) -> dict:
            if len(corpus) > 1000:
                raise AssertionError("no test counts the words of Linear A")
            return count(corpus, *rest)

        m.count = count_no_real_corpus

    def words(self, *tablets, aside=None, **named) -> dict:
        return self.m.account_words({**{f"X {i}": t for i, t in enumerate(tablets)}, **named}, aside)

    def three(self, towns: int, words: int, names: int) -> dict:
        """What held() gives, from three distances."""
        return {"words": 9, "towns": towns, "greek_words": words, "greek_names": names,
                "label": self.m.label(towns, words, names)}

    # ----------------------------------------------------------------------------------------- the words of Linear A
    def test_which_words_are_read(self):
        text = ("DI-NA-U 3 / KA-RA[ 2 / ]TA-NA 1 / A-[?]-RA 1 / KU-RO 7 / KI-RO 1 / SA-RA₂ 2 / PO-TO-KU-RO 9 / "
                "TA 4 / *409-VS 1 / A-AROM-TE 2 / GRA 5 / DA-U-*49 1 / OLE+KI 2")
        self.assertEqual(self.words(tablet(text)), {"di-na-u": {HT}, "da-u-*49": {HT}})
        self.assertEqual(set(self.words(tablet("QA-RA₂-WA 1 / PA₃-NI-NA 1 / *21F-TU-NE 1"))),
                         {"qa-ra2-wa", "pa3-ni-na", "qi-tu-ne"})

    def test_a_sign_for_wine_is_no_syllable(self):
        """PU-VIN (HT 14, HT 123+124a) is PU and the sign for wine, and no word of two signs."""
        self.assertEqual(self.words(tablet("PU-VIN 1 / PU-WI 1 / DA-VIN-RE 2 / VIN 5 / VIN-DA 1 / KA-VAS 1")),
                         {"pu-wi": {HT}})

    def test_a_lost_sign_beside_a_word(self):
        for text in ("~ A-MI 1", "A-MI ~", "~ A-MI ~", "3 / ~ A-MI 1", "TA-NA-TI 1 A-MI ~ / 3"):
            self.assertNotIn("a-mi", self.words(tablet(text)), text)
        # a loss that only the glyphs have, at the end of the word and inside it
        for glyphs in ("A" + LOST, "A" + LOST + "MI"):
            self.assertEqual(self.words(tablet("A-MI 1", glyphs={"A-MI": glyphs})), {})
        # losses that are not directly beside the word
        for text in ("A-MI 1 ~", "~ / A-MI 1", "A-MI / ~", "~ 2 A-MI 3"):
            self.assertEqual(set(self.words(tablet(text))), {"a-mi"}, text)
        # a word that stands whole on another tablet counts for that one
        self.assertEqual(self.words(tablet("A-MI ~"), tablet("A-MI 4", site="Khania")), {"a-mi": {"Khania"}})

    def test_the_same_word_twice(self):
        """One place beside a break and one whole: the word counts, whichever comes first."""
        for text in ("A-MI ~ / A-MI 2", "A-MI 2 / A-MI ~", "A-MI ~ / A-MI"):
            self.assertEqual(self.words(tablet(text)), {"a-mi": {HT}}, text)
        self.assertEqual(self.words(tablet("A-MI ~ / ~ A-MI 2")), {})

    def test_the_kinds_of_pieces_and_the_sides(self):
        for support in ("Tablet", "3-sided bar", "4-sided bar", "Lames (short thin tablet)"):
            self.assertEqual(len(self.words(tablet("A-MI 1", support=support))), 1, support)
        for support in ("Nodule", "Roundel", "Stone vessel", "Clay vessel"):
            self.assertEqual(self.words(tablet("A-MI 1", support=support)), {}, support)
        # twice on one side, on the other side and at another place: one word
        sides = {"HT1a": tablet("A-MI 1 / A-MI 2"), "HT1b": tablet("A-MI 3"), "KH1": tablet("A-MI 1", site="Khania")}
        self.assertEqual(self.words(**sides), {"a-mi": {HT, "Khania"}})

    def test_doubtful_words(self):
        one = tablet("A-MI 1 / KA-RU-NO 2")
        self.assertEqual(set(self.words(one)), {"a-mi", "ka-ru-no"})
        self.assertEqual(set(self.words(one, aside={"X 0": {0}})), {"ka-ru-no"})

    def test_a_record_that_does_not_fit_stops_the_program(self):
        with self.assertRaises(SystemExit):
            self.words({**tablet("A-MI 1"), "words": ["A-MI"]})
        with self.assertRaises(SystemExit):
            self.words({**tablet("A-MI 1"), "parsedInscription": "KA-RU"})

    def test_the_words_that_count(self):
        words = {"ka-ru-no": {"a"}, "ka-ru-na": {"b"}, "ka-ru": {"c"}, "ka-ra": {"d"}, "ka-pa": {"e"}, "te-ke": {"f"},
                 "a-ko-to": {"g"}, "*301-na": {"h"}, "*301-na-mi": {"i"}}
        lists = {"towns": ["ka-pa"], "words": ["te-ke"], "names": ["a-ko-to"]}
        # one of ka-ru-na and ka-ru-no, with the places of both; words of two signs all count; one that stands in a
        # list does not, nor one without a known sound before its last sign
        self.assertEqual(self.m.usable(words, lists),
                         {"*301-na-mi": {"i"}, "ka-ra": {"d"}, "ka-ru": {"c"}, "ka-ru-na": {"a", "b"}})

    # ------------------------------------------------------------------------------------------------- the distance
    def test_the_places_of_a_word(self):
        sound, row = self.m.sound, self.m.ROWS.index
        self.assertEqual([sound(s) for s in ("a", "ka", "ku", "ko", "ra2", "pa3", "au", "nwa", "*301")],
                         [(0, 0), (row("k"), 0), (row("k"), 3), (row("k"), 3), (row("r"), 0), (row("p"), 0), (0, 0),
                          (row("n"), 0), None])
        self.assertEqual([sound(s) for s in ("a2", "a3", "ai", "two", "twe", "dwe", "dwo", "pte", "nwo")],
                         [(0, 0)] * 3 + [sound(s) for s in ("to", "te", "de", "do", "pe", "no")])
        self.assertEqual(self.m.cells("ka-ru-no"), (row("k"), 26, 13 + row("r"), 30 + 3))        # -no does not count
        self.assertEqual((self.m.cells("*56-ko-we"), self.m.cells("*47-da")), ((13 + row("k"), 30 + 3), ()))

    def test_the_rows_and_the_vowels(self):
        sound, row = self.m.sound, self.m.ROWS.index
        for c in "djkmnpqrstwz":
            self.assertEqual(sound(c + "a"), (row(c), 0))
        self.assertEqual((len(self.m.ROWS), len(set(self.m.ROWS))), (13, 13))
        self.assertEqual([sound(v)[1] for v in "aeiou"], [0, 1, 2, 3, 3])

    def test_the_distance_worked_out_by_hand(self):
        # Two lists of two words; only the first signs count, ka and ka against ti and ti. In the table of consonants
        # two cells differ, k and t: one list has 2 + 1/4 there and the other 1/4, on average 1 1/4. Each of the two
        # gives 2.25 ln (2.25 / 1.25) + 0.25 ln (0.25 / 1.25), all others give nothing, and G is twice the sum. The
        # table of vowels is the same with a and i; the two tables of inner signs are empty.
        table = 2 * 2 * (2.25 * math.log(1.8) + 0.25 * math.log(0.2))
        self.assertAlmostEqual(table, 3.68064, places=5)
        one, other = ["ka-ra", "ka-ra"], ["ti-ra", "ti-ra"]
        x, y = (self.m.tally([self.m.cells(w) for w in ws]) for ws in (one, other))
        self.assertAlmostEqual(self.m.misfit(x, y), 2 * table)
        self.assertAlmostEqual(self.m.misfit(x, y, self.m.BLOCKS[:2]), table)
        self.assertAlmostEqual(self.m.misfit(x, x), 0)
        # Dealt anew, two of the six ways to pick two of the four words part them like that, and four make two lists
        # that are alike (G = 0). So G0 is a third of G, and D = 1000 (2/3) (2 x 3.68064) (1/2 + 1/2) = 4907.5.
        self.assertAlmostEqual(self.m.distance(one, other, random.Random(1), 20000), 4907.5, delta=110)

    def test_consonants_and_vowels(self):
        # lists that differ in their consonants alone, and in their vowels alone
        for other, far, near in (("ta-ra", "consonants", "vowels"), ("ki-ra", "vowels", "consonants")):
            got = self.m.halves(["ka-ra"] * 9, {"towns": [other] * 9}, random.Random(1), 400)
            self.assertGreater(got[far], 1000)
            self.assertEqual(got[near], 0)
        # together they make the whole
        rng, a, b = random.Random(2), self.lists["names"], self.lists["towns"]
        parts = self.m.halves(a, self.lists, rng, 400)
        self.assertAlmostEqual(sum(parts.values()), self.m.distance(a, b, rng, 400), delta=60)

    def test_the_known_distances_again(self):
        """Every row of consonants and every class of vowels has its part in these six numbers."""
        rng, whole = random.Random(5), self.known["linear_b"]["whole"]
        three = {w for k in self.m.DECIDE for w in self.lists[k]}
        persons = self.lists["names of Knossos, Greek beyond doubt"] + self.lists["names of Knossos, the others"]
        for name, words in (("words of the Greek accounts", self.lists["words"]),
                            ("names of Knossos, all", [w for w in persons if w not in three])):
            got = self.m.held(words, self.lists, rng, 1000)
            for k in ("towns", "greek_words", "greek_names"):
                self.assertAlmostEqual(got[k], whole[name][k], delta=12, msg=f"{name}, {k}")

    def test_the_lines_of_the_label(self):
        m, label = self.m, self.m.label
        self.assertEqual([label(600, 900, 900), label(-50, 2000, 900), label(600, 899, 2000), label(600, 2000, 899),
                          label(601, 2000, 2000), label(899, 100, 100), label(900, 100, 100), label(2000, 2000, 2000)],
                         [m.ONE, m.ONE, m.MIXED, m.MIXED, m.OPEN, m.OPEN, m.OTHER, m.OTHER])
        apart = lambda a, b: m.disagree({"towns": a}, {"towns": b})
        self.assertEqual([apart(600, 900), apart(900, 600), apart(601, 900), apart(600, 899), apart(100, 200),
                          apart(1000, 1100)], [True, True, False, False, False, False])

    def test_lists_of_one_size(self):
        words = [f"{a}-{b}" for a in "aeiou" for b in "aeiou"] + [f"ka-{a}-{b}" for a in "aeiou" for b in "aei"]
        got = self.m.drawn(words, {2: 10, 3: 5}, random.Random(3))
        self.assertEqual((len(set(got)), self.m.lengths(got)), (15, {2: 10, 3: 5}))
        # too few words of three signs: words of two take their place; more than there are: all of them
        self.assertEqual(self.m.lengths(self.m.drawn(words, {2: 5, 3: 20}, random.Random(3))), {2: 10, 3: 15})
        self.assertEqual(len(self.m.drawn(words, {2: 100, 3: 100}, random.Random(3))), len(words))

    def test_the_changes_of_the_known_cases(self):
        rng, words = random.Random(4), self.lists["words"]
        signs = lambda ws: [s for w in ws for s in w.split("-")[:-1]]
        changed = sum(a != b for a, b in zip(signs(words), signs(self.m.misread(words, 0.1, rng)))) / len(signs(words))
        self.assertTrue(0.08 < changed < 0.14, changed)
        rows = lambda ws: [(self.m.sound(s) or "?")[0] for s in signs(ws)]
        plain = [w for w in words if not re.search(r"\d|au|ai|pte|[nd t]w[aeo]", w)]
        self.assertEqual(rows(plain), rows(self.m.other_vowels(plain, rng)))
        half = self.m.mixed(self.lists["towns"], words, 0.5, rng)
        self.assertEqual((len(half), len(set(half) & set(self.lists["towns"]))), (79, 39))

    # ------------------------------------------------------------------------------ labels and sentences, made-up lists
    def made_up(self, *kinds, places=None) -> dict:
        """The registered count on made-up corpora joined: words made of the signs of a list, each for some sites."""
        corpus = {}
        for i, (words, sites) in enumerate(kinds):
            part = self.m.in_the_form_of_linear_a(self.m.recombined(words, random.Random(7 + i)), sites)
            corpus |= {f"{k}/{i}": rec for k, rec in part.items()}
        marked = {k: set(range(len(rec["words"]))) for k, rec in corpus.items() if places and k.endswith(places)}
        found = self.m.count(corpus, self.lists, marked, 100)
        return {**found, "sentence": self.m.sentence(found)}

    def test_words_like_the_towns(self):
        d = self.made_up((self.lists["towns"], (HT, "Khania")))
        x, near = d["decides"], d["as_near_as_this"]
        self.assertEqual(x["label"], self.m.ONE)
        self.assertEqual((near["other_words"], near["nouns"], near["p"]), (0, 0, round(1 / 106, 4)))
        shown = {k: f"{v:,}" for k, v in x.items() if k != "label"}
        want = self.m.SENTENCES[self.m.ONE].format(**shown, nearest=near["nearest_on_average"])
        self.assertEqual(d["sentence"], want)
        self.assertIn(f"distance {x['towns']};", d["sentence"])
        self.assertEqual({p["label"] for p in d["parts"].values()}, {self.m.ONE})
        text = "\n".join(self.m.results_lines(d))
        self.assertIn(f"THE COUNT THAT DECIDES: {x['words']} words; towns {x['towns']},", text)

    def test_words_like_greek_ones(self):
        d = self.made_up((self.lists["words"], (HT, "Khania")))
        self.assertEqual(d["decides"]["label"], self.m.OTHER)
        self.assertNotIn("consonants alone", d["sentence"])
        self.assertTrue(d["sentence"].startswith("In how often their signs occur"))
        self.assertIn("in 5 of 100 cases, in Hebrew and Arabic in 29, and in 15 if", d["sentence"])
        # a tenth of the words or of the towns less does not move the distance far
        for ends in d["without_a_tenth"].values():
            self.assertLess(max(abs(x - d["decides"]["towns"]) for x in ends), 250)

    def test_a_mixture(self):
        persons = self.lists["names of Knossos, Greek beyond doubt"] + self.lists["names of Knossos, the others"]
        d = self.made_up((persons, (HT, "Khania")))
        self.assertEqual(d["decides"]["label"], self.m.MIXED)
        self.assertIn("does not tell of what kind the words are", d["sentence"])

    def test_words_that_stand_at_both_places(self):
        up = lambda some: ["-".join(s.upper() for s in w.split("-")) for w in some]
        both, ht, other = up(["ka-ru", "ta-na"]), up(["di-na", "sa-mi", "pa-ro"]), up(["ku-pa", "no-ri"])
        corpus = {"HT1": tablet(" / ".join(f"{w} 1" for w in both + ht)),
                  "KH1": tablet(" / ".join(f"{w} 1" for w in both + other), site="Khania")}
        found = self.m.count(corpus, {**self.lists, "words": ["pe-re"], "names": ["do-ro"]}, {}, 5)
        self.assertEqual([found["parts"][k]["words"] for k in ("haghia_triada", "elsewhere_only")], [5, 2])

    def test_two_places_that_do_not_agree(self):
        d = self.made_up((self.lists["towns"], (HT,)), (self.lists["words"], ("Khania",)))
        a, b = (d["parts"][k] for k in ("haghia_triada", "elsewhere_only"))
        self.assertEqual([a["label"], b["label"]], [self.m.ONE, self.m.OTHER])
        self.assertIn(f"The words of Haghia Triada and those found only elsewhere do not agree (distances {a['towns']} "
                      f"and {b['towns']:,});", d["sentence"])

    def test_clear_readings_that_give_another_answer(self):
        # the words of the second kind are all marked as doubtful
        d = self.made_up((self.lists["towns"], (HT, "Khania")), (self.lists["words"], (HT, "Khania")), places="/1")
        self.assertNotEqual(d["decides"]["label"], self.m.ONE)
        self.assertEqual(d["clear_readings"]["label"], self.m.ONE)
        self.assertIn("would give another answer (near to the places and far from Greek)", d["sentence"])

    def test_the_vowels_alone(self):
        """The clause takes the place of the last sentence, which says that the count cannot tell."""
        d = self.made_up((self.lists["words"], (HT, "Khania")))
        d["halves"]["consonants"] = 200
        text = self.m.sentence(d)
        self.assertTrue(text.endswith("wrong value. By the consonants alone the words and the names of the places are "
                                      "near to each other (200), so that it is the vowels that differ."), text)
        self.assertNotIn("cannot say", text)
        d["halves"]["consonants"] = 201
        text = self.m.sentence(d)
        self.assertNotIn("the vowels that differ", text)
        self.assertTrue(text.endswith("wrong value. So the words, the values or the habits of spelling differ; the "
                                      "count cannot say which."), text)

    def test_the_whole_text_with_its_numbers(self):
        x = self.three
        d = {"decides": x(911, 1202, 1503), "parts": {"haghia_triada": x(504, 1205, 1506),
                                                      "elsewhere_only": x(1007, 1208, 1509)},
             "clear_readings": x(510, 1211, 1512), "halves": {"consonants": 113, "vowels": 14},
             "as_near_as_this": self.m.as_near(911)}
        text = self.m.sentence(d)
        for some in (("911", "1,202", "1,503"), ("113",), ("504", "1,007"), ("510", "1,211", "1,512")):
            self.assertEqual(sorted(some, key=text.index), list(some))
        d.update(sizes={"words": 3, "in_one_of_the_lists": [], "usable": 2, "lengths": {}, "at_haghia_triada": 1},
                 without_a_tenth={}, other_lists={}, sentence=text)
        lines = "\n".join(self.m.results_lines(d))
        self.assertIn("towns 911, Greek words 1202, Greek names 1503: ANOTHER_KIND", lines)
        # p goes by the larger of the two numbers
        near = self.m.as_near(1000)
        self.assertNotEqual(near["other_words"], near["nouns"])
        self.assertAlmostEqual(near["p"], (1 + max(near["other_words"], near["nouns"])) / 106, delta=0.001)

    def test_every_text_is_plain_prose(self):
        """All that the program can write for the paper: no label of the program, no gap left open, every clause under
        its own condition only."""
        m, x, near = self.m, self.three, self.m.as_near(600)
        kinds = [x(350, 1200, 1500), x(350, 700, 1500), x(350, 1200, 700), x(700, 1200, 1500), x(1000, 1200, 1500)]
        self.assertEqual({k["label"] for k in kinds}, set(m.LABELS))
        for one, ht, clear, consonants in itertools.product(kinds, kinds, kinds, (150, 300)):
            d = {"decides": one, "parts": {"haghia_triada": ht, "elsewhere_only": kinds[-1]}, "clear_readings": clear,
                 "halves": {"consonants": consonants, "vowels": 1}, "as_near_as_this": near}
            text = m.sentence(d)
            self.assertNotRegex(text, r"[A-Z]{2,}|_|[{}]|  |\.\.|towns")
            self.assertTrue(text.endswith("."), text)
            self.assertEqual("do not agree (distances 350 and 1,000)" in text, ht["towns"] == 350)
            self.assertEqual("do not agree" in text, ht["towns"] == 350)
            self.assertEqual("another answer" in text, clear["label"] != one["label"])
            self.assertEqual("another answer (" + m.IN_WORDS[clear["label"]] + ")" in text,
                             clear["label"] != one["label"])
            self.assertEqual("the vowels that differ" in text, one["label"] == m.OTHER and consonants == 150)
        self.assertEqual(len(set(m.IN_WORDS.values())), 4)

    def test_the_self_test(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(self.m.selftest(), out.getvalue())

    # ------------------------------------------------------------------------------------- the refusals and the run
    def test_no_test_can_count_linear_a(self):
        self.assertNotEqual(self.m.CURRENT.resolve(), REAL_CORPUS)
        with self.assertRaisesRegex(AssertionError, "no test counts the words of Linear A"):
            self.m.count(dict.fromkeys(range(1001)), self.lists, {})

    def test_nothing_is_counted_without_an_argument(self):
        with mock.patch.multiple(self.m, build=mock.DEFAULT, known_case=mock.DEFAULT, count=mock.DEFAULT) as run:
            for argv in ([], ["--register"], ["registered"]):
                with self.assertRaisesRegex(SystemExit, "nothing was counted.*--registered"):
                    self.m.main(argv)
            self.assertFalse(any(x.called for x in run.values()))

    def test_the_run_stops_if_a_file_has_changed(self):
        pins = {f: self.m.sha(ROOT / f) for f in self.m.PINNED}
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(self.m, "build", side_effect=AssertionError):
            other = Path(folder) / "registration.md"
            with mock.patch.object(self.m, "REGISTRATION", other):
                with self.assertRaisesRegex(SystemExit, "registration is missing"):
                    self.m.main(["--registered"])
                for change in ({self.m.PINNED[3]: "0" * 64}, {self.m.PINNED[0]: None}):
                    kept = {f: h for f, h in {**pins, **change}.items() if h}
                    other.write_text("".join(f"| `{f}` | `{h}` |\n" for f, h in kept.items()), encoding="utf-8")
                    with self.assertRaisesRegex(SystemExit, f"not the registered files: {re.escape(*change)}$"):
                        self.m.main(["--registered"])

    def test_the_whole_run_on_a_made_up_corpus(self):
        """--registered from end to end, twice with the same result; the corpus is the made-up one, and the files go
        into a folder of their own."""
        m, count = self.m, self.m.count
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out:
            report, results = Path(folder) / "report.json", Path(folder) / "results.txt"
            with mock.patch.multiple(m, OUT_JSON=report, OUT_RESULTS=results, count=lambda *x: count(*x, 60),
                                     pins=lambda: {f: m.sha(ROOT / f) for f in m.PINNED}):
                m.main(["--registered"])
                first = report.read_bytes()
                m.main(["--registered"])
            self.assertEqual(report.read_bytes(), first)
            d, text = json.loads(report.read_text(encoding="utf-8")), results.read_text(encoding="utf-8")
        self.assertEqual((d["round"], d["registered"], d["layer_sha256"]), ("r761", True, m.sha(m.CURRENT)))
        self.assertEqual((d["decides"]["label"], d["sizes"]["usable"]), (m.ONE, d["decides"]["words"]))
        self.assertEqual(d["sentence"], m.sentence(d))
        self.assertEqual(text, "\n".join(m.results_lines(d)) + "\n")
        self.assertTrue(text.endswith(f"\nTHE SENTENCE\n{d['sentence']}\n"))
        self.assertIn(text, out.getvalue())

    def test_the_known_cases_say_what_they_need(self):
        env = {k: v for k, v in os.environ.items() if k != "LINA_NORTHEURALEX"}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(self.m, "in_linear_b", return_value={}), \
                contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(SystemExit, "LINA_NORTHEURALEX.*Nothing was written"):
                self.m.main(["--known-case"])

    # ---------------------------------------------------------------------------------- the files and the registration
    def registration(self) -> str:
        return " ".join(self.m.REGISTRATION.read_text(encoding="utf-8").split())

    def test_the_tables(self):
        towns = self.m.table(self.m.TOWNS_TSV)
        names = [r["town"] for r in towns]
        self.assertEqual((len(names), len(set(names)), all(r["source"] for r in towns)), (79, 79, True))
        self.assertFalse(set("a3-ki-po e-ra-to te-ko-to-ne o-no ri-no a-ta-na-po-ti-ni-ja".split()) & set(names))
        self.assertLessEqual(set("ti-ri-to su-ki-ri-ta e-ra a-ka wi-na-to pa-i-to ko-no-so".split()), set(names))
        self.assertEqual(sum("table 11" in r["source"] for r in towns), 29)
        self.assertEqual([t for t in names if not self.m.cells(t)], ["*47-da", "*47-so"])           # so that 77 count
        self.assertEqual([len(self.lists[k]) for k in ("words", "names", "names of Knossos, the others")],
                         [466, 99, 533])
        self.assertNotIn("ti-ri-to", self.lists["names of Knossos, the others"])
        self.assertFalse({"sa-ke-re-u", "a-ke-re-we"} & set(self.lists["names"]))
        self.assertLessEqual({"sa-ke-re-u", "a-ke-re-we"}, set(self.lists["names of Pylos, the others"]))
        rows = self.m.table(self.m.LANGUAGES_TSV)
        every = [int(d) for r in rows for k in ("other_words", "nouns") for d in r[k].split()]
        self.assertEqual((len(rows), len(every)), (105, 2100))
        self.assertGreater(min(every), self.m.NEAR)

    @unittest.skipUnless(os.environ.get("LINA_LINEARB_JS"), "needs the local copy of linearb.xyz")
    def test_the_tables_are_made_again(self):
        maker = load("r761_linear_b_lists")
        towns, lists = maker.tables(maker.folder_of_the_files())
        self.assertEqual(towns, self.m.TOWNS_TSV.read_text(encoding="utf-8"))
        self.assertEqual(lists, self.m.LISTS_TSV.read_text(encoding="utf-8"))
        self.assertEqual(maker.account(towns, lists), maker.OUT_RESULTS.read_text(encoding="utf-8"))

    def test_the_known_cases_in_words(self):
        """The text of the known cases is made from the two files that the registration holds."""
        rows = [(r["language"], r["family"], *(list(map(int, r[k].split())) for k in ("other_words", "nouns")))
                for r in self.m.table(self.m.LANGUAGES_TSV)]
        self.assertEqual("\n".join(self.m.known_lines(self.known, rows)) + "\n",
                         self.m.KNOWN_TXT.read_text(encoding="utf-8"))

    def test_the_sizes_of_linear_a(self):
        """Numbers and lengths of words only; nothing here leads to a distance."""
        m, corpus = self.m, json.loads(REAL_CORPUS.read_text(encoding="utf-8"))
        never = mock.Mock(side_effect=AssertionError("no test counts the words of Linear A"))
        with mock.patch.multiple(m, **dict.fromkeys(LEAD_TO_A_DISTANCE, never)):
            words, listed = m.account_words(corpus), {w for k in m.DECIDE for w in self.lists[k]}
            fronts, mine = m.once({w: at for w, at in words.items() if w not in listed}), m.usable(words, self.lists)
            places, _ = load("r758_clear_readings_alone").align(corpus, m.table(m.MARKS))
            clear = m.usable(m.account_words(corpus, places), self.lists)
            passed_over = [w for w in mine if None in map(m.sound, w.split("-")[:-1])]
        self.assertGreater(len(corpus), 1000)                                    # so that count_no_real_corpus knows it
        self.assertEqual((len(words), len(fronts), len(mine), len(clear)), (423, 394, 382, m.CLEAR))
        self.assertEqual((m.lengths(mine), sum(HT in at for at in mine.values())), (m.LENGTHS, m.AT_HT))
        self.assertNotIn("pu-vin", words)
        text = self.registration()
        self.assertIn(f"That leaves {len(fronts)} words. Twelve of them", text)
        self.assertEqual(len(fronts) - len(mine), 12)
        self.assertIn(f"so that {len(mine)} do: {m.AT_HT} at Haghia Triada and {len(mine) - m.AT_HT} found only "
                      f"elsewhere. In {len(passed_over)} of these", text)

    def test_what_the_registration_holds(self):
        names = {"analysis": ("r758_clear_readings_alone.py", "r761_linear_b_lists.py", "r761_words_and_towns.py"),
                 "data": ("corpus_current/linear_a_current.json", "external/zolden/underdots.tsv"),
                 "reports/r761": ("known_cases.json", "languages_and_the_towns.tsv", "linear_b_lists.tsv",
                                  "towns_of_crete.tsv"),
                 "tests": ("test_r761_words_and_towns.py",)}
        want = {f"{folder}/{name}" for folder, some in names.items() for name in some}
        self.assertEqual((set(self.m.PINNED), set(self.m.pins())), (want, want))

    def test_the_hashes_in_the_registration(self):
        pins = self.m.pins()
        self.assertEqual({f: self.m.sha(ROOT / f) for f in pins}, pins)

    def test_the_sentences_in_the_registration(self):
        text = self.registration()
        d = {"towns": "T", "greek_words": "W", "greek_names": "N", "nearest": 775, "false": 5,
             "false_fifth": 15, "semitic": 29}
        for name, s in self.m.SENTENCES.items():
            self.assertIn(f"**{name}:** \"{s.format(**d)}\"", text)
        self.assertEqual(self.m.as_near(600)["nearest_on_average"], d["nearest"])
        added = {"vowels": {"consonants": "C"}, "parts": {"ht_towns": "T of the one", "else_towns": "T of the other"},
                 "clear": {"c_towns": "T", "c_words": "W", "c_names": "N", "c_answer": "that answer in words"}}
        for name, s in self.m.ADDED.items():
            self.assertIn(f"\"{s.format(**added[name]).strip()}\"", text)
        for words in self.m.IN_WORDS.values():
            self.assertIn(f"\"{words}\"", text)

    def test_the_words_of_the_sentences(self):
        """What the sentences say in words, held against the known cases."""
        m, x, groups = self.m, self.known["languages"], ("kept", "lines")
        for text in m.SENTENCES.values():
            self.assertIn(f"names of {sum(bool(m.cells(t)) for t in self.lists['towns'])} Cretan places", text)
        related = [x["pairs"][g]["same family"]["up_to_600"] for g in groups]                 # "about one case of ten"
        self.assertTrue(all(0.07 < r < 0.13 for r in related), related)
        third = [x["changed"]["half from a third language"][g][m.ONE] for g in groups]                  # "about half"
        self.assertTrue(all(0.4 <= r <= 0.6 for r in third), third)
        apart = x["parts"]["the_parts_disagree"] / x["parts"]["cases"]                     # "fewer than 2 of 100 cases"
        self.assertLess(apart, 0.02)
        same = [x["changed"][m.AS_IT_IS][g]["middle"][0] for g in groups]                                 # "about 250"
        self.assertTrue(all(225 < d < 280 for d in same), same)
        unrelated = [x["pairs"][g]["other family"]["middle"] for g in groups]                           # "above 2,000"
        self.assertTrue(all(d > 2000 for d in unrelated), unrelated)
        # "give the same picture"; and Greek words are never of one kind with the towns
        samples = self.known["linear_b"]["samples"]
        self.assertEqual(samples["names of Knossos, all"][m.MIXED], 1)
        self.assertEqual(samples["words of the Greek accounts"][m.OTHER], 1)

    def test_the_numbers_in_the_registration(self):
        text, m = self.registration(), self.m
        b, x, every = (self.known[k] for k in ("linear_b", "languages", "against_the_towns"))
        whole, changed, near = b["whole"], x["changed"], x["as_near_as_greek"]
        tenth, half = "signs of a tenth of the text with one wrong value each", "half from the foreign language"
        quarter, third = "a quarter from the foreign language", "half from a third language"
        dealt, groups = "the vowels dealt anew in every row", ("lines", "kept")
        pc = lambda share: f"{100 * float(f'{share:.2f}'):.0f}"                  # as the text of the known cases rounds
        rate = lambda name, g="kept": pc(changed[name][g]["rate"]["found"])
        ends = lambda name, how: " to ".join(pc(r) for r in changed[name]["kept"]["rate"][f"{how}_drawn_again"])
        exchanged = [b["parts_exchanged"][k] for k in ("names of Pylos", "places on the tablets of Pylos")]
        persons, two_signs = (whole[f"names of Knossos, {k}"] for k in ("all", "those of two signs or in -i"))
        few, parts, vowels = x["with_fewer_words_than_linear_a"], x["parts"], x["another_kind_and_consonants_up_to_200"]
        of = lambda k: f"{vowels[k]['consonants_up_to_200']} of {vowels[k]['at_900_or_more']}"
        pairs = lambda kind: [100 * x["pairs"][g][kind]["up_to_600"] for g in ("kept", "lines")]
        semitic = [x["by_language"][k] for k in ("Modern Hebrew", "Standard Arabic")]
        for phrase in (
                "Pylos (T {:,}) and Knossos ({:,}) and the places of Pylos ({:,})".format(*(whole[k]["towns"] for k in (
                    "Greek names of Pylos", "names of Knossos, Greek beyond doubt", "places on the tablets of Pylos"))),
                f"T {persons['towns']}, W {persons['greek_words']}, N {persons['greek_names']}",
                "in {} of 100 samples, against 77 places of Pylos in {} (1,000 samples each)".format(
                    *(pc(v[m.ONE]) for v in exchanged)),
                f"({few['of_them']} of the {few['languages']} languages have only {few['fewest']} to 381)",
                f"in {rate(m.AS_IT_IS)} of 100 cases in the 41 languages kept for the trial (95% range "
                f"{ends(m.AS_IT_IS, 'languages')}, and {ends(m.AS_IT_IS, 'families')} if whole families are drawn "
                f"again, since there are only 8), in {rate(m.AS_IT_IS, 'lines')} in the 52",
                f"in {pc(near['kept'][m.AS_IT_IS][m.ONE])} and {pc(near['lines'][m.AS_IT_IS][m.ONE])} with a foreign "
                "language as near as Greek",
                f"it is {rate(tenth)} ({ends(tenth, 'languages')}), with a fifth {rate(m.A_FIFTH)}.",
                "lie {:.1f} to {:.1f} of 100 pairs of unrelated languages".format(*sorted(pairs("other family"))),
                "{:.0f} to {:.0f} of related ones, and none of 2,100 lists from 105 languages".format(
                    *sorted(pairs("same family"))),
                f"(the nearest {every['nearest']}; only {every['different_lists']:,} of these lists are different ones",
                f"ANOTHER_KIND in {pc(changed[m.AS_IT_IS]['kept'][m.OTHER])} of 100 cases, with a fifth of wrong "
                f"values in {pc(changed[m.A_FIFTH]['kept'][m.OTHER])}.",
                f"ONE_KIND comes in {rate(half)} of 100 cases at most",
                "with a quarter in {} to {}, or in {} to {} if that language".format(
                    rate(quarter, "lines"), rate(quarter), *(pc(near[g]["a quarter foreign"][m.ONE]) for g in groups)),
                f"With half from a third language it comes in {rate(third, 'lines')} to {rate(third)}: the rule",
                f"they still give ONE_KIND in {rate(dealt)} to {rate(dealt, 'lines')}.",
                f"come out as MIXED ({two_signs['towns']}, {two_signs['greek_words']}, {two_signs['greek_names']:,})",
                "are recognised in {} and {} of 100 cases only; {} and {} come out as ANOTHER_KIND".format(
                    *(pc(r[k]) for k in (0, m.LABELS.index(m.OTHER)) for r in semitic)),
                f"holds for {of('the same language with wrong vowels')} of one language with wrong vowels, for one of "
                f"{vowels['an unrelated language']['at_900_or_more']} of an unrelated language and for "
                f"{of('a related language')} of a related one",
                f"({parts['the_parts_disagree']} of {parts['cases']} cases with one language",
                f"(with one language in {pc(parts['fewer_words_give_another_label'])} of 100 cases)",
                f"Clear readings alone ({m.CLEAR} words",
                f"p cannot fall below {round(1 / 106, 4)}, 1 of 106; it has this value at any T below "
                f"{every['nearest']}"):
            self.assertIn(phrase, text)
        self.assertIn(f"dealt at random into two such lists {m.DEALS:,} times", text)
        self.assertEqual((m.SEED, m.DEALS, m.NEAR, m.FAR), (761, 2000, 600, 900))
        self.assertEqual([v["cases"] for v in exchanged], [1000, 1000])
        self.assertEqual((vowels["an unrelated language"]["consonants_up_to_200"], every["up_to_600"]), (1, 0))
        self.assertGreater(pairs("same family")[0], 1)

    # ------------------------------------------------------------------------------------------------- after the run
    @unittest.skipUnless(REPORT.exists(), "before the registered run")
    def test_a_fresh_run_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        # a report on another corpus, such as a made-up one, is no leave to count this one
        self.assertEqual(report["layer_sha256"], self.m.sha(REAL_CORPUS))
        m = load("r761_words_and_towns")                                                # as it is, with the real corpus
        self.assertEqual(m.build(), report)
        self.assertEqual(m.OUT_RESULTS.read_text(encoding="utf-8"), "\n".join(m.results_lines(report)) + "\n")


if __name__ == "__main__":
    unittest.main()
