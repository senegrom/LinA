"""R790: how many signs can have another sound than in Linear B? (analysis/r790_signs_with_another_sound.py). The signs
made wrong, what the count cannot see, the rates, the densities and the even bet on small cases by hand, the committed
report made again from the known lists, and the texts held to it. No local file is needed."""
import importlib.util
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r790_signs_with_another_sound.py"
RESULTS = ROOT / "analysis" / "r790_signs_with_another_sound_results.txt"
FOLDER = ROOT / "reports" / "r790"


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r790_tested", SCRIPT)
        cls.m = sys.modules["r790_tested"] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.d = json.loads((FOLDER / "signs_with_another_sound.json").read_text(encoding="utf-8"))
        cls.known = json.loads((FOLDER / "known_cases.json").read_text(encoding="utf-8"))
        cls.hundred, cls.like = cls.d["a hundred languages"], cls.d["lists like Linear A"]


class WrongSounds(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        names = cls.m.R775.r767().R761.linear_b()
        cls.signs = cls.m.R775.tally(w for k in ("the others", "Greek beyond doubt") for w in names[
            f"names of Knossos, {k}"])

    def test_the_rarest_signs_exchange_their_sounds(self):
        m, signs = self.m, self.signs
        now = m.rarest(signs, 0.3, np.random.default_rng(1))
        k = 2 * round(0.3 * len(signs.names) / 2)
        line = sorted(signs.often)[k - 1]                                                 # as often as the k-th rarest
        other = signs.consonant != now.consonant
        self.assertTrue((signs.often[other] <= line).all())
        self.assertTrue(0.7 * k <= other.sum() <= k, (other.sum(), k))
        for x in ("consonant", "vowel"):                                                    # exchanged, none made up
            self.assertEqual(sorted(getattr(signs, x)), sorted(getattr(now, x)))
            self.assertGreaterEqual((getattr(signs, x) != getattr(now, x)).sum(), 0.7 * k, x)
        places = m.wrong(signs, now)
        self.assertLess(places[1], places[0] / 2)                                                # they weigh little
        self.assertEqual(m.wrong(signs, signs), [0, 0])
        self.assertTrue((signs.next == now.next).all() and signs.names == now.names)

    def test_two_kinds_of_vowels(self):
        m, signs = self.m, self.signs
        now = m.two_kinds(signs, np.random.default_rng(1))
        high = lambda x: np.isin(x.vowel, [m.R775.VOWELS.index(v) for v in "iu"])
        self.assertTrue((high(signs) == high(now)).all() and (signs.consonant == now.consonant).all())
        self.assertFalse((signs.vowel == now.vowel).all())

    def test_two_whole_series_that_exchange_their_consonants_are_not_seen(self):
        """The count knows groups, not sounds: to the last digit, for the consonants and for the vowels"""
        m, c = self.m, self.m.R775.CONSONANTS.index
        swap = np.arange(12)
        swap[[c("d"), c("r")]] = c("r"), c("d")
        swap[[c("k"), c("s")]] = c("s"), c("k")
        now = m.replace(self.signs, consonant=swap[self.signs.consonant])
        was, got = (m.R775.test(x, "consonants", 199, 5)["sum"] for x in (self.signs, now))
        self.assertAlmostEqual(was, got, places=9)
        was, got = (m.R775.values(m.R775.damped(x, 100), x.vowel[None], "vowels")[0] for x in (self.signs, now))
        np.testing.assert_allclose(was, got)                                       # the vowels are dealt in like groups

    def test_wrong_sounds_make_both_numbers_smaller(self):
        m, rng = self.m, np.random.default_rng(4)
        right = m.both(self.signs, rng)
        wrong = np.mean([m.both(m.R775.exchanged(self.signs, 0.5, rng), rng) for _ in range(4)], 0)
        self.assertTrue((wrong < np.array(right) / 2).all(), (right, wrong))

    def test_one_language(self):
        m = self.m
        pool = m.R775.r767().R761.linear_b()["names of Knossos, the others"]
        got = m.one_language(lambda: pool, np.random.default_rng(1), 2)
        self.assertEqual([len(got[m.BY_LOT]), len(got[m.RAREST]), len(got[m.TWO_KINDS])], [6, 6, 2])
        self.assertEqual({len(x) for some in got[m.BY_LOT] for x in some}, {2})
        self.assertEqual(got[m.RAREST][0], [x[:1] for x in got[m.BY_LOT][0]])                # nothing wrong: the same
        self.assertEqual([x[0] for x in got[m.TWO_KINDS]], [x[0] for x in got[m.BY_LOT][0]])
        lot, rare = (np.array(got["wrong"][way]) for way in (m.BY_LOT, m.RAREST))
        for x in (lot, rare):
            np.testing.assert_allclose(x[:, 0], 100 * np.array(m.SHARES), atol=4)
        self.assertTrue((rare[1:4, 1] < lot[1:4, 1] / 2).all())

    def test_lists_like_linear_a(self):
        """Twenty-seven languages, each with random numbers of its own"""
        m = self.m
        every = (*m.R775.LIKE, *m.R781.LIKE_SECOND)
        with mock.patch.object(m.R775, "lists", lambda which: dict.fromkeys(every, ["x"])), mock.patch.object(
                m.R781, "LikeLinearA", lambda pool, rng: rng.integers(1 << 60)):
            some = lambda only: {x[1]: x[2] for x in m.like_linear_a({(m.R775.LIKE_A, y) for y in only})}
            made = some(every)
            self.assertEqual((len(made), len({*made.values()})), (27, 27))
            self.assertEqual(some(["Turkish", "Xhosa"]), {x: made[x] for x in ("Turkish", "Xhosa")})
            self.assertEqual([x[4] for x in m.like_linear_a({(m.R775.LIKE_A, "Turkish")})], [10])


class WhatComesOfIt(Base):
    def test_near(self):
        m = self.m
        x = np.array([[1.0, 2.0], [1.8, 2.0], [1.8, 2.8]])
        np.testing.assert_allclose(m.near(x, (1, 2), 0.8), np.exp([0, -0.5, -1]))
        np.testing.assert_allclose(m.near(x[:, :1], (1, 2), 0.8), np.exp([0, -0.5, -0.5]))

    def test_crossing(self):
        """From 10 to 2.5 of 100 between a tenth and three tenths: 5 lies in the middle, by the logarithms"""
        self.assertAlmostEqual(self.m.crossing([0, 10, 30], [40, 10, 2.5]), 20)
        self.assertAlmostEqual(self.m.crossing([0, 10, 30], [40, 5, 1]), 10)
        self.assertEqual([self.m.crossing([0, 10, 30], x) for x in ([40, 20, 9], [4, 2, 1])], [30, 0])

    def test_an_even_bet(self):
        """All shares alike: half below 25, 95 below 47.5 of 100 up to a half; above a fifth 60, above a third 33"""
        got = self.m.bet([0, 25, 50], [1, 1, 1])
        for x, want in zip(got, (25, 47.5, 60, 33.3)):
            self.assertAlmostEqual(x, want, delta=0.2)
        self.assertLess(self.m.bet([0, 25, 50], [1, 0, 0])[1], 25)

    def test_all_numbers_of_two_made_up_languages(self):
        """One language whose lists with no wrong sign are as clear as 7 and 5, one where half are; with wrong signs
        both numbers fall. Two kinds of vowels give Linear A's two numbers in the one, and the vowels' alone in the
        other"""
        m = self.m
        lists = lambda *x: [[list(y)] * 2 for y in x]
        a = {m.BY_LOT: lists((7, 5), (7, 5), (1, 1), (1, 1), (1, 1), (1, 1)), m.TWO_KINDS: [[7, 5]] * 2}
        b = {m.BY_LOT: [[[7, 9], [1, 1]], *lists((7, 5), (1, 1), (1, 1), (1, 1), (1, 1))], m.TWO_KINDS: [[1, 5]] * 2}
        same = {m.RAREST: [[[7]] * 2] * 3 + [[[1]] * 2] * 3, "wrong": {
            way: [[x, x / k] for x in (0, 10, 20, 30, 40, 50)] for way, k in ((m.BY_LOT, 1), (m.RAREST, 2))}}
        got = m.measured({f"{k}, {m.R775.LIKE_A}": v | same for k, v in (("a", a), ("b", b))}, (m.R775.LIKE_A,),
                         (7, 5), np.random.default_rng(1))
        self.assertEqual((got["languages"], got["lists"]), (2, 4))
        clear = lambda way: [x[0] for x in got[way]["consonants as clear as in Linear A"]]
        self.assertEqual((clear(m.BY_LOT), clear(m.RAREST)), ([75, 100, 0, 0, 0, 0], [100, 100, 100, 0, 0, 0]))
        self.assertEqual([x[0] for x in got["vowels as weak as in Linear A"]], [75, 100, 100, 100, 100, 100])
        self.assertEqual([x[0] for x in got["both numbers foretold, none wrong = 1"]], [1, 2, 0, 0, 0, 0])  # 1/2 and 1
        self.assertEqual(got["by the consonants alone"], [1, 1.3, 0, 0, 0, 0])
        self.assertEqual([x[0] for x in got[m.TWO_KINDS].values()], [2, 1])         # the vowels' number twice as often
        self.assertEqual(got[m.RAREST]["wrong, of 100 signs and of 100 places"][2], [20, 10])


class TheReport(Base):
    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(self.m.build(self.known), self.d)
        self.assertEqual("\n".join(self.m.results_lines(self.d)) + "\n", RESULTS.read_text(encoding="utf-8"))

    def test_linear_as_numbers_are_those_of_the_registered_run(self):
        run = json.loads((ROOT / "reports" / "r775" / "sounds_inside.json").read_text(encoding="utf-8"))["decides"]
        self.assertEqual(self.d["linear_a"], [round(run[q]["sum"], 2) for q in ("consonants", "vowels")])
        self.assertEqual(self.d["linear_a"], [6.88, 4.90])

    def test_the_known_lists_are_whole(self):
        m, n = self.m, {kind: sum(k.endswith(kind) for k in self.known) for kind in self.m.LISTS}
        self.assertEqual([*n.values()], [23, 77, 27])
        for name, v in self.known.items():
            for way in (m.BY_LOT, m.RAREST):
                self.assertEqual([len(x) for x in v[way]], [m.LISTS[name.rsplit(", ", 1)[1]]] * len(m.SHARES), name)

    def test_without_the_local_lists_nothing_changes(self):
        path = FOLDER / "known_cases.json"
        before = path.read_bytes()
        with mock.patch.dict(os.environ, {"LINA_R770_LISTS": ""}):
            with self.assertRaisesRegex(SystemExit, "a local file is missing.*nothing was made"):
                self.m.main(["--known-case"])
        for wrong in (["--all"], ["--known-case", "9", "x"]):
            with self.assertRaisesRegex(SystemExit, "Usage"):
                self.m.main(wrong)
        self.assertEqual(path.read_bytes(), before)

    def test_the_next_call_goes_on(self):
        """Two languages; the one that is there stays, the other is made; a third call begins anew"""
        m, made = self.m, []

        def some(kind, language, only):
            if (kind, language) in only:
                made.append(language)
                yield kind, language, None, None, 1
        with tempfile.TemporaryDirectory() as folder, mock.patch.multiple(
                m.R775, alone=lambda _, samples, only: some(m.R775.AS_THEY_ARE, "a", only), LIKE=("b",),
                lists=lambda which: {"a": 0} if which == 1 else {}, local=lambda *x: 0), mock.patch.object(
                m.R781, "LIKE_SECOND", ()), mock.patch.multiple(
                m, FOLDER=Path(folder), KNOWN_JSON=Path(folder) / "known.json",
                one_language=lambda *x: {"n": len(made)}, like_linear_a=lambda only: some(
                    m.R775.LIKE_A, "b", only)), mock.patch("builtins.print"):
            (Path(folder) / "known.json").write_text('{"b, like Linear A": {"n": 9}}', encoding="utf-8")
            m.known_case(1e9)
            first = json.loads((Path(folder) / "known.json").read_text(encoding="utf-8"))
            m.known_case(1e9)
        self.assertEqual(first, {"a, as they are": {"n": 1}, "b, like Linear A": {"n": 9}})
        self.assertEqual(made, ["a", "a", "b"])

    def test_the_program(self):
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertLessEqual(text.count("\n"), 330)
        self.assertLessEqual(max(map(len, text.split("\n"))), 120)
        self.assertNotRegex(text, r"[A-Za-z]:[\\/]")


class TheDocuments(Base):
    """Every number of the texts against the report"""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        text = flat("docs/REEVALUATION_2026_09.md")
        start = text.index("**2. How many signs (R790).**")
        cls.section = re.split(r" ## \d+\. ", text[start:])[0]
        cls.number = re.findall(r" ## (\d+)\. ", text[:start])[-1]
        cls.clear = [x[0] for x in cls.hundred[cls.m.BY_LOT]["consonants as clear as in Linear A"]]

    def test_the_table_of_the_section(self):
        """The hundred languages, and in brackets the lists like Linear A"""
        shown, one = self.m.R775.shown, lambda x: [y[0] for y in x]
        rate = lambda a, b: " | ".join(f"{shown(x)} ({shown(y)})" for x, y in zip(a, b))
        both = "both numbers foretold, none wrong = 1"
        for head, cells in (
                ("signs with a wrong sound, of 100", " | ".join(f"{100 * x:.0f}" for x in self.m.SHARES)),
                ("consonants as clear as in Linear A, of 100 lists", rate(*(one(
                    x[self.m.BY_LOT]["consonants as clear as in Linear A"]) for x in (self.hundred, self.like)))),
                ("vowels as weak as in Linear A, of 100 lists", rate(*(one(
                    x["vowels as weak as in Linear A"]) for x in (self.hundred, self.like)))),
                ("how well both are foretold, none wrong = 1", "1 (1) | " + " | ".join(f"{x} ({y})" for x, y in zip(
                    one(self.hundred[both])[1:], one(self.like[both])[1:])))):
            self.assertIn(f"| {head} | {cells} |", self.section)

    def test_the_sentences_of_the_section(self):
        m, x, y = self.m, self.hundred, self.like
        ratio, limits = x["both numbers foretold, none wrong = 1"], "(95%: {:.1f} to {:.0f} times)"
        two = [z[m.TWO_KINDS]["by both"][0] for z in (x, y)]
        for sentence in (
                limits.format(*ratio[1][1:]), "{:.0f} times as well ({:.0f}), with no sign wrong".format(*two),
                "{} for the consonants and {:.2f} for the vowels".format(*self.d["linear_a"]),
                f"In brackets {y['languages']} languages",
                "{:.0f} ({:.0f}) of 100 cases lie above a third".format(*(
                    z["an even bet: half below, 95 below, above a fifth, above a third"][3][0] for z in (x, y))),
                "five of 100 lists are as clear with {:.0f} of 100 signs, by lot with {:.0f}".format(*(
                    x[way]["five of 100 as clear, signs wrong"][0] for way in (m.RAREST, m.BY_LOT)))):
            self.assertIn(sentence, self.section)
        self.assertEqual((x["languages"], x["lists"]), (100, 600))
        self.assertTrue(all(2.5 <= z[i][0] < 3.6 for z in (ratio, y["both numbers foretold, none wrong = 1"])
                            for i in (1, 2)))                                                              # three times
        self.assertLess(ratio[1][1], 1)                                                                # but not sure
        self.assertGreater(min(two), 2 * 3.5)                                                # two kinds do better
        for z in (x, y):                                                       # a third or more is hardly possible
            of_100 = [a[0] for a in z[m.BY_LOT]["consonants as clear as in Linear A"]]
            self.assertTrue(of_100[3] < 3 and max(of_100[4:]) < 1 and of_100[0] > 15 * of_100[3], of_100)

    def test_the_other_documents(self):
        shown, none, tenth, fifth, three = self.m.R775.shown, *self.clear[:4]
        said = (f"{shown(none)} show the consonants as clearly as Linear A if no sign is wrong, {shown(tenth)} with a "
                f"tenth wrong, {shown(fifth)} with a fifth, {shown(three)} with three in ten")
        self.assertIn(said, flat("FINDINGS.md"))
        said = (f"With no sign wrong {shown(none)} of 100 known lists show the consonants as clearly as Linear A, with "
                f"a tenth wrong {shown(tenth)}, a fifth {shown(fifth)}, three in ten {shown(three)}.")
        self.assertIn(said, flat("STATE.md"))
        for rel in ("STATE.md", "reports/r790/README.md", "analysis/r790_signs_with_another_sound.py"):
            self.assertIn(f"ection {self.number}", flat(rel), rel)
        self.assertIn("r790_signs_with_another_sound.py", flat("analysis/README.md"))


if __name__ == "__main__":
    unittest.main()
