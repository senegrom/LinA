"""R781: the table and its G by hand, with and without the pairs seen before, the ways to exchange e and i, o and u, p
as the worse rank of two among all ways, the label on its lines, the spoiled lists, the rates, a made-up language with
five vowels and the same with three, every sentence for every outcome, the registered run in a made-up repository, the
refusals, and the registration held against program, files and known cases (analysis/r781_e_and_i_o_and_u.py).

The ban: before the registered run nobody makes this count, or a part of it, on Linear A. No test does. Where the
program needs words, it gets made-up ones; the corpus of Linear A is opened for its hash alone. Local lists are not
needed."""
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
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(os.environ.get("LINA_ROOT") or Path(__file__).resolve().parents[1])
PROGRAM = Path(os.environ.get("LINA_R781_PROGRAM") or ROOT / "analysis" / "r781_e_and_i_o_and_u.py")
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
REGISTRATION = Path(os.environ.get("LINA_R781_TEXT") or ROOT / "docs" / "R781_E_AND_I_O_AND_U_REGISTRATION.md")
# the rows of the table in the registration, and their names in the file of the known cases
ROWS = {"all sounds right": "all values right", "a tenth wrong": "a tenth of the signs wrong",
        "a third wrong": "a third wrong", "three vowels (*e* = *i*, *o* = *u*), mere variants": "three vowels",
        "three; two schools of spelling": "three vowels, two schools of spelling",
        "three; *e*, *o* are different syllables": "three vowels, e and o for other syllables",
        "three; *e*, *o* only in foreign words, half of all": "e and o only in a second language's words"}
VOWELS, CONSONANTS = "aeiou", "djkmnpqrstwz"
SOUND = {**{c + v: (c, v) for c in CONSONANTS for v in VOWELS}, **{v: ("", v) for v in VOWELS}, "ra2": ("r", "a"),
         "pu2": ("p", "u"), "nwa": ("n", "a"), "au": ("", "a")}


def load(path: Path = PROGRAM, name: str = "t781"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def g_by_hand(words: list, sound: dict, apart: bool = False, damp: float = 100) -> float:
    """The registration's steps 1 to 6 with plain loops. `sound`: what each sign is read as; `apart`: without the pairs
    of a sign that Linear B reads with e or i and one with a"""
    fronts, n, cell = collections.defaultdict(set), collections.Counter(), collections.Counter()
    for w in words:
        if len(w) > 1:
            fronts[len(w) > 2, w[:-1] if len(w) > 2 else w].add(w)
    rows = [max(some) if len(some) == 1 else front for (_, front), some in fronts.items()]
    for s in itertools.chain(*rows):
        n[s] += 1
    for w in rows:
        for s, t in zip(w, w[1:]):
            if sound.get(s, ("",))[0] and t in sound:
                consonant, vowel = sound[t]
                two = SOUND[s][1] + SOUND[t][1]                                  # by Linear B, not as exchanged
                if apart and (two in ("ea", "ia") or consonant and two in ("ae", "ai")):
                    continue
                cell[sound[s][1], vowel if consonant else vowel.upper()] += 1 / (1 + n[s] / damp) / (
                    1 + n[t] / damp if consonant else 1)
    of_all, row, column = sum(cell.values()), collections.Counter(), collections.Counter()
    for (a, b), x in cell.items():
        row[a] += x
        column[b] += x
    return 2 * sum(x * math.log(x * of_all / row[a] / column[b]) for (a, b), x in cell.items())


def words_by_lot(seed: int, many: int = 300, signs=tuple("te ti ke ki ko ku po pu pu2 ta ka ra2 a i u *301".split())):
    """Words of one to five signs, some of them alike but for the last"""
    rng = random.Random(seed)
    often = [rng.paretovariate(1) for _ in signs]
    out = [tuple(rng.choices(signs, often, k=rng.choice((1, 2, 2, 3, 3, 4, 5)))) for _ in range(many)]
    return out + [w[:-1] + (rng.choice(signs),) for w in out[:many // 5] if len(w) > 2]


def a_language(m, seed: int = 3) -> list:
    """Words as long as Linear A's of a language that does not exist, with Linear A's fifty signs: its five vowels like
    some vowels after them more than others"""
    rng = random.Random(seed)
    signs = [s for s in m.m.SIGNS if m.m.sound(s)]
    often = [m.m.SIGNS[s] ** 0.5 for s in signs]
    like = {(a, b): rng.choice((0.4, 1, 2.5)) for a in VOWELS for b in VOWELS + VOWELS.upper()}
    kind = lambda s: m.m.sound(s)[1] if m.m.sound(s)[0] else m.m.sound(s)[1].upper()
    out = []
    for length, many in m.m.LENGTHS.items():
        some = {}
        while len(some) < many:
            w = []
            for _ in range(length):
                w += rng.choices(signs, [k * (like.get((kind(w[-1]), kind(s)), 1) if w else 1)
                                         for s, k in zip(signs, often)])
            some.setdefault(tuple(w[:-1] if length > 2 else w), tuple(w))
        out += some.values()
    return out


class EAndIOAndU(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()
        cls.known = json.loads(cls.m.KNOWN_JSON.read_text(encoding="utf-8"))
        cls.words = a_language(cls.m)

    # ---------------------------------------------------------------------------------------------- the count, by hand
    def test_g_by_hand(self):
        """Both G for Linear B's own way and for others, with the words of the registration's rule"""
        for seed in range(6):
            words = words_by_lot(seed)
            signs, plain = self.m.count(words)
            labels = self.m.exchanges(signs)
            x = self.m.tables(signs, plain, labels)
            for i in (0, 1, len(labels) // 2, len(labels) - 1):
                read = SOUND | {s: (SOUND[s][0], VOWELS[v]) for s, v in zip(signs.names, labels[i])}
                for name, apart in ((self.m.ALL, False), (self.m.APART, True)):
                    self.assertAlmostEqual(self.m.m.g(x[name])[i], g_by_hand(words, read, apart), 9)

    def test_the_ways(self):
        """Every way once, Linear B's own first; no consonant and no sign with a moves; the numbers of each stay"""
        signs, _ = self.m.count(words_by_lot(1))
        labels = self.m.exchanges(signs)
        self.assertEqual(len(labels), 2 * 2 * 2 * 3)                                 # TE TI, KE KI, KO KU, PO PU PU2
        self.assertEqual(len({*map(tuple, labels)}), len(labels))
        self.assertEqual(labels[0].tolist(), signs.vowel.tolist())
        for name, consonant, column in zip(signs.names, signs.consonant, labels.T):
            pair = {"a": "a", "e": "ei", "i": "ei", "o": "ou", "u": "ou"}[SOUND[name][1]]
            self.assertLessEqual({VOWELS[v] for v in column}, set(pair), name)
        for c in set(signs.consonant):
            some = labels[:, signs.consonant == c]
            self.assertEqual({tuple(sorted(x)) for x in some.tolist()}, {tuple(sorted(some[0].tolist()))})
        self.assertEqual([len(self.m.exchanges(signs, pairs=(x,))) for x in ("ei", "ou")], [4, 6])

    def test_linear_a_has_6144(self):
        """By the sizes in R775's program alone: 256 ways for e and i, 24 for o and u"""
        by = collections.defaultdict(collections.Counter)
        for s in self.m.m.SIGNS:
            if s in SOUND or s in ("ta2", "pa3"):
                consonant, vowel = SOUND.get(s) or (s[0], "a")
                by[consonant][vowel] += 1
        n = {two: math.prod(math.comb(x[two[0]] + x[two[1]], x[two[0]]) for c, x in by.items() if c)
             for two in self.m.PAIRS}
        self.assertEqual((n, math.prod(n.values())), ({"ei": 256, "ou": 24}, self.m.WAYS))

    def test_p_is_a_rank(self):
        """Linear B's own way counts, and so does every way that is as good"""
        self.assertEqual(self.m.as_good(np.array([3.0, 1.0, 3.0, 4.0, 2.0])), {"p": 0.6, "as_good": 3, "ways": 5})
        for seed in range(4):
            words = words_by_lot(seed)
            signs, plain = self.m.count(words)
            found, places = self.m.counted(signs, plain, self.m.exchanges(signs)), []
            for name, apart in ((self.m.ALL, False), (self.m.APART, True)):
                all_g, own = [], g_by_hand(words, SOUND, apart)
                for deals in itertools.product(*(set(itertools.permutations(x)) for x in ("ei", "ei", "ou", "ouu"))):
                    read = dict(zip(("te ti", "ke ki", "ko ku", "po pu pu2"), deals))
                    sound = SOUND | {s: (s[0], v) for names, some in read.items() for s, v in zip(names.split(), some)}
                    all_g.append(g_by_hand(words, sound, apart))
                places.append(sum(g >= own - 1e-9 for g in all_g))
                self.assertEqual(found[name], {"p": places[-1] / 24, "as_good": places[-1], "ways": 24})
            self.assertEqual(found["p"], max(places) / 24)                                 # the weaker result counts

    def test_the_label_on_its_lines(self):
        label = lambda n: self.m.m.label(n / self.m.WAYS)
        self.assertEqual([label(n) for n in (1, 61, 62, 307, 308, 6144)],
                         ["HOLD", "HOLD", "OPEN", "OPEN", "NOT_SEEN", "NOT_SEEN"])
        self.assertGreater(1 / 24, 0.01)                                              # so o and u alone cannot HOLD

    def test_all_change_together_and_nothing_changes(self):
        """If every sign with e and every sign with i change places, G is the same: it does not know which is which"""
        signs, plain = self.m.count(words_by_lot(4))
        other = np.array([0, 2, 1, 3, 4])[signs.vowel]
        x = self.m.tables(signs, plain, np.stack([signs.vowel, other]))
        for name in (self.m.ALL, self.m.APART):
            g = self.m.m.g(x[name])
            self.assertAlmostEqual(g[0], g[1], 9)

    def test_five_vowels_hold_and_three_do_not(self):
        """A made-up language with Linear A's sizes, its fifty signs and five vowels; and the same with three"""
        signs, plain = self.m.count(self.words)
        self.assertEqual(len(signs.names), 50)
        labels = self.m.exchanges(signs)
        self.assertEqual(len(labels), self.m.WAYS)
        self.assertLess(self.m.counted(signs, plain, labels)["p"], 0.01)
        rng, luck = np.random.default_rng(1), 0
        for _ in range(20):
            x = self.m.count(self.m.m.merged(self.words, rng))
            luck += self.m.counted(*x, self.m.exchanges(x[0]))["p"] < 0.01
        self.assertLessEqual(luck, 2)

    # ------------------------------------------------------------------------------------------------- the known cases
    def test_the_spoiled_lists(self):
        """What each of them may change, and what it must leave"""
        rng, m, words = np.random.default_rng(2), self.m, self.words
        signs_in = lambda some: collections.Counter(s for w in some for s in w)
        n = signs_in(words)
        slipped = m.slips(words, rng)
        changed = [(a, b) for v, w in zip(words, slipped) for a, b in zip(v, w) if a != b]
        self.assertTrue(all(a[0] == b[0] and {a[1], b[1]} in ({"e", "i"}, {"o", "u"}) for a, b in changed))
        of = sum(k for s, k in n.items() if s in m.two_of(words))
        self.assertAlmostEqual(len(changed) / of, 0.1, delta=0.03)
        few = signs_in(m.as_i_and_u(words))
        self.assertFalse([s for s in few if len(s) > 1 and s[1] in "eo"])
        self.assertEqual(few["ti"], n["te"] + n["ti"])
        other = signs_in(m.other_syllables(words, rng))
        self.assertEqual(other["ta"] + other["te"] + other["to"], n["ta"])
        self.assertEqual((other["te"], other["to"]), tuple(min(n[s], n["ta"] // 3) for s in ("te", "to")))
        lot = lambda school, x: mock.Mock(integers=lambda n: school, random=lambda: x)          # twice as much, or half
        for school, x, sign in ((0, 0.66, "te"), (0, 0.67, "ti"), (1, 0.33, "te"), (1, 0.34, "ti")):
            self.assertEqual(m.two_schools([("te",), ("ti",)], lot(school, x)), [(sign,)] * 2)
        schools = signs_in(m.two_schools(words, rng))
        for a, b in {m.two_of(words)[s] for s in m.two_of(words)}:
            self.assertEqual(schools[a] + schools[b], n[a] + n[b])

    def test_rates_by_hand(self):
        """Two languages count alike, however many lists they have"""
        p = lambda larger, r775: {"p": larger, "r775": r775}
        lists = [p(0.02, 0.001), p(0.6, 0.001), p(0.001, 0.001), p(0.7, 0.03)]
        got = self.m.rates({"one": [p(0.001, 0.5)], "two": lists})
        self.assertEqual((got["languages"], got["lists"], got["p"][0], got["p"][3:]), (2, 5, 62.5, [12.5, 25.0]))
        self.assertEqual((got["each"], got["r775"][0]), ({"one": 100, "two": 25}, 37.5))
        self.assertEqual(got["with R775"], [[12.5, 0.0, 50.0], [12.5, 0.0, 0.0], [12.5, 12.5, 0.0]])
        shares = [{"p": [0.01, 0.02, 0.03]}, {"p": [0.0, 0.0, 0.0]}]               # the ways that have the numbers seen
        got = self.m.rates({"one": shares, "two": [{"p": [0.0, 0.0, 0.04]}]})
        self.assertEqual((got["p"][0], got["p"][3:]), (7.1, [14.3, 78.6]))

    def test_the_file_of_the_known_cases(self):
        """Every kind of list has every state; rates add up to 100; no word of a list stands there"""
        m, state_of = self.m, lambda k: k.split(": ")[1]
        for kind, languages in ((m.FIRST, 23), (m.LIKE_A, 12), (m.SECOND, 77), (m.SECOND_LIKE, 15)):
            rows = {k: x for k, x in self.known.items() if k.startswith(f"{kind}: ")}
            self.assertEqual(len(rows), 18, kind)
            for k, x in rows.items():
                self.assertEqual((x["languages"], x["lists"]), (languages, languages * m.LISTS[kind]), k)
                self.assertTrue(x["p"] or state_of(k) == m.THREE_SEEN)                  # of these some kinds have none
                for form, y in x.items():
                    if isinstance(y, list) and form != "with R775":
                        self.assertAlmostEqual(y[0] + y[3] + y[4], 100, delta=0.21, msg=f"{k}, {form}")
                        self.assertTrue(y[1] <= y[0] <= y[2])
                self.assertEqual("with R775" in x, state_of(k) in m.WITH_R775)
                if x["p"]:
                    self.assertLessEqual(x["p"][0], min(x[m.ALL][0], x[m.APART][0]) + 0.1, k)  # the larger p decides
        self.assertEqual(self.known[m.NONSENSE]["lists"], 20 * m.LISTS[m.NONSENSE])
        self.assertEqual([*self.known][-2:], [m.REVIEW, m.READER])
        self.assertEqual(m.m.as_json(self.known), m.KNOWN_JSON.read_text(encoding="utf-8"))    # as it is written

    def test_the_known_cases_are_made_piece_by_piece(self):
        """What is made is kept, the rates are written when nothing is left, and what others counted stays"""
        m, made = self.m, []

        def one_language(kind, language):
            made.append((kind, language))
            return {m.NONSENSE: [{"p": 0.5, m.ALL: 0.5, m.APART: 0.001}]}
        with tempfile.TemporaryDirectory() as name, contextlib.redirect_stdout(io.StringIO()) as out, mock.patch.dict(
                os.environ, {"LINA_R781_KINDS": m.NONSENSE}), mock.patch.multiple(
                m, RAW=Path(name) / "raw", KNOWN_JSON=Path(name) / "known.json", one_language=one_language):
            others = {m.REVIEW: {"a": 2}, m.READER: {"b": 3}}
            m.KNOWN_JSON.write_text(json.dumps({"old": 1, **others}), encoding="utf-8")
            m.known_case(-1.0)
            self.assertEqual((made, "20 languages are left" in out.getvalue()), ([], True))
            self.assertEqual(json.loads(m.KNOWN_JSON.read_text("utf-8")), {"old": 1, **others})
            m.known_case()
            m.known_case()
            found = json.loads(m.KNOWN_JSON.read_text("utf-8"))
        self.assertEqual(len(made), 20)
        self.assertEqual(([*found], found[m.READER], found[m.NONSENSE]["p"]), (
            [m.NONSENSE, *others], {"b": 3}, [0.0, 0.0, 0.0, 0.0, 100.0]))

    # ------------------------------------------------------------------------------------------------------- the texts
    def outcomes(self):
        for n in (1, 61, 62, 307, 308, 2816):
            x, better = ({"as_good": k, "ways": 6144, "p": k / 6144} for k in (n, 1))
            for two in ({self.m.ALL: x, self.m.APART: better}, {self.m.ALL: better, self.m.APART: x}):
                texts = self.m.texts({"p": n / 6144, **two}, self.known)
                self.assertIn(f"Of 6,144 ways to deal out these vowels Linear B's own is number {n:,} in foretelling "
                              "the next vowel", texts["for_the_record"])
                yield self.m.m.label(n / 6144), texts

    def test_every_sentence_for_every_outcome(self):
        """At most 90 and 35 words, no gap; HOLD never says five vowels are proven, NOT_SEEN never says three are"""
        for label, x in self.outcomes():
            long, short = x["for_the_record"], x["in_the_paper"]
            self.assertEqual((self.m.m.length(long) <= 90, self.m.m.length(short) <= 35), (True, True))
            self.assertNotRegex(long + short, r"[{}]|\bnan\b|—|\bNone\b")
            self.assertEqual("So they are hardly all mere variants. That proves neither five vowels nor any sign: "
                             "other syllables, or many foreign words, would do it." in long, label == "HOLD")
            self.assertEqual("So what follows them shows no difference. That does not prove three vowels; signs with "
                             "*e* do end words more often" in long, label == "NOT_SEEN")
            self.assertEqual("That decides nothing." in long, label == "OPEN")
            self.assertEqual(("are hardly mere variants" in short and "or signs for other syllables" in short,
                              "about half the known lists show none" in short, "stays open" in short),
                             tuple(label == y for y in ("HOLD", "NOT_SEEN", "OPEN")))
            hold = lambda state: (12 * self.known[f"like Linear A: {state}"]["p"][0]
                                  + 15 * self.known[f"second set, like Linear A: {state}"]["p"][0]) / 27
            self.assertIn(f"{int(hold('all values right') + 0.5)} of 100 known lists like Linear A show a difference "
                          "with five vowels, fewer than 1 with mere variants.", long)              # not "with three"
            self.assertTrue(0 < hold("three vowels") < 1)
            self.assertIn("R781", short)
            self.assertTrue(long.startswith("If Linear A had three vowels, ") and " two counts)" in long)
        hold, *others = self.m.like_linear_a(self.known, self.m.RIGHT)
        self.assertTrue(40 <= sum(others) <= 60, "about half the known lists show none")

    def test_when_the_paper_gets_its_sentence(self):
        """Only beside a HOLD of R775's vowels; without its report the program says that it depends on it"""
        with tempfile.TemporaryDirectory() as name, mock.patch.object(self.m, "R775_JSON", Path(name) / "r775.json"):
            self.assertRegex(self.m.to_be_used(), "^depends on R775: to be used only if its vowels HOLD")
            for label in self.m.m.LABELS:
                report = {"decides": {"vowels": {"label": label}, "consonants": {"label": "HOLD"}}}
                self.m.R775_JSON.write_text(json.dumps(report), encoding="utf-8")
                self.assertEqual(self.m.to_be_used(), f"{'to be used' if label == 'HOLD' else 'NOT to be used'}: "
                                                      f"R775's vowels are {label}")
        self.assertEqual(self.m.R775_JSON, self.m.m.OUT_JSON)                                     # R775's own report

    def test_the_report(self):
        """For every label its own rates, five vowels before mere variants; the table counted by plain loops"""
        m, records = self.m, self.m.m.r767().R761.in_the_form_of_linear_a(["-".join(w) for w in self.words])
        d, table = m.all_counts(records), collections.Counter()
        d |= {"begin": "-", "end": "-", **m.texts(d, self.known)}
        for word, last_counts in m.m.shared(self.words):
            some = word if last_counts else word[:-1]
            for s, t in zip(some, some[1:]):
                if m.m.sound(s) and m.m.sound(s)[0] and m.m.sound(t):
                    table[m.m.sound(s)[1], m.m.sound(t)[1] if m.m.sound(t)[0] else m.m.sound(t)[1].upper()] += 1
        for label, k in (("HOLD", 0), ("OPEN", 3), ("NOT_SEEN", 4)):
            lines = m.results_lines(d | {"label": label}, self.known)
            at = lines.index(f"HOW OFTEN {label} COMES IN KNOWN LISTS, of 100: as they are; like Linear A; second set; "
                             "second set, like Linear A")
            self.assertEqual(lines[at + 1], f"(like Linear A in C. Tsirkas's two numbers too: "
                                            f"{self.known[m.READER]['in words'][label]})")
            kinds = (m.FIRST, m.LIKE_A, m.SECOND, m.SECOND_LIKE)
            for state in (m.RIGHT, m.THREE):
                line = f"   {m.m.in_words(state):46}" + "".join(
                    f"{self.known[f'{kind}: {state}']['p'][k]:7.1f}" for kind in kinds)
                self.assertIn(line, lines[at:])
            for form in (m.LAST, m.E_I, m.SIMILAR):
                five, few = (m.like_linear_a(self.known, state, form)[0] for state in (m.RIGHT, m.THREE))
                self.assertGreater(five, few)
                line = next(x for x in lines if x.startswith(f"   {form} "))
                self.assertTrue(line.endswith(f"{five:7.1f}{few:7.1f}"), line)
            for v in VOWELS:
                self.assertIn(f"   {v} " + "".join(f"{table[v, x]:5}" for x in VOWELS + VOWELS.upper()), lines)

    # ---------------------------------------------------------------------------------------------- the registered run
    def made_up_repository(self, folder: Path):
        """The program with what it needs in another folder, a made-up corpus in the place of Linear A's, and a
        registration with the hashes of all of them"""
        for name in ("docs", "data/corpus_2026_12_25"):
            (folder / name).mkdir(parents=True)
        for name in self.m.PINNED:
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            if name != CORPUS.relative_to(ROOT).as_posix():
                here = {"analysis/r781_e_and_i_o_and_u.py": PROGRAM, "reports/r781/known_cases.json": self.m.KNOWN_JSON,
                        "tests/test_r781_e_and_i_o_and_u.py": Path(__file__)}.get(name, ROOT / name)
                shutil.copy(here, folder / name)
        with mock.patch.dict(os.environ, {"LINA_ROOT": str(folder)}):
            os.environ.pop("LINA_R781_FOLDER", None)
            m = load(folder / "analysis" / "r781_e_and_i_o_and_u.py", "t781_made_up")
        records = m.m.r767().R761.in_the_form_of_linear_a(["-".join(w) for w in self.words])
        m.m.CORPUS.write_bytes(json.dumps(records, ensure_ascii=False).encode("utf-8"))
        rows = [f"| `{f}` | `{m.m.sha(folder / f)}` |" for f in m.PINNED]
        m.REGISTRATION.write_bytes(("| file | sha256 |\n|---|---|\n" + "\n".join(rows) + "\n").encode("utf-8"))
        return m

    def test_the_registered_run_from_end_to_end(self):
        """In a made-up repository: report and words, begin and end; a second run is refused; so is one before its time,
        with a changed file, without the registration, or after a self-test that fails"""
        refused = lambda why: self.assertRaisesRegex(SystemExit, why + ".*nothing was counted")
        with tempfile.TemporaryDirectory() as name, contextlib.redirect_stdout(io.StringIO()) as out, mock.patch.dict(
                os.environ):
            folder = Path(name)
            m = self.made_up_repository(folder)
            for variable in ("LINA_ROOT", "LINA_R781_FOLDER"):
                os.environ[variable] = str(folder)
                with refused("for trials elsewhere"):
                    m.main(["--registered"])
                del os.environ[variable]
            with mock.patch.multiple(m, selftest=lambda say: True), mock.patch.object(m.m, "utc", lambda: (
                    "2026-12-30 08:00:00")):
                with mock.patch.object(m, "all_counts", side_effect=AssertionError):
                    early = mock.patch.object(m.m, "utc", lambda: "2026-12-30 07:59:59")
                    with early, refused("before 2026-12-30 08:00"):
                        m.main(["--registered"])
                    with mock.patch.object(m, "selftest", return_value=False), refused("the self-test failed"):
                        m.main(["--registered"])
                    for file in (m.m.CORPUS, m.KNOWN_JSON, *(folder / f for f in m.PINNED[:5])):
                        before = file.read_bytes()
                        file.write_bytes(before + b" ")
                        with refused(f"not the registered files: {re.escape(file.relative_to(folder).as_posix())};"):
                            m.main(["--registered"])
                        file.write_bytes(before)
                    with mock.patch.object(m, "REGISTRATION", Path("none")), refused("not the registered files"):
                        m.main(["--registered"])
                self.assertFalse(m.OUT_JSON.exists())
                m.main(["--registered"])
                first = m.OUT_JSON.read_bytes()
                with refused("the one run has been made"):
                    m.main(["--registered"])
                self.assertEqual(m.OUT_JSON.read_bytes(), first)
            d, text = json.loads(first), m.OUT_RESULTS.read_text(encoding="utf-8")
            self.assertEqual((d["round"], d["registered"], d["words"], d["signs"], d[m.ALL]["ways"], d["label"]),
                             ("r781", True, 541, 50, 6144, "HOLD"))
        self.assertIn(text, out.getvalue())
        self.assertEqual(text, "\n".join(self.m.results_lines(d, self.known)) + "\n")
        self.assertNotRegex(text, r"\bnan\b|\binf\b|None|[{}]")
        self.assertEqual(d["p"], max(d[k]["p"] for k in (self.m.ALL, self.m.APART)))
        self.assertIn("IN THE PAPER (depends on R775: to be used only if its vowels HOLD; its report is not", text)
        for part in (f"THE COUNT THAT DECIDES: HOLD, p {self.m.m.chance(d['p'])}", d["for_the_record"],
                     d["in_the_paper"], self.m.LAST, self.m.SIMILAR, "Haghia Triada", "without the signs with T"):
            self.assertIn(part, text)
        self.assertEqual(len(d["beside it"]), 18)

    def test_other_words_are_refused(self):
        """The registered run stops if the words have not the registered lengths"""
        records = self.m.m.r767().R761.in_the_form_of_linear_a(["-".join(w) for w in self.words[5:]])
        with self.assertRaisesRegex(SystemExit, "not the words or the signs of the registration; nothing was counted"):
            self.m.all_counts(records, registered=True)

    def test_linear_a_is_refused(self):
        """Without --registered nothing is counted; a corpus as large as Linear A's is refused whoever asks for it"""
        jobs = dict.fromkeys(("registered", "known_case", "selftest"), mock.DEFAULT)
        with mock.patch.multiple(self.m, **jobs) as run:
            for argv in ([], ["--register"], ["registered"], ["--registered", "--selftest"], ["--known-case", "all"],
                         ["linear_a_2026_12_25.json"]):
                with self.assertRaisesRegex(SystemExit, "nothing was counted.*the one registered run alone"):
                    self.m.main(argv)
            self.assertFalse(any(x.called for x in run.values()))
        large = self.m.m.r767().R761.in_the_form_of_linear_a([f"{a}-{b}" for a in SOUND for b in SOUND])
        self.assertGreater(len(large), 1000)
        with self.assertRaisesRegex(SystemExit, "nothing was counted"):
            self.m.all_counts(large)
        source = PROGRAM.read_text(encoding="utf-8")
        only = source[source.index("def registered("):source.index("def main(")]
        for word in ("registered=True)", "CORPUS.read_text"):
            self.assertEqual((source.count(word), only.count(word)), (1, 1), word)

    # ------------------------------------------------------------------------------------------------ the registration
    def test_the_registration(self):
        """Every sentence of the program stands there, every rate of the tables is that of the file, the sizes agree"""
        text = REGISTRATION.read_text(encoding="utf-8")
        flat, m = re.sub(r"\s+", " ", text), self.m
        for sentence in (m.QUESTION, *m.RECORD.values(), m.WORTH, *m.PAPER.values()):
            self.assertIn(f'"{sentence}"', flat)
        shown = lambda x: "<1" if 0 < x < 1 else str(int(x + 0.5))
        cell = lambda x: f"{shown(x[0])} ({x[1]:.0f}-{x[2]:.0f}) {shown(x[3])} {shown(x[4])}" if x else "no such list"
        rows = dict(x.strip("| ").split(" | ", 1) for x in text.split("\n") if x.startswith("| "))
        kinds = (m.FIRST, m.SECOND, m.LIKE_A, m.SECOND_LIKE)
        for name, state in ROWS.items():
            self.assertEqual(rows[name], " | ".join(cell(self.known[f"{kind}: {state}"]["p"]) for kind in kinds), name)
        five, three, other = (m.like_linear_a(self.known, state) for state in (
            m.RIGHT, m.THREE, ROWS["three; *e*, *o* are different syllables"]))
        for k, label in enumerate(m.m.LABELS):
            cells = rows[label].split(" | ")
            self.assertEqual([cells[0].split(" ")[0], *cells[2:4]], [*map(shown, (five[k], three[k], other[k]))])
            if k:
                self.assertAlmostEqual(float(cells[4]), five[k] / three[k], delta=0.06)
        self.assertIn(f"HOLD {five[0] / other[0]:.1f} times as often, NOT_SEEN {five[2] / other[2]:.2f}.", flat)
        self.assertIn(f"*Nonsense* words by lot from its signs: {cell(self.known[m.NONSENSE]['p'])}.", flat)
        luck = [self.known[f"{kind}: {m.FREQUENCY}"]["p"][0] for kind in kinds]
        self.assertIn(f"Linear A's k-th commonest: HOLD in {min(luck):.1f} to {max(luck):.1f} of 100.", flat)
        for part in ("541 are left", "6,144", "seed 781", "50 signs", "one for both pairs",
                     f"{m.LISTS[m.FIRST]} lists each", f"{m.LISTS[m.LIKE_A]} lists each"):
            self.assertIn(part, flat)
        lines = text.split("\n")
        prose = [x for x in lines if not x.startswith("|")]
        self.assertEqual((len(lines) - 1 <= 195, max(map(len, prose)) <= 119, "\u2014" in text), (True, True, False))
        expected = re.findall(r"HOLD in (\d+) of 100 cases, OPEN in (\d+), NOT_SEEN in (\d+)", flat)[0]
        self.assertEqual(sum(map(int, expected)), 100)

    def test_the_registered_files(self):
        """The hashes in the registration are those of the files: else the run would be refused on its day"""
        text = REGISTRATION.read_text(encoding="utf-8")
        want = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", text, re.M))
        self.assertEqual(want, {f: self.m.m.sha(ROOT / f) for f in self.m.PINNED})

    def test_the_rule_in_the_registration(self):
        """The lines of the text that the program follows, and numbers that both files of known cases have"""
        flat, m = re.sub(r"\s+", " ", REGISTRATION.read_text(encoding="utf-8")), self.m
        most = [max(n for n in range(1, m.WAYS + 1) if n / m.WAYS < line) for line in (m.m.YES, m.m.NO)]
        r775 = json.loads(m.m.KNOWN_JSON.read_text(encoding="utf-8"))["three"]
        both = sorted(round(r775[f"{kind}: {m.THREE}"]["vowels"]["HOLD"][0]) for kind in (m.FIRST, m.SECOND))
        each = [x for kind in (m.LIKE_A, m.SECOND_LIKE) for x in self.known[f"{kind}: {m.RIGHT}"]["each"].values()]
        for part in (f"divided by 1 + *n*/{m.DAMP}, *n* being all its places that count",
                     f"**HOLD** if *p* < {m.m.YES} (at most {most[0]} ways)",
                     f"**NOT_SEEN** if *p* ≥ {m.m.NO:.2f} ({most[1] + 1} or more)",
                     "***p* is the larger of the two shares.**", f"not before {m.NOT_BEFORE[-5:]} UTC",
                     f"with three vowels gives too ({both[0]} to {both[1]} of 100)",
                     f"in {sum(x >= 80 for x in each)} of {len(each)} known languages lists like Linear A nearly "
                     f"always show it, in {sum(x <= 20 for x in each)} hardly ever"):
            self.assertIn(part, flat)

    def test_the_last_reader_s_count_in_the_registration(self):
        """C. Tsirkas's two numbers, and what they foretell: the text has the numbers of the file"""
        flat, x = re.sub(r"\s+", " ", REGISTRATION.read_text(encoding="utf-8")), self.known[self.m.READER]
        five, *few = (x[k]["of 100 of these" if k == "five vowels" else "of 100"] for k in (
            "five vowels", "mere variants, words as often as they stand", "mere variants, every word once"))
        n = lambda y: int(y + 0.5)
        for part in (f"right vowels only {n(x['five vowels']['of 100 so weak (z below 1.7)'])} of 100 look as weak;",
                     "100 of these give {} HOLD here, {} OPEN, {} NOT_SEEN".format(*map(n, five)),
                     f"rather {round(five[0], -1):.0f} of 100 with five vowels, {n(few[0][0])} to {n(few[1][0])} with "
                     "mere variants: below", f"may miss the lead's line too ({n(few[0][0])} to {n(few[1][0])})",
                     f"by luck HOLD in {n(few[0][0])} to {n(few[1][0])} of 100 (the last reader's count)",
                     f"{n(five[0] / few[1][0])} to {n(five[0] / few[0][0])} times, {five[2] / few[0][2]:.1f} to "
                     f"{five[2] / few[1][2]:.1f}."):
            self.assertIn(part, flat)
        for k, label in enumerate(self.m.m.LABELS):
            ends = sorted(n(y[k]) for y in few)
            self.assertEqual(x["in words"][label], f"five vowels {n(five[k])}, mere variants {ends[0]} to {ends[1]}")

    def test_the_reviewer_s_count_in_the_registration(self):
        """What the reviewer counted stands in the file as a part of its own, and the text has the same numbers"""
        flat, x = re.sub(r"\s+", " ", REGISTRATION.read_text(encoding="utf-8")), self.known[self.m.REVIEW]
        n = lambda y: str(int(y + 0.5))
        seen, in_print = x["both numbers seen, mere variants"], x["everything in print, five vowels"]
        variants, alone = x["everything in print, mere variants"], x["without one consonant, five vowels"]
        plain = x["a plain vowel after -i or -u at most 0.45 times chance, mere variants"]
        writers, foreign, places, neighbours = (x[f"mere variants, {k}"] for k in (
            "writers who like e and o so many times as much as usual, others as much less",
            "so many of 100 words foreign with five vowels", "e and o written by place or by the next consonant",
            "e and o written by a neighbouring vowel, a strong rule"))
        ratio = x["times as often a HOLD with five vowels as with mere variants"]["times and its middle 95%"][1:]
        ratio = [5 * round(y / 5) if y < 95 else 10 * round(y / 10) for y in ratio]
        for part in (
                f"false HOLD in about {n(seen['with all pairs alone'])} of 100 cases, not in 1",
                f"a false HOLD comes in {seen['lists with a HOLD']} of {seen['lists']} lists (the reviewer's count)",
                f"show five right vowels in {n(in_print['HOLD and its middle 95%'][0])} of 100, with a tenth wrong "
                f"in {in_print['a tenth of the signs wrong']}, mere variants in {n(variants['HOLD'])} (the reviewer's)",
                f"alone lifts false HOLDs to {n(plain['HOLD'])} of 100",
                f"with a HOLD {alone['of 100 of these lose it without at least one consonant']} lose it without at ",
                f"give a HOLD in {n(writers['3'])} ({n(writers['4'])}) of 100",
                f"20 of 100 words: none, 30: {n(foreign['30'])}, 50: {n(foreign['50'])}",
                f"| {ratio[0]} to {ratio[1]} |"):
            self.assertIn(part, flat)
        self.assertEqual(foreign["20"], 0)
        self.assertLessEqual(max(places[k] for k in ("at the end of words", "before r", "before k, q")), 1.2)
        self.assertGreater(min(neighbours[k] for k in ("before u, o", "after u, o")), 50)

    def test_what_stands_beside_r775(self):
        """How often this label comes beside R775's, of 100 lists like Linear A, from the file"""
        flat, m = re.sub(r"\s+", " ", REGISTRATION.read_text(encoding="utf-8")), self.m

        def share(state: str, here: int, there: int) -> float:
            two = [self.known[f"{kind}: {state}"] for kind in (m.LIKE_A, m.SECOND_LIKE)]
            x = sum(y["languages"] * np.array(y["with R775"]) for y in two)
            return 100 * x[here, there] / x[:, there].sum()
        shown = lambda x: "<1" if 0 < x < 1 else str(int(x + 0.5))
        unseen = [share(state, 2, 2) for state in m.WITH_R775]
        self.assertIn(f"NOT_SEEN too in {shown(min(unseen))} to {shown(max(unseen))} of 100 lists whatever", flat)
        five, tenth, three = (shown(share(state, 0, 0)) for state in (m.RIGHT, m.TENTH, m.THREE))
        self.assertIn(f"HOLD in {five} of 100 lists with five, {tenth} with a tenth wrong, {three} with mere variants",
                      flat)
        self.assertLess(max(share(state, 0, 2) for state in m.WITH_R775), 4.5)
        self.assertIn("a HOLD then (at most 4 of 100)", flat)

    def test_the_self_test(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(self.m.selftest())
        self.assertNotIn("WRONG", out.getvalue())

    def test_the_program_needs_nothing_else(self):
        """The standard library and numpy; no path of a machine, no line above 120 characters, at most 500 lines"""
        for path in (PROGRAM, Path(__file__)):
            text = path.read_text(encoding="utf-8")
            used = set(re.findall(r"^(?:import|from) (\w+)", text, re.M))
            self.assertLessEqual(used - {"numpy"}, set(sys.stdlib_module_names) | {"__future__"})
            self.assertLessEqual(max(map(len, text.split("\n"))), 120, path.name)
            self.assertNotRegex(text, r"\b[A-Z]:[/\\]\w")
        self.assertLessEqual(PROGRAM.read_text(encoding="utf-8").count("\n"), 500)


if __name__ == "__main__":
    unittest.main()
