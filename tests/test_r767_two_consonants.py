"""R767: the rules of reading on made-up texts, the count on cases worked out by hand and by trying every order, the
ways of writing on single words, the labels and sentences on made-up lists whose answer is known, the refusals, and the
registration held against the files and the known cases (analysis/r767_two_consonants.py).

No test can count the pairs of Linear A before the registered run, not even on a faulty copy of the program: for all
tests the program has a made-up corpus in the place of the real one, and its count refuses a corpus as large as the
real one. The real one is read for the sizes of its words alone, by their consonants, and while it is, nothing that
leads to the outcome can be called. After the run the last test makes the report again, if it is a report on this very
corpus."""
import collections
import contextlib
import importlib.util
import io
import itertools
import json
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
REPORT = ROOT / "reports" / "r767" / "two_consonants.json"
LEAD_TO_THE_OUTCOME = ("in_word", "pairs", "share", "exact_p", "measure", "interval", "rate_of_all", "count",
                       "sentence", "in_the_paper", "build")
LOST = "\U0001076b"
HT = "Haghia Triada"


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"t767_{name}", ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def record(text: str, support="Tablet", site=HT) -> dict:
    """A record from rows parted by '/'. '~' is a lost sign that only the line of text has."""
    tokens, written, line = [], [], ""
    for i, row in enumerate(text.split("/")):
        if i:
            tokens, written, line = tokens + ["\n"], written + ["\n"], line + "\n"
        for t in row.split():
            line += LOST if t == "~" else t
            if t != "~":
                tokens, written = tokens + [t], written + [t]
    return {"support": support, "site": site, "transliteratedWords": tokens, "words": written,
            "parsedInscription": line}


def by_r(first: str, second: str, consonant: str = "r") -> list:
    """Pairs of a sign with t and a sign with r (or another consonant), from the vowels of both"""
    return [("t", a, consonant, b, "", 0) for a, b in zip(first, second)]


class TwoConsonants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = m = load("r767_two_consonants")
        cls.lists = m.R761.linear_b()
        cls.known = json.loads(m.KNOWN_JSON.read_text(encoding="utf-8"))
        cls.persons = list(m.R761.once(dict.fromkeys(cls.lists["names of Knossos, the others"], ())))
        folder, count = tempfile.TemporaryDirectory(), m.count
        cls.addClassCleanup(folder.cleanup)
        cls.paths = m.CORPUS, m.OUT_JSON, m.OUT_RESULTS                            # as the registered run has them
        m.CORPUS = Path(folder.name) / "made_up_corpus.json"
        m.CORPUS.write_text(json.dumps(m.R761.in_the_form_of_linear_a(cls.persons), ensure_ascii=False),
                            encoding="utf-8")

        def count_no_real_corpus(corpus: dict, *rest) -> dict:
            if len(corpus) > 1000:
                raise AssertionError("no test counts the pairs of Linear A")
            return count(corpus, *rest)

        m.count = count_no_real_corpus

    def words(self, *texts, aside=None, accounts=False, **named) -> dict:
        return self.m.whole_words({**{f"X {i}": t for i, t in enumerate(texts)}, **named}, aside, accounts)

    # ------------------------------------------------------------------------------------------ the words of Linear A
    def test_which_words_are_read(self):
        text = ("DI-NA-U 3 / KA-RA[ 2 / ]TA-NA-RE 1 / A-[?]-RA 1 / KU-RO 7 / KI-RO 1 / SA-RA₂ 2 / PO-TO-KU-RO 9 / TA "
                "4 / PU-VIN 1 / A-AROM-TE 2 / GRA 5 / DA-U-*49 1 / KA-RA-*21F 2 / TA₂-RA₂-WA 1 / PA₃-RE 1")
        self.assertEqual(self.words(record(text)), {w: {HT} for w in (
            "di-na-u", "da-u-*49", "ka-ra-qi", "ta2-ra2-wa", "pa3-re")})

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

    def test_a_word_counts_once(self):
        sides = {"HT1a": record("KA-RU-NO 1 / KA-RU-NO 2"), "HT1b": record("KA-RU-NO 3"),
                 "KH1": record("KA-RU-NA 1", site="Khania"),
                 "PK1": record("KA-RU 1 / KA-RA 1", "Stone vessel", "Palaikastro")}
        # one of ka-ru-na and ka-ru-no, with the places of both; ka-ru has two signs and is a word of its own
        self.assertEqual(self.words(**sides), {"ka-ru-na": {HT, "Khania"}, "ka-ru": {"Palaikastro"},
                                               "ka-ra": {"Palaikastro"}})

    def test_long_groups_of_signs_are_no_words(self):
        ten, eleven = ("-".join(["TA-RA"] * 5), "-".join(["TA-RA"] * 5 + ["TA"]))
        self.assertEqual(self.words(record(f"{ten} 1 / {eleven} 1")), {ten.lower(): {HT}})

    def test_doubtful_words(self):
        one = record("A-RA-MI 1 / KA-RU-NO 2")
        self.assertEqual(set(self.words(one)), {"a-ra-mi", "ka-ru-no"})
        self.assertEqual(set(self.words(one, aside={"X 0": {0}})), {"ka-ru-no"})

    # ------------------------------------------------------------------------------------------------------ the pairs
    def test_the_sounds(self):
        self.assertEqual([self.m.sound(s) for s in "a ka ku ko ra2 pa3 au a3 nwa two dwe pte *301 qi".split()],
                         [("", "a"), ("k", "a"), ("k", "u"), ("k", "o"), ("r", "a"), ("p", "a"), ("", "a"), ("", "a"),
                          ("n", "a"), ("t", "o"), ("d", "e"), ("p", "e"), None, ("q", "i")])

    def test_what_two_consonants_count_for(self):
        rows, found = ("", *"djkmnpqrstwz"), collections.defaultdict(set)
        for c, d in itertools.product(rows, rows):
            found[self.m.kind(c, d)].add((c, d))
        self.assertEqual(found["tested"], set(itertools.product("ptkqd", "rs")))
        no_stop = {"", *"jmnrswz"}
        self.assertEqual(found["no stop"], set(itertools.product(no_stop, "rs")) - {("w", "r")})
        self.assertEqual(found["others"], set(itertools.product(no_stop, "djkmnpqtwz")) - {
            ("m", "n"), ("n", "w"), ("s", "m")})
        self.assertEqual(sum(map(len, found.values())), 169)

    def test_which_neighbours_count(self):
        signs = lambda word, **how: {k: [f"{p[0]}{p[1]}-{p[2]}{p[3]}" for p in v] for k, v in self.m.pairs(
            [word], **how).items() if v}
        for word, want in (("ka-ra-ta", {"tested": ["ka-ra"]}), ("ka-ra", {}), ("du-si", {}), ("ka-*301-ra-ta", {}),
                           ("*301-ra-ta", {}), ("qa-si-ra-te", {"tested": ["qa-si"], "no stop": ["si-ra"]}),
                           ("pa3-ra2-ta", {"tested": ["pa-ra"]}), ("a-ra-ta", {"no stop": ["a-ra"]}),
                           ("a-na-ta", {"others": ["a-na"]}), ("ka-na-ta", {}), ("ka-a-ra-ta", {"no stop": ["a-ra"]}),
                           ("mi-na-ta", {}), ("ni-wa-ta", {}), ("sa-ma-ta", {}), ("wi-ra-ta", {}),
                           ("wi-sa-ta", {"no stop": ["wi-sa"]}), ("ta-ta-ra", {})):
            self.assertEqual(signs(word), want, word)
        self.assertEqual(signs("ka-ra", last=True), {"tested": ["ka-ra"]})
        self.assertEqual(self.m.pairs(["a-ka-ru-na"])["tested"], [("k", "a", "r", "u", "a-ka-ru-na", 1)])

    # -------------------------------------------------------------------------------------------------- the statistic
    def test_the_surplus_worked_out_by_hand(self):
        # with r: a a a i i u before a a i i a u. Four are alike. Dealt anew: a 3 x 3 / 6, i 2 x 2 / 6, u 1 x 1 / 6,
        # together 14/6. So K = (4 - 14/6) / (6 - 14/6) = 5/11.
        some = by_r("aaaiiu", "aaiiau")
        like, expected, k = self.m.share(some)
        self.assertEqual((like, round(expected, 12), round(k, 12)), (4, round(14 / 6, 12), round(5 / 11, 12)))
        # two pairs with s are dealt among themselves: (1 + 1) / 2 = 1. K = (6 - 20/6) / (8 - 20/6) = 4/7
        both = some + by_r("ai", "ai", "s")
        like, expected, k = self.m.share(both)
        self.assertEqual((like, round(expected, 12), round(k, 12)), (6, round(20 / 6, 12), round(4 / 7, 12)))
        self.assertEqual((self.m.share([]), self.m.share(by_r("aa", "aa"))), ((0, 0, 0.0), (2, 2.0, 0.0)))

    def test_the_exact_chance_is_that_of_every_order(self):
        rng = random.Random(1)
        for _ in range(12):
            r, s = (["".join(rng.choices("aeiou", (4, 1, 3, 1, 2), k=n)) for _ in range(2)] for n in (6, 3))
            some = by_r(*r) + by_r(*s, "s")
            hits = [[sum(a == b for a, b in zip(x, order)) for order in itertools.permutations(y)] for x, y in (r, s)]
            like, every = self.m.share(some)[0], [a + b for a in hits[0] for b in hits[1]]
            self.assertAlmostEqual(self.m.exact_p(some), sum(x >= like for x in every) / len(every), places=12)
            self.assertAlmostEqual(self.m.share(some)[1], sum(every) / len(every), places=12)
        self.assertEqual((self.m.exact_p([]), self.m.exact_p(by_r("aa", "ii"))), (1.0, 1.0))

    def test_the_difference_of_the_two_kinds(self):
        # tested ka-ra, ti-ri, tu-ra, pi-ra: 2 like, expected (2 x 1 + 1 x 1 ...): a 1 x 3 / 4, i 2 x 1 / 4, u 0
        words = ["ka-ra-ta", "ti-ri-ta", "tu-ra-ta", "pi-ra-ta", "a-na-ta", "i-na-ta", "a-ni-ta", "da-sa"]
        x = self.m.measure(words)
        k, other = (2 - 1.25) / (4 - 1.25), (1 - (2 * 2 + 1 * 1) / 3) / (3 - 5 / 3)
        self.assertEqual((x["tested"], x["with_r"], x["like"], x["others"], x["no_stop"]), (4, 4, 2, 3, 0))
        for name, want in (("expected", 1.25), ("K", k), ("K_others", other), ("D", k - other), ("Y", -other)):
            self.assertAlmostEqual(x[name], want, places=12, msg=name)
        self.assertEqual([self.m.measure(words, stops=s)["tested"] for s in ("ptk", "k", "qd")], [4, 1, 0])
        self.assertEqual(self.m.measure(words, last=True)["tested"], 5)

    def test_the_lines_of_the_label(self):
        m = self.m
        self.assertEqual([m.label(*x) for x in ((.30, .0099), (.30, .01), (.2999999, 0), (.9, 0), (.05, 0), (.05, 1),
                                                (.0500001, 1), (-.2, 0))],
                         [m.RULE, m.OPEN, m.OPEN, m.RULE, m.NO, m.NO, m.OPEN, m.NO])
        self.assertEqual([m.shown(x) for x in (.2996, .3, .3004, .05, .0504, .0496, .1496, .4149, -.034, .15, -.0004)],
                         ["0.2996", "0.30", "0.3004", "0.05", "0.0504", "0.0496", "0.1496", "0.41", "−0.03", "0.15",
                          "0.00"])
        self.assertEqual([m.chance(p) for p in (3e-9, .00996, .0134, .0004, .214, 1.0)],
                         ["below 0.0001", "0.00996", "0.0134", "0.0004", "0.21", "1.00"])
        self.assertEqual([m.of_100(*x) for x in ((0, 0), (.1, 0), (89.1, 89.6), (4.2,), (1.3, 2.0))],
                         ["none", "fewer than 1", "89 to 90", "4", "1 to 2"])

    def test_the_interval(self):
        """Of 400 draws of the words ten lie below it and ten above."""
        m, rng = self.m, random.Random(3)
        low, high = m.interval(self.persons, random.Random(3), 400)
        with_pairs, found = [w for w in self.persons if m.in_word(w)], []
        for _ in range(400):
            x = m.pairs(rng.choices(with_pairs, k=len(with_pairs)))
            found.append(m.share(x["tested"])[2] - m.share(x["others"])[2])
        self.assertEqual((sum(d < low for d in found), sum(d > high for d in found)), (10, 10))
        self.assertTrue(low < m.measure(self.persons)["D"] < high)

    # ------------------------------------------------------------------------------------------------ the known cases
    def test_the_known_numbers_of_linear_b_again(self):
        """Every rule about signs has its part in these: the archives as they stand, names, places and words."""
        got = self.m.in_short(self.m.whole_lists(self.lists))
        self.assertEqual(got, self.known["linear_b"]["whole"])
        self.assertEqual({k: (v["words"], v["tested"]) for k, v in got.items() if k in self.m.ARCHIVES},
                         {"Knossos": (1295, 253), "Pylos": (1653, 501), "Mycenae with Thebes": (382, 98)})
        self.assertEqual({name: self.m.in_short(self.m.before_each(self.m.words_of(*sites)))
                          for name, sites in self.m.ARCHIVES.items()}, self.known["linear_b"]["a stop before"])

    def test_the_ways_of_writing(self):
        spelled = lambda phones, way: "-".join(c + v for c, v, _ in self.m.written(tuple(phones), way))
        for phones, want in (
                ("TRiPoS", {"linear_b": "ti-ri-po", "cyprus": "ti-ri-po-se", "stop_out": "ri-po", "second_out": "ti-po",
                            "always_a": "ta-ri-po", "always_i": "ti-ri-po", "always_u": "tu-ri-po",
                            "vowel_before": "ti-ri-po"}),
                ("aKTRiS", {"linear_b": "a-ki-ti-ri", "cyprus": "a-ki-ti-ri-se", "stop_out": "a-ri",
                            "second_out": "a-ki-ti", "always_a": "a-ka-ta-ri", "always_u": "a-ku-tu-ri",
                            "vowel_before": "a-ka-ta-ri"}),
                ("aRKuRo", {"linear_b": "a-ku-ro", "cyprus": "a-ra-ku-ro", **dict.fromkeys(self.m.SIX, "a-ku-ro")}),
                ("PaiSToS", {"linear_b": "pa-i-to", "cyprus": "pa-i-si-to-se", "always_u": "pa-i-to"}),
                ("aMNiSoS", dict.fromkeys(("linear_b", *self.m.SIX), "a-mi-ni-so")),
                ("KJoRa", {"linear_b": "ki-jo-ra", "always_a": "ka-jo-ra", "stop_out": "jo-ra"}),
                ("oPSoN", {"linear_b": "o-po-so", "cyprus": "o-po-so-ne", "second_out": "o-po",
                           "always_i": "o-pi-so"})):
            for way, word in want.items():
                self.assertEqual(spelled(phones, way), word, (phones, way))
            self.assertEqual(spelled(phones, "linear_b"), "-".join(self.m.r748().spell(list(phones))).lower())
        self.assertEqual([b for _, _, b in self.m.written(tuple("aKTRiS"))], [False, True, True, False])
        self.assertEqual(self.m.SIX, ("stop_out", "second_out", "always_a", "always_i", "always_u", "vowel_before"))

    def test_one_word_of_each_front(self):
        """As R761 has it for the tablets: a word of two signs is no front of a longer one."""
        words = [tuple(w) for w in ("TaRa", "TaRaTa", "TaRaTo", "TaRaKe", "TRaMa", "TRaMu", "oPSa", "KaMa", "a")]
        got = self.m.in_this_way(words, "linear_b")
        every = {"-".join(c + v for c, v, _ in self.m.written(w)) for w in words} - {"a"}
        self.assertEqual(set(got), set(self.m.R761.once(dict.fromkeys(every, ()))))
        self.assertEqual(set(got), {"ta-ra", "ta-ra-ke", "ta-ra-ma", "o-pa-sa", "ka-ma"} - {"ta-ra-ma"})
        self.assertEqual(set(self.m.in_this_way(words, "no_clusters")), {"ta-ra", "ta-ra-ke", "ka-ma"})
        two = self.m.in_this_way([tuple(w) for w in ("TRaMa", "TeRaMa", "PSoMi", "MaTRi")], "linear_b")
        self.assertAlmostEqual(self.m.for_two_consonants(two.values()), 2 / 3)           # ma-ti-ri has it at the end

    def test_samples_as_linear_a_came(self):
        m, rng, words = self.m, random.Random(5), self.m.words_of("KN")
        tablets = [words[i::260] for i in range(260)]
        got = m.as_it_came(tablets, rng)
        self.assertEqual(collections.Counter(m.front(w)[0] for w in got), collections.Counter(m.LENGTHS))
        self.assertEqual(len(set(map(m.front, got))), 541)
        # one word of each front, the first that comes
        few = m.as_it_came([["ka-ru-na", "ka-ru-no", "ka-ru"]], rng)
        self.assertEqual(sorted(few), ["ka-ru", "ka-ru-na"])
        tested, others = m.cut(m.by_length(got), rng)
        self.assertEqual(collections.Counter(p[2] for p in tested), {"r": 44, "s": 27})
        self.assertEqual((len(others), {p[0] in m.STOPS for p in tested}, {p[0] in m.STOPS for p in others}),
                         (221, {True}, {False}))
        self.assertEqual((sum(m.TESTED.values()), sum(m.OTHERS.values()), sum(m.LENGTHS.values())), (71, 221, 541))
        # a length that has too few pairs takes those of the next
        few = m.by_length([f"ka-ra-t{v}-ma" for v in "a"] + ["ti-ri-ta", "pu-su-ma"] + ["a-na-ta"])
        self.assertEqual([len(x) for x in m.cut(few, rng)], [71, 221])

    def test_the_changes_of_the_samples(self):
        m, rng, words = self.m, random.Random(4), self.m.words_of("PY")[:800]
        rows = lambda some: [[m.sound(s) and m.sound(s)[0] for s in w.split("-")] for w in some]
        new = m.other_vowels(words, rng)
        self.assertEqual(rows(new), rows(words))
        self.assertGreater(sum(a != b for a, b in zip(new, words)), 500)
        vowels = lambda some, v: sum(s[-1] == v for w in some for s in w.split("-") if m.sound(s) and s[-1] in "aeiou")
        new = m.fewer_e_and_o(words, rng)
        self.assertEqual(rows(new), rows(words))
        for v in "eo":
            self.assertAlmostEqual(vowels(new, v) / vowels(words, v), .5, delta=.06)
        pool = m.by_length(words)
        tested = m.cut(pool, rng)[0]
        free = m.free_of_the_rule(tested, pool, rng)
        self.assertEqual(collections.Counter(p[2] for p in free), {"r": 44, "s": 27})
        self.assertEqual(sorted((p[2], p[3]) for p in free), sorted((p[2], p[3]) for p in tested))
        self.assertEqual(collections.Counter(p[1] for p in free), collections.Counter(p[1] for p in tested))
        self.assertTrue(5 < 71 - len(set(tested) & set(free)) <= 26)
        alone = m.ptk_alone(tested, pool, rng)
        self.assertEqual((collections.Counter(p[2] for p in alone), {p[0] for p in alone} - set("ptk")),
                         ({"r": 29, "s": 16}, set()))

    def test_the_short_cut_to_p(self):
        """outcome() asks the exact p only where K lies between 0.10 and 0.27."""
        m, rng, pool, seen = self.m, random.Random(6), self.m.by_length(self.m.words_of("KN", "PY")), []
        for part in (None, m.free_of_the_rule, m.ptk_alone, m.free_of_the_rule):
            for _ in range(25):
                tested, others = m.cut(pool, rng)
                tested = part(tested, pool, rng) if part else tested
                if len(seen) % 2:
                    tested = m.free_of_the_rule(tested, pool, rng)
                d, sure = m.outcome(tested, others)
                seen.append(m.share(tested)[2])
                self.assertAlmostEqual(d, seen[-1] - m.share(others)[2])
                self.assertEqual(sure, m.exact_p(tested) < m.ALPHA, seen[-1])
        self.assertTrue(min(seen) < .15 and max(seen) > .4)

    def test_what_became_of_some_trials(self):
        m, trials = self.m, [(.4, True), (.3, True), (.3, False), (.2, True), (.2, False), (.15, True), (.1, True),
                             (.05, True), (.04, False), (-.1, False)]
        got = m.rates(trials)
        self.assertEqual({k: got[k] for k in got if k != "D"}, {
            m.RULE: 20, m.OPEN: 50, m.NO: 30, m.LOW_ONES: 50, m.HIGH_ONES: 10, m.BOTH_HIGH: 10, "trials": 10})
        self.assertAlmostEqual(got["D"], .175)

    def test_the_two_numbers_that_were_known(self):
        # ka-ra-ta, a-na, ti-ri-pi: pairs ka-ra, ra-ta, a-na, ti-ri, ri-pi, all alike. First signs a a i, inner a i,
        # last a a i: first and inner (2 x 1 + 1 x 1) / 6 twice, inner and last (1 x 2 + 1 x 1) / 6 twice, first and
        # last (2 x 2 + 1 x 1) / 9 once
        words = ["ka-ra-ta", "a-na", "ti-ri-pi"]
        self.assertAlmostEqual(self.m.rate_of_all(words), 5 / (4 * .5 + 5 / 9))
        # without the last sign: two stops before r, one other sign before n
        self.assertAlmostEqual(self.m.odds_of_a_stop(words + ["a-na-ta"]), 2.5 * 1.5 / (.5 * .5))

    def test_the_known_cases_in_words(self):
        """The text of the known cases is made from the file that the registration holds."""
        text = "\n".join(self.m.known_lines(self.known)) + "\n"
        self.assertEqual(text, self.m.KNOWN_TXT.read_text(encoding="utf-8"))
        self.assertEqual(list(self.known), list(self.m.PARTS))

    def test_the_table_of_languages(self):
        m, rows = self.m, self.m.R761.table(self.m.LANGUAGES_TSV)
        self.assertEqual((len(rows), len({r["language"] for r in rows})), (963, 107))
        self.assertEqual({r["way"] for r in rows}, set(m.WAYS))
        self.assertEqual({r["family"] for r in rows if r["half"] == "development"}, m.DEVELOPMENT)
        for r in rows:
            self.assertAlmostEqual(float(r["K_tested"]) - float(r["K_others"]), float(r["D"]), delta=.0011)
        ways, few = self.known["languages"]["ways"], self.known["languages"]["few_clusters"]
        for way, half in itertools.product(m.WAYS, m.HALVES):
            some = [r for r in rows if (r["way"], r["half"]) == (way, half) and r[m.RULE]]
            self.assertEqual(len(some), ways[way][half]["languages"])
            for name in (m.RULE, m.NO):
                self.assertAlmostEqual(statistics.mean(float(r[name]) for r in some), ways[way][half][name], delta=.11)
        under = {r["language"] for r in rows if r["way"] == "linear_b" and r[m.RULE] and float(r["share"]) < .15}
        self.assertEqual(under, set(few))

    def test_the_known_cases_say_what_they_need(self):
        env = {k: v for k, v in os.environ.items() if k not in ("LINA_NORTHEURALEX", "LINA_LINEARB_JS")}
        before = self.m.KNOWN_JSON.read_bytes()
        with mock.patch.dict(os.environ, env, clear=True):
            for argv in (["--known-case"], ["--known-case", "made_up"]):
                with self.assertRaisesRegex(SystemExit, "LINA_LINEARB_JS.*LINA_NORTHEURALEX.*Nothing was written"):
                    self.m.main(argv)
        self.assertEqual(self.m.KNOWN_JSON.read_bytes(), before)

    @unittest.skipUnless(os.environ.get("LINA_LINEARB_JS"), "needs the local copy of linearb.xyz")
    def test_the_tablets(self):
        """The whole words of the tablets are those of the table that R765 made."""
        for name, some in self.m.tablets().items():
            words = self.m.R761.once(dict.fromkeys((w for tablet in some for w in tablet), ()))
            self.assertEqual(set(words), {w for w in self.m.words_of(*self.m.ARCHIVES[name]) if w.count("-") < 10})

    # ---------------------------------------------------------------------------- labels and sentences, made-up lists
    def found(self, words, **sites) -> dict:
        """The registered count on a made-up corpus of these words, with its sentence"""
        d = self.m.count(self.m.R761.in_the_form_of_linear_a(words, **sites), {}, self.lists, 200)
        return {**d, "sentence": self.m.sentence(d, self.known), "in_the_paper": self.m.in_the_paper(d, self.known)}

    def filled(self, text: str, d: dict) -> str:
        x, ptk, accounts = d["decides"], d["beside_it"]["p, t and k alone"], d["beside_it"]["the accounts alone"]
        n = lambda v: self.m.shown(v, ())
        return text.format(
            **self.m.quoted(self.known), like=x["like"], tested=x["tested"], expected=round(x["expected"]),
            p=self.m.chance(x["p"]), K=n(x["K"]), R=n(x["K_others"]), D=self.m.shown(x["D"]), low=n(x["interval"][0]),
            high=n(x["interval"][1]), ptk=n(ptk["D"]), ptk_pairs=ptk["tested"], accounts=n(accounts["D"]),
            accounts_pairs=accounts["tested"])

    def test_names_written_by_the_rule(self):
        m, d = self.m, self.found(self.persons)
        x = d["decides"]
        self.assertEqual((x["label"], x["tested"], x["like"], d["words"]), (m.RULE, 78, 47, 533))
        self.assertEqual(d["sentence"], self.filled(m.HEAD + m.SENTENCES[m.RULE] + m.TAIL, d))
        self.assertEqual(d["in_the_paper"], self.filled(m.SHORT + m.SHORT_SENTENCES[m.RULE], d))
        text = "\n".join(m.results_lines(d, self.known))
        self.assertIn("THE COUNT THAT DECIDES: NEXT_VOWEL\n   47 of 78 pairs like, by chance 17.9 (p below 0.0001); K "
                      "0.48, others −0.01 (244 pairs), D 0.50, 95% ", text)
        # the parts, by hand
        beside, words = d["beside_it"], self.persons
        self.assertEqual(beside["p, t and k alone"]["tested"], sum(p[0] in "ptk" for p in m.pairs(words)["tested"]))
        self.assertEqual({k: v["words"] for k, v in beside.items()}, {        # four on a tablet, every second one there
            "p, t and k alone": 533, "the accounts alone": 533, "Haghia Triada": 268, "found only elsewhere": 265,
            "clear readings alone": 533, "o taken with u, e with i": 533, "the last sign counted too": 533,
            "without the words in R761's lists of Linear B": 0})
        self.assertGreater(beside["the last sign counted too"]["tested"], x["tested"])
        self.assertNotIn("label", {k for v in beside.values() for k in v})                  # no label for a side count
        self.assertEqual(sum(v["pairs"] for v in d["r_and_s_apart"].values()), 78)
        self.assertEqual(beside["p, t and k alone"]["p"], m.exact_p([p for p in m.pairs(words)["tested"]
                                                                     if p[0] in "ptk"]))
        # the table and the words say the same as the count
        table = collections.Counter((p[1], p[3]) for p in m.pairs(words)["tested"])
        self.assertEqual(d["vowels"], {v: {u: table[v, u] for u in "aeiou"} for v in "aeiou"})
        self.assertEqual(sum(d["vowels"][v][v] for v in "aeiou"), 47)
        self.assertEqual((sum(map(sum, (v.values() for v in d["vowels"].values()))), len(d["the_words"])), (78, 78))
        self.assertEqual(sum(w["like"] for w in d["the_words"]), 47)
        # and so does the printed report
        lines = text.split("\n")
        title = "THE VOWELS OF THE TESTED PAIRS (the first sign in the rows, the second in the columns)"
        self.assertTrue(lines[2].startswith("533 words; "))
        self.assertEqual([[int(n) for n in line.split()[1:]] for line in lines[lines.index(title) + 2:][:5]],
                         [[table[v, u] for u in "aeiou"] for v in "aeiou"])
        for title, like, number in (("THE WORDS WITH THE SAME VOWEL", True, 47),
                                    ("THE WORDS WITH ANOTHER VOWEL", False, 31)):
            some = re.findall(r"([A-Z0-9*₂₃-]+) \(([A-Z0-9*₂₃-]+); ", lines[lines.index(title) + 1])
            self.assertEqual((some, len(some)), ([(w["word"], w["pair"]) for w in d["the_words"] if w["like"] == like],
                                                 number))
        for c in "rs":
            some = [p for p in m.pairs(words)["tested"] if p[2] == c]
            like, expected, k = m.share(some)
            self.assertIn(f"   before {c}: {like} of {len(some)} like, by chance {expected:.1f}, K {m.shown(k, ())}",
                          lines)
        self.assertIn(f"   no stop before r or s: Y {m.shown(x['Y'], ())} ({x['no_stop']} pairs). ", text)
        self.assertEqual(d["the_words"][:2], [
            {"word": "A-DA-RA-RO", "pair": "DA-RA", "like": True, "sites": ["Khania"]},
            {"word": "A-DU-RU-PO-TO", "pair": "DU-RU", "like": True, "sites": [HT]}])

    def test_names_written_in_another_way(self):
        m = self.m
        for vowel in "ai":
            d = self.found(m.with_one_vowel(self.persons, vowel))
            self.assertEqual(d["decides"]["label"], m.NO, vowel)
            self.assertEqual(d["sentence"], self.filled(m.HEAD + m.SENTENCES[m.NO] + m.TAIL, d))
            self.assertEqual(d["in_the_paper"], self.filled(m.SHORT + m.SHORT_SENTENCES[m.NO], d))

    def test_words_whose_vowels_agree(self):
        """Every second word has one vowel throughout: many like pairs, but in the other pairs as well."""
        rng = random.Random(8)
        words = {"-".join(c + (v if one else rng.choice("aeiou")) for c in rng.choices("ptkqdnmrsj", k=6))
                 for _ in range(500) for v, one in [(rng.choice("aeiou"), rng.random() < .5)]}
        d = self.found(sorted(words))
        self.assertEqual((d["decides"]["label"], d["decides"]["p"] < 1e-6), (self.m.NO, True))
        self.assertGreater(d["decides"]["K"], .3)
        self.assertTrue(d["sentence"].endswith(self.filled(self.m.ADDED["all"] + self.m.TAIL, d)))

    def test_words_at_two_places(self):
        """Haghia Triada takes what stands there, the other part what is found only elsewhere, the accounts no
        vessel."""
        corpus = {"HT1": record("KA-RA-TA 1 / TI-RI-NA 1"), "KH1": record("KA-RA-TA 1 / PU-SA-NA 1", site="Khania"),
                  "PK1": record("DU-RU-NA / A-NA-TI", "Stone vessel", "Palaikastro")}
        got = self.m.count(corpus, {"HT1": {3}}, self.lists, 5)["beside_it"]
        self.assertEqual({k: (v["words"], v["tested"]) for k, v in got.items()}, {
            "p, t and k alone": (5, 3), "the accounts alone": (3, 3), "Haghia Triada": (2, 2),
            "found only elsewhere": (3, 2), "clear readings alone": (4, 3), "o taken with u, e with i": (5, 4),
            "the last sign counted too": (5, 4), "without the words in R761's lists of Linear B": (5, 4)})
        self.assertEqual(self.m.with_i_and_u(["ke-ro-*301", "pa3-so"]), ["ki-ru-*301", "pa-su"])

    def outcome(self, d: float, p: float) -> dict:
        part = {"like": 9, "tested": 21, "expected": 4.4, "p": .02, "K": .31, "K_others": .02, "D": .29, "others": 77}
        return {"decides": {"like": 26, "tested": 71, "expected": 17.6, "p": p, "K": d + .01, "K_others": .01, "D": d,
                            "interval": [d - .14, d + .15], "label": self.m.label(d, p)},
                "beside_it": {"p, t and k alone": part, "the accounts alone": {**part, "tested": 22, "D": -.08}}}

    def test_every_text_is_plain_prose(self):
        """All that the program can write for the paper: no label of the program, no gap left open, every addition under
        its own condition only."""
        m, texts = self.m, {}
        for d, p in itertools.product((-.1, .05, .0501, .15, .1501, .2999, .30, .45), (.00001, .0099, .01, .4)):
            x = self.outcome(d, p)
            text = texts[d, p] = m.sentence(x, self.known)
            self.assertNotRegex(text.replace("SU-KI-RI-TA", ""), r"[A-Z]{2,}|_|[{}]|  |\.\.")
            self.assertTrue(text.startswith("Linear B and the syllabary of Cyprus") and text.endswith("(22 pairs)."))
            kind = x["decides"]["label"]
            self.assertEqual([some in text for some in ("show the mark of this rule. The count", "do not show the mark",
                                                        "could not be decided")],
                             [kind == m.RULE, kind == m.NO, kind == m.OPEN])
            self.assertEqual("these do not point to the rule" in text, d <= .05 and p < .01)
            self.assertEqual("are unlikely" in text, .05 < d <= .15)
            self.assertEqual("is weak evidence for the rule" in text, .15 < d < .30 and p < .01)
            self.assertEqual("likely beforehand" in text, kind == m.NO)
            some = ["26 of 71", "chance gives 18", m.chance(p), f"difference, {m.shown(d)}", "0.29 (21 pairs)",
                    "−0.08 (22 pairs)"]
            self.assertEqual(sorted(some, key=text.index), some)
            # the short form says the same, and no more
            short = m.in_the_paper(x, self.known)
            self.assertNotRegex(short.replace("R767", ""), r"[A-Z]{2,}|_|[{}]|  |\.\.")
            self.assertTrue(short.startswith("Linear B writes a stop before *r* or *s*") and short.endswith("."))
            self.assertLess(len(short.split()), 200)
            self.assertIn(f"chance gives 18 (p {m.chance(p)})", short)
            self.assertEqual("give this answer too" in short, .15 < d < .30 and p < .01)
            self.assertEqual(["likely beforehand" in short, "needs other evidence" in short,
                              "yes from 0.30 on" in short], [kind == m.NO, kind == m.RULE, kind == m.OPEN])
            self.assertEqual(["show the mark; lists" in short, "do not show the mark, which" in short,
                              "does not decide" in short], [kind == m.RULE, kind == m.NO, kind == m.OPEN])
            self.assertEqual("are unlikely" in short, .05 < d <= .15)
            some = ["26 of 71", "chance gives 18", f"that is {m.shown(d)} (95%"]
            self.assertEqual(sorted(some, key=short.index), some)
            ends = re.search(r"\(95% (\S+) to (\S+?)\)", text)
            self.assertIn(f"(95% {ends[1]} to {ends[2]})", short)
        self.assertEqual((m.label(.30, .01), "could not be decided" in texts[.30, .01]), (m.OPEN, True))
        self.assertEqual(len(set(texts.values())), len(texts))

    def test_the_self_test(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(self.m.selftest(), out.getvalue())

    # ---------------------------------------------------------------------------------------- the refusals and the run
    def test_no_test_can_count_linear_a(self):
        self.assertNotEqual(self.m.CORPUS.resolve(), REAL_CORPUS)
        with self.assertRaisesRegex(AssertionError, "no test counts the pairs of Linear A"):
            self.m.count(dict.fromkeys(range(1001)), {}, self.lists)

    def test_which_files_the_run_reads_and_writes(self):
        self.assertEqual(self.paths, (REAL_CORPUS, REPORT, ROOT / "analysis" / "r767_two_consonants_results.txt"))
        self.assertIn(REAL_CORPUS.relative_to(ROOT).as_posix(), self.m.PINNED)

    def test_nothing_is_counted_without_an_argument(self):
        with mock.patch.multiple(self.m, build=mock.DEFAULT, known_case=mock.DEFAULT, count=mock.DEFAULT) as run:
            for argv in ([], ["--register"], ["registered"], ["--registered", "--selftest"], ["--known-case", "a"]):
                with self.assertRaisesRegex(SystemExit, "nothing was counted.*--registered"):
                    self.m.main(argv)
            self.assertFalse(any(x.called for x in run.values()))

    def test_the_run_stops_if_a_file_has_changed(self):
        pins = {f: self.m.sha(ROOT / f) for f in self.m.PINNED}
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(self.m, "build", side_effect=AssertionError):
            other = Path(folder) / "registration.md"
            with mock.patch.object(self.m, "REGISTRATION", other):
                with self.assertRaisesRegex(SystemExit, "registration is missing.*nothing was counted"):
                    self.m.main(["--registered"])
                for change in ({self.m.PINNED[3]: "0" * 64}, {self.m.PINNED[0]: None},
                               {self.m.PINNED[-1]: "f" * 64}):
                    kept = {f: h for f, h in {**pins, **change}.items() if h}
                    other.write_text("".join(f"| `{f}` | `{h}` |\n" for f, h in kept.items()), encoding="utf-8")
                    with self.assertRaisesRegex(SystemExit, f"not the registered files: {re.escape(*change)}; nothing"):
                        self.m.main(["--registered"])

    def test_the_run_stops_if_linear_b_gives_other_numbers(self):
        """The control comes before the corpus is opened."""
        with mock.patch.object(self.m, "whole_lists", return_value={}), mock.patch.object(
                self.m, "CORPUS", Path("no such file")):
            with self.assertRaisesRegex(SystemExit, "known numbers; nothing was counted"):
                self.m.build()

    def test_the_whole_run_on_a_made_up_corpus(self):
        """--registered from end to end, twice with the same result; the corpus is the made-up one, one of its words is
        marked as doubtful, and the files go into a folder of their own."""
        m, count = self.m, self.m.count
        first_word = json.loads(m.CORPUS.read_text(encoding="utf-8"))["T0"]["words"][0]
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out:
            report, results, marks = (Path(folder) / name for name in ("report.json", "results.txt", "marks.tsv"))
            marks.write_text(f"doc_id\ttok_index\tkind\tnorm\nT0\t0\tWORD\t{first_word}\n", encoding="utf-8")
            with mock.patch.multiple(m, OUT_JSON=report, OUT_RESULTS=results, count=lambda *x: count(*x, 200), pins=(
                    lambda: {f: m.sha(ROOT / f) for f in m.PINNED})), mock.patch.object(m.R761, "MARKS", marks):
                m.main(["--registered"])
                first = report.read_bytes()
                m.main(["--registered"])
            self.assertEqual(report.read_bytes(), first)
            d, text = json.loads(report.read_text(encoding="utf-8")), results.read_text(encoding="utf-8")
        self.assertEqual((d["round"], d["registered"], d["corpus_sha256"]), ("r767", True, m.sha(m.CORPUS)))
        self.assertEqual((d["decides"]["label"], d["words"], d["beside_it"]["clear readings alone"]["words"]),
                         (m.RULE, 533, 532))
        self.assertEqual(d["sentence"], m.sentence(d, self.known))
        self.assertEqual(text, "\n".join(m.results_lines(d, self.known)) + "\n")
        self.assertEqual(d["in_the_paper"], m.in_the_paper(d, self.known))
        self.assertTrue(text.endswith(f"\nTHE SENTENCE\n{d['sentence']}\n\nIN THE PAPER\n{d['in_the_paper']}\n"))
        self.assertIn(text, out.getvalue())

    # ---------------------------------------------------------------------------------- the files and the registration
    def registration(self) -> str:
        return " ".join(self.m.REGISTRATION.read_text(encoding="utf-8").replace("\n> ", "\n").split())

    def test_the_sizes_of_linear_a(self):
        """Words and pairs by their consonants; nothing here leads to a vowel or to the outcome."""
        m, corpus = self.m, json.loads(REAL_CORPUS.read_text(encoding="utf-8"))
        never = mock.Mock(side_effect=AssertionError("no test counts the pairs of Linear A"))
        with mock.patch.multiple(m, **dict.fromkeys(LEAD_TO_THE_OUTCOME, never)):
            words, accounts = m.whole_words(corpus), m.whole_words(corpus, accounts=True)
            some = lambda ws: [(k, m.front(w)[0], *(m.sound(s)[0] for s in w.split("-")[i:i + 2]))
                               for w in ws for k, i in m.places(w)]
            pairs, of_accounts, odds = some(words), some(accounts), m.odds_of_a_stop(words)
            lengths = collections.Counter(m.front(w)[0] for w in words)
        self.assertGreater(len(corpus), 1000)                                 # so that count_no_real_corpus knows it
        number = lambda some, kind: sum(k == kind for k, *_ in some)
        self.assertEqual((len(words), dict(lengths)), (541, {k: lengths[k] for k in m.LENGTHS}))
        self.assertEqual({k: lengths[k] for k in m.LENGTHS}, m.LENGTHS)
        self.assertEqual(collections.Counter((n, d) for k, n, _, d in pairs if k == "tested"), m.TESTED)
        self.assertEqual(collections.Counter(n for k, n, _, _ in pairs if k == "others"), m.OTHERS)
        self.assertEqual(collections.Counter(d for k, _, c, d in pairs if k == "tested" and c in "ptk"), m.WITH_PTK)
        self.assertEqual((number(pairs, "tested"), number(of_accounts, "tested"), number(pairs, "others"),
                          round(odds, 2)), (71, 49, 221, 1.10))
        text = self.registration()
        for phrase in ("That leaves 541 words.", "There are 71 (44 and 27), 49 of them in the accounts. 26 begin with "
                       "*q* or *d*", "There are 221.", f"(ratio of the odds {odds:.2f};"):
            self.assertIn(phrase, text)
        self.assertEqual(71 - sum(m.WITH_PTK.values()), 26)

    def test_what_the_registration_holds(self):
        want = {"analysis": ("r758_clear_readings_alone.py", "r761_words_and_towns.py", "r767_two_consonants.py"),
                "data": ("corpus_2026_12_25/linear_a_2026_12_25.json", "external/zolden/underdots.tsv"),
                "reports": ("r761/linear_b_lists.tsv", "r761/towns_of_crete.tsv", "r765/archives.tsv",
                            "r767/known_cases.json", "r767/living_languages.tsv"),
                "tests": ("test_r767_two_consonants.py",)}
        want = {f"{folder}/{name}" for folder, some in want.items() for name in some}
        self.assertEqual((set(self.m.PINNED), set(self.m.pins())), (want, want))

    def test_the_hashes_in_the_registration(self):
        pins = self.m.pins()
        self.assertEqual({f: self.m.sha(ROOT / f) for f in pins}, pins)

    def test_the_sentences_in_the_registration(self):
        text, m = self.registration(), self.m
        run = {"like": "L", "tested": 71, "expected": "E", "p": "P", "K": "K", "R": "R", "D": "D", "low": "A",
               "high": "B", "ptk": "C", "ptk_pairs": 45, "accounts": "G", "accounts_pairs": 49}
        say = lambda some: some.format(**m.quoted(self.known), **run).strip()
        for some in (m.HEAD, m.TAIL):
            self.assertIn(f'"{say(some)}"', text)
        for name, some in m.SENTENCES.items():
            self.assertIn(f'**{name}:** "{say(some)}"', text)
        for when, name in (("NO_TRACE, and p is below 0.01,", "all"), ("OPEN, and D is 0.15 or less,", "low"),
                           ("OPEN, D is above 0.15, and p is below 0.01,", "high")):
            self.assertIn(f'**{when}** besides: "{say(m.ADDED[name])}"', text)
        self.assertIn(f'"{say(m.SHORT)}"', text)
        for name, some in m.SHORT_SENTENCES.items():
            self.assertIn(f'{name}: "{say(some)}"', text)
        for some in m.SHORT_ADDED.values():
            self.assertIn(f'besides: "{say(some)}"', text)
        self.assertEqual((m.UP, m.DOWN, m.ALPHA, m.LOW, m.LONGEST), (.30, .05, .01, .15, 10))
        self.assertEqual((m.SEED, m.DRAWS), (767, 2000))
        for row in ("| NEXT_VOWEL | D is 0.30 or more, and p is below 0.01 |", "| NO_TRACE | D is 0.05 or less |"):
            self.assertIn(row, text)

    def test_what_the_sentences_say_in_words(self):
        """Their words held against the known cases."""
        b, x, y = self.known["linear_b"], self.known["languages"], self.m.quoted(self.known)
        self.assertEqual((y["none"], y["samples"]), ("none", "2,000"))
        for name in ("Japanese", "Tamil"):                                              # "hardly any", "show as little"
            self.assertLess(x["few_clusters"][name]["share"], .03)
            self.assertLess(x["few_clusters"][name]["whole list"], .02)
            self.assertGreater(x["few_clusters"][name][self.m.NO], 85)
        self.assertLess(b["whole"][self.m.PERSONS]["p"], 1e-6)                                         # "show the mark"
        self.assertTrue(.01 < b["whole"][self.m.TOWNS]["p"] < .02)
        self.assertGreater(x["scale"]["correlation"], .9)                                            # "about the share"
        # "most of them from one", "which none of 600 such samples shows", "point the same way"
        few, f = [r[self.m.RULE] for r in x["few_clusters"].values()], self.known["foreseen"]
        self.assertGreater(max(few), sum(few) / 2)
        self.assertEqual(f["with the rate of 0.93 to 1.03, of 100"]["samples of Knossos and Pylos"], 0)
        self.assertEqual((y["known_rule"], y["known_other"]), ("2", "1"))
        self.assertGreater(b["whole"][self.m.TOWNS]["D"], .3)

    def test_the_numbers_in_the_registration(self):
        text, m, b, x = self.registration(), self.m, self.known["linear_b"], self.known["languages"]
        f, w = self.known["foreseen"], self.known["wrong_sounds"]["at 37 or less, of 100"]
        kn, py = b["samples"].values()
        whole, before = b["whole"], b["a stop before"]["Knossos"]
        n, of = lambda v: m.shown(v, ()), lambda state, what: m.of_100(kn[state][what], py[state][what])
        one = lambda v: f"{v:.1f}" if 0 < v < 2 else f"{v:.0f}"

        def row(name: str, *some) -> str:
            cells = ("; ".join(one(r[k]) for r in some) for k in (m.RULE, m.OPEN, m.NO))
            return f"| {name} | {' | '.join(cells)} |"

        six = [{k: statistics.mean(x["ways"][way][half][k] for way in m.SIX) for k in m.LABELS} for half in m.HALVES]
        rate, ends = f["with the rate of 0.93 to 1.03, of 100"], f["samples of Knossos and Pylos, 5 to 95 of 100"]
        few = sorted(x["few_clusters"].items(), key=lambda r: -r[1][m.RULE])
        trial, odds, scale = x["share of 0.30 or more"]["trial"], f["at even odds beforehand"], x["scale"]
        third, dealt = "a third of the text misread", "the vowels dealt anew in every row"
        free, both = "26 of the 71 pairs free of the rule", "the same, a fifth of the text misread"
        persons, towns, only = whole[m.PERSONS], whole[m.TOWNS], whole[m.ONLY_THERE]
        greek, fixed = whole["names of persons at Pylos, Greek beyond doubt"], [rate[way] for way in m.SIX[:5]]
        shares = zip(m.SHARES, ("under 15%", "15 to 30%", "30 to 45%", "45% or more"))
        for phrase in (
                f"is {n(before['n'][1])} before *n* and {n(before['m'][1])} before *m* at Knossos, but "
                f"{n(before['r'][1])} before *r* and {n(before['s'][1])} before *s*)",
                "({:.2f} to {:.2f} in 90 of 100)".format(*ends["rate"]), "{:.1f} to {:.1f} in such samples)".format(
                    *ends["odds"]),
                f"give NEXT_VOWEL in {odds[m.RULE]:.0f}, OPEN in {odds[m.OPEN]:.0f} and NO_TRACE in {odds[m.NO]:.0f} "
                f"of 100", "The lists written by the rule alone give {:.0f}, {:.0f} and {:.0f}, those in the other "
                "ways {:.0f}, {:.0f} and {:.0f}:".format(*(f[k][name] for k in ("linear_b", "the six other ways")
                                                      for name in (m.RULE, m.OPEN, m.NO))),
                "the highest for NEXT_VOWEL is {} (the second consonant left out)".format(max(
                    x["ways"][way][half][m.RULE] for way in m.SIX for half in m.HALVES)),
                "Southern Yukaghir's from {} pairs".format(*(int(r["pairs_with_r"]) + int(r["pairs_with_s"])
                    for r in m.R761.table(m.LANGUAGES_TSV) if (r["language"], r["way"]) == (few[0][0], "linear_b"))),
                f"({sum(m.TESTED.values()) - 49} of the 71 pairs stand in other texts)",
                f"In {scale['languages']} known languages", f"correlation {scale['correlation']:.2f}",
                "off by {} to +{};".format(*map(n, scale["two thirds of them"])),
                f"value in {min(v['held in'] for v in b['interval'].values()):.0f} of 100 trials",
                "{y_cyprus} in languages written as on Cyprus and {y_archives} in the archives of Linear B, but "
                "{y_only} in the names found only at Knossos".format(**m.quoted(self.known)),
                row("tablets of Knossos; of Pylos", kn[m.AS_IT_IS], py[m.AS_IT_IS]),
                row("the same, signs of a tenth of the text with a wrong value", kn[m.A_TENTH], py[m.A_TENTH]),
                row("of a fifth", kn[m.A_FIFTH], py[m.A_FIFTH]), row("of a third", kn[third], py[third]),
                row("every sign with the vowel of another sign of its row", kn[dealt], py[dealt]),
                row("living languages in six other ways of writing*, both halves", *six),
                row("the same written as on Cyprus", *(x["ways"]["cyprus"][half] for half in m.HALVES)),
                *(row(f"by this rule, such clusters in {name} of the pairs ({x['by_share'][k]['languages']} languages)",
                      x["by_share"][k]) for k, name in shares),
                "NEXT_VOWEL comes in {}, {}, {} and {} of 100 and NO_TRACE in {}, {}, {} and {}.".format(*(
                    one(self.known["made_up"][k][name]) for name in (m.RULE, m.NO) for k in ("0.10", "0.20", "0.30",
                                                                                            "0.40"))),
                f"Knossos has D {n(whole['Knossos']['D'])}, Pylos {n(whole['Pylos']['D'])}, Mycenae with Thebes, which "
                f"has fewer words than Linear A, {n(whole['Mycenae with Thebes']['D'])}.",
                f"not surely Greek have {n(persons['D'])} ({persons['tested']} pairs)",
                f"no Greek ending {n(only['D'])} ({only['tested']} pairs), the 77 Cretan places {n(towns['D'])}, on "
                f"{towns['tested']} pairs only (p {towns['p']:.3f})",
                "of the pairs or more: {}, {} and {} of 100".format(*(one(trial[k][m.NO]) for k in (
                    m.AS_IT_IS, m.A_TENTH, m.A_FIFTH))),
                f"NEXT_VOWEL would come in {of(free, m.RULE)} of 100, NO_TRACE in {of(free, m.NO)}, with a fifth of "
                f"wrong values besides in {of(both, m.NO)}. *p*, *t* and *k* alone find the archives in "
                f"{of('p, t and k alone, 45 pairs', m.RULE)} of 100",
                "NEXT_VOWEL would come in {} of 100, NO_TRACE in {}.".format(*(of(
                    "half of the e written as i, half of the o as a", k) for k in (m.RULE, m.NO))),
                f"of the {len(few)} languages with such clusters in under 15% of the pairs {few[0][0]} passes in "
                f"{few[0][1][m.RULE]:.0f} of 100 samples and {few[1][0]} in {few[1][1][m.RULE]:.0f}, the others in at "
                f"most {few[2][1][m.RULE]:.0f}.", f"beyond doubt have D {n(greek['D'])} ({greek['tested']} pairs)",
                f"only {rate['vowel_before']:.0f} of 100 lists so written have Linear A's rate, against "
                f"{min(fixed):.0f} to {max(fixed):.0f} for the other five",
                f"would give NO_TRACE in {of(third, m.NO)} of 100 samples",
                f"in {w[m.AS_IT_IS]:.0f} of 100 cases, with a third of wrong values in {w[third]:.0f}, with all vowels "
                f"dealt anew in {w[dealt]:.0f}."):
            self.assertIn(phrase, text)
        self.assertEqual(rate["samples of Knossos and Pylos"], 0)                      # "lower than that of any of 600"
        # what the criterion asked for
        self.assertLessEqual(max(kn[m.A_FIFTH][m.NO], py[m.A_FIFTH][m.NO]), 2)
        self.assertGreater(min(kn[m.AS_IT_IS][m.RULE], py[m.AS_IT_IS][m.RULE]), 80)
        self.assertTrue(all(r[m.RULE] <= 2 and r[m.NO] >= 50 for r in six) and trial[m.A_FIFTH][m.NO] <= 5)

    # ------------------------------------------------------------------------------------------------- after the run
    @unittest.skipUnless(REPORT.exists(), "before the registered run")
    def test_a_fresh_run_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        # a report on another corpus, such as a made-up one, is no leave to count this one
        self.assertEqual(report["corpus_sha256"], self.m.sha(REAL_CORPUS))
        m = load("r767_two_consonants")                                                 # as it is, with the real corpus
        self.assertEqual(m.build(), report)
        self.assertEqual(m.OUT_RESULTS.read_text(encoding="utf-8"),
                         "\n".join(m.results_lines(report, self.known)) + "\n")


if __name__ == "__main__":
    unittest.main()
