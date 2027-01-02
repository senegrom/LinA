"""R789: was Linear A's d an l? (analysis/r789_d_beside_r.py). The spelling, the count, the lines and the cut lists on
small cases by hand, made-up languages whose answer is known, the committed report made again, and the texts held to it.
No local file is needed."""
import importlib.util
import json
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
SCRIPT = ROOT / "analysis" / "r789_d_beside_r.py"
RESULTS = ROOT / "analysis" / "r789_d_beside_r_results.txt"
FOLDER = ROOT / "reports" / "r789"


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r789_tested", SCRIPT)
        cls.m = sys.modules["r789_tested"] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.d = json.loads((FOLDER / "d_beside_r.json").read_text(encoding="utf-8"))
        cls.known = json.loads((FOLDER / "known_cases.json").read_text(encoding="utf-8"))
        cls.first, cls.second = cls.d["known"]


class TheSpelling(Base):
    def test_which_sound_stands_in_the_series_of_d(self):
        """labyrinthos with M. Lejeune's l is da-pu-ri-to (da-pu2-ri-to- on the tablets of Knossos)"""
        said = {way: "-".join(self.m.spelled("LaPuRiNHoS", way)) for way in ("d", "l", "both", "a th")}
        self.assertEqual(said, {"d": "ra-pu-ri-to", "l": "da-pu-ri-to", "both": "da-pu-ri-to", "a th": "ra-pu-ri-do"})
        self.assertEqual(["-".join(self.m.spelled("DoXa", way)) for way in ("d", "l", "both", "another lateral")],
                         ["do-sa", "to-sa", "do-sa", "to-da"])
        self.assertEqual(["-".join(self.m.spelled("GaHe", way)) for way in ("d", "l", "a th")],
                         ["da-te", "ta-te", "da-de"])

    def test_an_l_follows_the_rules_of_r(self):
        """After a stop or a w it is written, before one it is not, whichever series it stands in"""
        for word, signs in (("KLeWoS", "ke-?e-wo"), ("WLaTa", "wa-?a-ta"), ("aLTa", "a-ta"), ("PoLLa", "po-?a")):
            for way, series in (("d", "r"), ("l", "d")):
                self.assertEqual("-".join(self.m.spelled(word, way)), signs.replace("?", series), (word, way))
                self.assertEqual(self.m.spelled(word, way), tuple(
                    s.replace("r", series) for s in self.m.spelled(word.replace("L", "R"), way)))

    def test_the_different_words_of_a_list(self):
        words = ["DaRa", "DaRa", "Da", "KLeWo", "DaDRa"]
        self.assertEqual(self.m.pool(words, "d"), [("da", "da", "ra"), ("da", "ra"), ("ke", "re", "wo")])
        self.assertEqual(self.m.pool(words, f"d, {self.m.GROUPS}"), [("da", "ra")])


class TheCount(Base):
    rows = staticmethod(lambda *words: [(tuple(w.split("-")), True) for w in words])

    def test_every_place_of_a_word(self):
        code, kind, after = self.m.read([(("da", "ra2", "*301", "a"), True), (("ta", "ra", "ri"), False)])
        letters = [(*self.m.R775.CONSONANTS, "", "?")[c] for c in code]
        self.assertEqual(letters, ["d", "r", "?", "", "t", "r"])                    # the last sign of the second is out
        self.assertEqual((kind.tolist(), after.tolist()), ([0, 1, 1, 2, 0, 1], [1, 2, 3, 5]))

    def test_side_by_side_and_by_chance(self):
        """Each of three consonants before each of the two others once: as by chance. da-da does not count"""
        six = self.rows("da-ri", "ri-da", "da-ti", "ti-da", "ri-ti", "ti-ri", "da-da")
        self.assertEqual(self.m.count(six), {"d-r": [2, 2.0], "d-t": [2, 2.0], "one way": [[1, 1.0], [1, 1.0]]})
        rng = np.random.default_rng(1)
        o = rng.integers(0, 9, (3, 12, 12)) * self.m.NOT_ONE
        e = self.m.chance(o, 200)
        for axis in (1, 2):
            np.testing.assert_allclose(e.sum(axis), o.sum(axis), rtol=1e-6)
        self.assertEqual(float(np.abs(np.einsum("kii->k", e)).sum()), 0)
        ratio = e[0] / np.maximum(e[0][:1], 1e-12)                                   # rows are alike but for a factor
        self.assertAlmostEqual(ratio[4, 5], ratio[4, 9])

    def test_r775_has_the_same_level_of_chance(self):
        """G of R775, made from the table and from chance()"""
        o = np.random.default_rng(2).integers(1, 20, (12, 12)).astype(float)
        part, e = o * self.m.NOT_ONE, self.m.chance(o * self.m.NOT_ONE)
        g = 2 * (part[part > 0] * np.log(part[part > 0] / e[part > 0])).sum()
        self.assertAlmostEqual(g, float(self.m.R775.g_apart(o[None])[0]), places=6)

    def test_the_signs_are_dealt_among_like_places(self):
        """In da-ka, ta-ra a deal puts ra behind da in one of two cases: as few as none in the other. In da-ra, ta-ka
        none has more"""
        for words, share in ((("da-ka", "ta-ra"), 0.5), (("da-ra", "ta-ka"), 1.0)):
            p = self.m.count(self.rows(*words), 3000, np.random.default_rng(3))["d-r"][2]
            self.assertAlmostEqual(p, share, delta=0.04)
        never = self.m.count(self.rows("da-ka-ra", "ta-pa-na"), 500, np.random.default_rng(3))         # nowhere beside
        self.assertEqual(never["d-r"][:1] + never["d-r"][2:], [0, 1.0])

    def test_the_lines(self):
        m = self.m
        self.assertEqual([m.label(*x) for x in ((0.59, 0.009), (0.59, 0.01), (0.6, 0.001), (0.79, 0.5), (0.8, 0.001))],
                         [m.LIKE_L, m.OPEN, m.OPEN, m.OPEN, m.NO_L])
        found = lambda r, t: {"d-r": [r, 10.0], "d-t": [t, 10.0]}
        self.assertEqual([m.as_with_d(found(*x)) for x in ((8, 7), (7, 7), (8, 8))], [True, False, False])


class MadeUpLanguages(Base):
    """Four thousand words. In the one an l never stands in the syllable next to an r, in the other l and r do as they
    like; d keeps away from t in both"""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        rng, cls.lists = random.Random(789), {}
        for avoids in (True, False):
            words = set()
            while len(words) < 4000:
                letters = rng.choices("DLRTKNSMPWJ", (3, 3, 5, 5, 4, 4, 3, 3, 2, 1, 1), k=rng.choice(
                    (2, 3, 3, 4, 4, 5, 6)))
                pairs = {frozenset(x) for x in zip(letters, letters[1:])}
                if frozenset("DT") not in pairs and not (avoids and frozenset("LR") in pairs):
                    words.add("".join(c + rng.choice("aaeiou") for c in letters))
            cls.lists[avoids] = {"set": 1, "kind": "made up", "family": "none", "words": sorted(words)}

    def test_lists_as_large_as_linear_a(self):
        m = self.m
        cut = m.Cut(m.pool(self.lists[True]["words"], "d"), np.random.default_rng(1))
        self.assertTrue(cut.good)
        for _ in range(3):
            rows = m.R775.shared(cut.draw())
            sizes = np.bincount([min(6, len(w)) for w, _ in rows])[2:].tolist()
            self.assertEqual(sizes, [*m.R775.LENGTHS.values()])
            code = m.read(rows)[0]
            for c, goal in zip("dr", m.Cut.GOAL):
                self.assertAlmostEqual((code == m.AT[c]).sum() / goal, 1, delta=0.2)
        self.assertEqual(m.Cut.GOAL.tolist(), [148, 207])
        self.assertFalse(m.Cut(m.pool(self.lists[True]["words"][:300], "d"), np.random.default_rng(1)).good)

    def test_the_forms_of_a_word_stay_together(self):
        """One word of three signs is asked for; its second form stands right behind it and is taken, the next is not"""
        cut = object.__new__(self.m.Cut)
        cut.words, cut.size = [("ka", "ra", "te"), ("ka", "ra", "ti"), ("pa", "ta", "ma"), ("ka", "ra", "to")], {3: 1}
        cut.has, cut.x, cut.of = np.zeros((4, 2)), np.zeros(2), {3: np.arange(4)}
        cut.rng = mock.Mock(gumbel=lambda size: np.array([4.0, 3.0, 2.0, 1.0]))
        self.assertEqual(cut.draw(), cut.words[:2])

    def test_an_l_that_avoids_r_is_seen_and_a_d_is_none(self):
        m, rng = self.m, np.random.default_rng(2)
        got = {avoids: m.one_list(v, rng, 1.05) for avoids, v in self.lists.items()}
        hits = lambda avoids, way: dict(zip(m.HITS, got[avoids][way]["cut"]))
        self.assertEqual(hits(True, "l")[m.LIKE_L], m.DRAWS)
        self.assertEqual([hits(True, way)[m.NO_L] for way in "ld"], [0, m.DRAWS])
        self.assertGreaterEqual(hits(True, "d")[m.BOTH], m.DRAWS - 1)
        self.assertEqual(hits(False, "l")[m.LIKE_L], 0)                                    # here an l cannot be told
        self.assertGreaterEqual(hits(False, "l")[m.NO_L], m.DRAWS - 1)
        self.assertLess(hits(False, "l")[m.BOTH], m.DRAWS / 2)            # but it stands beside t as often as it likes
        self.assertEqual(sorted(got[True]), ["both", "d", f"d, {m.GROUPS}", "l", f"l, {m.GROUPS}"])

    def test_the_second_set_is_not_cut(self):
        v = {**self.lists[True], "set": 2, "words": self.lists[True]["words"][:900]}
        got = self.m.one_list(v, np.random.default_rng(3), 1.05)
        self.assertTrue(all("cut" not in x for x in got.values()))
        self.assertEqual(got["l"]["whole"][0], 0)
        languages_for_their_th = self.m.one_list({**v, "set": 1, "kind": self.m.WITH_TH}, np.random.default_rng(3), 1)
        self.assertEqual(languages_for_their_th, {})


class TheReport(Base):
    def test_rates_by_hand(self):
        """Two lists of one family and one of another; of the second set the list with too few pairs is out"""
        m = self.m
        row = lambda which, family, cut, whole: {"set": which, "kind": "", "family": family, "d": {
            "whole": whole} | ({"cut": cut} if cut else {})}
        some = {"a": row(1, "x", [0, 10, 5, 2, 1.0, 0.5], [9, 10.0, 5, 10.0]),
                "b": row(1, "x", [10, 0, 0, 0, 0.4, 0.9], [4, 10.0, 9, 10.0]),
                "c": row(1, "y", [0, 10, 10, 10, 1.2, 0.4], [12, 10.0, 4, 10.0]),
                "e": row(2, "y", None, [8, 10.0, 7, 10.0]), "f": row(2, "y", None, [20, 10.0, 8, 10.0]),
                "g": row(2, "y", None, [9, 9.9, 1, 50.0])}
        first, second = m.rates(some)
        self.assertEqual([first["d"][k][0] for k in m.HITS], [33.3, 66.7, 50.0, 40.0])
        self.assertEqual(first["d"]["families"], [2, 25.0, 75.0, 62.5, 55.0])
        self.assertEqual([first["d"][k] for k in ("in the middle", "whole lists", "together")], [[1, 0.5], 3, [25, 30]])
        self.assertEqual(second["d"], {"lists": 2, "d-r 0.8 or more": 100.0, m.BOTH: 50.0, "in the middle": [1.4, 0.75],
                                       "whole lists": 3, "together": [37.0, 29.9]})

    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(self.m.build(self.known), self.d)
        self.assertEqual("\n".join(self.m.results_lines(self.d)) + "\n", RESULTS.read_text(encoding="utf-8"))

    def test_without_the_local_file_nothing_changes(self):
        path = FOLDER / "known_cases.json"
        before = path.read_bytes()
        with mock.patch.dict(os.environ, {"LINA_R789_SOUNDS": ""}):
            with self.assertRaisesRegex(SystemExit, "LINA_R789_SOUNDS is missing.*nothing was counted"):
                self.m.main(["--known-case"])
        for wrong in (["--all"], ["--known-case", "9", "x"]):
            with self.assertRaisesRegex(SystemExit, "Usage"):
                self.m.main(wrong)
        self.assertEqual(path.read_bytes(), before)

    def test_the_next_call_goes_on_and_a_list_comes_out_alike(self):
        words = {f"list {i}": {"set": 2, "kind": "k", "family": "f", "words": [
            f"{a}{v}{b}{w}{c}a" for a in "DLRT" for b in "DLRTK" for c in "RTLD" for v in "aei" for w in "ou"][i:]}
                 for i in range(3)}
        with tempfile.TemporaryDirectory() as folder:
            sounds, known = Path(folder) / "sounds.json", Path(folder) / "known.json"
            sounds.write_text(json.dumps(words), encoding="utf-8")
            with mock.patch.dict(os.environ, {"LINA_R789_SOUNDS": str(sounds)}), mock.patch.multiple(
                    self.m, KNOWN_JSON=known, FOLDER=Path(folder)), mock.patch("builtins.print"):
                self.m.known_case(1e9)
                whole = json.loads(known.read_text(encoding="utf-8"))
                known.write_text(json.dumps({k: whole[k] for k in ("list 0", "list 2")}), encoding="utf-8")
                self.m.known_case(0)
                self.assertEqual(sorted(json.loads(known.read_text(encoding="utf-8"))), ["list 0", "list 2"])
                self.m.known_case(1e9)
                self.assertEqual(json.loads(known.read_text(encoding="utf-8")), whole)
        self.assertEqual([*whole], ["list 0", "list 1", "list 2"])
        self.assertEqual(sorted(whole["list 1"])[:3], ["both", "d", f"d, {self.m.GROUPS}"])

    def test_the_known_lists_are_whole(self):
        n = lambda which: sum(v["set"] == which for v in self.known.values())
        self.assertEqual((n(1), n(2)), (199, 464))
        for v in self.known.values():
            for way, x in v.items():
                if way in self.m.WAYS:
                    self.assertEqual(len(x["whole"]), 4)
                    self.assertEqual("cut" in x and v["set"] == 2, False)
                    self.assertTrue(all(0 <= k <= self.m.DRAWS for k in x.get("cut", [])[:4]))

    def test_the_program(self):
        """Compact, plain, no path of a machine, and no word of Linear A printed: what follows a first A-, I- or JA- is
        still to be counted, and nobody should see it here"""
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertLessEqual(text.count("\n"), 330)
        self.assertLessEqual(max(map(len, text.split("\n"))), 120)
        self.assertNotRegex(text, r"[A-Za-z]:[\\/]")
        printed = RESULTS.read_text(encoding="utf-8")
        self.assertNotRegex(printed, r"\b(?:A|I|JA)-[A-Z]{1,2}\b")


class TheDocuments(Base):
    """Every number of the texts against the report"""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        text = flat("docs/REEVALUATION_2026_09.md")
        start = re.search(r"## \d+\. Was Linear A's \*d\* an \*l\*", text).start()
        cls.section = re.split(r" ## \d+\. ", text[start:])[0]
        cls.number = re.match(r"## (\d+)", cls.section)[1]
        cls.share = staticmethod(lambda way: sorted([cls.first[way][cls.m.BOTH][0], cls.second[way][cls.m.BOTH]]))

    def test_the_table_of_the_section(self):
        """Of 100 known lists, those of the second set in brackets; the numbers that decide stand in bold"""
        m = self.m
        for way, head, bold in (("d", "*d*", "**"), ("l", "*l*", "**"), ("both", "*l* and *d*", "")):
            one, two = self.first[way], self.second[way]
            self.assertIn(f"| {head} | {one['lists']} ({two['lists']}) | {one[m.LIKE_L][0]:.0f} | {one[m.NO_L][0]:.0f} "
                          f"({two['d-r 0.8 or more']:.0f}) | {bold}{one[m.BOTH][0]:.0f} ({two[m.BOTH]:.0f}){bold} |",
                          self.section)

    def test_the_numbers_of_linear_a(self):
        d, m, pair = self.d, self.m, lambda x: f"{x[0]} for {x[1]}"
        a, by_sign, b = d["linear_a"], d["without one"]["sign"], d["linear_b"]
        (r, t), ratio = (a["d-r"], a["d-t"]), m.times
        self.assertEqual((d["label"], d[m.BOTH]), (m.NO_L, True))
        part = {k: (pair(x["d-r"]), pair(x["d-t"])) for k, x in d["parts"].items()}
        low, high = d["without one"]["word"]
        for sentence in (
                f"*d* beside *r* {r[0]} times for {r[1]} by chance ({ratio(r):.2f}, p {r[2]:.2f})",
                f"*d* beside *t* {t[0]} times for {t[1]} ({ratio(t):.2f}, p {t[2]:.3f})",
                "At Haghia Triada it is {} and {}".format(*part["Haghia Triada"]),
                "elsewhere {} and {}".format(*part["found only elsewhere"]),
                "on clear readings {} and {}".format(*part["clear readings alone"]),
                f"Without any one word the first is {low:.2f} to {high:.2f} of chance",
                f"without any one sign {by_sign['da']:.2f} (DA) to {max(by_sign.values()):.2f}",
                "{:.2f} and {:.2f} at Knossos, {:.2f} and {:.2f} at Pylos".format(*(
                    ratio(b[site][k]) for site in ("Knossos", "Pylos") for k in ("d-r", "d-t"))),
                f"R775's {d['words']} words", "a known *l* has both numbers in {} ({}) of 100 lists, a known *d* in "
                "{} ({})".format(*(f"{np.ravel(some[f'{way}, {m.GROUPS}'][m.BOTH])[0]:.0f}" for way in "ld"
                                   for some in (self.first, self.second))),
                "(Haghia Triada alone, with {:.2f} for *t*, misses the line of {}.)".format(
                    ratio(d["parts"]["Haghia Triada"]["d-t"]), m.APART_FROM_T)):
            self.assertIn(sentence, self.section)
        self.assertEqual(min(by_sign.values()), by_sign["da"])
        other = self.second["another lateral"]
        self.assertEqual(other["whole lists"], 11)
        self.assertIn("eleven languages: {:.0f} for {:.0f}".format(*other["together"]), self.section)

    def test_what_the_sentences_rest_on(self):
        """A known d has both numbers many times as often as a known l, in every family and without groups like tr too;
        l and r avoid each other, d and r do not, d and t do"""
        m = self.m
        by_family = lambda way: [self.first[way]["families"][1 + m.HITS.index(m.BOTH)]]
        for d, l in ((self.share("d"), self.share("l")), (by_family("d"), by_family("l")), (
                self.share(f"d, {m.GROUPS}"), self.share(f"l, {m.GROUPS}"))):
            self.assertGreater(min(d), 5 * max(l))
        middle = {way: self.first[way]["in the middle"] for way in "dl"}
        self.assertTrue(middle["l"][0] < m.LOW < m.HIGH < middle["d"][0])
        self.assertTrue(middle["d"][1] < m.APART_FROM_T < middle["l"][1])
        self.assertGreater(min(self.share("both")), 10)                                    # so one series stays open

    def test_the_other_documents(self):
        d, l = ([f"{x:.0f}" for x in self.share(way)] for way in "dl")
        a = self.d["linear_a"]
        for rel in ("STATE.md", "FINDINGS.md"):
            text = flat(rel)
            self.assertIn(f"*r* {a['d-r'][0]} times for {a['d-r'][1]} by chance", text, rel)
            self.assertIn(f"*t* {a['d-t'][0]} times for {a['d-t'][1]}", text, rel)
            self.assertIn(f"in {d[0]} to {d[1]} of 100 lists", text, rel)
        self.assertIn(f"a known *l* in {l[0]} to {l[1]}.", flat("STATE.md"))
        self.assertIn(f"in {l[0]} to {l[1]} of 100 with *l*", flat("FINDINGS.md"))
        for rel in ("STATE.md", "reports/r789/README.md"):
            self.assertIn(f"ection {self.number}", flat(rel), rel)
        for rel in ("analysis/README.md", "docs/CORPUS_PROVENANCE.md", "data/provenance/corpus_sources.tsv"):
            self.assertIn("LINA_R789_SOUNDS", flat(rel), rel)


if __name__ == "__main__":
    unittest.main()
