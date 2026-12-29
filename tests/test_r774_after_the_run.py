"""R774, after the run: the counts behind the notes in section 70, on small cases worked out by hand; the committed
report comes from the committed program (analysis/r774_after_the_run.py); the registered outcome stands unchanged beside
it."""
import importlib.util
import itertools
import json
import os
import random
import re
import statistics
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r774"
read = lambda name: json.loads((FOLDER / f"{name}.json").read_text(encoding="utf-8"))
LOST = "\U0001076b"                                                                   # the digital text's lost sign


def record(*tokens) -> dict:
    """An inscription of these words; a word that begins or ends with a bracket has lost a sign there"""
    glyphs = [("" if t[0] != "]" else LOST) + "x" * (t.count("-") + 1) + ("" if t[-1] != "[" else LOST) for t in tokens]
    return {"transliteratedWords": list(tokens), "words": glyphs}


class AfterTheRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r774_after", ROOT / "analysis" / "r774_after_the_run.py")
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.P = cls.m.P
        cls.run_, cls.known, cls.d = map(read, ("phaistos_disk", "known_cases", "after_the_run"))
        cls.corpus = json.loads(cls.P.CORPUS.read_text(encoding="utf-8"))
        cls.disk = cls.P.the_disk()
        cls.pairs = cls.m.pairs_of_the_disk(cls.disk)

    # -------------------------------------------------------------------------------------------- the committed report
    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(self.m.build(self.d["younger"]), self.d)
        text = (ROOT / "analysis" / "r774_after_the_run_results.txt").read_text(encoding="utf-8")
        self.assertEqual(text, "\n".join(self.m.results_lines(self.d)) + "\n")

    @unittest.skipUnless(os.environ.get("LINA_R736_INPUTS"), "local copies of J. Younger's pages")
    def test_youngers_pages_are_counted_afresh(self):
        self.assertEqual(self.m.on_youngers_pages(self.pairs), self.d["younger"])

    def test_the_registered_numbers_come_out_again(self):
        """Value, pairs, times and words of the run, on our list and on Younger's pages"""
        run, d = self.run_, self.d
        for mine, theirs in ((d["lists"]["as in the run"]["our corpus"], "our list"),
                             (d["younger"]["as in the run"], "Younger's list")):
            told = run["the_disk"]["on each list"][theirs]
            self.assertEqual((mine["occur"], mine["of"]), (told["occur"], told["of"]))
            self.assertAlmostEqual(mine["value"], told["value"], places=3)
        for name, theirs in (("our corpus", "our list"), ("J. Younger's pages, as in the run", "Younger's list")):
            self.assertEqual(d["worth"][name]["word"], run["words on each list"][theirs])
        for kind, times in run["beside"][self.P.BAR]["times"].items():
            self.assertAlmostEqual(d["worth"]["our corpus"]["times as often"][kind], times, delta=.006)

    def test_the_third_list_of_the_run_did_not_show_the_loss(self):
        """What section 70 says of it: it added two pairs that our corpus still had"""
        lists = self.run_["the_disk"]["on each list"]
        self.assertEqual(lists["our list"], lists["our list with the two pairs that are no longer read"])
        self.assertEqual(sorted("-".join(p) for p in self.P.LOST_PAIRS), self.d["one_pair"]["lost"])

    # -------------------------------------------------------------------------------------------------- by hand: lists
    def test_the_two_readings_of_2024(self):
        m, corpus = self.m, {"ARKHZf9": record("MI-DA-MA-RA₂"), "TROZg1": record("PI-MI-TA-TI-RA₂"),
                             "TROZg2": record("DU-MI-TA-TI-RA₂"), "HT1": record("TI-NA", "MA-MA")}
        later = m.as_in_the_supplement(corpus)
        self.assertEqual(sorted(later), ["ARKHZf9", "HT1"])
        self.assertEqual(later["ARKHZf9"]["transliteratedWords"], ["MI-DA-RU-RA₂"])
        self.assertEqual(corpus["ARKHZf9"]["transliteratedWords"], ["MI-DA-MA-RA₂"])                       # untouched
        with self.assertRaises(SystemExit):
            m.as_in_the_supplement(later)
        now, then = (self.P.pairs_of(m.words_of(c)) for c in (self.corpus, m.as_in_the_supplement(self.corpus)))
        self.assertEqual(set(self.pairs) & now - then, set(self.P.LOST_PAIRS))

    def test_the_words_of_a_list(self):
        """Pieces of broken words, whole words alone, words with a doubtful sign"""
        m, corpus = self.m, {"HT1a": record("KA-PA", "GRA", "TI-NA[", "]MA-MA-DA"), "HT2": record("KA-PA")}
        self.assertEqual(m.words_of(corpus), {("ka", "pa"): ["HT1a", "HT2"], ("ti", "na"): ["HT1a"],
                                              ("ma", "ma", "da"): ["HT1a"]})
        self.assertEqual(m.words_of(corpus, whole=True), {("ka", "pa"): ["HT1a", "HT2"]})
        self.assertEqual(m.words_of(corpus, marked={"HT1a": {0, 2}}),
                         {("ka", "pa"): ["HT2"], ("ma", "ma", "da"): ["HT1a"]})
        self.assertEqual([m.tablet(x) for x in ("HT1a", "HT123+124b", "ZA6b", "ARKHZf9", "PHZb5", "KHWc2005")],
                         ["HT1", "HT123+124", "ZA6", "ARKHZf9", "PHZb5", "KHWc2005"])

    def test_the_value_by_all_dealings(self):
        """Four signs, 24 ways to deal their values; the count of the pairs that occur, and the value"""
        pairs, words = [("a", "b"), ("b", "c"), ("c", "d")], [("a", "b", "c"), ("d", "a")]
        inside = {("a", "b"), ("b", "c"), ("d", "a")}
        hits = [sum((v[x], v[y]) in inside for x, y in pairs) for v in (
            dict(zip("abcd", p)) for p in itertools.permutations("abcd"))]
        got = self.m.count(pairs, words)
        self.assertEqual((got["of"], got["occur"]), (3, 2))
        self.assertAlmostEqual(got["value"], (2 - statistics.mean(hits)) / statistics.pstdev(hits), places=4)

    # -------------------------------------------------------------------------------------- by hand: what it is worth
    def test_what_a_value_is_worth(self):
        """Even odds after 1.5 and 3 times as often: 60 and 75 of 100. Each draw gives one word: mostly 'against' for a
        value that hardly a text in the same language has, mostly 'for' for a high one"""
        got = self.m.what_it_is_worth(2.12, self.run_, self.known, random.Random(1))
        low, high = min(got["times as often"].values()), max(got["times as often"].values())
        self.assertEqual(got["even odds become, of 100"], [round(100 * x / (1 + x)) for x in (low, high)])
        self.assertEqual(got["word"], self.P.form(self.run_["first"], got["times as often"]))
        for value, word, least in ((-0.5, self.P.AGAINST, 45), (3, self.P.FOR, 45)):
            words = list(self.m.drawn_again(value, self.run_, self.known, random.Random(2), 60))
            self.assertEqual(len(words), 60)
            self.assertGreaterEqual(words.count(word), least, value)

    # --------------------------------------------------------------------------------------------- by hand: the partne
    def test_who_stands_beside_whom(self):
        """If every pair of the fourteen values occurs, all rewirings have as many; if none does, too"""
        m, values = self.m, [self.disk.shape[s] for s in self.disk.first]
        for words, occur in ((list(itertools.product(values, values)), 23), ([("xa", "xe")], 0)):
            got = m.company(self.disk, words, random.Random(3))
            self.assertEqual(got, {"occur": occur, "in rewirings": occur, "of 100 rewirings as many": 100})
        for x in self.d["company"].values():
            self.assertTrue(x["occur"] - 3 < x["in rewirings"] < x["occur"], x)
        new = m.exchanged(self.pairs, random.Random(4))
        self.assertNotEqual(sorted(new), self.pairs)
        self.assertEqual(len(set(new)), len(self.pairs))
        for side in (0, 1):
            self.assertEqual(sorted(p[side] for p in new), sorted(p[side] for p in self.pairs))

    def test_the_look_alikes(self):
        """Counted once more from the table of the Disk"""
        rows = [r for r in self.P.table(self.P.DISK_TSV) if r["kind"] == "sign" and r["year"] == "2018"]
        got = self.d["look_alikes"]
        self.assertEqual(got["of 2018"], len(rows))
        self.assertEqual(got["of these in Y. Duhoux 1983 too"], sum(r["duhoux"] == r["shape"] for r in rows))
        self.assertEqual(got["with another value in Davis's solution of 2026"],
                         {r["name"]: [r["shape"], r["found"]] for r in rows if r["shape"] != r["found"]})
        fewer = got["without sign 45, the look-alike of ra2"]
        lost = [p for p in self.pairs if "ra2" in p]
        self.assertEqual(fewer["of"], len(self.pairs) - len(lost))
        self.assertTrue(set(self.P.LOST_PAIRS) <= set(lost))

    # ------------------------------------------------------------------------------------------- the readings in print
    def test_the_table_of_readings(self):
        """One row for each pair that occurs, and one for ti-i of J. Younger's pages; the inscriptions that it names
        have the pair in our corpus; the two lost ones are the ones that are given up"""
        rows = self.P.table(FOLDER / "readings_in_print.tsv")
        words = self.m.words_of(self.corpus)
        there = [p for p in self.pairs if p in self.P.pairs_of(words)]
        self.assertEqual([r["pair"] for r in rows], ["-".join(p) for p in there] + ["ti-i"])
        self.assertEqual({r["verdict"].split(" by ")[0] for r in rows}, {"safe", "doubtful", "given up"})
        self.assertEqual([r["pair"] for r in rows if r["verdict"] == "given up"], self.d["one_pair"]["lost"])
        self.assertEqual([r["pair"] for r in rows if r["verdict"] == "doubtful"], ["ma-ma", "ma-pi", "ti-i"])
        for r, p in zip(rows, there):
            names = {n.replace(" ", "") for n in re.findall(
                r"\b[A-Z]{2,4} (?:Wc |Z[abdfg] )?\d+(?:\+\d+)?[ab]?", r["inscriptions on our list"])}
            has = {n for w, at in words.items() if p in zip(w, w[1:]) for n in at}
            self.assertTrue(names and all(any(h.startswith(n) for h in has) for n in names), (r["pair"], names, has))

    def test_what_section_70_says(self):
        """Its table and its numbers stand in the report"""
        text = (ROOT / "docs" / "REEVALUATION_2026_09.md").read_text(encoding="utf-8")
        part = " ".join(text[text.index("\n## 70. "):].split("\n## 71. ")[0].split())
        d, worth = self.d, self.d["worth"]
        times = lambda x: "{:.1f} to {:.1f} times".format(min(x.values()), max(x.values()))
        for name, x in (("ours, as in the run", worth["our corpus"]),
                        ("ours without the two readings", worth["our corpus with the two readings of 2024"]),
                        ("Younger's pages, as in the run", worth["J. Younger's pages, as in the run"]),
                        ("Younger's pages without the two",
                         worth["J. Younger's pages, with the two readings of 2024"])):
            self.assertRegex(part, rf"\| {re.escape(name)} \| \d\d \| {x['value']:.2f} \| "
                                   rf"{re.escape(times(x['times as often']))} \| ")
        rewired, miss = d["company"]["our corpus"], d["miss the bar, of 100 texts"]
        for phrase in (f"16 pairs or more occur in {rewired['of 100 rewirings as many']} of 100 trials",
                       "after 2.12 hold it for {} to {} of 100".format(*worth["our corpus"][
                           "even odds become, of 100"]),
                       "after 1.42 for {} to {}".format(*worth["our corpus with the two readings of 2024"][
                           "even odds become, of 100"]),
                       f"of 100 known texts in the language of their list {miss[self.P.NAMES]} miss the bar, of 100 "
                       f"made of Linear A's own words {miss[self.P.OWN]}",
                       f"in {worth['our corpus'][self.m.FOR_DRAWS]} of 100 draws",
                       self.run_["sentence"], self.run_["on_the_steps"]):
            self.assertIn(phrase, part.replace(" > ", " "))


if __name__ == "__main__":
    unittest.main()
