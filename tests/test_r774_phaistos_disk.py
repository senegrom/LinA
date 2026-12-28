"""R774: the value of 2018 over all ways to deal, the best fit on cases solved by trying all, what Davis did by rule,
the texts like the Disk, the readers, every label on its line, the sentences for every outcome, the whole run on made-up
languages with a disk in disguise, the refusals, and the registration held against the files and the known cases
(analysis/r774_phaistos_disk.py).

The ban: before the registered run nobody counts the Phaistos Disk against a list of Linear A, and nobody opens the
languages of half B. No test does either. The Disk is held against nothing but its own numbers and what B. Davis prints;
where the program needs a disk, it gets a text in a made-up language. Linear A's list is opened for its sizes alone.
Local lists are not needed, and numba is not used."""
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
import statistics
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "analysis" / "r774_phaistos_disk.py"
CORPUS = ROOT / "data" / "corpus_2026_12_25" / "linear_a_2026_12_25.json"
REPORT = ROOT / "reports" / "r774" / "phaistos_disk.json"
RESULTS = ROOT / "analysis" / "r774_phaistos_disk_results.txt"
NOT_RUN = """\
R774 -- TWO ARGUMENTS THAT THE PHAISTOS DISK IS IN LINEAR A'S LANGUAGE, TRIED ON KNOWN LANGUAGES (registered)

Not run yet. The design is registered in docs/R774_PHAISTOS_DISK_REGISTRATION.md; the known cases stand in
reports/r774/known_cases.json. The run on the languages of half B and on the Disk writes its result into this file.
"""
LOST = "\U0001076b"
MINUS = "\N{MINUS SIGN}"
# Davis 2026, table 50 (p. 27): the 115 pairs with the values found. In capitals those that are shaded there, which
# means "unattested ... in LA"
TABLE_50 = """
a-du a-ka a-re a-ri a-ru a-*301 i-se o-ka o-te u-na u-ta2 da-te de-ta di-mi DI-NU du-ko du-re ja-nu ja-pa ja-to ju-ti
ka-ku ka-mi ka-qa ka-re ka-ro ka-ru ka-sa ka-se ki-di ki-na ko-ja ku-ri ma-i ma-ju ma-ma MA-NI ma-pa ma-pi ma-ra mi-ja
mi-na mi-nu na-da na-nu na-qe na-ra2 na-ta na-ti ne-ti ni-su ni-ti nu-ra nu-re nu-si nu-te nu-ti nu-wi pa-na pa-ra PA-TU
pi-na qa-da QA-SU qe-tu qi-tu ra-o ra-ra RA-SU re-di re-ju re-pi RE-RE re-ta re-te re-tu re-za ri-ka ri-ni ri-te ro-su
ru-nu ru-te sa-ma sa-su sa-ta sa-*301 se-tu si-da su-ka su-pa su-te su-ti ta-u ta-qe ta-re ta2-qe te-mi TE-NA te-*301
ti-i ti-ju ti-ka ti-na ti-nu ti-ra ti-se ti-te tu-ja tu-nu tu-qa za-i *301-de *301-na *301-wa""".split()


def load(plain: bool = True):
    """The program, as a rule without numba"""
    with mock.patch.dict(os.environ, {"LINA_R774_PLAIN": "1"} if plain else {}):
        if not plain:
            os.environ.pop("LINA_R774_PLAIN", None)
        spec = importlib.util.spec_from_file_location("t774", PROGRAM)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["t774"] = mod
        spec.loader.exec_module(mod)
    return mod


def words(text: str) -> list:
    """'ab bc': words whose signs are letters"""
    return [tuple(w) for w in text.split()]


def numbers(m, world: tuple) -> dict:
    """What some jobs give on the made-up languages, small ones of every kind that draws random numbers"""
    (langs, disk, lists), n = world, {**m.SMALL, "lists": 1, "same": 2, "others": 1, "texts": 1, "values": 1}
    how, rng = {"runs": 1, "steps": 300}, lambda: random.Random(5)
    three = dict(list(langs.items())[:3])
    return json.loads(json.dumps({
        "like the disk": m.like_the_disk("one", three, disk, lists, n, {**how, "rewirings": 2}, 900, rng()),
        "names": m.bar_against("two", three, disk, lists, n, True, rng()),
        "names, like the disk": m.against_names("two", three, disk, lists, n, 900, rng()),
        "against the list": m.against_linear_a("two", three, disk, lists, n, how, rng()),
        "its own words": m.in_the_same(m.OWN, {}, three, disk, lists, 1, True, how, 900, rng()),
        "another freedom": m.other_freedom("two", three, disk, lists, 1, how, rng()),
        "in the middle": m.in_the_middle("two", three, disk, lists, 1, 1, how, 900, rng()),
        "how good": m.missed(lists, disk, 1, how, rng())}))


class PhaistosDisk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = m = load()
        cls.known = json.loads(m.KNOWN_JSON.read_text(encoding="utf-8"))
        cls.world = m.made_up_world()                     # languages, a disk in the language of the list, the lists
        cls.counted = m.Counted(say=lambda *_, **__: None)
        cls.report = m.run(*cls.world, cls.known, cls.counted, m.SMALL, m.SMALL_HOW, m.SMALL_WORK)

    def as_lines(self, some: str) -> str:
        return " ".join(some.split())

    # ------------------------------------------------------------------------------------------------ the value of 2018
    def test_the_value_over_all_ways_to_deal(self):
        """Against every way to deal the values, one by one: small sets of pairs, signs beside themselves too"""
        rng, seen = random.Random(1), collections.Counter()
        for n in (2, 3, 4, 5):
            every = list(itertools.product("abcde"[:n], repeat=2))
            for _ in range(25):
                pairs = set(rng.sample(every, rng.randint(1, len(every) - 1)))
                inside = set(rng.sample(every, rng.randint(1, len(every))))
                signs = sorted({s for p in pairs for s in p})
                hits = [sum((v[a], v[b]) in inside for a, b in pairs)
                        for v in (dict(zip(signs, p)) for p in itertools.permutations(signs))]
                spread = statistics.pstdev(hits)
                want = (hits[0] - statistics.mean(hits)) / spread if spread > 1e-9 else 0
                self.assertAlmostEqual(self.m.value(pairs, inside | {("x", "a")}), want, places=6)
                seen[spread > 1e-9] += 1
        self.assertGreater(seen[True], 60)

    def test_a_value_by_hand(self):
        """ab, bc and cc in a list that has ab, bc, ca and bb: 2 of 3 occur. Over the six ways to deal a, b, c the
        number is 2, 1, 0, 2, 3 and 0, so the mean is 4/3 and the variance 11/9: the value is 2 by the root of 11."""
        pairs, inside = set(words("ab bc cc")), set(words("ab bc ca bb"))
        hits = [sum((v[a], v[b]) in inside for a, b in pairs)
                for v in (dict(zip("abc", p)) for p in itertools.permutations("abc"))]
        self.assertEqual(hits, [2, 1, 0, 2, 3, 0])
        self.assertAlmostEqual(self.m.value(pairs, inside), 2 / math.sqrt(11))

    @unittest.skipUnless(Path(os.environ.get("LINA_DAVIS_TABLES") or "none").is_file(), "Davis's tables are not here")
    def test_the_published_values_of_2024(self):
        tables = json.loads(Path(os.environ["LINA_DAVIS_TABLES"]).read_text(encoding="utf-8"))["tables"]
        of = lambda k: {tuple(p) for p in tables[k]["pairs_ab"]}
        for text, listed, z in (("8.5", "8.4", 2.91), ("8.5", "8.3", 1.76), ("8.6", "8.7", 2.27), ("8.6", "8.8", -.42)):
            self.assertAlmostEqual(self.m.value(of(text), of(listed)), z, delta=.0051)

    # ---------------------------------------------------------------------------------------------------- the best fit
    def test_the_fit_finds_the_best(self):
        """Six signs, two of them given, and a list with seven values: against all 5 x 4 x 3 x 2 ways to give the others
        a value; and with leave to change one of the given ones"""
        m, rng = self.m, random.Random(3)
        for _ in range(12):
            text = words("".join(rng.choice("uvwxyz") if i % 4 else " " + rng.choice("uvwxyz") for i in range(24)))
            listed = m.Words(tuple(rng.choice("abcdefg") for _ in range(3)) for _ in range(9))
            pairs, signs = m.pairs_of(text), sorted({s for w in text for s in w})
            given = dict(zip(signs, listed.signs[:2]))
            best = collections.Counter()
            for values in itertools.permutations(listed.signs, len(signs)):
                v = dict(zip(signs, values))
                other = sum(v[s] != given[s] for s in given)
                for free in range(other, 2):
                    best[free] = max(best[free], m.occur(pairs, v, listed))
            for free in (0, 1):
                hits, found = m.fit(pairs, given, listed, "x", free, runs=4, steps=1800)
                self.assertEqual(hits, best[free])
                self.assertEqual((m.occur(pairs, found, listed), len(set(found.values()))), (hits, len(signs)))
                self.assertLessEqual(sum(found[s] != v for s, v in given.items()), free)

    def test_a_list_with_too_few_values(self):
        """More signs than values: the rest gets none, and nothing is counted for it."""
        m = self.m
        hits, found = m.fit(m.pairs_of(words("abc cde")), {"a": "k"}, m.Words(words("klm")), "x", runs=2, steps=600)
        self.assertEqual((hits, found["a"], sum(v[0] == "?" for v in found.values())), (2, "k", 2))

    @unittest.skipUnless(importlib.util.find_spec("numba"), "numba is not here")
    def test_numba_changes_no_number(self):
        plain, fast = self.m, load(False)
        self.assertEqual((plain.numba, fast.numba is None), (None, False))
        langs, disk, lists = self.world
        for m in (plain, fast):
            rng, pool = random.Random(5), m.Words(langs["one"]["text"])
            text = m.made_like(pool, disk, lists.ours, lists.ours, m.NOTHING, rng, work=3000)
            row = m.measured(text, lists.ours, lists.whole, "x", rewirings=2, runs=2, steps=3000)
            four = m.fit(text.pairs, text.shape, lists.ours, "y", 4, runs=2, steps=3000)
            if m is plain:
                want = text.words, row, four
            else:
                self.assertEqual((text.words, row, four), want)

    # ------------------------------------------------------------------------------------------ what Davis did, by rule
    def test_the_changes(self):
        """One exchange and one new value, tried against all of them; and the worst look-alike set free"""
        m, rng, freed = self.m, random.Random(8), 0
        for _ in range(12):
            listed = m.Words(tuple(rng.choice("abcdefghk") for _ in range(4)) for _ in range(6))
            shape = dict(zip("VWXYZ", rng.sample(listed.signs, 5)))
            text = m.Text([rng.choices("VWXYZ", k=4) for _ in range(4)] + [("V", "q")], shape, "VWXY", {}, {})
            pairs, best = text.among(shape), 0
            for two in [(), *itertools.combinations("VWXYZ", 2)]:
                now = {**shape, **{a: shape[b] for a, b in zip(two, two[::-1])}}
                rest = [s for s in "VWXYZ" if s not in two]
                for s, v in [("V", now["V"]), *itertools.product(rest, set(listed.signs) - {*shape.values()})]:
                    best = max(best, m.occur(pairs, {**now, s: v}, listed))
            got = m.changes(text, listed)
            with mock.patch.object(m, "max", lambda *x, **more: None if "default" in more else max(*x, **more),
                                   create=True):
                kept = m.changes(text, listed)                                     # the same before one is set free
            self.assertEqual((m.occur(pairs, kept, listed), len(kept), len(set(kept.values()))), (best, 5, 5))
            self.assertLessEqual(sum(kept[s] != shape[s] for s in kept), 3)
            self.assertEqual(got, {s: v for s, v in kept.items() if s in got})
            for s in kept.keys() - got.keys():
                freed += 1
                missing = lambda s: [m.occur([p], kept, listed) for p in pairs if s in p]
                share = {r: statistics.mean(missing(r)) for r in kept if missing(r)}
                self.assertEqual(share[s], min(share.values()))
                self.assertGreaterEqual(missing(s).count(0), 2)
        self.assertGreater(freed, 3)

    def test_the_steps_of_2026(self):
        """By hand: x can be c or d after A, which is a. More words have a c after an a, but only a d leaves y a value.
        And with the look-alikes' right values and a list that has the text's own words the steps find nearly all pairs,
        never more than the best fit does."""
        m, (langs, disk, lists) = self.m, self.world
        text, look = m.Text(words("AB Ax xy"), dict(A="a", B="b"), "AB", {}, {}), m.Words(words("ab ac aca ad de"))
        self.assertEqual((m.by_steps(text, look), m.by_steps(text, m.Words(words("ab ac aca ad ee")))), (3, 2))
        text = m.Text([[f"{s}!" for s in w] for w in list(lists.ours.words)[:40]], {}, (), {}, {})
        text.shape = {s: s[:-1] for s, _ in text.often.most_common(15)}
        steps, best = m.by_steps(text, lists.ours), m.changed(text, lists.ours, "x", runs=3, steps=30000)[0]
        self.assertGreater(steps, .8 * len(text.pairs))
        self.assertLessEqual(steps, best)

    def test_the_rewiring(self):
        """Every sign keeps the number of its partners after it and before it; the pairs are others."""
        m, disk = self.m, self.world[1]
        other = m.rewired(disk, random.Random(2))
        self.assertEqual((other.after, other.before, len(other.pairs)), (disk.after, disk.before, len(disk.pairs)))
        self.assertLess(len(other.pairs & disk.pairs), .6 * len(disk.pairs))
        self.assertEqual((other.shape, other.kept, other.words), (disk.shape, disk.kept, disk.words))
        self.assertEqual(disk.turned().pairs, {p[::-1] for p in disk.pairs})

    # ---------------------------------------------------------------------------------------------- the Disk by itself
    def test_the_text_of_the_disk(self):
        disk = self.m.the_disk()
        self.assertEqual([len(x) for x in (disk.words, set(disk.words), disk.often, disk.pairs)], [61, 53, 45, 115])
        self.assertEqual(sum(disk.often.values()), 241)
        self.assertEqual((len(disk.first), len(disk.shape), len(disk.kept), len(disk.nine), len(disk.solution)),
                         (14, 15, 14, 9, 45))
        self.assertEqual((len(disk.among(disk.first)), len(disk.among(disk.shape)), len(disk.among(disk.nine)),
                          len(disk.pairs) - len(disk.among(disk.kept))), (23, 25, 4, 93))
        places = [r["name"] for r in self.m.table(self.m.DISK_TSV) if r["kind"] == "word"]
        self.assertEqual(places, [f"A{i}" for i in range(1, 32)] + [f"B{i}" for i in range(1, 31)])
        self.assertEqual({k: disk.shape[k] for k in ("12", "38", "25", "45")},
                         {"12": "qe", "38": "ka", "25": "*86", "45": "ra2"})
        self.assertEqual({k: v for k, v in disk.kept.items() if disk.shape[k] != v},
                         {"12": "ka", "38": "qe", "25": "ta"})
        self.assertEqual(disk.shape.keys() - disk.kept.keys(), {"45"})
        self.assertEqual({k for k, v in disk.nine.items() if disk.shape.get(k) != v}, {"39"})
        self.assertEqual({k: disk.solution[k] for k in disk.kept}, disk.kept)
        self.assertEqual(self.m.LOST_PAIRS, (("ma", "ra2"), ("ti", "ra2")))
        self.assertLessEqual({*self.m.LOST_PAIRS}, {(disk.shape[a], disk.shape[b]) for a, b in disk.among(disk.first)})

    def test_the_published_solution(self):
        """By print alone, nothing is looked up in a list: with the 45 values that Davis has found the Disk's pairs are
        those of table 50; 7 of them are shaded there as not occurring, 5 of these outside the look-alikes kept."""
        disk = self.m.the_disk()
        mine = {p: "-".join(disk.solution[s] for s in p) for p in disk.pairs}
        self.assertEqual(sorted(mine.values()), sorted(x.lower() for x in TABLE_50))
        self.assertEqual(len(set(disk.solution.values())), 45)
        shaded = {x.lower() for x in TABLE_50 if x.isupper()}
        self.assertEqual(shaded, {"di-nu", "ma-ni", "pa-tu", "qa-su", "ra-su", "re-re", "te-na"})
        out = [name for p, name in mine.items() if not disk.kept.keys() >= set(p)]
        self.assertEqual((115 - len(shaded), len(out), len(out) - len(shaded & set(out))), (108, 93, 88))
        self.assertEqual((self.m.DAVIS_ALL, self.m.DAVIS_KEPT), (round(10800 / 115, 4), round(8800 / 93, 4)))

    # -------------------------------------------------------------------------------------------------- the known texts
    def test_texts_by_shape(self):
        """As many words of each length as on the Disk, in the order of the running text; the signs that stand for the
        look-alikes are signs of the text, about as many pairs among them, each in one"""
        m, rng, disk = self.m, random.Random(4), self.m.the_disk()
        running = self.world[0]["two"]["text"]
        size, length = collections.Counter(map(len, disk.words)), len(running)
        for _ in range(6):
            some = m.text_like(running, disk, rng)
            self.assertEqual(collections.Counter(map(len, some)), size)
            self.assertTrue(40 <= len({s for w in some for s in w}) <= 50 and 100 <= len(m.pairs_of(some)) <= 130)
            at, begin = 0, next(i for i in range(length) if running[i:i + 1] == some[:1])
            order = iter(running[begin:] + running[:begin] + running)
            self.assertTrue(all(w in order for w in some), "not in the order of the text")
            for look, allowed in ((disk.first, None), (disk.shape, self.world[2].ours.often)):
                role = m.stand_ins(some, disk, look, rng, allowed)
                if role:
                    at += 1
                    signs = set(role.values())
                    inner = [p for p in m.pairs_of(some) if signs >= set(p)]
                    self.assertEqual((role.keys(), len(signs)), (set(look), len(look)))
                    self.assertLessEqual(abs(len(inner) - len(disk.among(look))), 4)
                    self.assertEqual({s for p in inner for s in p}, signs)
                    self.assertTrue(allowed is None or signs <= allowed.keys())
            self.assertGreater(at, 0)
        for poor in (words("ab cd ef") * 30, words("ab"), []):                 # too few signs, too few words, no word
            self.assertIsNone(m.text_like(poor, disk, rng, 3))

    def test_lengths_that_are_not_there(self):
        """Words that a text lacks are made up by shorter ones, at the end by longer ones; never more than there are"""
        short_of = self.m.short_of
        self.assertEqual(short_of([5, 5, 4, 2], {5: 1, 4: 5, 3: 3, 2: 1}), {5: 1, 4: 2, 2: 1})
        self.assertEqual(short_of([2, 2, 2, 3], {2: 1, 3: 2, 4: 9}), {2: 1, 3: 2})
        self.assertEqual(short_of([2, 3, 4], {2: 9, 3: 9, 4: 9}), {2: 1, 3: 1, 4: 1})

    def test_the_frequency_of_the_stand_ins(self):
        """If every sign has a frequency of its own, the stand-ins have the ranks of the look-alikes."""
        m, rng = self.m, random.Random(6)
        signs = [chr(65 + i) for i in range(20)]
        disk = m.Text([[s] * (21 - i) for i, s in enumerate(signs)] + [[a, b] for a, b in zip(signs, signs[1:])],
                      {s: s for s in signs[2:9]}, signs[2:8], {}, {})
        text = [[s.lower() for s in w] for w in disk.words]
        self.assertEqual(m.stand_ins(text, disk, disk.shape, rng), {s: s.lower() for s in signs[2:9]})

    def test_texts_made_like_the_disk(self):
        """Different words of the pool, of the lengths of the Disk's different words; the look-alikes have nearly as
        many partners as on the Disk, much more nearly than in texts by shape; `off` counts it."""
        m, rng, disk, lists = self.m, random.Random(9), self.m.the_disk(), self.world[2]
        pool = m.Words(self.world[0]["three"]["text"])
        for kind, kept in ((m.RIGHT, False), (m.NOTHING, False), (m.RIGHT, True)):
            text = m.made_like(pool, disk, lists.ours, lists.ours, kind, rng, kept, 45000)
            self.assertEqual((len(set(text.words)), set(text.words) <= pool.words), (53, True))
            self.assertEqual(sorted(map(len, text.words)), sorted(map(len, set(disk.words))))
            by_hand = sum(abs(sum(p[i] == s for p in text.pairs) - sum(p[i] == k for p in disk.pairs))
                          for k, s in zip(disk.shape, text.shape) for i in (0, 1))
            self.assertEqual(m.off(text, disk), by_hand)
            self.assertLess(by_hand, 35)
            self.assertEqual([len(x) for x in (text.shape, text.first, text.kept, text.nine)], [15, 14, 14, 9])
            self.assertLessEqual(abs(len(text.among(text.shape)) - 25), 3)
            self.assertTrue(42 <= len(text.often) <= 48 and 110 <= len(text.pairs) <= 120)
            if kind == m.RIGHT:
                self.assertTrue(all(s == v for some in (text.shape, text.kept, text.nine) for s, v in some.items()))
            else:
                self.assertEqual(list(text.shape.values()), list(disk.shape.values()))
                self.assertEqual(sorted(text.nine.values()), sorted(disk.nine.values()))

    def test_words_by_lot_with_the_repeats_of_the_disk(self):
        m, disk = self.m, self.m.the_disk()
        some = m.words_like(self.world[2].ours.words, disk, {}, random.Random(4), close=False, work=9000)
        self.assertTrue(40 <= len({s for w in some for s in w}) <= 50 and 100 <= len(m.pairs_of(some)) <= 130)
        text, times = m.with_repeats(some, disk), lambda words: sorted((len(w), k) for w, k in collections.Counter(
            words).items())
        self.assertEqual((len(some), len(set(some)), len(text), set(text)), (53, 53, 61, set(some)))
        self.assertEqual(times(text), times(disk.words))

    def test_right_roles_go_by_the_partners_in_the_list(self):
        m, rng = self.m, random.Random(1)
        listed = m.Words(words("ab ac ad ae bc bd cd de"))                       # after a: 4, b: 2, c: 1, d: 1, e: 0
        disk = m.Text([("1", "2"), ("2", "3")], {"1": "x", "2": "y"}, "12", {}, {})
        pool = m.Words(itertools.product("abcde", repeat=2))
        for _ in range(5):
            with mock.patch.object(rng, "random", return_value=0):
                self.assertEqual(m.roles(pool, disk, disk.shape, rng, listed, {"1": (4, 0), "2": (0, 2)}),
                                 {"1": "a", "2": "e"})

    # ------------------------------------------------------------------------------------- the measures of one text
    def test_letters_and_words(self):
        m = self.m
        # ka-ka has k twice, a twice; the list k, a, t, i once each: |2 - 1| + |2 - 1| + 1 + 1 of 4 letters
        self.assertEqual(m.apart([("ka", "ka")], [("ka", "ti")]), 1)
        self.assertEqual(m.apart([("ka", "ti", "*301", "ra2")], [("ka", "ti")]), 0)             # these have no letters
        self.assertAlmostEqual(m.apart([("a", "ka")], [("a", "ka"), ("ka", "a", "a", "ka")]), 0)     # a longer list
        listed = m.Words([("ka", "pa", "ti", "no"), ("ru", "to")])
        self.assertEqual(m.alike([("pa", "ti", "no", "a"), ("pa", "ti", "ru"), ("ru", "to")], listed), 1)

    def test_the_measures(self):
        """Each by another way on the made-up disk"""
        m, (langs, disk, lists) = self.m, self.world
        row = self.counted.done["the text itself, 0"]
        self.assertEqual(row[m.BAR], round(m.bar(disk, lists.ours), 4))
        turned = {(disk.shape[b], disk.shape[a]) for a, b in disk.pairs if {a, b} <= disk.first}
        self.assertEqual(row[m.BAR_TURNED], round(m.value(turned, lists.ours.pairs), 4))
        again = m.measured(disk, lists.ours, lists.whole, "the text 0", [k for k in m.MEASURES if k != m.REWIRED],
                           **m.SMALL_HOW)
        self.assertEqual({k: again[k] for k in row}, row)
        among = m.occur(disk.among(disk.shape), disk.shape, lists.ours)
        hits = m.fit(disk.pairs, disk.shape, lists.ours, "the text 0 shapes", runs=2, steps=3000)[0]
        self.assertAlmostEqual(row[m.SHAPES], 100 * (hits - among) / (len(disk.pairs) - len(disk.among(disk.shape))), 3)
        self.assertEqual(m.occurring(m.Text(words("ab bc"), {}, (), {}, {}), m.Words(words("ab cb"))), 50)
        read = [(disk.shape[a], disk.shape[b]) for a, b in disk.among(disk.first)]
        lost = next(p for p in read if p not in lists.ours.pairs)
        with mock.patch.object(m, "LOST_PAIRS", (lost,)):                                    # nothing is counted anew
            found = m.count_the_disk(disk, lists, self.counted, m.SMALL, m.SMALL_HOW)["on each list"]
        self.assertEqual(found[m.WITH_LOST]["occur"], found[m.OURS]["occur"] + 1)

    # ------------------------------------------------------------------------------------------------ Linear A's words
    def test_the_reader_of_linear_a(self):
        for token, glyphs, pieces, complete in (
                ("KU-RO", "ab", ["ku-ro"], True), ("QA-RA\u2082-WA", "abc", ["qa-ra2-wa"], True),
                ("*21F-TU-NE", "abc", ["qi-tu-ne"], True), ("KA-[?]-RA", f"a{LOST}b", [], False),
                ("KA-PA-[?]-RA-ME", f"ab{LOST}cd", ["ka-pa", "ra-me"], False),
                ("]KU-RO", f"{LOST}ab", ["ku-ro"], False), ("KA-PA[", f"ab{LOST}", ["ka-pa"], False),
                ("KA-PA-RA-ME", f"ab{LOST}cd", ["ka-pa", "ra-me"], False), ("KA-PA?-RA-ME", "abcd", ["ra-me"], False),
                ("VIN-MI-RA", "abc", ["mi-ra"], False), ("KA-PA-VS", "abc", ["ka-pa"], False),
                ("KA-*304+PA-DA-KU", "abcd", ["da-ku"], False), ("KA-PA-RA", f"a{LOST}", [], False),
                ("KA-PA-RA", "ab", ["ka-pa-ra"], True)):
            some, whole = self.m.unbroken(token, glyphs)
            self.assertEqual((["-".join(w) for w in some], whole), (pieces, complete), token)

    def test_the_size_of_linear_as_list(self):
        """Sizes alone; the registration has the same."""
        pieces, complete = self.m.linear_a(json.loads(CORPUS.read_text(encoding="utf-8")))
        listed, said = self.m.Words(pieces), self.known["lists"]["Linear A"]
        self.assertEqual({"words": len(pieces), "pairs": len(listed.pairs), "signs": len(listed.signs),
                          "whole words": len(complete)}, said)
        self.assertTrue(complete < pieces and all(2 <= len(w) <= 10 for w in pieces))

    def test_the_reader_of_youngers_pages(self):
        page = ("<P>HT 1 a.1 <B>KU-RO</B> 10<BR>A Text on PA-I-TO by the editor<BR>.2 QA-RA<sub>2</sub>-WA \x95 "
                "KA-*47[-DI<BR>vest. TA-NA-\u2022-TI-RI<TD>*301-NA</TD>").encode("cp1252", "xmlcharrefreplace")
        with tempfile.TemporaryDirectory() as folder:
            for name in self.m.YOUNGER_PAGES:
                (Path(folder) / name).write_bytes(page)
            self.assertEqual({"-".join(w) for w in self.m.younger(Path(folder))},
                             {"ku-ro", "qa-ra2-wa", "ka-*47", "ta-na", "ti-ri", "*301-na"})

    # -------------------------------------------------------------------------------------- the languages and the lists
    def test_the_table_of_languages(self):
        rows = self.m.table(self.m.LANGUAGES_TSV)
        names = [r["language"] for r in rows]
        self.assertEqual((names, len(names)), (sorted(names), 57))
        self.assertEqual([r["half"] for r in rows], ["AB"[i % 2] for i in range(57)])
        half = {r["language"]: r["half"] for r in rows}
        self.assertEqual({r["language"]: r["twin"] for r in rows if r["twin"] != "-"},
                         {"Kirundi": "Kinyarwanda", "Spanish": "Portuguese", "Tswana": "Sotho"})
        self.assertTrue(all(half[r["twin"]] == "A" and r["half"] == "B" for r in rows if r["twin"] != "-"))

    def test_the_spelling(self):
        for word, code, want in (
                ("rights", "eng", "ri-ka-so"), ("children", "eng", "zi-ri-de"), ("Jugend", "deu", "ju-ke"),
                ("dich", "deu", "di"), ("jour", "fra", "so-u"), ("hijo", "spa", "i-ko"),
                ("\u00e5r", "dan", "a"), ("\u00feing", "isl", "ti"), ("article1", "eng", "")):
            got = "-".join(self.m.spelled(word, code))
            self.assertRegex(got, r"^([djkmnpqrstwz]?[aeiou](-|$))*$", word)
            if word in ("dich", "article1", "\u00e5r", "hijo", "jour"):
                self.assertEqual(got, want, word)

    def local_files(self, folder: Path) -> dict:
        """Small local lists with languages of half A alone in them: the others are missing on purpose"""
        rows, lists = self.m.table(self.m.LANGUAGES_TSV), {"persons": {}, "places": {}, "mixtures": {}}
        for r in (r for r in rows if r["half"] == "A"):
            for kind in ("persons", "places"):
                if r[kind] != "-":
                    lists[kind][r[kind]] = {"words": ["ka-pa", "ti", "ka-pa", "-".join(["na"] * 9)]}
            if not r["text"].endswith(".txt"):
                lists["mixtures"][r["text"]] = {"text": ["a-na", "ti-ri-po", "a-na"]}
        for kind, some in lists.items():
            (folder / f"{kind}.json").write_text(json.dumps(some), encoding="utf-8")
        with zipfile.ZipFile(folder / "udhr_txt.zip", "w") as z:
            for r in rows:
                if r["half"] == "A" and r["text"].endswith(".txt"):
                    z.writestr(r["text"], "Head of the file\n---\n\u201cTiripo, ana 1948 ana\u2013tiri\u201d")
        return {"LINA_R770_LISTS": str(folder), "LINA_R774_DECLARATION": str(folder)}

    def test_the_known_languages(self):
        m = self.m
        with tempfile.TemporaryDirectory() as name:
            with mock.patch.dict(os.environ, self.local_files(Path(name))):
                langs = m.known_languages("A")
                self.assertEqual((len(langs), langs["Danish"]["text"]), (29, words_("ti-ri-po a-na a-na ti-ri")))
                self.assertEqual((langs["Swahili"]["text"], langs["Greek"]["persons"]),
                                 (words_("a-na ti-ri-po a-na"), words_("ka-pa ka-pa")))
                self.assertFalse(any(d["twin"] for d in langs.values()))
                with self.assertRaisesRegex(SystemExit, "opens the languages of half B.*nothing was counted"):
                    m.known_languages("B")

    def test_what_is_missing_is_named(self):
        with mock.patch.dict(os.environ, {k: "" for k in set(self.m.LOCAL.values())}):
            for argv in (["--known-case"], ["--known-case", "--minutes", "1"]):
                with self.assertRaisesRegex(SystemExit, r"local files are missing.*persons\.json \(LINA_R770_LISTS\).*"
                                                        r"udhr_txt\.zip \(LINA_R774_DECLARATION\).*Nothing was "
                                                        r"counted"):
                    self.m.main(argv)

    def test_lists_as_long_as_linear_as(self):
        m, rng, lists = self.m, random.Random(2), self.world[2]
        langs = self.world[0]
        both = {"persons": langs["one"]["persons"] + langs["two"]["persons"],
                "places": [("X", *w[1:]) for w in langs["three"]["persons"] + langs["four"]["persons"]]}
        some, had = m.names_like(both, lists, rng)
        self.assertEqual((collections.Counter(map(len, some)), had, len(set(some))), (lists.size, 1, len(some)))
        places = sum(w[0] == "X" for w in some)
        self.assertAlmostEqual(places / len(some), .5, delta=.02)
        few, had = m.names_like({"persons": words("ab cd abc"), "places": []}, lists, rng)
        self.assertEqual(sorted(few), sorted(words("ab cd abc")))
        self.assertAlmostEqual(had, 4 / lists.neighbours)
        tablets = [langs["three"]["persons"][i:i + 5] for i in range(0, 1500, 5)]
        listed = m.tablets_like(tablets, lists, rng)
        pairs = sum(len(w) - 1 for w in listed)
        self.assertTrue(lists.neighbours <= pairs < lists.neighbours + 40)
        whole = [t for t in tablets if set(t) <= set(listed)]
        self.assertGreaterEqual(5 * len(whole), len(listed))

    # -------------------------------------------------------------------------------------------- the rates, the labels
    @staticmethod
    def names(same: dict, others: dict) -> tuple:
        """(values against names, languages): in language y, `same[y]` of ten texts in y reach 2 and `others[y]` of ten
        in every other language; every language a family of its own"""
        ten = lambda k: [2.0] * k + [1.9999] * (10 - k)
        return ({y: {"as it is": {x: ten(same[y] if x == y else others[y]) for x in same}, "occurring": {y: [50.0]}}
                 for y in same}, {x: {"family": x, "twin": x == "a"} for x in same})

    def test_the_first_label_on_its_lines(self):
        m = self.m
        for same, others, want in ((dict(a=6, b=6, c=6), dict(a=4, b=4, c=4), m.TELLS),             # exactly 1.5 times
                                   (dict(a=6, b=6, c=5), dict(a=4, b=4, c=4), m.TELLS_NOT),
                                   (dict(a=6, b=6, c=6), dict(a=4, b=4, c=5), m.TELLS_NOT),
                                   (dict(a=9, b=9, c=0), dict(a=1, b=1, c=1), m.TELLS_NOT),       # all c: 0 against 1
                                   (dict(a=3, b=3, c=3), dict(a=0, b=0, c=0), m.TELLS),
                                   (dict(a=0, b=0, c=0), dict(a=0, b=0, c=0), m.TELLS_NOT),
                                   (dict(a=1, b=1, c=1), dict(a=5, b=5, c=5), m.TELLS_NOT)):
            names, langs = self.names(same, others)
            got = m.bar_decides(names, langs)
            self.assertEqual(got["label"], want, (same, others))
            self.assertAlmostEqual(got["same"], 10 * statistics.mean(same.values()))
            self.assertAlmostEqual(got["others"], 10 * statistics.mean(others.values()))
            self.assertAlmostEqual(got["without twins"][0], 10 * (same["b"] + same["c"]) / 2)
        self.assertEqual((m.HIGH, m.OFTEN, m.FEW), (2, 1.5, 5))
        self.assertEqual(m.LABELS, ("TELLS", "DOES_NOT_TELL", "ADDS", "ADDS_LITTLE"))

    def test_families_are_kept_apart(self):
        """A text in another language of the family of the list counts neither as the same nor as another."""
        names, langs = self.names(dict(a=8, b=8, c=8), dict(a=2, b=2, c=2))
        names["a"]["as it is"]["b"] = [2.0] * 10
        langs["b"]["family"] = "a"
        got = self.m.bar_decides(names, langs)
        self.assertEqual((round(got["same"], 6), round(got["others"], 6), round(got["family"], 6)), (80, 20, 60))

    def test_the_second_label_on_its_lines(self):
        """At most 5 of 100, for both kinds of values, every language with the same weight"""
        m = self.m
        hit, miss = {m.KEPT: m.DAVIS_KEPT, m.ALL: m.DAVIS_ALL}, {m.KEPT: m.DAVIS_KEPT - .001, m.ALL: 0}
        rows = lambda k, n: [hit] * k + [miss] * (n - k)
        for right, nothing, want in ((1, 1, m.ADDS), (1, 0, m.ADDS), (2, 0, m.ADDS_LITTLE), (0, 2, m.ADDS_LITTLE)):
            against = {x: {m.RIGHT: rows(right, 20), m.NOTHING: rows(nothing, 20)} for x in "ab"}
            got = m.fit_decides(against, {"a": {"twin": True}, "b": {}})
            self.assertEqual(got["label"], want)
            self.assertAlmostEqual(got[f"outside, {m.RIGHT}"]["reach"], 5 * right)
            self.assertAlmostEqual(got[f"all, {m.NOTHING}"]["without twins"], 5 * nothing)
        uneven = {x: {m.RIGHT: rows(k, n), m.NOTHING: rows(0, n)} for x, k, n in (("a", 1, 2), ("b", 0, 50))}
        self.assertAlmostEqual(m.fit_decides(uneven, {"a": {}, "b": {}})[f"outside, {m.RIGHT}"]["reach"], 25)

    def test_where_a_value_lies(self):
        """By hand: 40 texts in another language with the values 0, .1, ... 3.9; those in the same language 1 higher"""
        m = self.m
        like = {"x": {m.RIGHT: [{m.BAR: i / 10} for i in range(40)], m.NOTHING: [{m.BAR: 0.0}] * 40}}
        known = {"yardstick": {w: {m.BAR: [0, 1]} for w in m.SAME},
                 "same language": {w: {m.BAR: [1 + i / 10 for i in range(40)]} for w in m.SAME}}
        got = m.standing(m.BAR, 2, like, {"x": [2.0, 9.0]}, known)
        self.assertEqual({k: round(v, 6) for k, v in got["reach"].items()}, {
            m.RIGHT: 50, m.NOTHING: 0, m.NAMES: 100, **{w: 75 for w in m.SAME}})
        # 1.75 to 2.25 holds 1.8 to 2.2: five of forty in both; and one of the two texts against names
        self.assertEqual({k: round(v, 6) for k, v in got["times"].items()}, {m.NAMES: 4, **{w: 1 for w in m.SAME}})
        # none of the forty whose values mean nothing is there: as if half a text were, 1.25 of 100
        self.assertEqual({k: round(v, 6) for k, v in got["times, nothing"].items()}, {m.NAMES: 40, **{
            w: 10 for w in m.SAME}})
        low, high = (m.standing(m.BAR, v, like, {}, known)["times"][m.OWN] for v in (-7, 70))
        self.assertEqual((low, round(high, 6)), (0, round(5 / 4, 6)))             # taken at the edges, 0.1 and 3.8

    def test_measures_are_taken_from_the_others_on_the_same_list(self):
        """All pairs: a text in the same language whose list gives 10 more to everybody stands as high as one without"""
        m = self.m
        like = {"x": {m.RIGHT: [{m.ALL: 80 + i} for i in range(9)], m.NOTHING: [{m.ALL: 70}]}}
        spread = statistics.pstdev(range(9))
        known = {"yardstick": {w: {m.ALL: [94, spread]} for w in m.SAME},
                 "same language": {w: {m.ALL: [90, 94, 98]} for w in m.SAME}}
        got = m.standing(m.ALL, 84, like, {}, known)
        self.assertEqual({k: round(v, 3) for k, v in got["reach"].items()},
                         {m.RIGHT: 55.556, m.NOTHING: 0, **{w: 66.667 for w in m.SAME}})

    # --------------------------------------------------------------------------------------------------- the sentences
    def outcomes(self):
        """(label of the first, form, label of the second, outcome, the disk's numbers): all of them, with common and
        with extreme numbers"""
        m = self.m
        for first, second, (low, high), (same, others), few, z in itertools.product(
                (m.TELLS, m.TELLS_NOT), (m.ADDS, m.ADDS_LITTLE),
                ((1.5, 4.94), (.667, 1.5), (0, .4), (.3, 1.2), (0, .01)), ((36.4, 15.2), (100, 0), (.3, 0)),
                ((0, 0), (.2, 4.6), (15.2, 30.4), (99.7, 100)), (1.5234, -.3, 1.99999, 0, 12.3)):
            reach = lambda a: {"reach": a}
            out = {"languages": 28, "first": {"label": first, "same": same, "others": others, "texts": 26,
                                              "by language": dict.fromkeys(range(20))},
                   "second": {"label": second, f"outside, {m.RIGHT}": reach(few[1]),
                              f"outside, {m.NOTHING}": reach(few[0])},
                   "occurring": {"mean": 57.3}, "beside": {m.BAR: {"times": {m.OWN: high, m.KNOSSOS: low}},
                                                           m.KEPT: {"reach": {m.RIGHT: 73.4, m.NOTHING: (
                                                               .4 if few[1] < 5 else 71.2)}}}}
            yield first, m.form(out["first"], {"a": low, "b": high}), second, out, {m.BAR: z}

    def test_every_sentence_is_plain_prose(self):
        """All that the program can write: no word of the program, no gap, no pronoun of gender, not too long; what
        speaks for the claim comes first"""
        m, seen, longest = self.m, set(), collections.Counter()
        for first, form, second, out, own in self.outcomes():
            seen.add((first, form, second))
            for texts, most in ((m.LONG, 150), (m.SHORT, 45)):
                some = m.said(texts, out, own, self.known)
                longest[most] = max(longest[most], len(some.split()))
                self.assertNotRegex(some, r"[A-Z]{2,}|_|[{}<>\[\]]|  |\.\.|\bnan\b|\binf\b|None")
                self.assertNotRegex(some.lower(), r"\b(he|she|his|her|hers|him|himself|herself)\b|\u2014")
                self.assertTrue(some.startswith("B. Davis (2018, 2026)") and some.endswith("."))
                self.assertEqual(some.count("(R774)"), 1)
                self.assertIn("without claiming proof, that the Phaistos Disk is in Linear A's language." if most == 150
                              else "that the Phaistos Disk is probably in Linear A's language.", some[:150])
        self.assertLessEqual(longest[150], 150)
        self.assertLessEqual(longest[45], 45)
        self.assertEqual({(f, w) for f, w, _ in seen}, {
            (m.TELLS, m.FOR), (m.TELLS, m.NEITHER), (m.TELLS, m.AGAINST), (m.TELLS_NOT, m.TELLS_NOT)})
        self.assertEqual({(f, s) for f, _, s in seen},
                         set(itertools.product((m.TELLS, m.TELLS_NOT), (m.ADDS, m.ADDS_LITTLE))))

    def test_the_words_go_by_the_outcome(self):
        """No text says more than its labels and its numbers do"""
        m = self.m
        for first, form, second, out, own in self.outcomes():
            some, short = (m.said(texts, out, own, self.known) for texts in (m.LONG, m.SHORT))
            low, high = out["beside"][m.BAR]["times"][m.KNOSSOS], out["beside"][m.BAR]["times"][m.OWN]
            self.assertEqual("speaks for one language" in some, first == m.TELLS and low >= 1.5)
            self.assertEqual("speaks for this" in short, first == m.TELLS and low >= 1.5)
            self.assertEqual("rather against" in some, first == m.TELLS and high <= 2 / 3)
            self.assertEqual("rather against" in short, first == m.TELLS and high <= 2 / 3)
            self.assertEqual("decides nothing" in some, form in (m.NEITHER, m.TELLS_NOT))
            self.assertEqual("can tell" in some, first == m.TELLS)
            self.assertEqual("with signs rightly matched, such a value comes" in some, first == m.TELLS)
            self.assertEqual("hardly tells" in some and "hardly tells" in short, first == m.TELLS_NOT)
            self.assertEqual("a computer finds for few texts in other languages" in some, second == m.ADDS)
            self.assertEqual("few texts in other languages reach" in short, second == m.ADDS)
            self.assertEqual("come from fitting" in some and "come from fitting" in short, second == m.ADDS_LITTLE)
            self.assertIn("% of the pairs occur in such lists." if second == m.ADDS_LITTLE else
                          "% of the pairs occur, not the 94% of 2026.", some)
            self.assertEqual("It may still be one language." in some, form != m.FOR)
            self.assertEqual("It remains possible." in short, form != m.FOR and second != m.ADDS)

    def test_the_numbers_of_the_sentences(self):
        m = self.m
        out, own = next((o, d) for f, w, s, o, d in self.outcomes() if w == m.NEITHER and s == m.ADDS_LITTLE and
                        o["first"]["same"] == 36.4 and o["second"][f"outside, {m.RIGHT}"]["reach"] == 30.4)
        rows = {r["case"]: r for r in self.known["texts"]}
        shares = [57.3] + [rows[f"by shape, {case}"]["occurring"]["mean"] for case in m.SAME_BY_SHAPE]
        text = m.said(m.LONG, out, own, self.known)
        for phrase in ("On 20 to 26 known languages", "36 of 100 texts reach its bar, 2,", ", 15 against others.",
                       "the Disk has 1.52 (2.2 in 2018)", "such a value comes 0.7 to 1.5 times as often",
                       f"only {min(shares):.0f} to {max(shares):.0f}% of the pairs",
                       "finds for 15 to 30 of 100 texts in other languages;",
                       "finds for the Disk, for 71 to 73 of 100 made like it."):
            self.assertIn(phrase, text)
        self.assertEqual([m.shown(z) for z in (1.5234, 1.99999, 2, -.3, -.001, 12)],
                         ["1.52", "1.99999", "2.00", f"{MINUS}0.30", "0.00", "12.00"])
        self.assertEqual([m.whole(x) for x in (0, .2, .5, 1.4, 99.4)],
                         ["none", "under 1", "under 1", "1", "99"])
        self.assertEqual((m.between(3.1, 3.4), m.between(3, 4), m.between(.01, .3, m.tenth)),
                         ("3", "3 to 4", "under 0.1 to 0.3"))

    def test_the_words_of_the_report(self):
        """The words beside each value of 2018 in the report are those of the sentences"""
        m = self.m
        self.assertEqual({k: f" That {v}." for k, v in m.IN_WORDS.items() if k != m.TELLS_NOT}, {
            k: m.LONG[k] for k in (m.FOR, m.NEITHER, m.AGAINST)})
        self.assertTrue(m.LONG[m.TELLS_NOT].endswith(f", {m.IN_WORDS[m.TELLS_NOT]}."))

    def test_the_sentence_on_the_steps(self):
        """ABOVE only if no text of any kind does as well on its own kind of list, and none of half A came as far"""
        m, known = self.m, self.known
        top = max(known["by steps"][kind]["highest"] for kind in (m.RIGHT, m.NOTHING))
        among = ("{}% of the Disk's pairs occur in Linear A; of 100 texts made like it, {} in other languages and {} "
                 "in the language of their list do as well.")
        above = ("% of the Disk's pairs occur in Linear A; none of 900 known texts made like it does as well on its "
                 "list, in the same language or another, so no known case tells what this means.")
        for share, others, same, want in (
                (top + .1, (0, 0), (0, 0, 0), f"{top + .1:.0f}{above}"), (100, (0, 0), (0, 0, 0), f"100{above}"),
                (top, (0, 0), (0, 0, 0), among.format(f"{top:.0f}", "none", "none")),             # one came as far
                (93.913, (0, 0), (0, 1.25, 0), among.format(94, "none", "none to 1")),
                (93.913, (.4, 0), (0, 0, 0), among.format(94, "none to under 1", "none")),
                (86.1, (52.4, 45.2), (62.5, 66.2, 82.5), among.format(86, "45 to 52", "62 to 82")),
                (60, (100, 100), (100, 100, 100), among.format(60, 100, 100))):
            reach = dict(zip((m.RIGHT, m.NOTHING, *m.SAME), (*others, *same)))
            out = {"beside": {m.BY_STEPS: {"reach": reach}}, "texts by steps": 900}
            some = m.said_of_the_steps(out, {m.BY_STEPS: share}, known)
            self.assertEqual(some, "With Davis's steps of 2026, imitated by rule, " + want)
            self.assertLessEqual(len(some.split()), 45)

    # --------------------------------------------------------------------------------- the whole run, made-up languages
    def test_the_made_up_run(self):
        """A disk in the language of the list has a value of 2 or more, one in another language not; the first test
        tells the made-up languages apart; the labels are those of the rates"""
        m, d = self.m, self.report
        self.assertEqual((d["first"]["label"], d["languages"], d["first"]["lists"]), (m.TELLS, 5, 5))
        self.assertGreaterEqual(d["the_disk"][m.BAR], 2)
        self.assertEqual(m.conclude(d, d["the_disk"], self.known, self.world[0]), {k: d[k] for k in (
            "languages", "first", "second", "occurring", "beside", "second, made like", "words on each list",
            "texts by steps", "sentence", "in_the_paper", "on_the_steps")})
        by_rule = [r for v in d["like"].values() for k in v for r in v[k] if m.BY_STEPS in r]
        self.assertEqual(d["texts by steps"], len(by_rule) + sum(x["texts"] for x in self.known["by steps"].values()))
        self.assertEqual(d["words on each list"].keys(), d["the_disk"]["on each list"].keys())
        self.assertEqual(d["words on each list"][m.OURS], m.form(d["first"], d["beside"][m.BAR]["times"]))
        for name, x in d["the_disk"]["on each list"].items():
            times = m.standing(m.BAR, x["value"], d["like"], d["same"], self.known)["times"]
            self.assertEqual(d["words on each list"][name], m.form(d["first"], times))
        other = {**d["the_disk"], "on each list": {"high": {"value": 9.0}, "low": {"value": -9.0}}}
        got = m.conclude(d, other, self.known, self.world[0])["words on each list"]
        self.assertEqual((got["low"], got["high"] != got["low"]), (m.AGAINST, True))
        langs, other, lists = m.made_up_world(False)
        self.assertLess(m.bar(other, lists.ours), 2)
        for y, ways in d["names"].items():                    # two lists, six texts each in its language, two in others
            self.assertTrue(all(0 < len(v) <= (12 if x == y else 4) for x, v in ways["as it is"].items()))
        self.assertEqual({len(v[k]) for v in d["like"].values() for k in v}, {m.SMALL["values"]})
        for rows in (v[k] for v in d["like"].values() for k in v):       # all measures of the first text of each kind
            self.assertLessEqual({*m.MEASURES}, rows[0].keys())
            self.assertEqual(rows[1].keys(), {m.BAR, m.BAR_TURNED, "off"})

    def test_the_report_in_words(self):
        """Every number of the made-up disk stands in it, the labels before the Disk, the Disk without a label"""
        m, d = self.m, self.report
        lines = m.results_lines(d, self.known)
        text = "\n".join(lines)
        self.assertEqual(lines[0], NOT_RUN.split("\n")[0])
        self.assertEqual((lines[lines.index("THE SENTENCE") + 1], lines[lines.index("IN THE PAPER") + 1]),
                         (d["sentence"], d["in_the_paper"]))
        self.assertEqual(lines[lines.index("ON THE STEPS, beside it") + 1], d["on_the_steps"])
        for name, form in d["words on each list"].items():
            self.assertEqual(sum(x.startswith(f"   value of 2018, {name}: ") and x.endswith(
                f"; by the rule for the words: {m.IN_WORDS[form]})") for x in lines), 1, name)
        both = " | {} times; {} times".format(*(m.between(*m.span(d["beside"][m.BAR][k]), m.tenth) for k in (
            "times", "times, nothing")))
        self.assertIn(both, lines[next(i for i, x in enumerate(lines) if x.startswith(f"   {m.BAR}: ")) + 1])
        for name in m.MEASURES:
            self.assertEqual(sum(x.startswith(f"   {name}: ") for x in lines), 1, name)
        after = text[text.index("THE DISK, beside the two labels and without one"):]
        for name in m.LABELS:
            self.assertNotRegex(after, rf"\b{name}\b")
            told = name in (d["first"]["label"], d["second"]["label"])
            self.assertEqual(len(re.findall(rf": {name}\n", text)), int(told))
        half = m.results_lines({**d, "the_disk": None}, self.known)
        later = [x for x in lines if not x.startswith("   Of texts made like the Disk 88 of the 93: ")]
        self.assertEqual((len(lines) - len(later), half[:-1]), (1, later[:len(half) - 1]))
        self.assertEqual(half[-1], "The labels stand. The Disk itself has not been counted yet.")
        self.assertNotRegex(text, r"\bnan\b|\binf\b|None")

    def test_the_same_numbers_in_every_process(self):
        """Python goes through a set of words in another order in every process; no number may hang on that"""
        env = {**os.environ, "PYTHONHASHSEED": "2" if os.environ.get("PYTHONHASHSEED") == "1" else "1"}
        there = subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, "--numbers"], env=env, check=True,
                               capture_output=True, encoding="utf-8")
        here = numbers(self.m, self.world)
        self.assertEqual({k: v for k, v in json.loads(there.stdout).items() if v != here[k]}, {})
        self.assertFalse([k for k, v in here.items() if not v])

    def test_the_self_test(self):
        with contextlib.redirect_stdout(io.StringIO()) as out, mock.patch.object(
                self.m, "run", return_value=self.report):
            self.assertTrue(self.m.selftest(), out.getvalue())
            with mock.patch.object(self.m, "value", return_value=.5):
                self.assertFalse(self.m.selftest())

    def test_a_stopped_count_goes_on(self):
        """Jobs in a file: the same numbers whatever the order and wherever it stopped; no job twice"""
        m, times = self.m, collections.Counter()

        def job(name, rng):
            times[name] += 1
            return [name, rng.random()]

        with tempfile.TemporaryDirectory() as folder:
            path, say = Path(folder) / "so_far.json", lambda *_, **__: None
            one = m.Counted(path, say=say)
            first = [one(x, job, x) for x in "abc"]
            self.assertEqual(len({number for _, number in first}), 3)                 # every job has numbers of its own
            two = m.Counted(path, 0.0000001, say)
            self.assertEqual([two(x, job, x) for x in "cba"], first[::-1])
            with self.assertRaisesRegex(SystemExit, "the time is over; the same command goes on from here"):
                two("d", job, "d")
            self.assertEqual((m.Counted(say=say)("b", job, "b"), dict(times)), (first[1], dict(a=1, b=2, c=1)))

    def registered_on_made_up_files(self, folder: Path):
        """The registered run as it is, but for the languages, the disk, the lists and the sizes"""
        m, run, (langs, disk, lists) = self.m, self.m.run, self.world
        asked = mock.Mock(side_effect=lambda half, registered=False: langs if (half, registered) == ("B", True) else 0)
        size, how = {"lists": 1, "same": 4, "values": 1, "rewired": 2}, {"runs": 1, "steps": 1200, "rewirings": 1}
        small = lambda *a, **more: run(*a, **{"n": {**m.SMALL, **size}, "how": how, "work": 1500, **more})
        return mock.patch.multiple(
            m, OUT_JSON=folder / "report.json", OUT_RESULTS=folder / "results.txt", SO_FAR=folder / "so_far.json",
            known_languages=asked, the_disk=lambda: disk, lists_of_linear_a=lambda: lists, run=small,
            need=lambda *_: None, local=lambda name: m.DISK_TSV, selftest=lambda say: True,
            pins=lambda: {**{f: m.sha(ROOT / f) for f in m.PINNED}, **{f: m.sha(m.DISK_TSV) for f in m.LOCAL}})

    def test_the_registered_run_from_end_to_end(self):
        """The labels stand in the report before the disk is counted; a run that breaks off there goes on; a second one
        is refused"""
        m, count = self.m, self.m.count_the_disk
        with tempfile.TemporaryDirectory() as name, contextlib.redirect_stdout(io.StringIO()) as out:
            folder = Path(name)
            with self.registered_on_made_up_files(folder):
                def breaks_off(*_):
                    d = json.loads(m.OUT_JSON.read_text(encoding="utf-8"))
                    self.assertEqual((d["the_disk"], "beside" in d, d["first"]["label"]), (None, False, m.TELLS))
                    self.assertIn("The Disk itself has not been counted yet.",
                                  m.OUT_RESULTS.read_text(encoding="utf-8"))
                    raise KeyboardInterrupt

                with mock.patch.object(m, "count_the_disk", breaks_off), self.assertRaises(KeyboardInterrupt):
                    m.main(["--registered"])
                half = json.loads(m.SO_FAR.read_text(encoding="utf-8"))
                with mock.patch.object(m, "count_the_disk", wraps=count) as again:
                    m.main(["--registered", "--minutes", "9"])
                self.assertEqual((again.call_count, again.call_args.args[-1], m.SO_FAR.exists()), (1, True, False))
                d, first = json.loads(m.OUT_JSON.read_text(encoding="utf-8")), m.OUT_JSON.read_bytes()
                with self.assertRaisesRegex(SystemExit, "the one run has been made.*nothing was counted"):
                    m.main(["--registered"])
                self.assertEqual(m.OUT_JSON.read_bytes(), first)
                text = m.OUT_RESULTS.read_text(encoding="utf-8")
                self.assertEqual(text, "\n".join(m.results_lines(d, self.known)) + "\n")
                self.assertIn(text, out.getvalue())
        self.assertEqual((d["round"], d["registered"], d["corpus_sha256"]), ("r774", True, m.sha(CORPUS)))
        self.assertEqual(d["names"], {y: half[f"{y}: names"] for y in self.world[0]})
        self.assertTrue(d["the_disk"][m.BAR] >= 2 and "{" not in d["sentence"] + d["in_the_paper"])

    # ------------------------------------------------------------------------------------------- the refusals, the ban
    def test_the_disk_is_refused(self):
        """Also in disguise, with other names for its signs; and whatever asks for it"""
        m, lists = self.m, self.world[2]
        disk = m.the_disk()
        other = {s: f"sign {i}" for i, s in enumerate(sorted(disk.often, reverse=True))}
        in_disguise = m.Text([[other[s] for s in w] for w in disk.words], {other[k]: v for k, v in disk.shape.items()},
                             [other[k] for k in disk.first], {other[k]: v for k, v in disk.kept.items()}, {})
        with mock.patch.object(m, "measured", side_effect=AssertionError):
            for text in (disk, in_disguise):
                with self.assertRaisesRegex(SystemExit, "nobody counts the Phaistos Disk against a list of Linear A"):
                    m.count_the_disk(text, lists, m.Counted(), m.SMALL, m.SMALL_HOW)
        source = PROGRAM.read_text(encoding="utf-8")
        only = source[source.index("def registered("):source.index("def known_case(")]
        self.assertEqual((source.count("registered=True"), only.count("registered=True")), (2, 2))
        self.assertEqual(source.count("the_disk(), lists_of_linear_a()"), 2)  # there, and for the known cases' shapes

    def test_nothing_is_counted_without_an_argument(self):
        jobs = dict.fromkeys(("registered", "known_case", "selftest"), mock.DEFAULT)
        with mock.patch.multiple(self.m, **jobs) as run:
            for argv in ([], ["--register"], ["registered"], ["--registered", "--selftest"], ["--minutes", "3"],
                         ["--selftest", "--minutes", "3"], ["--registered", "--minutes"]):
                with self.assertRaisesRegex(SystemExit, "nothing was counted.*--registered"):
                    self.m.main(argv)
            self.assertFalse(any(x.called for x in run.values()))
            self.m.main(["--registered", "--minutes", "2.5"])
            run["registered"].assert_called_once_with(2.5)

    def test_the_run_stops_if_a_file_has_changed(self):
        m = self.m
        with tempfile.TemporaryDirectory() as name, self.registered_on_made_up_files(Path(name)):
            pins = m.pins()
            with mock.patch.object(m, "run", side_effect=AssertionError):
                for file in (m.PINNED[0], m.PINNED[-1], "persons.json", "udhr_txt.zip"):
                    for changed in ({**pins, file: "0" * 64}, {k: v for k, v in pins.items() if k != file}):
                        with mock.patch.object(m, "pins", return_value=changed), self.assertRaisesRegex(
                                SystemExit, f"not the registered files: {re.escape(file)}; nothing was counted"):
                            m.main(["--registered"])
                with mock.patch.object(m, "selftest", return_value=False), self.assertRaisesRegex(
                        SystemExit, "self-test failed; nothing was counted"):
                    m.main(["--registered"])
        with mock.patch.object(m, "REGISTRATION", Path("none")), self.assertRaisesRegex(
                SystemExit, "registration is missing"):
            m.pins()

    def test_the_ban(self):
        """Before the run no file of the round holds a number of the Disk or of half B. After it the last tests hold the
        report against a second reckoning."""
        text, files = RESULTS.read_text(encoding="utf-8"), {p.name for p in REPORT.parent.iterdir()}
        if REPORT.exists():
            self.assertTrue(text.startswith(NOT_RUN.split("\n")[0]))
            self.assertIn("\nTHE FIRST ARGUMENT, the bar of 2018: ", text)
            return
        self.assertEqual((text, files), (NOT_RUN, {"README.md", "disk.tsv", "languages.tsv", "known_cases.json"}))
        half_b = [r["language"] for r in self.m.table(self.m.LANGUAGES_TSV) if r["half"] == "B"]
        known = self.m.KNOWN_JSON.read_text(encoding="utf-8")
        self.assertEqual([x for x in half_b if f'"{x}"' in known], [])
        for path in (self.m.REGISTRATION, REPORT.parent / "README.md", self.m.KNOWN_JSON):
            some = path.read_text(encoding="utf-8")
            for word in ("THE DISK, beside", "its published values", "the text itself", "The labels stand"):
                self.assertNotIn(word, some, path.name)
        self.assertNotRegex(self.registration(), r"the Disk has -?\d")

    def test_the_program_needs_nothing_else(self):
        """The standard library alone, and numba if it is there; no path of a machine, no line above 120 characters"""
        for path in (PROGRAM, Path(__file__)):
            text = path.read_text(encoding="utf-8")
            used = set(re.findall(r"^ *(?:import|from) (\w+)", text, re.M))
            self.assertLessEqual(used - {"numba", "numpy"}, set(sys.stdlib_module_names) | {"__future__"})
            self.assertLessEqual(max(map(len, text.split("\n"))), 120, path.name)
            self.assertNotRegex(text, r"\b[A-Z]:[/\\]\w")

    # ----------------------------------------------------------------------------- the known cases, the registration
    def registration(self) -> str:
        return self.as_lines(self.m.REGISTRATION.read_text(encoding="utf-8").replace("\n> ", "\n"))

    def test_the_file_of_the_known_cases(self):
        m, known = self.m, self.known
        self.assertEqual(m.as_json(known), m.KNOWN_JSON.read_text(encoding="utf-8"))
        self.assertEqual([x["language"] for x in known["languages"]], [
            r["language"] for r in m.table(m.LANGUAGES_TSV) if r["half"] == "A"])
        for world, size in ((m.OWN, 120), (m.KNOSSOS, 80), (m.PYLOS, 80)):
            some = known["same language"][world]
            self.assertEqual({k: len(v) for k, v in some.items()}, {
                k: size + 600 * (k in (m.BAR, m.BAR_TURNED)) for k in m.MEASURES})
        for row in (*known["bar"], *known["texts"]):
            for r in (x for x in row.values() if isinstance(x, dict)):
                self.assertTrue(r["texts"] > 0 and ("reach" not in r or 0 <= r["reach"] <= 100), row)
        for way, got in known["labels"]["first"].items():                        # the labels are those of their rates
            row = next(r for r in known["bar"] if r["way"] == way)
            self.assertAlmostEqual(got["same"], row["same"]["reach"])
            self.assertEqual(got["label"] == m.TELLS, got["same"] >= 1.5 * got["others"] and got["low"] > 0, way)
        self.assertEqual(known["worth"], json.loads(json.dumps(known["worth"])))

    def test_the_tables_in_the_registration(self):
        """Line for line those that the program makes from the known cases"""
        lines = self.m.REGISTRATION.read_text(encoding="utf-8").split("\n")
        for name, some in self.m.tables(self.known).items():
            at = lines.index(some[0])
            self.assertEqual((lines[at:at + len(some)], lines[at - 1], lines[at + len(some)]), (some, "", ""), name)
        self.assertLessEqual(len(lines), 331)
        self.assertLessEqual(max(len(x) for x in lines if not x.startswith("|")), 119)

    def test_the_sentences_in_the_registration(self):
        """Word for word those of the program, every part under its label; the numbers stand as gaps"""
        m, text = self.m, self.registration()
        for texts in (m.LONG, m.SHORT, m.ON_STEPS):
            for name, part in texts.items():
                if part:
                    self.assertIn(f'"{part.strip()}"', text, name)
        for name, when in (
                (m.TELLS, "texts reach the bar at least 1.5 times as often against names in their own language as "
                          "against names of other families, and the middle 95% of the difference, if the languages are "
                          "drawn again, lies above 0"),
                (m.ADDS, "at most 5 of 100 texts in other languages reach 88 of 93, both with right values and with "
                         "values that mean nothing"), (m.TELLS_NOT, "everything else"),
                (m.ADDS_LITTLE, "everything else")):
            self.assertIn(f"| {name} | {when} |", text)

    def test_the_numbers_in_the_registration(self):
        """Those in its text that come from the known cases"""
        m, text, known = self.m, self.registration(), self.known
        first, second = known["labels"]["first"]["as it is"], known["labels"]["second"]
        size, theirs = known["lists"]["Linear A"], known["lists"]["Younger"]
        both = lambda key: m.between(*sorted(second[f"{key}, {kind}"]["reach"] for kind in (m.RIGHT, m.NOTHING)))
        made = {r["case"]: r for r in known["texts"]}
        like = lambda key: m.between(*sorted(made[f"made like the Disk, other languages, {kind}"][key]["reach"]
                                             for kind in (m.RIGHT, m.NOTHING)))
        same = [made[f"by shape, {case}"] for case in m.SAME_BY_SHAPE]
        shares = [known["occurring"]["names"]["mean"], *(r["occurring"]["mean"] for r in same)]
        middle = [known["in the middle"][x]["rank"] for x in (m.BAR, m.ALL, m.KEPT)]
        lowest = min(r[m.ALL]["lowest"] for case, r in made.items() if "other languages" in case)
        own = [r[m.ALL]["reach"] for case, r in made.items() if case.startswith("made like the Disk, ") and
               "other languages" not in case or "four shapes misleading" in case]
        between = lambda values: m.between(min(values), max(values))
        more = lambda key: between([statistics.mean(known["same language"][w][key]) - known["yardstick"][w][key][0]
                                    for w in m.SAME])                             # than others on the same lists
        alike = lambda key: between([made[f"made like the Disk, {w}"][key]["reach"] for w in m.SAME])
        took = [(x["of 100 pieces"] >= m.SELDOM, x["names"]) for x in known["languages"]]
        near = next(r["times, nothing"] for r in known["worth"] if r["value"] == 1.5)
        steps = known["by steps"]
        self.assertEqual((len(same), len(own)), (6, 4))
        for phrase in (
                f"{size['words']} words and pieces, {size['whole words']} of them whole, with {size['pairs']:,} "
                f"different pairs of {size['signs']} signs", f"{theirs['words']} words with {theirs['pairs']:,} pairs",
                f"{known['lists']['pairs in both']} pairs are in both",
                f"{first['same']:.0f} of 100 against {first['others']:.0f}",
                f"(95% {first['low']:.0f} to {first['high']:.0f})", f"in {first['surely']:.0f} of 100",
                f"{both('all')} of 100 texts by shape", f"{like(m.ALL)} of 100 of those made like the Disk",
                f"{both('outside')} of 100 texts by shape", f"{like(m.KEPT)} of 100 of those made like it",
                f"all pairs in {known['missed']['all found']} of {known['missed']['texts']}",
                f"{min(shares):.0f} to {max(shares):.0f} of 100 pairs occur, never more than "
                f"{known['occurring']['highest text']:.0f}",
                f"{made['the same, each look-alike chosen from two'][m.BAR]['reach']:.0f} of 100 texts in other "
                "languages",
                "in half A {} and {}, {} with both".format(sum(a for a, _ in took), sum(b for _, b in took),
                                                          sum(a and b for a, b in took)),
                "rest on {}, {} and {} languages".format(*(known["bar"][0][k]["languages"] for k in (
                    "same", "family", "others"))),
                f"near 1.5 it comes {m.between(*m.span(near), m.tenth)} times as often",
                f"on the same ones they have {more(m.ALL)} of 100 pairs more than other languages",
                f"in the language of the list in {alike(m.APART)} and {alike(m.ALIKE)}.",
                f"in {like(m.APART)} and {like(m.ALIKE)} of 100 of the last", f"No text stays below {int(lowest)}%",
                f"{between([r[m.ALL]['reach'] for r in same])} of 100 by shape do and {between(own)} of 100 made "
                "like it",
                f"to {m.between(*sorted(known['by steps'][x]['mean'] for x in (m.RIGHT, m.NOTHING)))}% on average",
                f"and {m.between(*sorted(known['by steps'][x]['reach'] for x in (m.RIGHT, m.NOTHING)))} of 100 to 94%",
                f"in the language of the list to {between([steps[w]['mean'] for w in m.SAME])}%, {more(m.BY_STEPS)} "
                "points more than others on the same lists", "The highest of {} has {:.0f}%".format(
                    sum(x["texts"] for x in steps.values()), max(x["highest"] for x in steps.values())),
                "ranks {:.0f}, {:.0f} and {:.0f} of 100".format(*middle)):
            self.assertIn(phrase, text)
        self.assertEqual((first["label"], second["label"]), (m.TELLS, m.ADDS_LITTLE))

    def test_the_hashes_in_the_registration(self):
        m = self.m
        pins = m.pins()
        self.assertEqual(set(pins), set(m.PINNED) | set(m.LOCAL))
        self.assertEqual({f: m.sha(ROOT / f) for f in m.PINNED}, {f: pins[f] for f in m.PINNED})
        self.assertIn(PROGRAM.relative_to(ROOT).as_posix(), m.PINNED)

    def test_the_expectation_of_the_lead(self):
        text = self.registration().partition("## The lead's expectation ")[2].partition(" ## ")[0]
        if "[LEAD]" in text:
            self.skipTest("the lead's expectation is still a gap in the registration")
        for name in self.m.LABELS:
            self.assertIn(name, text)

    # -------------------------------------------------------------------------------------------------- after the run
    @unittest.skipUnless(REPORT.exists(), "before the registered run")
    def test_the_report_says_what_was_counted(self):
        """Labels, places among the known texts and sentences once more from the counts that the report holds"""
        m, d = load(), json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(d["corpus_sha256"], m.sha(CORPUS))
        langs = {r["language"]: {"family": r["family"], "twin": r["twin"] != "-"} for r in m.table(m.LANGUAGES_TSV)
                 if r["half"] == "B"}
        again = json.loads(json.dumps(m.conclude(copy.deepcopy(d), d["the_disk"], self.known, langs)))
        self.assertEqual({k: d[k] for k in again}, again)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(m.results_lines(d, self.known)) + "\n")


def words_(text: str) -> list:
    """'a-na ti-ri': words whose signs are parted by hyphens"""
    return [tuple(w.split("-")) for w in text.split()]


if __name__ == "__main__":
    if sys.argv[1:] == ["--numbers"]:
        sys.stdout.reconfigure(encoding="utf-8")
        program = load()
        print(json.dumps(numbers(program, program.made_up_world())))
    else:
        unittest.main()
