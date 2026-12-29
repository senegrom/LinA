"""R778: nine words of Linear A in r that Knossos has with -ro (analysis/r778_names_at_knossos.py). The rules on made-up
words by hand, a fresh run against the committed report, and the documents against the report."""
import csv
import importlib.util
import itertools
import json
import math
import random
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r778_names_at_knossos.py"
FOLDER = ROOT / "reports" / "r778"
RESULTS = ROOT / "analysis" / "r778_names_at_knossos_results.txt"


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


def knossos(*words, name=True) -> dict:
    return {w: {"where": {"Knossos"}, "name": name} for w in words}


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r778_tested", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        sys.modules["r778_tested"] = cls.m
        spec.loader.exec_module(cls.m)
        cls.report = json.loads((FOLDER / "names_at_knossos.json").read_text(encoding="utf-8"))


class TheRules(Base):
    def test_what_makes_a_pair(self):
        m = self.m
        self.assertEqual([m.cut("A-RA-NA-RE"), m.cut("KU-A")], [("A-RA-NA", "R", "E"), ("KU", "", "A")])
        lb = knossos("PA-TA-RO", "KU-PA-RO", "KU-PA-RI", "DA-MA-TO") | {
            "SU-KI-RO": {"where": {"elsewhere"}, "name": False}, "TI-NO-RO": {"where": {"Knossos", "elsewhere"},
                                                                             "name": False}}
        t = m.Targets(lb)
        words = ["PA-TA-RE", "PA-TA-RO", "KU-PA-RI", "KU-PA-RA", "DA-MA-TE", "DA-MA-RE", "SU-KI-RU", "TI-NO-RI"]
        self.assertEqual(t.pairs(words), ["PA-TA-RE", "KU-PA-RA", "DA-MA-TE", "TI-NO-RI"])         # KU-PA-RI is there
        self.assertEqual(t.pairs(words, whole=True), ["PA-TA-RE", "KU-PA-RI", "KU-PA-RA", "DA-MA-TE", "TI-NO-RI"])
        self.assertEqual(t.pairs(words, "elsewhere"), ["SU-KI-RU", "TI-NO-RI"])
        self.assertEqual(t.pairs(words, "names, Knossos"), ["PA-TA-RE", "KU-PA-RA", "DA-MA-TE"])
        self.assertEqual(t.pairs(words, vowels="I"), ["KU-PA-RA"])
        self.assertEqual(t.by["TI-NO"]["R", "O"], ["all", "Knossos", "elsewhere", "no names", "no names, Knossos"])

    def test_the_chances_of_the_single_words(self):
        """Four words of three signs, last signs RE, RE, TE, NA: PA-TA has -ro and -to at Knossos."""
        m, words = self.m, ["PA-TA-NA", "PA-TA-RE", "KU-KU-RE", "MI-MI-TE"]
        t = m.Targets(knossos("PA-TA-RO", "PA-TA-TO", "PA-TA-RI"))
        found, chances = t.table(words)
        self.assertEqual(dict(found), {(k, "R", v): 1 for k in ("all", "Knossos", "at Knossos only", "names",
                                                                "names, Knossos") for v in "OI"})
        self.assertEqual((chances["Knossos", "R", "O"], chances["Knossos", "T", "O"]), ([.5, .5], [.25, .25]))
        self.assertEqual(m.kept(words, t), {"r": [.5, .5], "others": [.25, .25]})
        self.assertEqual(m.kept(words[1:], t), {"r": [2 / 3], "others": [1 / 3]})
        self.assertEqual(m.kept(words[1:2], t, among=words), {"r": [.5], "others": [.25]})
        self.assertEqual(m.split(words), [2, 2])
        self.assertEqual(sorted(m.made_up(words, random.Random(1)))[0][:4], "KU-K")
        self.assertEqual(sorted(w[-2:] for w in m.made_up(words, random.Random(1))), ["NA", "RE", "RE", "TE"])
        # own signs, place by place: the first two are PA (2 of 4) and TA (2 of 4), the last RE (2 of 4)
        self.assertEqual(m.own_signs(words, t), {"PA-TA-RO": .5, "PA-TA-TO": .25})
        self.assertEqual(m._beginning(words, "PA-TA-RO"), 1)

    def test_so_many_or_more(self):
        chances = [.1, .5, .3, .7]
        for k in range(6):
            by_hand = sum(math.prod(q if x else 1 - q for q, x in zip(chances, some))
                          for some in itertools.product((0, 1), repeat=4) if sum(some) >= k)
            self.assertAlmostEqual(self.m.at_least(k, chances), by_hand)
        self.assertAlmostEqual(self.m.binomial(10, 9, .5), 11 / 1024)

    def test_words_made_of_neighbours(self):
        """Knossos has every beginning of KA and KE before -ko, and all words end in KA or KE: each makes a pair."""
        m, words = self.m, ["KA-KA-KE", "KA-KE-KA", "KE-KA-KA"]
        t = m.Targets(knossos(*(f"{a}-{b}-KO" for a in ("KA", "KE") for b in ("KA", "KE"))))
        self.assertEqual(m.neighbours(words, words, t, 2), [0, 3])
        self.assertEqual(m.neighbours(words, words, m.Targets(knossos("KI-KI-KO")), 2), [0, 0])

    def test_other_sounds(self):
        """Two signs, RA and TA, dealt anew: half of the deals make TA-TA-RA of RA-RA-TA, which Knossos has with -ro."""
        t = self.m.Targets(knossos("TA-TA-RO"))
        self.assertAlmostEqual(self.m.other_sounds(["RA-RA-TA"], t, random.Random(1), 4000)[0], .5, delta=.05)
        self.assertEqual(self.m.other_sounds(["RA-RA-TA"], t, random.Random(1), 50)[1], 0)

    def test_the_free_pick(self):
        """The least p is that of the most striking group; with the factor every chance grows."""
        m, words = self.m, ["PA-TA-RE", "KU-KU-RU", "MI-MI-TE", "NA-NA-NA"]
        t = m.Targets(knossos("PA-TA-RO", "KU-KU-RO", "MI-MI-TO"))
        table = t.table(words)
        self.assertAlmostEqual(m.least(table, {}, ("Knossos",), "O"), .25)                  # RE or RU: 2 of 4, twice
        self.assertAlmostEqual(m.least(table, {"Knossos, O": 1.6}, ("Knossos",), "O"), .4)      # MI-MI-TE: 0.25 x 1.6
        self.assertEqual(m.least(table, {}, ("elsewhere",), "O"), 1)
        got = m.looks(words, t, {}, random.Random(3), 300)
        self.assertEqual(got["the consonant"][0], .25)
        self.assertGreater(got["and names or not"][1], got["the consonant"][1] - 1)

    def test_the_entries_of_a_tablet(self):
        m = self.m
        half, sign = "¹⁄₂", "\U00010740"
        tokens = ["KU-NI-SU", "GRA", "5", half, "\n", "KI-RO", "𐄁", "PA-JA-RE", "1", "TE-TU[", "1", "]RI", "1",
                  "SA-MA", sign, "KU-RO", "7", "NA-DA-RE"]
        self.assertEqual(m.entries(tokens), [("KU-NI-SU", 5.5, False, 0), ("PA-JA-RE", 1, True, 1),
                                             ("TE-TU[", 1, True, 1), ("SA-MA", .5, True, 1),
                                             ("NA-DA-RE", None, False, 2)])
        ones = [x for w in ("PA-JA-RE", "TA-TA", "TE-TE", "KU-KU-TA", "MI-MI") for x in (w, "1")]
        corpus = {"HT1": {"support": "Tablet", "transliteratedWords": ["KI-RO", *ones, "KU-RO", "5", "NA-NA-NA", "7"]},
                  "HT2": {"support": "Nodule", "transliteratedWords": ["PO-PO-PO", "1"]}}
        got = m.context(corpus, ["PA-JA-RE", "KU-KU-TA", "NA-NA-NA", "PO-PO-PO"], ["PA-JA-RE"])
        self.assertEqual(got, {"with_an_amount": 3, "under KI-RO": [1, 1, 1, 2, .667], "in a list of ones":
                               [1, 1, 1, 2, .667]})


class TheReport(Base):
    def test_a_fresh_run_gives_the_committed_report(self):
        got = json.loads(json.dumps(self.m.build(self.report["languages"]), ensure_ascii=False))
        self.assertEqual(got, self.report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(self.report)) + "\n")

    def test_the_nine_words(self):
        with (FOLDER / "nine_words.tsv").open(encoding="utf-8", newline="") as fh:
            rows = {r["word"]: r for r in csv.DictReader(fh, delimiter="\t")}
        self.assertEqual(sorted(rows), self.report["pairs"]["in_r"])
        lb = self.m.r751.linear_b()
        for w, r in rows.items():
            self.assertEqual(r["linear_b"], (w[:-1] + "O").lower())
            self.assertIn("Knossos", lb[w[:-1] + "O"]["where"])
        men = [w for w, r in rows.items() if r["who"].startswith(("a man", "a shepherd", "in a list"))]
        self.assertEqual(len(men), self.report["names"]["in_r"])


class TheDocuments(Base):
    def test_section_72(self):
        text, d = flat("docs/REEVALUATION_2026_09.md"), self.report
        section = text[text.index("## 72. "):].partition("*Nothing here gives a value to a sign or")[0]
        c, looks, of = d["by_chance"], d["looks"], d["languages"]
        both = lambda name: f"| {c[name][0]} | {c[name][1]} |"
        factor, new, parts = of["factor"]["Knossos, O"], d["new_words"], d["by_the_book_of_1974"]
        for words in (
                f"the signs dealt anew place by place {both('own signs')}",
                f"the last signs are dealt anew {both('beginnings kept')}",
                f"have beyond it ({factor:.2f}) {both('beginnings kept, times the factor of the languages')}",
                "Linear A's own neighbours | {} to {} | {} to {} |".format(*c["neighbours"][0], *c["neighbours"][1]),
                f"signs about equally common {both('other sounds')}",
                f"Nine for {c['beginnings kept'][0]} has p {d['p']['in_r']}",
                *(f"| {name} | {looks[k][1]} | {of['as_small'][k]:.1f} |" for name, k in (
                    ("the consonant", "the consonant"), ("and the last vowel in Linear B",) * 2,
                    ("and the place: all, Knossos, elsewhere", "and the place"),
                    ("and names or not, there alone or there as well", "and names or not"))),
                f"{d['beginnings that stand before -ro']['Knossos'][0]} words begin like a Knossos word in *-ro*",
                "as well and has {}, {}, {} and {} in the last column".format(
                    *d["languages, spelled by a reviewer"].values()),
                f"for {d['names']['by_chance']} by chance (p {d['names']['p']}",
                f"All consonants together have ten pairs for {d['all_consonants']['by_chance']}",
                "some {} more".format(d["all_consonants"]["more_pairs_at_the_rate_of_r"]),
                "seven for {}, the {} later ones two for {}".format(
                    parts["older"]["by_chance"], parts["later"]["words"], parts["later"]["by_chance"]),
                "{2} of {3} other words".format(*d["context"]["in a list of ones"]),
                "nine of {} (p {:.2f}".format(d["context"]["under KI-RO"][3], d["context"]["under KI-RO"][4]),
                f"(p {new['four_of_ten_by_chance']})"):
            self.assertIn(words, section)
        self.assertEqual([d["all_consonants"]["pairs"], parts["older"]["pairs_in_r"], parts["later"]["pairs_in_r"],
                          d["context"]["under KI-RO"][:3], d["names"]["in_r"]], [10, 7, 2, [3, 9, 9], 7])     # in words
        for w, x in d["chance_of_each_pair_in_100"].items():
            row = re.search(rf"\| {w} \|[^|]*\|[^|]*\| ([\d.]+) \|", section)
            self.assertAlmostEqual(float(row[1]), x, delta=.5, msg=w)

    def test_the_other_documents(self):
        for name in ("STATE.md", "FINDINGS.md"):
            self.assertIn("R778", flat(name))
        self.assertIn("nine words in *-re*, *-ru*, *-ra* or *-ri* stand at Knossos with *-ro*", flat("PAPER.md"))


if __name__ == "__main__":
    unittest.main()
