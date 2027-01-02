"""R791: does the rare i and u before a vowel speak against a language? (analysis/r791_rare_i_and_u.py). The count, the
errors of a line and the choice of a habit on small cases by hand and on made-up languages, the committed report made
again from the known lists, and the texts held to it. No local file is needed."""
import importlib.util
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
SCRIPT = ROOT / "analysis" / "r791_rare_i_and_u.py"
RESULTS = ROOT / "analysis" / "r791_rare_i_and_u_results.txt"
FOLDER = ROOT / "reports" / "r791"
# the old languages that have been proposed for Linear A or stand in the project's lists: none of them may be counted
OLD = ("Luwian", "Hittite", "Lycian", "Lydian", "Akkadian", "Ugaritic", "Hurrian", "Urartian", "Etruscan", "Hattic",
       "Sumerian", "Elamite", "Phoenician", "Aramaic", "Sanskrit", "Avestan", "Gothic", "Latin", "Old High German")


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r791_tested", SCRIPT)
        cls.m = sys.modules["r791_tested"] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.d = json.loads((FOLDER / "rare_i_and_u.json").read_text(encoding="utf-8"))
        cls.known = json.loads((FOLDER / "known_cases.json").read_text(encoding="utf-8"))
        cls.of_a = {r: [x[0] + x[2], x[1] + x[3]] for r, x in cls.d["linear_a"].items()}

    def made(self, languages: dict) -> dict:
        """{language: {kind: {reading: (hits, 100 places)}}}, all readings alike"""
        return {k: {kind: dict.fromkeys(self.m.OF_LISTS, (x, 100)) for kind, x in lists.items()}
                for k, lists in languages.items()}


class TheCount(Base):
    def test_places_and_hits(self):
        """[hits of i, places of i, hits of u, places of u]"""
        m, none = self.m, [0, 0, 0, 0]
        for word, want in {
                "ti-ja": [1, 1, 0, 0], "ti-a": [1, 1, 0, 0], "ti-i": [0, 1, 0, 0], "ti-ji": [0, 1, 0, 0],
                "ti-wa": [0, 1, 0, 0], "ti-ka": [0, 1, 0, 0], "ku-wa": [0, 0, 1, 1], "ku-a": [0, 0, 1, 1],
                "ku-u": [0, 0, 0, 1], "ku-ja": [0, 0, 0, 1], "ti-a'": [0, 1, 0, 0], "ta-ja": none, "ka-ti": none,
                "i-ja": none, "ti-*301": none, "*301-ti-ja-ku-wa": [1, 1, 1, 1]}.items():
            for reading in (m.AS_WRITTEN, m.OUT, m.WORST):
                self.assertEqual(m.hits(word.split("-"), reading), want, (word, reading))

    def test_signs_that_can_hide_such_a_sequence(self):
        """As written, in the worst case, by the finer reading. PU2 is a place of u only as written; *86 has no known
        sound as written, so that TI before it is no place; a sign of two kinds (tswa) is one place"""
        m, none, i, u = self.m, [0, 0, 0, 0], [1, 1, 0, 0], [0, 0, 1, 1]
        for word, *want in (
                ("ra2-ka", none, i, none), ("ta2-ka", none, i, i), ("pu2-ka", [0, 0, 0, 1], i, none),
                ("nwa-ka", none, u, u), ("*86-ka", none, u, u), ("za-ka", none, i, none), ("zu-a", u, [1, 1, 1, 1], u),
                ("qa-ka", none, u, none), ("qi-ka", [0, 1, 0, 0], [0, 1, 1, 1], [0, 1, 0, 0]), ("ri-ja", i, i, none),
                ("ku-wa", u, u, none), ("ni-ja", i, i, i), ("ti-*86", none, [0, 1, 1, 1], [0, 1, 1, 1])):
            self.assertEqual([m.hits(word.split("-"), r) for r in (m.AS_WRITTEN, m.WORST, m.FINER)], want, word)
        self.assertEqual([m.hits((s, "ka"), m.WORST) for s in ("za^", "za~", "qo~", "qo^")], [i, i, i, u])
        self.assertEqual([m.hits((s, "ka"), m.OUT) for s in ("za", "ta~", "na^", "qa")], [none, i, u, u])

    def test_a_list_has_the_lengths_of_linear_a(self):
        """541 words: 153 of two signs, 208 of three, 46 of five, 21 of six or more. Forms of one word count once,
        without their last signs"""
        m, both = self.m, 541 / (153 + 208)
        self.assertEqual(m.shares(["ka-ti-ja"]), dict.fromkeys(m.OF_LISTS, (541, 541)))
        self.assertEqual(m.shares(["ka-ti-ja", "ka-ti-jo", "ka-ti-ja"])[m.OUT], (0, 0))
        for got, want in zip(m.shares(["ti-ja", "ka-ti-ta"])[m.OUT], (153 * both, 541)):
            self.assertAlmostEqual(got, want)
        for got, want in zip(m.shares(["ti-ja", "ni-ka", "ka-ti-ta"], [m.FINER])[m.FINER], (76.5 * both, 541)):
            self.assertAlmostEqual(got, want)
        long = m.shares(["ti-ja-ta-ta-ta-ta-ta", "ti-ka-ta-ta-ta-ta", "ti-ka-ta-ta-ta"])[m.OUT]
        self.assertAlmostEqual(self.m.of_100(long), 100 * 10.5 / (46 + 21))

    def test_as_low_as_linear_a(self):
        """With a share of 1 in 4 a list of two places has no hit in 9 of 16 cases"""
        self.assertAlmostEqual(self.m.as_low((1, 4), (0, 2)), 9 / 16)
        self.assertAlmostEqual(self.m.as_low((50, 100), (5, 10)), 0.623, 3)
        self.assertAlmostEqual(self.m.as_low((1, 4), (2, 2)), 1)

    def test_found_on_the_way(self):
        """Three signs and six pairs; PA3 and ti-jo have no counterpart. Five of the pairs do not end their word"""
        words = ["ka-ra2-ta", "ta2-ta", "ka-nwa", "pa3-ta", "ri-ja-ta", "ri-a-ka", "ti-ja-ka", "ka-ti-a", "nu-wa-ti",
                 "ta-nu-a", "ti-jo-ta"]
        self.assertEqual(self.m.found_on_the_way(words), ([3, 6], [5, 5]))
        self.assertEqual(self.m.chance(3, 1, 1, 3), 0.24)                        # the lady who tasted tea: 17 of 70
        self.assertEqual(self.m.chance(0, 4, 3, 1), 1)


class HowOftenALineIsWrong(Base):
    def test_counted(self):
        """One of three languages has a list of 60 of 100 and one of 2, which is as low as 5 in 98 of 100 cases"""
        m = self.m
        known = self.made({"a": {"x": 60, "y": 2}, "b": {"x": 60, "y": 60}, "c": {"x": 80, "y": 80}})
        for reading in (m.AS_WRITTEN, m.WORST):
            got = m.errors(known, reading, (5, 100))
            self.assertEqual([got[t][:2] for t in (30, 60, 70)], [[3, 32.8], [3, 32.8], [1, 0.0]])
        only_worst = {k: {kind: x | {m.WORST: (90, 100)} for kind, x in lists.items()} for k, lists in known.items()}
        self.assertEqual(m.errors(only_worst, m.WORST, (5, 100))[30][1], 0)             # the list in Linear A's place

    def test_just_at_the_line_and_above_it(self):
        """Six hundred languages, two lists each, 0.4 apart in log odds from the middle of their language. By the
        normal distribution a list whose sister has 50 of 100 is at 28.5 or below in 6 of 100 cases"""
        rng, share = np.random.default_rng(791), lambda x: 1000 / (1 + math.exp(-x))
        middle = rng.uniform(-2.5, 1.5, 600)
        known = {str(k): {kind: dict.fromkeys(self.m.OF_LISTS, (share(x + rng.normal(0, 0.4)), 1000)) for kind in "xy"}
                 for k, x in enumerate(middle)}
        got = self.m.errors(known, self.m.WORST, (285, 1000))
        self.assertAlmostEqual(got[50][2], 5.8, delta=2)
        self.assertLess(got[50][3], got[50][2] / 2)
        each = [got[line][2] for line in (30, 40, 50, 60)]
        self.assertEqual(each, sorted(each, reverse=True))
        self.assertGreater(got[30][2], 5 * got[50][2])

    def test_languages_weigh_alike(self):
        """Twenty languages with two lists that agree, one with twenty lists that do not: it is one of 21"""
        known = self.made({f"language {k}": {"x": 4 * k, "y": 4 * k} for k in range(1, 21)}
                          | {"many lists": {str(k): 2 if k % 2 else 90 for k in range(20)}})
        at = self.m.errors(known, self.m.WORST, (5, 100))[50][2]
        self.assertTrue(0 < at <= 100 / 21, at)

    def test_words_and_names(self):
        """The third list is held against the line of both; a language without names, or with nothing else, is out"""
        both = {"words, a": 40, "names, b": 40}
        known = self.made({"low": both | {"words, c": 3}, "high": both | {"words, c": 40}, "two": both,
                           "none": {"words, a": 40, "words, c": 3}})
        self.assertEqual(self.m.words_and_names(known, (10, 100)), [50.0, 2, {"low": 100.0}])

    def test_how_they_lie(self):
        m = self.m
        known = self.made({"a": {"words, x": 4, "words, y": 10, "names, z": 20}, "b": {"words, x": 50}})
        self.assertEqual(m.how_they_lie(known, {m.AS_WRITTEN: (5, 100), m.WORST: (30, 100)}), {
            "languages": 2, "lists": 4, "lists as low as written": 25.0, "languages as low as the worst case": 50.0,
            "points apart": {"names and words": 13.0, "words": 6.0}})

    def test_spelled_otherwise(self):
        """k: one of its lists falls from 40 to 2; l: its list of 10 falls to 1. The line is asked of the first way"""
        known = {"plain": self.made({"k": {"n": 40, "o": 40}, "l": {"n": 10, "o": 50}}),
                 "helped": self.made({"k": {"n": 2, "o": 40}, "l": {"n": 1, "o": 50}})}
        low = lambda x: 100 * self.m.as_low((x, 100), (5, 100))
        got = self.m.spelled_otherwise(known, (5, 100))
        self.assertAlmostEqual(got["plain"], low(10) / 2, delta=0.06)
        self.assertAlmostEqual(got["helped"], (low(2) / 2 + low(1)) / 2, delta=0.06)


class AHabitThatWasPicked(Base):
    def test_the_habits_of_four_words(self):
        """ti-ja-ta, ku-a-ta, ra2-ka as ri-ja-ka, ni-ji-ta: after i three times a j, but once with the same vowel, which
        is not ours; after u a plain vowel; after a twice something else"""
        got = self.m.habits(["ti-ja-ta", "ku-a-ta", "ra2-ka", "ni-ji-ta"]).tolist()
        self.assertEqual(len(got), 17)
        self.assertEqual(got[:3], [[0, 2]] * 3)                                            # a before a vowel, j, w
        self.assertEqual(got[6:9] + got[12:15], [[0, 4], [3, 4], [0, 4], [1, 1], [0, 1], [0, 1]])
        self.assertEqual(got[15:], [[1, 5], [3, 5]])

    @staticmethod
    def made_up_languages() -> dict:
        """Sixteen languages with habits of their own, two lists each, in which the habits differ a little"""
        lot, lists, behind = random.Random(3), {}, ("", *"jwtkrsnm")
        for k in range(16):
            habit = {(v, c): lot.gammavariate(1.2, 1) for v in "aeiou" for c in behind}
            for kind in ("one", "two"):
                mine, words = {x: y * lot.lognormvariate(0, 0.5) for x, y in habit.items()}, set()
                while len(words) < 800:
                    w = [lot.choice("tkrsnmp") + lot.choice("aaeiiouu")]
                    for _ in range(lot.choice((1, 2, 2, 3, 3, 4))):
                        w.append(lot.choices(behind, [mine[w[-1][-1], c] for c in behind])[0] + lot.choice("aaeiiouu"))
                    words.add("-".join(w))
                lists.setdefault(f"language {k}", {})[kind] = sorted(words)
        return lists

    def test_a_line_for_a_picked_habit_is_wrong_more_often(self):
        """A line is made to be wrong in 1 of 100 cases. Lists without i and u cannot be asked and change nothing"""
        lists = self.made_up_languages()
        picked, *ours = self.m.choice(lists, np.random.default_rng(3))
        self.assertGreater(picked, 4)
        self.assertEqual([picked, *ours], [10.0, 0.0, 3])
        rare = {f"{k} without i and u": {kind: [w for w in words if not {*"iu"} & {*w}] for kind, words in some.items()}
                for k, some in lists.items()}
        self.assertEqual(self.m.choice(lists | rare, np.random.default_rng(3)), [picked, *ours])


class TheReport(Base):
    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(self.m.build(self.known), self.d)
        self.assertEqual("\n".join(self.m.results_lines(self.d)) + "\n", RESULTS.read_text(encoding="utf-8"))

    def test_linear_as_numbers(self):
        """Pinned; and the places are those of R775's table of what follows a sign (j, w, a plain vowel, others)"""
        self.assertEqual(self.d["linear_a"], {
            "as written": [12, 228, 8, 167], "worst case": [81, 297, 68, 225], "finer": [13, 126, 14, 133]})
        kind = json.loads((ROOT / "reports" / "r775" / "sounds_inside.json").read_text(encoding="utf-8"))["tables"][
            "vowels"]["kind"]
        i, u = kind["aeiou".index("i")], kind["aeiou".index("u")]
        self.assertEqual(self.d["linear_a"]["as written"], [i[0] + i[2] - 1, sum(i), u[1] + u[2], sum(u)])    # SI-I
        hide = self.d["signs that can hide one"]
        self.assertEqual(hide, {"ra2": 12, "ta2": 6, "pa3": 13, "pu2": 4, "nwa": 1, "*82": 1, "*86": 4,
                                "the row of z": 34, "the row of q": 54})
        of_i = sum(hide[s] for s in ("ra2", "ta2", "pa3", "pu2", "the row of z"))
        self.assertEqual((of_i, sum(hide.values()) - of_i), (81 - 12, 68 - 8))
        self.assertEqual(self.d["words"], 541)

    def test_the_known_lists_are_whole(self):
        ways = [self.known[way] for way in self.m.WAYS.values()]
        self.assertEqual([(len(x), sum(map(len, x.values()))) for x in ways],
                         [(156, 369), (154, 358), (153, 355), (153, 353)])
        for way, rows in self.known.items():
            for lists in rows.values() if way != self.m.CHOICE else ():
                for x in lists.values():
                    self.assertEqual(len(x), 6)
                    self.assertTrue(all(h <= p for h, p in zip(x[::2], x[1::2])) and x[5] >= self.m.LEAST)

    def test_no_old_language_but_greek_is_counted(self):
        """They stay unseen for a better test. The two in the local file are named in the program, without a number"""
        for path in (FOLDER / "known_cases.json", FOLDER / "rare_i_and_u.json", RESULTS):
            text = path.read_text(encoding="utf-8")
            self.assertEqual([x for x in OLD if x in text], [], path.name)
        self.assertEqual(self.m.OLD, ("Latin", "Old High German"))
        self.assertNotRegex(SCRIPT.read_text(encoding="utf-8"), "luwian|hittite|akkadian|ugaritic|ancient_words")

    def test_the_known_lists_are_counted_from_a_local_file(self):
        """A made-up file: an old language is passed over, a list with few places is left out, no word is written"""
        m, lot = self.m, random.Random(1)
        words = sorted({"-".join(lot.choice("tknsrm") + lot.choice("aeiou") for _ in range(lot.choice((2, 3, 4))))
                        for _ in range(900)})
        some = {"Latin": {"words, a": words}, "Old High German": {"words, a": words},
                "Made up": {"words, a": words, "names, b": words[:300], "words, c": [
                    w for w in words if not {*"iu"} & {*w}]}}
        asked = []
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "lists.json").write_text(json.dumps(
                dict.fromkeys(m.WAYS, some) | {"spelled": {"as in a": some}}), encoding="utf-8")
            with mock.patch.dict(os.environ, {"LINA_R791_LISTS": f"{folder}/lists.json"}), mock.patch.multiple(
                    m, FOLDER=Path(folder), KNOWN_JSON=Path(folder) / "known.json",
                    choice=lambda lists, rng: asked.append([*lists]) or [1.0, 0.0, 2]):
                m.known_case()
                text = (Path(folder) / "known.json").read_text(encoding="utf-8")
        got = json.loads(text)
        self.assertEqual([*got], [*m.WAYS.values(), f"{m.SPELLED}: as above, v a consonant", m.CHOICE])
        self.assertEqual(asked, [["Made up"]] * 4)
        for way in [*got][:-1]:
            self.assertEqual({k: [*x] for k, x in got[way].items()}, {"Made up": ["words, a", "names, b"]})
        self.assertEqual(got["no h"]["Made up"]["words, a"], [round(y, 1) for x in m.shares(words).values() for y in x])
        self.assertNotRegex(text, r"[a-z]{2}-[a-z]{2}")

    def test_without_the_local_file_nothing_changes(self):
        path = FOLDER / "known_cases.json"
        before = path.read_bytes()
        with mock.patch.dict(os.environ, {"LINA_R791_LISTS": ""}):
            with self.assertRaisesRegex(SystemExit, "a local file is missing.*LINA_R791_LISTS.*nothing was made"):
                self.m.main(["--known-case"])
        for wrong in (["--all"], ["--known-case", "9"]):
            with self.assertRaisesRegex(SystemExit, "Usage"):
                self.m.main(wrong)
        self.assertEqual(path.read_bytes(), before)

    def test_the_program(self):
        """Compact, no path of a machine, and no word of Linear A printed: what follows a first A-, I- or JA- is still
        to be counted, and nobody should see it here"""
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertLess(text.count("\n"), 330)
        self.assertLessEqual(max(map(len, text.split("\n"))), 120)
        self.assertNotRegex(text, r"[A-Za-z]:[\\/]")
        for path in (RESULTS, FOLDER / "rare_i_and_u.json", FOLDER / "known_cases.json"):
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?i)\b(?:a|i|ja)-[a-z]{1,2}\b", path.name)


class TheDocuments(Base):
    """Every number of the texts against the report"""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        text = flat("docs/REEVALUATION_2026_09.md")
        start = re.search(r"## \d+\. Does the rare \*i\* and \*u\* before a vowel", text).start()
        cls.section = re.split(r" ## \d+\. ", text[start:])[0]
        cls.number = re.match(r"## (\d+)", cls.section)[1]
        cls.ways = [*cls.d["known"].values()]
        cls.span = staticmethod(lambda x: "{:.0f} to {:.0f}".format(min(x), max(x)))
        cls.of_100 = staticmethod(lambda x: 100 * x[0] / x[1])
        b = cls.d["linear_b"]
        cls.tablets = cls.span([b[site]["as written"] for site in ("Knossos", "Pylos", "Thebes")])
        cls.at = lambda _, reading, line, which: [x[reading][str(line)][which] for x in cls.ways]

    def test_the_table_of_the_section(self):
        for head, reading, bold in (
                ("as written", "as written", "**"), ("worst case: also RA₂, TA₂, PA₃, PU₂, Z; Q, NWA, \\*82, \\*86",
                                                     "worst case", "**"),
                ("finer: *i* not after *r, p, k, d*, *u* not after *k*", "finer", "")):
            i, pi, u, pu = self.d["linear_a"][reading]
            h, p = self.of_a[reading]
            self.assertIn(f"| {head} | {i} of {pi} | {u} of {pu} | {h} of {p} | {bold}{100 * h / p:.1f}{bold} |",
                          self.section)
        after_i, after_u = self.m.READ[self.m.FINER][:2]
        self.assertEqual([{*"djkmnpqrstwz"} - {*x} for x in (after_i, after_u)], [{*"rpkd"}, {"k"}])

    def test_linear_a_and_the_greek_of_the_tablets(self):
        b, worst = self.d["linear_b"], self.of_100(self.of_a["worst case"])
        for sentence in (f"in {self.of_100(self.of_a['as written']):.0f} of 100 places, in the Greek of the tablets in "
                         f"{self.tablets}.", f"Linear A has {worst:.0f} of 100, like many languages",
                         f"Linear A, {self.d['words']} words",
                         "Greek too (Thebes {:.0f}, spelled out; words from Homer {:.0f}, in the worst case)".format(
                             b["Thebes"]["written out"], b["Homer"]["worst case"])):
            self.assertIn(sentence, self.section)
        self.assertGreaterEqual(b["Thebes"]["written out"], 50)                       # so Greek is struck out at 50 ...
        self.assertLessEqual(b["Homer"]["worst case"], worst)                          # ... if Homer's words are asked

    def test_why_no_line_holds(self):
        ways, at = self.ways, self.at
        picked, alone, languages = zip(*(x[self.m.CHOICE] for x in ways))
        wrong, both, _ = zip(*(x["finer, words and names at 30"] for x in ways))
        apart = [y for x in ways for y in x["points apart"].values()]
        helped = [y for how, y in self.d[self.m.SPELLED].items() if how.endswith("before a consonant")]
        glide = self.d[self.m.SPELLED]["no glide after a consonant (ta for tja)"]
        for sentence in (
                f"differ by {self.span(apart)} points on average",
                f"even at a line of 50, {self.span(at('worst case', 50, 1))} of 100 are struck out wrongly",
                f"{self.span([x['languages as low as the worst case'] for x in ways])} of 100 languages are as low as",
                f"a line of 30 seems to hold (at most {max(at('as written', 30, 1))} of 100)",
                f"an estimate from all pairs of lists has up to {max(at('as written', 30, 2)):.0f} at the line itself",
                f"a habit picked so is wrong in {self.span(picked)} (for this very one in {self.span(alone)}, on few",
                "the line is wrong in {:.0f} or {:.0f}, with *ta* for *tja* in {:.0f}".format(*sorted(helped), glide),
                f"both reach 30: {min(both)} to {max(both)} languages, {self.span(wrong)} of 100 wrong"):
            self.assertIn(sentence, self.section)
        self.assertEqual(len(helped), 2)
        self.assertTrue(all(abs(x["languages"] - 155) < 3 for x in ways))                                   # some 155
        self.assertLess(max(languages), 25)                                                            # few languages
        self.assertEqual(self.d["without a known sound, the commonest"], [94, 10])
        signs = json.loads(self.m.R775.CORPUS.read_text("utf-8"))
        unread = {}
        for _, word in self.m.counted(self.m.R775.words_of(signs, registered=True)):
            for s in word:
                unread[s] = unread.get(s, 0) + (self.m.value(s) is None)
        self.assertEqual([s for s, n in unread.items() if n == 10], ["*301"])                    # the commonest unread

    def test_what_the_sentences_rest_on(self):
        """In the worst case no way of writing keeps to 1 of 100 at 50, counted or estimated; as written at 30 all do by
        the count, and none for a picked habit; the finer reading fails in two of four ways"""
        for which in (1, 2, 3):
            self.assertGreater(min(self.at("worst case", 50, which)), 1)
        self.assertGreater(min(self.at("worst case", 70, 2)), 1)
        self.assertLess(max(self.at("as written", 30, 1)), 1)
        self.assertGreater(min(x[self.m.CHOICE][0] for x in self.ways), 5)
        self.assertEqual(sum(x["finer, words and names at 30"][0] > 1 for x in self.ways), 2)
        plain, *otherwise = self.d[self.m.SPELLED].values()
        self.assertTrue(plain < 1 and min(otherwise) > 5)

    def test_found_on_the_way(self):
        found = self.d["by one sign, by two"]
        of = {k: f"{x[0]} of {x[0] + x[1]}" for k, x in found.items()}
        self.assertIn(f"in {of['Linear A']} places, Knossos in {of['Knossos']}, Pylos in {of['Pylos']} (p 0.0004 or "
                      "less)", self.section)
        self.assertLessEqual(max(found[k][2] for k in ("Knossos", "Pylos")), 0.0004)
        some = self.of_100(self.d["if RA2, TA2 and NWA alone do"])
        self.assertIn(f"with them Linear A has {some:.0f} of 100.", self.section)
        self.assertIn("as written {:.0f} of 100, other names at Knossos that are not surely Greek {:.0f}.".format(*(
            self.d["linear_b"][k]["as written"] for k in (self.m.PLACES, self.m.NAMES))), self.section)
        self.assertLess(some, 0.5 * min(self.d["linear_b"][k]["as written"] for k in ("Knossos", "Pylos", "Thebes")))

    def test_the_other_documents(self):
        """FINDINGS and STATE say the same numbers; the number of the section, the local file and the sources stand
        where they should"""
        h, p = self.of_a["as written"]
        one, worst = self.d["by one sign, by two"], f"{self.of_100(self.of_a['worst case']):.0f}"
        low = self.span([x["languages as low as the worst case"] for x in self.ways])
        written, wrong = f"{100 * h / p:.0f} of 100 places ({h} of {p};", self.span(self.at("worst case", 50, 1))
        for rel, sentences in {
                "FINDINGS.md": (f"it is {written}", f"in the Greek of the tablets {self.tablets}.",
                                f"it is {worst}, and {low} of 100 living languages, read alike, have as few.",
                                f"at 50 would strike out {wrong} of 100 true languages."),
                "STATE.md": (f"in {written} the Greek of the tablets in {self.tablets})",
                             f"and in {worst} if the signs", f"strikes out {wrong} of 100 true languages",
                             f"wrong in {self.span([x[self.m.CHOICE][0] for x in self.ways])} of 100 cases")}.items():
            text = flat(rel)
            for sentence in (*sentences, f"in {one['Linear A'][0]} of {sum(one['Linear A'])} places",
                             f"{one['Knossos'][0]} of {sum(one['Knossos'][:2])}"):
                self.assertIn(sentence, text, rel)
        for rel in ("STATE.md", "reports/r791/README.md"):
            self.assertIn(f"ection {self.number}", flat(rel), rel)
        for rel in ("analysis/README.md", "STATE.md", "docs/CORPUS_PROVENANCE.md", "data/provenance/corpus_sources.tsv",
                    "reports/r791/README.md"):
            self.assertIn("LINA_R791_LISTS", flat(rel), rel)


if __name__ == "__main__":
    unittest.main()
