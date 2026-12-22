"""R751: the counts of the registered test on made-up words, and the committed report made again where the lists of the
other languages are at hand (analysis/r751_words_in_both_scripts.py)."""
import importlib.util
import itertools
import json
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r751_words_in_both_scripts.py"
REPORT = ROOT / "reports" / "r751" / "words_in_both_scripts.json"
RESULTS = ROOT / "analysis" / "r751_words_in_both_scripts_results.txt"


def entry(*where, name=False):
    return {"where": set(where), "name": name}


class WordsInBothScripts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r751", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.lb = {"KA-RA-TO": entry("Knossos", name=True), "KA-RA-TI": entry("elsewhere"), "PA-I-TO": entry("Knossos"),
                  "DI-DE-RO": entry("Knossos", "elsewhere", name=True), "A-RA-NA-RO": entry("elsewhere", name=True),
                  "TA-NA-I": entry("Knossos")}

    # ------------------------------------------------------------------------------------------------- the words
    def test_the_tested_words(self):
        words = ["KA-RA", "KA-RA-TO", "KA-RA-TO", "A-*301-DA", "RA₂-DA-RE", "A-TA-NA-TE", "A-TA-I-NA-TE", "KA-RA2-TO"]
        self.assertEqual(self.m.tested(words), ["A-TA-NA-TE", "KA-RA-TO"])

    def test_what_a_word_meets(self):
        met = lambda t: self.m.met(t, self.lb)
        self.assertEqual(met("KA-RA-TO"), ("whole", ["KA-RA-TO"]))            # not its neighbour as well
        self.assertEqual(met("KA-RA-TA"), ("last vowel", ["KA-RA-TI", "KA-RA-TO"]))
        self.assertEqual(met("DI-DE-RU"), ("last vowel", ["DI-DE-RO"]))
        self.assertEqual(met("DI-DE-TU"), ("", []))                           # another consonant
        self.assertEqual(met("DI-DA-RO"), ("", []))                           # another vowel, not in the last sign
        self.assertEqual(met("TA-NA-E"), ("last vowel", ["TA-NA-I"]))         # vowels alone
        self.assertEqual(met("TA-NA-RI"), ("", []))
        self.assertEqual(self.m.met("KU-RU-KA", {"KU-RU-KU": entry("Knossos")}), ("last vowel", ["KU-RU-KU"]))
        self.assertEqual(self.m.meetings(["KA-RA-TO", "RI-RI-RI", "DI-DE-RU"], self.lb),
                         {"whole": {"KA-RA-TO": ["KA-RA-TO"]}, "last vowel": {"DI-DE-RU": ["DI-DE-RO"]}})

    def test_the_words_that_would_meet(self):
        got = self.m.targets(self.lb)
        self.assertEqual(got["whole"], sorted(self.lb))
        for t in ("KA-RA-TA", "DI-DE-RU", "TA-NA-E", "A-RA-NA-RE", "RI-RI-RI", "KA-RA-TO", "DI-DE-TO"):
            self.assertEqual(t in got["last vowel"], self.m.met(t, self.lb)[0] == "last vowel", t)

    def test_linear_b_as_it_is_read(self):
        lb = self.m.linear_b()
        self.assertEqual(len(lb), 3109)
        self.assertEqual(lb["PA-I-TO"]["where"], {"Knossos"})
        self.assertTrue(all(len(t.split("-")) in (3, 4) for t in lb))
        self.assertEqual({x for v in lb.values() for x in v["where"]}, {"Knossos", "elsewhere"})

    # ---------------------------------------------------------------------------------------- the expected numbers
    def test_the_signs_dealt_anew(self):
        """Against every way to put a word together from the signs of each place."""
        words = ["KA-RA-TO", "KA-NA-TO", "DI-RA-TI", "A-RA-NA-RO", "TA-TA-TA-TA"]
        three = [w.split("-") for w in words[:3]]
        got = self.m.dealt(words, ["KA-RA-TO", "DI-NA-TI", "A-RA-NA-RO", "TO-RA-KA", "KA-RA"])
        for t in ("KA-RA-TO", "DI-NA-TI", "TO-RA-KA"):
            ways = [c for c in itertools.product(*([w[i] for w in three] for i in range(3))) if "-".join(c) == t]
            self.assertAlmostEqual(got[t], 3 * len(ways) / 27)
        self.assertAlmostEqual(got["A-RA-NA-RO"], 2 / 16)                     # four signs, each of them half of a place
        self.assertNotIn("KA-RA", got)                                        # no word of two signs to deal
        self.assertEqual(self.m.by_length({"KA-RA-TO": 1.0, "A-RA-NA-RO": 0.5, "DI-NA-TI": 0.25}), {3: 1.25, 4: 0.5})

    def test_the_chance_of_as_many(self):
        """Against every outcome written out: three words of one length and two of the other."""
        sizes, shares = {3: 3, 4: 2}, {3: 0.2, 4: 0.5}
        for count in range(7):
            by_hand = 0.0
            for hit in itertools.product((0, 1), repeat=5):
                p = 1.0
                for i, h in enumerate(hit):
                    s = shares[3] if i < 3 else shares[4]
                    p *= s if h else 1 - s
                by_hand += p * (sum(hit) >= count)
            self.assertAlmostEqual(self.m.at_least(count, sizes, shares), by_hand, places=12)

    def test_the_ratio_counts_each_family_once(self):
        row = lambda a, b: {"whole": {"met": a, "own": b}, "last vowel": {"met": 1, "own": 1}}
        rows, family = {"a": row(4, 2), "b": row(2, 2), "c": row(1, 4)}, {"a": "x", "b": "x", "c": "y"}
        self.assertAlmostEqual(self.m.ratio(rows, family, "whole"), (3 + 1) / (2 + 4))        # not 7 / 8
        words = ["KA-RA-TO", "KA-NA-TI", "DI-DE-RU"]
        got = self.m.language(words, self.lb, self.m.targets(self.lb))
        self.assertEqual((got["whole"]["met"], got["last vowel"]["met"]), (1, 1))
        wanted = self.m.targets(self.lb)
        self.assertEqual([got[k]["own"] for k in self.m.KINDS],
                         [sum(self.m.dealt(words, wanted[k]).values()) for k in self.m.KINDS])
        self.assertNotAlmostEqual(got["whole"]["own"], got["last vowel"]["own"])

    def test_the_surplus_and_its_line(self):
        own, sizes = {"KA-RA-TO": 2.0, "A-RA-NA-RO": 0.1}, {3: 184, 4: 96}
        few, many = self.m.surplus(11, sizes, own, 1.0), self.m.surplus(11, sizes, own, 3.0)
        self.assertEqual((few["label"], few["expected"]), ("MORE", 2.1))
        self.assertEqual((many["label"], many["expected"]), ("NOT_SHOWN", 6.3))
        self.assertAlmostEqual(few["p"], self.m.at_least(11, sizes, {3: 2 / 184, 4: 0.1 / 96}))
        six = self.m.surplus(6, sizes, own, 1.0)                              # a p between 0.01 and 0.05 is not enough
        self.assertTrue(0.01 < six["p"] < 0.05 and six["label"] == "NOT_SHOWN")
        got = self.m.planted(sizes, own, 1.0)
        tail = lambda c: self.m.surplus(c, sizes, own, 1.0)["p"]
        self.assertTrue(tail(got["line"]) <= 0.01 < tail(got["line"] - 1))
        reached = list(got["reached_with_a_share_of"].values())
        self.assertEqual(reached, sorted(reached))
        self.assertGreater(reached[-1], 0.9)
        self.assertAlmostEqual(reached[0], self.m.at_least(got["line"], sizes, {
            3: 0.01 + 0.99 * 2 / 184, 4: 0.01 + 0.99 * 0.1 / 96}), delta=0.0051)
        self.assertEqual(self.m.by_single_length({"KA-RA-TO": 0, "A-RA-NA-RO": 0, "A-RA-NA-RI": 0}, own, 1.5),
                         {"3 signs": [1, 3.0], "4 signs": [2, 0.15]})

    # ------------------------------------------------------------------------------------------------ regions, vowels
    def test_the_regions(self):
        region = lambda *there: self.m.region(list(there), self.lb)
        self.assertEqual([region("KA-RA-TO"), region("KA-RA-TI"), region("KA-RA-TO", "KA-RA-TI"), region("DI-DE-RO")],
                         ["Knossos", "elsewhere", "", ""])
        self.assertEqual(self.lb["KA-RA-TO"]["where"], {"Knossos"})           # nothing is taken out of the list itself
        found = {"whole": {"PA-I-TO": ["PA-I-TO"], "TA-NA-I": ["TA-NA-I"]},
                 "last vowel": {"A-RA-NA-RE": ["A-RA-NA-RO"], "DI-DE-RU": ["DI-DE-RO"],
                                "KA-RA-TA": ["KA-RA-TI", "KA-RA-TO"]}}
        own = {"whole": {"KA-RA-TO": 3.0, "KA-RA-TI": 0.5, "DI-DE-RO": 9.0}, "last vowel": {"A-RA-NA-RE": 0.5}}
        got = self.m.at_knossos(found, own, self.lb)
        # PA-I-TO is one of the three places; two words meet both regions; chance has three of four at Knossos
        self.assertEqual((got["linear_a"], got["share_by_its_own_signs"], got["label"]), ([1, 2], 0.75, "NOT_SHOWN"))
        self.assertAlmostEqual(got["p"], 1 - 0.25 ** 2)
        labels = []
        for n in (1, 2, 3):
            many = {"whole": {f"{t}-NA-I": ["TA-NA-I"] for t in ("TA", "KA", "RA")[:n]}, "last vowel": {}}
            labels.append(self.m.at_knossos(many, {"whole": {"KA-RA-TO": 1.0, "KA-RA-TI": 4.0}, "last vowel": {}},
                                            self.lb)["label"])
        self.assertEqual(labels, ["NOT_SHOWN", "HINT", "YES"])               # 0.2, 0.04 and 0.008

    def test_u_for_o(self):
        found = {"DI-DE-RU": ["DI-DE-RO"], "KA-RA-TU": ["KA-RA-TI", "KA-RA-TO"], "A-RA-NA-RE": ["A-RA-NA-RO"],
                 "TA-NA-U": ["TA-NA-I"]}
        got = self.m.u_for_o(found, {"DI-DE-RU": 1.0, "A-RA-NA-RE": 3.0}, self.lb)
        self.assertEqual(got, {"linear_a": [2, 4], "share_by_its_own_signs": 0.25})

    def test_all_the_questions_on_made_up_words(self):
        """Linear A shares eleven words of Knossos, one word of the mainland and one of the three places with Linear B,
        and four words but for the last vowel, which stand on the mainland."""
        shared = [f"{a}-DE-{b}O" for a in ("KA", "KE", "KI", "TA") for b in "RNS"][:11]
        lb = {**dict.fromkeys([*shared, "PA-I-TO"], entry("Knossos")),
              **dict.fromkeys(["MO-MO-MO", "WE-WE-RO", "WE-WE-NO", "WE-WE-SO", "SI-SI-SI-SI"], entry("elsewhere"))}
        other = ["-".join(t) for t in itertools.product(("MI", "ME", "ZA", "ZE"), ("WI", "MO", "WO"),
                                                        ("JA", "JE", "MO"))]
        words = sorted([*shared, "PA-I-TO", "MO-MO-MO", "WE-WE-RU", "WE-WE-NA", "WE-WE-SU", *other, "SI-SI-SI-SA",
                        "A-A-A-A"])
        d = self.m.analyse(words, lb, {"whole": 1.0, "last vowel": 1.0})
        a = d["questions"]
        self.assertEqual(d["words"], {"3": 16 + 36, "4": 2})
        self.assertEqual((a["T1 whole words"]["linear_a"], a["T1 whole words"]["label"]), (13, "MORE"))
        self.assertEqual(a["T1a without the three places"]["linear_a"], 12)
        self.assertEqual(a["T1 by length [found, expected]"]["4 signs"][0], 0)
        self.assertEqual(a["T2 but for the last vowel"]["linear_a"], 4)
        dealt = lambda kind: round(sum(self.m.dealt(words, self.m.targets(lb)[kind]).values()), 2)
        self.assertEqual([a["T1 whole words"]["expected"], a["T2 but for the last vowel"]["expected"]],
                         [dealt("whole"), dealt("last vowel")])
        self.assertNotEqual(a["T3 at Knossos"]["label"], "NOT_READ")
        self.assertEqual(a["T3 at Knossos"]["linear_a"], [11, 11 + 1 + 4])
        self.assertEqual(a["T5 U for O (a description)"]["linear_a"], [2, 4])
        more = self.m.analyse(words, lb, {"whole": 9.0, "last vowel": 1.0})["questions"]
        self.assertGreater(more["T1 whole words"]["expected"], a["T1 whole words"]["expected"])
        self.assertEqual(more["T1a without the three places"]["expected"], more["T1 whole words"]["expected"])
        none = self.m.analyse(words, lb, {"whole": 90.0, "last vowel": 90.0})["questions"]
        self.assertEqual([none[k]["label"] for k in ("T1 whole words", "T2 but for the last vowel", "T3 at Knossos")],
                         ["NOT_SHOWN", "NOT_SHOWN", "NOT_READ"])
        self.assertEqual(more["T2 but for the last vowel"], a["T2 but for the last vowel"])

    # ------------------------------------------------------------------------------------------------- the report
    @unittest.skipUnless(REPORT.exists(), "the registered run has not been made")
    def test_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(report)) + "\n")
        self.assertEqual((report["languages"], len(report["ratio_by_family"])), (106, 21))
        r687, lb = self.m._load("t751_r687", "analysis/r687_grid_consistency_minimal_pairs.py"), self.m.linear_b()
        for name, corpus in (("current", self.m.CURRENT), ("uncorrected", self.m.BASELINE)):
            self.assertEqual(self.m.meetings(self.m.linear_a(r687, corpus), lb), report[name]["met"])

    @unittest.skipUnless(REPORT.exists() and os.environ.get("LINA_NORTHEURALEX"), "LINA_NORTHEURALEX is not set")
    def test_a_fresh_run(self):
        before = REPORT.read_bytes(), RESULTS.read_bytes()
        texts = lambda: [p.read_text(encoding="utf-8") for p in (REPORT, RESULTS)]      # whatever the line ends are
        committed = texts()
        try:
            self.m.main()
            self.assertEqual(texts(), committed)
        finally:
            REPORT.write_bytes(before[0])
            RESULTS.write_bytes(before[1])


if __name__ == "__main__":
    unittest.main()
