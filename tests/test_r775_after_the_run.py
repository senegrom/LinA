"""R775 and R781, after the runs: the counts behind sections 75 and 76, on small cases worked out by hand or with every
way to shuffle; the committed report comes from the committed program (analysis/r775_after_the_run.py); the registered
outcomes stand unchanged beside it."""
import collections
import contextlib
import copy
import importlib.util
import io
import itertools
import json
import math
import os
import random
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PROGRAM, FOLDER = ROOT / "analysis" / "r775_after_the_run.py", ROOT / "reports" / "r775"
read = lambda rel: json.loads((ROOT / "reports" / rel).read_text(encoding="utf-8"))
LOST = "\U0001076b"                                                                   # the digital text's lost sign
IU, AEO, KLACI = "i, u", "a, e, o", "KLaci's number"
BACK = THERE, COMMON, HELD = ("the habits of Haghia Triada come back there", "the same, among similarly common signs",
                              "the same, N and Q left as they are")
quiet = lambda: contextlib.redirect_stdout(io.StringIO())


def record(site: str, *words) -> dict:
    """An inscription of pairs (word, its glyphs): '?' is a sign that is lost in the word, '!' one directly beside it;
    no glyph comes twice"""
    other = map(chr, itertools.count(0x10600))
    glyphs = ["".join(next(other) if c == "x" else LOST if c == "?" else c for c in g) for _, g in words]
    return {"support": "Tablet", "site": site, "transliteratedWords": [w for w, _ in words],
            "words": [g.strip("!") for g in glyphs], "parsedInscription": " ".join(glyphs).replace("!", LOST)}


def words_by_lot(seed: int, signs: str, many: int = 150) -> list:
    """Words of two to four of these signs, some signs commoner than others"""
    rng, signs = random.Random(seed), signs.split()
    often = [rng.paretovariate(1.5) for _ in signs]
    return [tuple(rng.choices(signs, often, k=rng.choice((2, 3, 3, 4)))) for _ in range(many)]


def every_way(own, groups) -> np.ndarray:
    """All ways to deal the numbers `own` among the places that have the same group, its own way first"""
    out, groups = [list(own)], list(groups)
    for one in sorted(set(groups)):
        at, now = [i for i, g in enumerate(groups) if g == one], out
        out = []
        for row in now:
            for p in itertools.permutations([own[i] for i in at]):
                out.append(list(row))
                for i, x in zip(at, p):
                    out[-1][i] = x
    return np.array(out)


class AfterTheRuns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plain = mock.patch.dict(os.environ, {"LINA_R774_PLAIN": "1"})        # R774's program reads pages; without numba
        plain.start()
        cls.addClassCleanup(plain.stop)
        spec = importlib.util.spec_from_file_location("r775_after", PROGRAM)
        cls.a = a = importlib.util.module_from_spec(spec)
        sys.modules["r775_after"] = a
        spec.loader.exec_module(a)
        cls.m, cls.Q = a.m, a.Q
        cls.run_, cls.run781, cls.d = map(read, ("r775/sounds_inside.json", "r781/e_and_i_o_and_u.json",
                                                 "r775/after_the_run.json"))
        cls.corpus = json.loads(cls.m.CORPUS.read_text(encoding="utf-8"))
        cls.found = a.places(cls.corpus)
        cls.words = [*dict.fromkeys(w for _, w in cls.found)]
        cls.small = words_by_lot(1, "ta te ti to ka ke ki ko ra re ri ro a i u")             # 24 x 24 x 24 ways to deal
        cls.knossos = cls.m.r767().R761.linear_b()["names of Knossos, the others"]

    def near(self, mine: float, theirs: float, times: int, what: str = "") -> None:
        """Two shares agree as far as luck allows if one of them rests on so many shuffles alone"""
        self.assertLess(abs(mine - theirs), 5 * math.sqrt(theirs * (1 - theirs) / times) + 5 / times + 1e-4, what)

    # ------------------------------------------------------------------------------------------- the committed report
    def test_a_fresh_run_gives_the_committed_report(self):
        """Linear A's part once more, with a twentieth of the shuffles: every count the same, every p within luck"""
        few = {k: n // 20 for k, n in self.a.TIMES.items() if k not in ("one left out", "known", "ways")}
        pages = [self.m.r774().local(name).is_file() for name in self.m.r774().YOUNGER_PAGES]
        with mock.patch.dict(self.a.TIMES, few), mock.patch.object(
                self.a, "in_youngers_text", wraps=self.a.in_youngers_text) as text:
            fresh, d = self.a.build(self.d), self.d
        self.assertEqual(text.called, all(pages))                          # made anew if the pages are there, else kept
        for part in ("round", "post_hoc", "six_places", "e_and_i_o_and_u", "linear_b", "lengths", "by_language"):
            self.assertEqual(fresh[part], d[part])
        self.assertEqual(fresh["younger"]["e_and_i_o_and_u"], d["younger"]["e_and_i_o_and_u"])
        for (mine, theirs) in ((fresh, d), (fresh["younger"], d["younger"])):
            self.assertEqual([*mine["habit"], *mine["vowels"]], [*theirs["habit"], *theirs["vowels"]])
            for name, x in theirs["habit"].items():
                self.assertEqual({**mine["habit"][name], "p": x["p"]}, x)
                self.near(mine["habit"][name]["p"], x["p"], few["habit"], name)
            for name, p in theirs["vowels"].items():
                self.near(mine["vowels"][name], p, few["vowels"], name)
        mine, theirs, lot = fresh["consonants"], d["consonants"], "as weak, of 1,000 parts by lot"
        for name in ("without any one sign, at most", "without any one word, at most", "N and Q left as they are"):
            self.near(mine[name], theirs[name], few["consonants"] // 4, name)
        mine, theirs = (x["outside Haghia Triada"] for x in (mine, theirs))
        self.assertEqual({**mine, "parts by lot": 3000, lot: theirs[lot]}, theirs)
        self.near(mine[lot] / 1000, theirs[lot] / 1000, few["parts"])
        for name in BACK:
            mine, theirs, half = fresh["consonants"][name], d["consonants"][name], "as far above chance, of 100 halves"
            self.assertEqual([*mine], [*theirs])
            for key in ("what follows", "place", "both"):
                self.near(mine[key], theirs[key], few["consonants"] // 2, f"{name}: {key}")
            self.assertAlmostEqual(mine["spreads above chance, place"], theirs["spreads above chance, place"], delta=.4)
            self.near(mine.get(half, 0) / 100, theirs.get(half, 0) / 100, few["halves"])
        mine, theirs = fresh["granted"], d["granted"]
        self.near(mine["two kinds of vowels"], theirs["two kinds of vowels"], few["vowels"])
        for name in ("as good as Linear B's, of 100", "HOLD, of 100"):
            self.near(mine[KLACI][name] / 100, theirs[KLACI][name] / 100, mine[KLACI]["shuffles that give it"], name)
        for name, p in d["tsirkas"].items():
            self.near(fresh["tsirkas"][name], p, few["tsirkas"] // 2, name)

    def test_the_files_are_those_of_the_numbers(self):
        """The rates come from the counts of each language, the report in words from the numbers"""
        a, d = self.a, self.d
        high = d["e_and_i_o_and_u"]["with the broken words"]["p"]
        self.assertEqual(a.rates(d["by_language"], high), d["known_lists"])
        self.assertEqual(a.OUT_RESULTS.read_text(encoding="utf-8"), "\n".join(a.results_lines(d)) + "\n")
        self.assertEqual(a.OUT_JSON.read_text(encoding="utf-8"), self.m.as_json(d))
        self.assertEqual({part: len(x) for part, x in d["by_language"].items()},
                         {"clearer": 100, "together": 27, "by neighbours": 27, "with new text": 27, "cut in two": 100})
        self.assertEqual(a.AT_HT, self.run_["beside_it"]["Haghia Triada"]["words"])

    def test_the_registered_numbers_come_out_again(self):
        d, run, other = self.d, self.run_, self.run781
        self.assertEqual(set(self.words), set(self.m.words_of(self.corpus, registered=True)))
        self.near(run["decides"]["vowels"]["p"], d["vowels"]["all words"], 9_999)
        self.near(run["beside_it"]["without doubtful readings"]["vowels"], d["vowels"]["clear readings"], 9_999)
        self.assertEqual(d["consonants"]["outside Haghia Triada"]["p"],
                         run["beside_it"]["found only elsewhere"]["consonants"])
        self.assertEqual(d["e_and_i_o_and_u"]["all words"], {"number": [
            other[k]["as_good"] for k in (self.Q.ALL, self.Q.APART)], "of": other[self.Q.ALL]["ways"], "p": .0031})
        kind, habit, plain = run["tables"]["vowels"]["kind"], d["habit"]["all words"], other["table"]
        for k, (name, rows) in enumerate(((AEO, (0, 1, 3)), (IU, (2, 4)))):
            self.assertEqual(habit[name], [sum(kind[i][2] for i in rows), sum(sum(kind[i]) for i in rows)])
            self.assertEqual(habit["before I or U"][k], sum(plain[i][7] + plain[i][9] for i in rows))
        self.assertEqual(len(d["six_places"]), sum(plain[3][5:]))

    # ----------------------------------------------------------------------------------------------- by hand: the words
    def test_the_places_of_the_words(self):
        """Each place once; no broken word, no word of account, no single sign"""
        corpus = {"KNZc6": record("Knossos", ("KA-RU", "xx"), ("KA-RU", "xx"), ("TI-NA", "!xx"), ("KA-[?]-RI", "x?x"),
                                  ("KU-RO", "xx"), ("RO", "x")),
                  "KH9": record("Khania", ("KA-RU", "xx"), ("PO-A", "xx"))}
        found = self.a.places(corpus)
        self.assertEqual(found, [("KNZc6", "ka-ru")] * 2 + [("KH9", "ka-ru"), ("KH9", "po-a")])
        self.assertEqual(self.a.six_places(found + [("PHWc3a", "ki-ko-u-ro-e"), ("HT1", "ku-a")]), [
            ("KH 9", "po-a", "po-a"), ("PH Wc 3a", "ko-u", "ki-ko-u-ro-e"), ("PH Wc 3a", "ro-e", "ki-ko-u-ro-e")])
        self.assertEqual([*map(self.a.named, ("PRZa1", "KNZc6", "ARKH2", "HT123+124b"))],
                         ["PR Za 1", "KN Zc 6", "ARKH 2", "HT 123+124b"])

    def test_the_pieces_of_broken_words(self):
        """Cut at lost signs, brackets and signs that are no syllable; none that a whole word or a longer piece has"""
        corpus = {"KH1": record(
            "Khania", ("KA-[?]-RI-TA", "x?xx"), ("TI-NA", "xx!"), ("SA-RA₂", "!xx"), ("DA-RE", "xx"), ("QA-[?]", "x?"),
            ("*416-VS-KA-RO-PA₃", "?xxxx"), ("]MA-RU-RI[", "xxx"), ("MA-RU", "!xx"), ("KI-DA-RO", "!xxx"),
            ("*21F-TI-*301-[?]", "xxx?"))}
        self.assertEqual(self.a.broken_words(corpus, ["da-re-ti", "ki-da-ro"]), [
            ("ri", "ta"), ("ti", "na"), ("ka", "ro", "pa3"), ("ma", "ru", "ri"), ("qi", "ti", "*301")])
        pieces = [("a", "b"), ("b", "c", "d"), ("b", "c", "d"), ("c", "d"), ("d", "a")]
        self.assertEqual(self.a.beyond(pieces, ["d-a-b"]), [("b", "c", "d")])

    def test_the_other_lists(self):
        """Which signs and places are left, counted in another way"""
        a, m = self.a, self.m
        pieces, six = a.broken_words(self.corpus, self.words), {w for *_, w in a.six_places(self.found)}
        some = a.cases(self.corpus, self.found, pieces)
        self.assertEqual([*some], [*self.d["vowels"]])
        cut = "without the six places", "without the places before a plain vowel"
        for name, left in zip(("all words", *cut), (55, 49, 0)):
            signs, plain = some[name]
            self.assertEqual((plain.sum(), plain.sum(1).tolist()), (left, signs.plain.tolist()))
            self.assertEqual(signs.often.tolist(), some["all words"][0].often.tolist())    # the signs keep their places
        with_consonant = lambda words: sum(bool(m.sound(s) and m.sound(s)[0]) for w in words for s in w.split("-"))
        self.assertEqual(some["every word as often as it stands"][0].often.sum(),
                         with_consonant(w for _, w in self.found))
        self.assertEqual(some["without the six words"][0].names, self.Q.count(set(self.words) - six)[0].names)
        self.assertEqual(len(six), 6)
        clear = [some[f"clear readings{name}"][0].often.sum() for name in (
            "", ", the word of PR Za 1 left out", ", all four left out")]
        marked = [w for w in self.words if w.endswith(tuple(a.MARKS.values()))]
        self.assertEqual([clear[0] - clear[1], clear[0] - clear[2]], [3, with_consonant(marked)])
        self.assertEqual(len(marked), 4)

    def test_the_parts_by_lot(self):
        """As many words of each length as found only elsewhere; as weak or not by the run's p; the sign and the word
        that matter most; N and Q stay in place"""
        words, asked = [*dict.fromkeys(self.knossos)][:200], []
        elsewhere, size = words[:60], lambda some: collections.Counter(min(6, len(w.split("-"))) for w in some)
        run = lambda p: {"beside_it": {"found only elsewhere": {"consonants": p}}}

        def shuffled(signs, question, times, rng, within=None):
            """The fewer places the weaker; a part has p 0.5"""
            asked.append((signs, within))
            return .5 if times < 1000 else signs.often.sum() / 1e5, signs.often.sum()
        for p, want in ((.5, 1000), (.51, 0)):
            with mock.patch.dict(self.a.TIMES, {"parts": 7, "halves": 1}), mock.patch.multiple(
                    self.a, shuffled=shuffled, come_back=lambda *_: {"spreads above chance, place": 0}), \
                    mock.patch.object(self.m, "tally", wraps=self.m.tally) as tally:
                got = self.a.the_consonants(words, elsewhere, run(p))
            self.assertEqual(got["outside Haghia Triada"], {"p": p, "different words": 60, "parts by lot": 7,
                                                            "as weak, of 1,000 parts by lot": want})
            parts = [x.args[0] for x in tally.call_args_list if len(x.args[0]) == 60]
            self.assertEqual([size(x) for x in parts], [size(elsewhere)] * 7)
        every, left = self.m.tally(words).often, [self.m.tally([w for w in words if w != x]).often.sum() for x in words]
        self.assertEqual([got[f"without any one {x}, at most"] for x in ("sign", "word")],
                         [round(n / 1e5, 5) for n in (every.sum() - every.max(), min(left))])
        signs, within = next(x for x in asked if x[1] is not None)
        held = np.array([name[0] in "nq" for name in signs.names])
        self.assertEqual(within[~held].tolist(), signs.vowel[~held].tolist())
        self.assertEqual((len({*within[held]}), min(within[held]) > 4), (held.sum(), True))     # each a group by itself

    def test_what_is_held_against_what(self):
        """The words found only elsewhere against the rest: with all shuffles, among similarly common signs, and with N
        and Q held; and eight parts by lot, as long, of which two are as far above chance"""
        words, asked, size = [*dict.fromkeys(self.knossos)][:200], [], lambda some: collections.Counter(
            min(6, len(w.split("-"))) for w in some)
        run = {"beside_it": {"found only elsewhere": {"consonants": 0}}}
        elsewhere, signs = words[:60], self.m.tally(words)
        there, rest = self.m.shared(elsewhere), self.m.shared(words[60:])

        def come_back(one, two, signs, times, rng, within=None):
            asked.append((one, two, times, within if within is None else within.tolist(), rng.random()))
            return {"spreads above chance, place": 6.5 if two == there else len(asked)}
        with mock.patch.dict(self.a.TIMES, {"parts": 1, "halves": 8}), mock.patch.multiple(
                self.a, shuffled=lambda *_: (.5, 0), come_back=come_back), \
                mock.patch.object(self.m, "shared", wraps=self.m.shared) as shared:
            got = self.a.the_consonants(words, elsewhere, run)
        held = [100 + i if s[0] in "nq" else v for i, (s, v) in enumerate(zip(signs.names, signs.vowel))]
        self.assertEqual([x[:4] for x in asked[8:]], [(rest, there, *how) for how in (
            (99_999, None), (1_999, None), (99_999, self.m.halves(signs, signs.vowel).tolist()),
            (99_999, held))])
        self.assertEqual({x[2:] for x in asked[:8]}, {asked[9][2:]})                 # the same luck for all: to compare
        self.assertEqual([got[THERE][x] for x in ("halves by lot", "as far above chance, of 100 halves")], [8, 25])
        parts = [x.args[0] for x in shared.call_args_list if len(x.args[0]) == 60]
        self.assertEqual([size(x) for x in parts], [size(elsewhere)] * (1 + 8 + 4))

    def test_linear_b_by_hand(self):
        """Pylos once more, with plain loops"""
        rows = [x.split("\t") for x in (ROOT / "reports" / "r765" / "archives.tsv").read_text(
            encoding="utf-8").splitlines() if x[0] != "#"]
        words = {tuple(w.split("-")) for w, sites in rows[1:] if "PY" in sites.split(",")}
        places = {AEO: [0, 0], IU: [0, 0], "j after i": [0, 0]}
        for s, t in (x for w in words if len(w) < 9 for x in zip(w, w[1:])):
            (c, v), (next_, known) = (self.m.sound(x) or ("", "") for x in (s, t))
            if c and known:
                for name, hit in [(IU if v in "iu" else AEO, not next_)] + [("j after i", next_ == "j")] * (v == "i"):
                    places[name] = [places[name][0] + hit, places[name][1] + 1]
        self.assertEqual([self.a.linear_b()["Pylos"], self.d["linear_b"]["Pylos"]], [places] * 2)

    # ---------------------------------------------------------------------------------- by every way: p of the shuffles
    def test_p_against_every_way_to_shuffle(self):
        """R775's p with the vowels dealt inside a consonant, and inside a, e, o and i, u of each consonant"""
        signs = self.m.tally(self.small)
        for within in (signs.consonant, self.a.two_kinds(signs)):
            x = self.a.measured(signs, "vowels", every_way(signs.vowel, within))
            want = self.a.share(self.a.total(x, x))
            self.near(self.a.shuffled(signs, "vowels", 20_000, 1, within)[0], want, 20_000)
        self.assertEqual(self.a.two_kinds(signs).tolist(),
                         [2 * c + (v in (2, 4)) for c, v in zip(signs.consonant, signs.vowel)])
        self.assertEqual(self.a.share(np.array([3, 5, 3, 1])), .75)

    def test_the_habits_that_come_back_by_every_way(self):
        """Two parts of a small list with plain loops: each with its own weights, z in every cell of its two tables, the
        sum of the products, for all 1,296 ways to deal the consonants"""
        rows, signs = self.m.shared(self.small), self.m.tally(self.small)
        ways, cut, x = every_way(signs.consonant, signs.vowel), (rows[::2], rows[1::2]), []

        def tables(rows, of) -> list:
            """{(consonant, next consonant): sum}, {(consonant, place): sum}, if the signs have the consonants `of`"""
            words = [(w, w if last else w[:-1]) for w, last in rows]
            places = [(s, 0 if i == 0 else 2 if i == len(w) - 1 else 1)
                      for w, some in words for i, s in enumerate(some)]
            d = {s: 1 / (1 + n / 50) for s, n in collections.Counter(s for s, _ in places).items()}
            after, place = collections.Counter(), collections.Counter()
            for s, t in (two for _, some in words for two in zip(some, some[1:])):
                if of.get(s, 0) != of.get(t, 0) and s in of and t in of:
                    after[of[s], of[t]] += d[s] * d[t]
            for s, k in places:
                if s in of:
                    place[of[s], k] += d[s]
            return [after, place]

        def z(table) -> dict:
            row, column = collections.Counter(), collections.Counter()
            for (i, j), some in table.items():
                row[i] += some
                column[j] += some
            by_chance = {(i, j): row[i] * column[j] / sum(table.values()) for i in row for j in column}
            return {cell: (table[cell] - e) / math.sqrt(e) for cell, e in by_chance.items()}
        for way in ways:
            one, two = (map(z, tables(some, dict(zip(signs.names, way)))) for some in cut)
            x.append([sum(y * b.get(cell, 0) for cell, y in a.items() if cell[0] != cell[1] or place)
                      for place, (a, b) in enumerate(zip(one, two))])
        x, share = np.array(x), self.a.share
        with mock.patch.object(self.m, "deal", lambda *_: ways[1:]):
            got = self.a.come_back(*cut, signs, len(ways) - 1, None)
        self.assertEqual((len(ways), got), (1_296, {
            "what follows": round(share(x[:, 0]), 5), "place": round(share(x[:, 1]), 5),
            "both": round(share(self.a.total(x, x)), 5),
            "spreads above chance, place": round((x[0, 1] - x[:, 1].mean()) / x[:, 1].std(), 2)}))

    def test_the_habit_by_hand_and_by_every_way(self):
        """ta-i, ti-a-ta, to-ka, ti-ka: after a and o in one of two places, after i in one of two"""
        got = self.a.habit(self.a.whole([("ta", "i"), ("ti", "a", "ta"), ("to", "ka"), ("ti", "ka"), ("ta", "*301")]))
        self.assertEqual([got[k] for k in (AEO, IU, "before I or U")], [[1, 2], [1, 2], [1, 0]])
        x = self.Q.count(self.small)
        n, k = x[0].kind.sum(1), x[0].plain
        high = [np.isin(way, (2, 4)) for way in every_way(x[0].vowel, x[0].consonant)]
        less = np.array([k[~h].sum() / n[~h].sum() - k[h].sum() / n[h].sum() for h in high])
        with mock.patch.dict(self.a.TIMES, {"habit": 20_000}):
            self.near(self.a.habit(x)["p"], self.a.share(less), 20_000)

    def test_what_is_granted_by_every_way(self):
        """Only the ways in which a plain vowel follows i and u as seldom as it does"""
        signs = self.m.tally(self.small)
        ways = every_way(signs.vowel, signs.consonant)
        x = self.a.measured(signs, "vowels", ways)
        sums, often = self.a.total(x, x), np.isin(ways, (2, 4)) @ signs.plain
        some = sums[often <= often[0]]
        with mock.patch.dict(self.a.TIMES, {"granted": 100_000, "vowels": 999}):
            got = self.a.if_granted(signs)[KLACI]
        n = got["shuffles that give it"]
        self.near(n / 100_000, len(some) / len(sums), 100_000)
        self.near(got["as good as Linear B's, of 100"] / 100, (some >= sums[0] - 1e-9).mean(), n)
        self.near(got["HOLD, of 100"] / 100, (some >= np.quantile(sums, .99)).mean(), n)

    def test_the_count_of_c_tsirkas_by_every_way(self):
        """Seven signs, 5,040 ways; plain vowels count with the others, an unknown sign does not"""
        words, names = words_by_lot(3, "ta ti ka ku a i re *301"), ["a", "i", "ka", "ku", "re", "ta", "ti"]
        own = [self.m.VOWELS.index(s[-1]) for s in names]
        pairs = [(names.index(s), names.index(t)) for w in words for s, t in zip(w, w[1:]) if "*301" not in (s, t)]

        def g(way) -> float:
            table = np.zeros((5, 5))
            for s, t in pairs:
                table[way[s], way[t]] += 1
            return sum(2 * o * math.log(o * table.sum() / table[i].sum() / table[:, j].sum())
                       for (i, j), o in np.ndenumerate(table) if o)
        with mock.patch.dict(self.a.TIMES, {"tsirkas": 20_000}):
            got = self.a.tsirkas(words)
        for name, counts_as in (("five vowels", [0, 1, 2, 3, 4]), ("three vowels", [0, 2, 2, 4, 4])):
            found = [g([counts_as[v] for v in way]) for way in itertools.permutations(own)]
            self.near(got[name], self.a.share(np.array(found)), 2_000, name)                  # p has two decimals alone

    # ----------------------------------------------------------------------------------------- lists in known languages
    def test_the_rates_by_hand(self):
        """Two languages: both count alike; the HOLDs of R781 all together"""
        a, met = self.a, {"five vowels": 3, "mere variants": 0}
        of = {"clearer": {"X": {a.RIGHT: [8, 4, 6], a.THIRD: [0, 0, 1]},
                          "Y": {a.RIGHT: [6, 4, 8], a.THIRD: [2, 0, 1]}},
              "together": {"X": met, "Y": {**met, "five vowels": 0}},
              "by neighbours": {"X": [.01, .2], "Y": [.049, .05]},
              "with new text": {"X": {"true": [.002, .0657], "lucky": [.0658]},
                                "Y": {"true": [], "lucky": [.5, .01, .01]}},
              "cut in two": {"X": [8, 4, 0], "Y": [5, 0, 0]}}
        high = ", as high as Linear A's, of 100"
        self.assertEqual(a.rates(of, .0658), {
            a.RIGHT: dict(zip(a.CLEARER, (87.5, 50.0, 87.5))), a.THIRD: dict(zip(a.CLEARER, (12.5, 0.0, 12.5))),
            "the places of the consonants come back": {a.RIGHT: 81.2, a.THIRD: 25.0, "all wrong": 0.0},
            "all answers together": {"five vowels": 5.0, "mere variants": 0.0},
            "right vowels seen by the neighbours": 50.0,
            "HOLDs of R781 after new text": {"true": 2, "true" + high: 0.0, "lucky": 4, "lucky" + high: 50.0},
            "lists": {"clearer": 16, "together": 60, "by neighbours": 16, "cut in two": 16}})
        self.assertEqual([a.rates({}, .1), a.rates({**of, "with new text": {}}, .1)], [{}, {}])

    def test_when_all_answers_meet(self):
        """HOLD three times, and NOT_SEEN for the vowels counted as three: each of the four can spoil it by itself"""
        same = lambda words, *rest: words
        for p in itertools.product((.009, .01), (.05, .049), (.009, .01), (.009, .01)):
            five, three, consonants, other = p
            shuffled = lambda signs, q, times, rng: (
                three if signs == "as three" else consonants if q == "consonants" else five, 0)
            number = lambda x, rng: {"p": other}
            with mock.patch.multiple(self.a, LISTS={"together": 3}, shuffled=shuffled, number=number), \
                    mock.patch.multiple(self.m, merged=same, exchanged=same, as_three=lambda signs: "as three"), \
                    mock.patch.multiple(self.Q, other_syllables=same, count=lambda words: (words, None)):
                got = self.a.together(lambda: "words", None, None, None)
            self.assertEqual([*got.values()], [3 * (p == (.009, .05, .009, .009))] * 5, p)

    def test_the_known_lists_go_on_and_begin_anew(self):
        """A language that is there is not made again; when all are there, all are made anew"""
        made, words = [], [("ka", "ra"), ("ta", "ri", "ro")]
        pool = "clearer", "together", "by_neighbours", "with_new_text", "cut_in_two"
        part = lambda name: lambda make, rng, *given: made.append((name, set(make()), *given)) or len(made)
        with mock.patch.multiple(self.m, lists=lambda k: {"X": [words]} if k == 1 else {"Y": [words]}, LIKE=("X",)), \
                mock.patch.multiple(self.Q, LIKE_SECOND=(), LikeLinearA=lambda some, rng: lambda: some), \
                mock.patch.multiple(self.a, **{name: part(name) for name in pool}), quiet() as said:
            of = self.a.known_case({"clearer": {"X": "kept"}}, 9e9, "sums", "lengths")
            self.assertEqual(of, {"clearer": {"X": "kept", "Y": 1}, "together": {"X": 2}, "by neighbours": {"X": 3},
                                  "with new text": {"X": 4}, "cut in two": {"X": 5, "Y": 6}})
            self.assertEqual(made, [(name, set(words), "sums", "lengths") for name in (*pool, pool[-1])])
            self.assertEqual(self.a.known_case(of, -1, "sums", "lengths"), {k: {} for k in of})
        self.assertEqual(re.findall(r"left: (\d)", said.getvalue()), ["0", "7"])

    def test_a_list_cut_in_two(self):
        """As many words in the one part as Haghia Triada has; with right sounds, a third of them wrong, all wrong"""
        words, asked = [*dict.fromkeys(self.knossos)][:600], []
        rows, right = self.m.shared(words), self.m.tally(words)

        def come_back(one, two, signs, times, rng):
            asked.append((len(one), sorted(one + two) == sorted(rows), times,
                          np.mean(signs.consonant != right.consonant)))
            return {"place": .01 if len(asked) % 3 == 0 else .0099}
        with mock.patch.object(self.a, "come_back", come_back):
            self.assertEqual(self.a.cut_in_two(lambda: words, np.random.default_rng(1), None, None), [8, 8, 0])
        self.assertEqual({x[:3] for x in asked}, {(302, True, 999)})
        self.assertEqual(max(x[3] for x in asked[::3]), 0)
        self.assertTrue(all(.2 < a[3] < .4 and b[3] > .8 for a, b in zip(asked[1::3], asked[2::3])))

    @unittest.skipUnless(os.environ.get("LINA_R770_LISTS"), "local lists of known languages")
    def test_one_language_of_each_part_is_made_again(self):
        """It comes out as in the report, whatever is made before it"""
        of = copy.deepcopy(self.d["by_language"])
        for part, language in (("clearer", "Yoruba"), ("together", "Irish"), ("by neighbours", "Akan"),
                               ("with new text", "Uzbek"), ("cut in two", "Yoruba")):
            del of[part][language]
        with quiet() as said:
            of = self.a.known_case(of, 9e9, {q: x["sum"] for q, x in self.run_["decides"].items()},
                                   {int(n): k for n, k in self.d["lengths"].items()})
        self.assertEqual(json.loads(json.dumps(of)), self.d["by_language"])
        self.assertEqual(said.getvalue().count(" s  "), 5)

    def test_the_neighbours_see_right_vowels(self):
        """Names of Knossos, with their own vowels and with vowels dealt anew among all signs"""
        names, rng, sound = [tuple(w.split("-")) for w in self.knossos], np.random.default_rng(1), self.m.sound
        names = [w for w in names if all(map(sound, w))]
        signs, near = sorted({s for w in names for s in w if sound(s)[0]}), lambda: self.a.by_neighbours(
            lambda: names, rng, None, None)
        right, luck = near(), []
        for _ in range(9):
            other = rng.permutation([sound(s)[1] for s in signs])
            new = {s: (sound(s)[0], v) for s, v in zip(signs, other)}
            with mock.patch.object(self.m, "sound", lambda s: new.get(s) or sound(s)):
                luck.append(np.median(near()))
        self.assertEqual(len(right), self.a.LISTS["by neighbours"])
        self.assertLess(max(right), .05)
        self.assertGreater(np.median(luck), .1)

    # ------------------------------------------------------------------------------------ the program, tables and texts
    def test_what_the_program_refuses(self):
        a, built = self.a, lambda kept: {**self.d, "known_lists": "made anew"}
        for argv in (["--local"], ["--known-case", "soon"], ["--known-case", "1", "2"]):
            with self.assertRaisesRegex(SystemExit, "Usage"):
                a.main(argv)
        with tempfile.TemporaryDirectory() as folder, mock.patch.multiple(
                a, OUT_JSON=Path(folder) / "a.json", OUT_RESULTS=Path(folder) / "a.txt"):
            with self.assertRaisesRegex(SystemExit, "comes first"):
                a.main(["--known-case"])
            with mock.patch.dict(os.environ, {"LINA_R736_INPUTS": "no folder"}), self.assertRaisesRegex(
                    SystemExit, "LINA_R736_INPUTS"):
                a.main([])
            self.assertEqual([*Path(folder).iterdir()], [])
            with mock.patch.object(a, "build", built), quiet():
                a.main([])
            self.assertEqual(json.loads(a.OUT_JSON.read_text(encoding="utf-8")), self.d)

    def test_the_six_places_in_print(self):
        """The table has the places that the program finds; three have a sign that the print marks"""
        head, *rows = (x.split("\t") for x in (FOLDER / "six_places.tsv").read_text(
            encoding="utf-8").splitlines() if x[0] != "#")
        self.assertEqual({len(x) for x in rows}, {len(head)})
        rows = [dict(zip(head, x)) for x in rows]
        self.assertEqual([[r["inscription"], r["pair"].lower()] for r in rows], self.d["six_places"])
        self.assertEqual([r["inscription"] for r in rows if r["doubtful"]], ["KH 11", "PK Za 11", "PR Za 1"])
        for r in rows:
            self.assertEqual("dot" in r["print"], bool(r["doubtful"]))
            self.assertTrue(r["print"].endswith(r["doubtful"]) and r["doubtful"] in ("", *r["pair"].split("-")))
            self.assertRegex(r["pages"], r"^(I|II|III|IV|V) \d+-\d+$")

    def section(self, n: int) -> str:
        """A section in one line, without the marks of quotation"""
        text = (ROOT / "docs" / "REEVALUATION_2026_09.md").read_text(encoding="utf-8")
        return " ".join(text[text.index(f"\n## {n}. ") + 1:].split("\n## ")[0].replace("\n> ", " ").split())

    def holds(self, text: str, *phrases) -> None:
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_what_section_75_says(self):
        """Every number that the run or the program makes, in its sentence"""
        d, run, known = self.d, self.run_, read("r775/known_cases.json")["sizes"]
        habit, vowels, lists, younger = d["habit"], d["vowels"], d["known_lists"], d["younger"]["habit"]
        beside, of, parts = run["beside_it"], lambda x: "{} of {}".format(*x), d["consonants"]["outside Haghia Triada"]
        percent = lambda key: [round(100 * x[key][0] / x[key][1]) for x in d["linear_b"].values()]
        span = lambda key: f"{min(percent(key))} to {max(percent(key))}"
        kind, granted = run["tables"]["vowels"]["kind"], d["granted"]
        both = lambda name: f"{of(habit[name][IU])}, {of(habit[name][AEO])}"
        rate = lambda state, what: f"{lists[state][self.a.CLEARER[what]]:.0f}"
        long = known["as long as 'found only elsewhere': all values right"]["consonants"]["HOLD"][0]
        back, seen = d["consonants"], lists["the places of the consonants come back"]
        self.holds(
            self.section(75), run["for_the_record"], "counted again by `analysis/r775_after_the_run.py`",
            f"left as they are, p is still {d['consonants']['N and Q left as they are']:.4f}.",
            f"(p {parts['p']:.2f}; of known lists as long {long:.0f} of 100 do)",
            f"are as weak in only {parts['as weak, of 1,000 parts by lot']:.0f} of 1,000 cases",
            f"(looked at afterwards, without a rule fixed before: p {back[THERE]['place']:.5f}, with *n* and *q* left "
            f"as they are {back[HELD]['place']:.4f}; of known lists {seen[self.a.RIGHT]:.0f} of 100 show it, with all "
            f"sounds wrong fewer than 1). What follows does not come back (p {back[THERE]['what follows']:.2f}).",
            f"with *i* or *u* in {of(habit['all words'][IU])} places, signs with *a*, *e* or *o* in "
            f"{of(habit['all words'][AEO])}.",
            "Mostly it is I or U ({1} and {0} times)".format(*habit["all words"]["before I or U"]),
            f"Without these places p is {vowels['without the places before a plain vowel']:.2f}.",
            f"much the same ({span(IU)} and {span(AEO)} of 100)",
            f"in only {100 * kind[2][0] / sum(kind[2]):.0f} of 100 places (Linear B: {span('j after i')})",
            f"{granted[KLACI]["as good as Linear B's, of 100"]:.0f} in 100 do as well as Linear B's vowels",
            f"a false HOLD comes in {granted[KLACI]['HOLD, of 100']:.0f} of 100 cases",
            f"says little here too (p {run['decides']['vowels']['tables']['next']['p']:.2f})",
            f"({of(habit['Haghia Triada'][IU])} places against {of(habit['Haghia Triada'][AEO])}) and elsewhere "
            f"({both('outside Haghia Triada')}), on clear readings alone ({both('clear readings')})",
            f"({both('broken words')}, p {habit['broken words']['p']:.3f}; by J. Younger's text p is "
            f"{younger["broken words, J. Younger's text"]['p']:.2f})",
            f"({beside['Haghia Triada']['vowels']:.2f} and {beside['found only elsewhere']['vowels']:.2f}), without "
            f"any one of five words, without weights ({beside['without weights']['vowels']:.3f}), with the broken "
            f"words ({vowels['with the broken words']:.3f}) and with every word as often as it stands "
            f"({vowels['every word as often as it stands']:.2f})",
            f"the run has {beside['without doubtful readings']['vowels']:.3f};",
            f"Without it p is {vowels['clear readings, the word of PR Za 1 left out']:.3f}.",
            f"(p {granted['two kinds of vowels']:.2f}), where known languages with right sounds show more (p below "
            f"0.05) in {rate(self.a.RIGHT, 2)} of 100 lists",
            f"(p {beside[self.m.COUNTED_AS_THREE]['vowels']:.2f}; section 76)",
            f"With all sounds right {rate(self.a.RIGHT, 0)} of 100 lists in known languages show them more clearly "
            f"than Linear A does, with a third of the signs wrong {rate(self.a.THIRD, 0)}.")
        one = [p for name, p in vowels.items() if name.startswith("without the word of ")]
        self.assertEqual([len(one), sum(p >= .01 for p in one)], [6, 5])                                  # five words
        self.assertLess(max(d["consonants"][f"without any one {x}, at most"] for x in ("sign", "word")), .001)
        self.assertLess(max(seen["all wrong"], 100 * back[COMMON]["place"]), 1)
        self.assertAlmostEqual(lists[self.a.RIGHT][self.a.CLEARER[1]], 50, delta=5)                       # about half
        self.assertAlmostEqual(lists["right vowels seen by the neighbours"], 75, delta=4)                # three of four

    def test_the_same_places_in_both_parts(self):
        """n and r seldom first, q and k often, at Haghia Triada and elsewhere, as section 75 says; and what the paper,
        FINDINGS and STATE say of it"""
        at_ht = {w for name, w in self.found if self.corpus[name]["site"] == "Haghia Triada"}
        for some in (at_ht, {*self.words} - at_ht):
            signs = self.m.tally([*some])
            first = {c: signs.place[signs.consonant == i, 0].sum() / signs.often[signs.consonant == i].sum()
                     for i, c in enumerate(self.m.CONSONANTS)}
            usual = signs.place[:, 0].sum() / signs.often.sum()
            self.assertEqual(first["j"] > usual, some is not at_ht)                               # j the other way
            self.assertLess(max(first["n"], first["r"]), .75 * usual)
            self.assertGreater(min(first["q"], first["k"]), 1.3 * usual)
        back, text = self.d["consonants"][THERE], lambda name: (ROOT / name).read_text(encoding="utf-8")
        place, after = f"{back['place']:.5f}", f"{back['what follows']:.2f}"
        seen = f"as at Haghia Triada (p = {place}; looked at afterwards, without a rule fixed before)"
        self.holds(text("FINDINGS.md"), f"{seen}; what follows them does not come back (p = {after}).")
        self.holds(text("STATE.md"), f"{seen}.",
                   f"as at Haghia Triada, {place}, while what follows does not come back, {after}.)")

    def test_what_section_76_says(self):
        d, run, known = self.d, self.run781, read("r781/known_cases.json")
        ours, vowels, lists = d["e_and_i_o_and_u"], d["vowels"], d["known_lists"]
        place, new, met = run["table"], lists["HOLDs of R781 after new text"], lists["all answers together"]
        no_plain, (younger,) = ours["without the places before a plain vowel"], d["younger"]["e_and_i_o_and_u"].values()
        clear = [x["p"] for name, x in ours.items() if name.startswith("clear readings")]
        high = ", as high as Linear A's, of 100"
        self.holds(
            self.section(76), run["for_the_record"],
            "(on our words {five vowels:.2f} and {three vowels:.2f})".format(**d["tsirkas"]),
            "(p {:.4f}; number {} with all pairs of signs, {} without those seen before)".format(
                run["p"], *ours["all words"]["number"]),
            "({}; three with a doubtful sign): {} of {}, for *u* {} of {}.".format(
                ", ".join(name for name, _ in d["six_places"]), *(y for k in (3, 4) for y in (
                    sum(place[k][5:]), sum(place[k])))),
            f"Without these pairs of signs p is {ours['without the six places']['p']:.2f}, without the six words "
            f"{ours['without the six words']['p']:.2f}, and R775's vowels do not HOLD either "
            f"({vowels['without the six places']:.3f} and {vowels['without the six words']:.3f})",
            f"is number {max(no_plain['number'])} (p {no_plain['p']:.2f})",
            f"p is {ours['with the broken words']['p']:.2f} by our corpus, {younger['p']:.3f} by J. Younger's text",
            f"Of {new['true']} such results in known lists with five right vowels two rose so high",
            f"of {new['lucky']} lucky ones {new['lucky' + high]:.0f} in 100",
            f"give {min(clear):.3f} to {max(clear):.3f}, Haghia Triada {run['beside it']['Haghia Triada']['p']:.2f}, "
            f"the other places {run['beside it']['found only elsewhere']['p']:.3f}.",
            f"never met in {lists['lists']['together']} known lists with variants",
            "in {:.0f} to {:.0f} of 100 with five vowels and in {:.0f} or {:.0f} with signs for other syllables".format(
                *(met[x] for x in met if x != "mere variants")))
        self.assertEqual([met["mere variants"], round(new["true" + high] * new["true"] / 100)], [0, 2])
        self.assertIn("five vowels {}, mere variants {} to {}".format(*re.search(
            r"(\d+) of 100 lists with five vowels HOLD, (\d) to (\d) with variants", self.section(76)).groups()),
                      known["the last reader's count"]["in words"]["HOLD"])

    def test_what_the_readme_says(self):
        """The note on the side count without doubtful readings"""
        text, vowels = " ".join((FOLDER / "README.md").read_text(encoding="utf-8").split()), self.d["vowels"]
        self.holds(text, "`after_the_run.json`", "`six_places.tsv`", *(f"`{part}`" for part in self.d["by_language"]),
                   f"vowels: p {self.run_['beside_it']['without doubtful readings']['vowels']})",
                   f"Without the first p is {vowels['clear readings, the word of PR Za 1 left out']:.3f}, without all "
                   f"four {vowels['clear readings, all four left out']:.3f}", *self.a.MARKS)

    def test_no_word_in_a_is_named(self):
        """Which signs follow A-, I-, JA- at the beginning of a word is still to be counted: nothing here shows it"""
        for path in (self.a.OUT_JSON, self.a.OUT_RESULTS, FOLDER / "six_places.tsv", PROGRAM):
            self.assertNotRegex(path.read_text(encoding="utf-8"),
                                r"(?i)(?<![\w*-])(a|i|ja)-(\*\d|[djkmnpqrstwz]?[aeiou]\b)", path.name)

    def test_the_program_needs_nothing_else(self):
        """The standard library and numpy; no path of a machine, no line above 120 characters"""
        for path in (PROGRAM, Path(__file__)):
            text = path.read_text(encoding="utf-8")
            used = set(re.findall(r"^(?:import|from) (\w+)", text, re.M))
            self.assertLessEqual(used - {"numpy"}, set(sys.stdlib_module_names) | {"__future__"})
            self.assertLessEqual(max(map(len, text.split("\n"))), 120, path.name)
            self.assertNotRegex(text, r"\b[A-Z]:[/\\]\w")


if __name__ == "__main__":
    unittest.main()
