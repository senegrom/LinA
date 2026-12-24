"""R757: the counts behind what the corrected short paper says of names and endings. The parts that take seconds are
made again and are the committed report's, real names among them; the long ones (the lean by the list, the power of the
first test) are made again in small runs; their helpers are tried on small made-up cases whose answer is counted by
hand; the numbers that the documents quote are typed here; and the table of the pages held against the print adds up to
what its head says."""
import csv
import importlib.util
import json
import math
import os
import random
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "analysis/r757_names_and_endings_again.py"                                    # reads the current corpus
REPORT = ROOT / "reports" / "r757" / "names_and_endings_again.json"
RESULTS = ROOT / "analysis" / "r757_names_and_endings_again_results.txt"
PAGES = ROOT / "reports" / "r757" / "held_against_the_print.tsv"


def load():
    spec = importlib.util.spec_from_file_location("t757", ROOT / SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["t757"] = mod
    spec.loader.exec_module(mod)
    return mod


class NamesAndEndings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()
        cls.r748 = cls.m._load("t757_r748", "analysis/r748_other_languages_control.py")
        cls.r701 = cls.r748._load("t757_r701", "analysis/r701_formant_transfer_crossfit.py")
        cls.r750 = cls.m._load("t757_r750", "analysis/r750_short_paper_numbers.py")
        cls.r751 = cls.m._load("t757_r751", "analysis/r751_words_in_both_scripts.py")
        cls.r687 = cls.m._load("t757_r687", "analysis/r687_grid_consistency_minimal_pairs.py")
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.words = cls.m.words_of_linear_a(cls.r750)

    # ------------------------------------------------------------------------------------------ made again
    def test_the_short_parts_are_made_again(self):
        times = json.loads((ROOT / "reports" / "r751" / "words_in_both_scripts.json").read_text(encoding="utf-8"))[
            "ratio"]["whole"]
        m, r = self.m, self.report
        self.assertEqual(m.whole_names(self.r750, self.r751, self.r701.r692, times), r["whole_names"])
        self.assertEqual(m.single_readings(self.r751, self.r687, times), r["single_readings"])
        self.assertEqual(m.second_test(self.words, self.r750), r["second_test"])
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(m.results_lines(r)) + "\n")

    def test_the_beginnings_and_the_words_are_counted_again(self):
        """The counts of the long parts without their draws."""
        value = {}
        for which, (lexicon, names) in self.m.lists().items():
            ways = [("as_printed", (), ()), ("six_entries_moved", self.m.SIX, ())]
            if which == "first":
                ways.append(("six_entries_moved and three missed names added", self.m.SIX, self.m.MISSED))
            for how, moved, added in ways:
                mine = names - set(moved) | set(added)
                v = value[which, how] = self.m.value_of(mine, lexicon - mine, self.r701)
                x = self.report["names_by_list"][f"{which}, {how}"]
                got = self.r748.linear_a(self.r701, self.r748.CURRENT)[0]
                self.assertEqual([x[k] for k in ("names", "beginnings", "before_names_only",
                                                 "before_other_words_only")],
                                 [len(mine), len(got)] + [sum(v.get(p) == k for p in got) for k in (1, -1)])
        self.assertNotEqual(value["first", "as_printed"], value["second", "as_printed"])
        entries = [t for t in self.r748.linear_a_words(self.r701, self.m.CURRENT)[0] if len(t) >= 2]
        self.assertEqual(self.report["first_test"]["words"], len(entries))
        p = self.m.first_test([list(t) for t in sorted(entries)], random.Random("757/first"), 999)
        self.assertEqual(self.report["first_test"]["linear_a"], round(p, 3))
        plain = [t.split("-") for t, on in self.words.items() if on and t.count("-") >= 2
                 and all(map(self.m.PLAIN.fullmatch, t.split("-")))]
        for key, ratio in (("linear_a", False), ("linear_a_by_the_ratio", True)):
            high, vowel = self.m.stands_out(plain, ratio)
            self.assertEqual([round(high, 1), vowel], self.report["favourite_last_vowel"][key])

    @unittest.skipUnless(os.environ.get("LINA_NORTHEURALEX"), "needs NorthEuraLex (LINA_NORTHEURALEX)")
    def test_the_languages_are_counted_again(self):
        plain = [t.split("-") for t, on in self.words.items() if on and t.count("-") >= 2
                 and all(map(self.m.PLAIN.fullmatch, t.split("-")))]
        self.assertEqual(self.m.favourite_last_vowel(plain, self.r748, Path(os.environ["LINA_NORTHEURALEX"])),
                         self.report["favourite_last_vowel"])

        self.assertEqual(self.m.by_one_length(self.r748, self.r751, self.r687, Path(os.environ["LINA_NORTHEURALEX"])),
                         self.report["by_one_length"])

    def test_real_names_are_counted_again(self):
        self.assertEqual(self.m.real_names(self.r748, self.r701), self.report["real_names"])
        self.assertEqual(self.m.real_names(self.r748, self.r701, shared=True),
                         self.report["real_names_with_the_shared"])

    def test_the_test_sees_names_that_are_alike(self):
        """The control that real_names() lacks: the names of Pylos against the lists of Pylos itself are found."""
        at = {t: set(row["sites"].split(",")) for t, row in self.m.table("lb_lexicon.tsv").items()}
        names = self.m.lists()["first"][1]
        here = {t for t in at if "PY" in at[t]}
        value = self.m.value_of(here & names, here - names, self.r701)
        mine = [tuple(self.r701.r692.signs_of(t)) for t in sorted(here & names)]
        got = self.r748.run_language("control", mine, value, 150, 2)
        self.assertTrue(all(x["p"] < 0.01 for x in got["samples"]), got["samples"])

    def test_one_row_of_the_lean_and_of_the_power_is_counted_again(self):
        """Few sets, the first 250 of the 4,000, and four of the forty samples, with their own seeds."""
        key = "first, six_entries_moved"
        got = self.m.names_by_list(self.r748, self.r701, 250, only={key})[key]
        want = self.report["names_by_list"][key]
        self.assertEqual({k: got[k] for k in got if k != "p"}, {k: want[k] for k in want if k != "p"})
        self.assertAlmostEqual(got["p"], want["p"], delta=0.07)
        entries = [list(t) for t in sorted(self.r748.linear_a_words(self.r701, self.m.CURRENT)[0]) if len(t) >= 2]
        few = self.m.power_of_the_first_test(entries, 4)
        self.assertTrue(few["first list, names"][0] >= 3 and few["first list, other words"][0] <= 1, few)

    def test_the_lines_are_at_one_in_a_hundred(self):
        words, lengths = {"KA-RA-TA", "KA-RA-TO", "KO-RA-TA"}, {3: 2}
        for p, seen in ((0.01, 3), (0.02, 0)):
            with mock.patch.object(self.m, "first_test", lambda some, rng, p=p: p):
                self.assertEqual(self.m.seen_by_the_first_test(words, lengths, 3, random.Random(1)), seen)
            rows = {"samples": [{"surplus": 0.1, "p": p - 0.001}] * 8}
            with mock.patch.object(self.r748, "run_language", lambda *a, rows=rows: rows):
                got = self.m.real_names(self.r748, self.r701)
            self.assertEqual({x["p_below_0.01"] for x in got.values()}, {8 if seen else 0})
        with self.assertRaises(ValueError):                             # a list with too few words of a length
            self.m.seen_by_the_first_test(words, {3: 4}, 1, random.Random(1))

    # ------------------------------------------------------------------------------------------ by hand
    def test_the_lists(self):
        got = self.m.lists()
        for which, (lexicon, names) in got.items():
            self.assertLess(names, lexicon, which)
            self.assertLessEqual(set(self.m.SIX), names, which)
        self.assertLessEqual(set(self.m.MISSED), got["first"][0] - got["first"][1])
        self.assertEqual(got["joined"], (got["first"][0] | got["second"][0], got["first"][1] | got["second"][1]))
        self.assertEqual([len(x[1]) for x in got.values()],
                         [self.report["names_by_list"][f"{k}, as_printed"]["names"] for k in got])

    def test_the_value_of_a_beginning(self):
        # the beginning is the first two signs of a word of three or more: ka-ra before a name and another word, pa-ra
        # before a name only, to-ro before another word only
        got = self.m.value_of({"ka-ra-jo", "pa-ra-te"}, {"ka-ra-to", "to-ro-no"}, self.r701)
        self.assertEqual(sorted(got.values()), [-1, 0, 1])
        self.assertEqual(self.m.value_of({"pa-ra-te"}, set(), self.r701), {p: 1 for p in got if got[p] == 1})

    def test_the_unevenness_by_hand(self):
        # after A and after C always B: the last sign is certain; before B stand A twice and C once
        words = [["A", "B"], ["A", "B"], ["C", "B"]]
        first = -(2 / 3 * math.log2(2 / 3) + 1 / 3 * math.log2(1 / 3))
        self.assertAlmostEqual(self.m.unevenness(words), 0 - first)
        self.assertAlmostEqual(self.m.unevenness([t[::-1] for t in words]), first)

    def test_the_first_test_sees_a_language_with_endings(self):
        rng = random.Random(1)
        ends = [[rng.choice("KLMNPRST") + str(rng.randrange(6)), rng.choice("KLMNPRST") + str(rng.randrange(6)),
                 rng.choice(("JO", "TA"))] for _ in range(150)]
        self.assertLessEqual(self.m.first_test(ends, random.Random(2)), 0.01)
        self.assertGreater(self.m.first_test([t[::-1] for t in ends], random.Random(2)), 0.9)
        # the same words, all of them or none of them misread
        words, lengths = {"-".join(t) for t in ends}, {3: 100}
        self.assertEqual(self.m.seen_by_the_first_test(words, lengths, 3, random.Random(3)), 3)
        self.assertEqual(self.m.seen_by_the_first_test(words, lengths, 3, random.Random(3), 1.0), 0)
        # half of them, and for the other half the same words read backwards, which undoes it
        back = {"-".join(t[::-1]) for t in ends}
        self.assertEqual(self.m.seen_by_the_first_test(words, lengths, 3, random.Random(3), 0, back), 0)
        self.assertEqual(self.m.seen_by_the_first_test(words, lengths, 3, random.Random(3), 0, words), 3)
        drawn = []
        with mock.patch.object(self.m, "first_test", lambda some, rng: drawn.append(some) or 1):
            self.m.seen_by_the_first_test({"A-B", "C-D", "E-F"}, {2: 3}, 1, random.Random(1), 0, {"X-Y", "Z-W"})
        self.assertEqual((len(drawn[0]), sum(t[0] in "XZ" for t in drawn[0])), (3,
                                                                                2))      # one from here, two from there

    def test_each_length_has_its_own_factor_by_hand(self):
        """Two languages of two families. Of three signs each meets one word of Linear B where its own signs, which
        stand in one place each, give one: factor 1. Of four signs the first meets one where its signs give a half."""
        lb = {"KA-RA-TA": {}, "KA-RA-TA-NA": {}}
        there = {"one": [("KA", "RA", "TA"), ("KA", "RA", "TA", "NA"), ("PA", "RA", "TA", "NE")],
                 "two": [("KA", "RA", "TA"), ("KO", "RO", "TO", "NO")]}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(self.r748, "language_words", lambda f: there), \
                mock.patch.object(self.r751, "linear_b", lambda: lb), \
                mock.patch.object(self.r751, "linear_a", lambda r687, corpus: ["KA-RA-TA", "KA-RA-TA-NA",
                                                                               "PA-RI-TI-NI"]):
            (Path(tmp) / "languages.csv").write_text("ID,Family\none,A\ntwo,B\n", encoding="utf-8")
            got = self.m.by_one_length(self.r748, self.r751, self.r687, Path(tmp))
        self.assertEqual((got["languages"], got["3 signs"]["factor"], got["4 signs"]["factor"]), (2, 1.0, 2.0))
        # Linear A's own two words of four signs give 2 x (1/2)^4 = 1/8, so that 1/4 is expected and one is met
        self.assertEqual({k: got["4 signs"][k] for k in ("words", "found", "expected", "p")},
                         {"words": 2, "found": ["KA-RA-TA-NA"], "expected": 0.25, "p": 0.23})

    def test_the_pairs_by_hand(self):
        got = self.m.last_vowel_pairs(["KA-RA", "KA-RE", "KA-TA", "TI-RA", "KA-A", "KA-E", "RA", "KA-RA2", "TU-KA-RO"])
        self.assertEqual(got, {("KA", "R"): {"A", "E"}, ("KA", ""): {"A", "E"}})

    def test_the_second_test_sees_a_preferred_pair(self):
        """Twelve stems with -ra and -ro, in a script whose r stands with five vowels: p is small; and the same number
        of pairs spread over all ten kinds is nothing."""
        stems = "KA KE KI KO KU TA TE TI TO TU PA PE".split()
        others = {f"MA-{s}-NA": True for s in ("RA", "RE", "RI", "RO", "RU")}
        clear = {f"{s}-R{v}": True for s in stems for v in "AO"} | others
        every = [a + b for i, a in enumerate("AEIOU") for b in "AEIOU"[i + 1:]]
        spread = {f"{s}-R{v}": True for s, pair in zip(stems, every) for v in pair} | others
        with mock.patch.object(self.r750, "linear_b", lambda what, names: ["ka-ra", "ka-ro", "ka-ta-ra", "ka-ta-ro"]):
            got = self.m.second_test(clear, self.r750, 300)
            none = self.m.second_test(spread, self.r750, 300)
        self.assertEqual((got["pairs"], got["of_two_signs"], got["both_on_tablets"]), (12, 12, 12))
        self.assertLess(got["p"], 0.02)
        self.assertEqual(got["lb: a and o in pct of the pairs, two signs and more"], [100, 100])
        for how in ("the whole table", "a and o alone"):
            self.assertEqual(got[f"lb, {how}: seen in pct of cases, by the test's line and by the pairs' own"],
                             [100, 100])
        self.assertGreater(none["p"], 0.5)

    def test_the_favourite_vowel_by_hand(self):
        # last places: e, e, a; the other places: a, a, e, i, i, i
        words = [["KA", "TI", "RE"], ["KA", "TI", "TE"], ["KE", "TI", "RA"]]
        high, vowel = self.m.stands_out(words)
        self.assertEqual((round(high, 1), vowel), (50.0, "E"))
        # e has two of three last places and one of six others: four times; a one of three and two of six: once
        self.assertEqual(self.m.stands_out(words, True), (4.0, "E"))

    # ------------------------------------------------------------------------------------------ what is quoted
    def test_the_sentences_of_the_documents(self):
        r = self.report
        for k in ("first", "second", "joined"):
            self.assertGreater(r["names_by_list"][f"{k}, six_entries_moved"]["p"], 0.03)
        self.assertEqual([r["names_by_list"][f"{k}, as_printed"]["p"] for k in ("second", "joined")], [0.001, 0.0147])
        self.assertEqual([r["names_by_list"][f"first, six_entries_moved{x}"]["p"] for x in (
            "", " and three missed names added")], [0.1555, 0.0482])
        real = r["real_names"].values()
        self.assertEqual((sum(x["p_below_0.01"] for x in real), sum(x["samples"] for x in real)), (0, 32))
        shared = r["real_names_with_the_shared"].values()
        self.assertEqual((sum(x["p_below_0.01"] for x in shared), sum(x["samples"] for x in shared)), (8, 32))
        self.assertEqual({k: (len(x["found"]), x["expected"], x["p"]) for k, x in r["by_one_length"].items()
                          if k != "languages"}, {"3 signs": (8, 5.04, 0.13), "4 signs": (3, 0.16, 0.0006)})
        self.assertEqual([r["first_test"][f"{w} list, half names and half other words"] for w in ("first", "second")],
                         [[17, 40], [17, 40]])
        self.assertEqual(r["whole_names"]["the_first_rules"]["found"], ["I-TA-JA", "PA-RA-NE", "TA-NA-TI"])
        self.assertEqual([(x["words"], x["label"]) for x in r["single_readings"].values()],
                         [(11, "NOT_SHOWN"), (12, "MORE"), (10, "NOT_SHOWN"), (10, "NOT_SHOWN")])
        kinds = ("names", "other words", *(f"names, {q}% of the signs misread" for q in (5, 10, 20)))
        self.assertEqual({w: [r["first_test"][f"{w} list, {k}"][0] for k in kinds] for w in ("first", "second")},
                         {"first": [37, 1, 35, 33, 28], "second": [36, 1, 33, 26, 29]})
        s, line = r["second_test"], "seen in pct of cases, by the test's line and by the pairs' own"
        self.assertEqual((s["pairs"], s["of_two_signs"], s["p"]), (31, 25, 0.6))
        for y in ("lb", "lb2"):
            whole, alone = s[f"{y}, the whole table: {line}"], s[f"{y}, a and o alone: {line}"]
            self.assertTrue(94 <= whole[0] <= 98 and 84 <= whole[1] <= 89, whole)
            self.assertTrue(58 <= alone[0] <= 65 and 35 <= alone[1] <= 42, alone)
        v = r["favourite_last_vowel"]
        self.assertEqual((v["linear_a"][1], v["as_much_or_more"], v["as_much_or_more_by_the_ratio"], v["languages"]),
                         ("E", 73, 21, 99))

    def test_the_pages_held_against_the_print(self):
        text = PAGES.read_text(encoding="utf-8")
        rows = list(csv.DictReader([x for x in text.splitlines() if not x.startswith("#")], delimiter="\t"))
        sides = [y for x in rows if " to " not in x["sides"] for y in x["sides"].split("; ")]
        self.assertEqual((len(sides), len(set(sides)), len(rows)), (36, 36, 26))    # and one page with ten nodules
        self.assertEqual(sum(int(x["printed_breaks_not_in_the_layer"]) for x in rows), 11)
        for phrase in ("36 inscribed sides", "0 of 551", "2 of 189 (HT 27a, HT 113)", "of which 11 are not marked"):
            self.assertIn(phrase, text)
        self.assertEqual([x["sides"] for x in rows if "in print" in x["what_else_differs"]], ["HT 27a",
                                                                                              "HT 113; HT 113ter"])


if __name__ == "__main__":
    unittest.main()
