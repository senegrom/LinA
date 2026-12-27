"""R767, after the run: the families of words and the table of the 71 pairs by hand; the committed report comes from the
committed program; the registered outcome stands unchanged beside it."""
import collections
import importlib.util
import json
import os
import random
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r767"
read = lambda name: json.loads((FOLDER / name).read_text(encoding="utf-8"))


class AfterTheRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r767_after", ROOT / "analysis" / "r767_after_the_run.py")
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.registered, cls.d, cls.fits = (read(f"{name}.json") for name in (
            "two_consonants", "after_the_run", "what_it_fits"))
        cls.words, cls.rows = cls.m.words_of_linear_a(), cls.m.table()

    def groups(self, words: str, rule: str) -> list:
        """The words of each group, for the tested pairs of some words"""
        found = self.m.families(self.m.P.pairs(words.split())["tested"], rule)
        return sorted(sorted(p[4] for p in g) for g in found)

    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(json.loads(json.dumps(self.m.build())), self.d)
        text = (ROOT / "analysis" / "r767_after_the_run_results.txt").read_text(encoding="utf-8")
        self.assertEqual(text, "\n".join(self.m.results_lines(self.d, self.fits)) + "\n")

    def test_the_registered_count_comes_out_again(self):
        x, y = self.registered["decides"], self.d["all"]
        self.assertEqual([x[q] for q in ("tested", "like", "others")], [y[q] for q in ("tested", "like", "others")])
        self.assertEqual(x["label"], "OPEN")
        for key in ("p", "K", "K_others", "D"):
            self.assertAlmostEqual(x[key], y[key], delta=.0006)
        self.assertEqual(self.fits["own"], y["D"])

    # ---------------------------------------------------------------------------------------------- the table of pairs
    def test_the_table_has_the_pairs_of_the_run(self):
        """The same pairs with the same outcome; every document of the table holds its word"""
        mine = collections.Counter((r["pair"], r["same_vowel"] == "yes") for r in self.rows)
        self.assertEqual(mine, collections.Counter((w["pair"], w["like"]) for w in self.registered["the_words"]))
        for w in self.registered["the_words"]:                                  # the run names one word of each front
            self.assertTrue(any(w["word"] in r["words"].split(", ") and w["pair"] == r["pair"] for r in self.rows), w)
        corpus = json.loads(self.m.P.CORPUS.read_text(encoding="utf-8"))
        as_printed = lambda t: t.translate(str.maketrans("₂₃₄", "234")).replace("*21F", "QI")          # TA₂ as TA2
        for r in self.rows:
            named = dict(x.split(": ") for x in r["documents"].split("; "))
            self.assertEqual(", ".join(named), r["words"])
            for word, places in named.items():
                for place in places.split(", "):
                    whole = set(map(as_printed, corpus[place]["transliteratedWords"]))
                    self.assertIn(word, whole, place)

    def test_the_reasons_for_doubt(self):
        self.assertEqual(collections.Counter(r["doubt"] for r in self.rows), {"": 55, "S": 12, "W": 2, "D": 1, "V": 1})
        self.assertTrue(all(r["remark"] for r in self.rows if r["doubt"]))
        self.assertEqual({r["seen"] for r in self.rows}, {"print", "marks"})
        self.assertEqual(self.d["doubtful"], {"pairs": 16, "like": sum(
            r["same_vowel"] == "yes" for r in self.rows if r["doubt"])})
        self.assertEqual(self.d["without_doubtful_pairs"]["tested"], 55)

    def test_the_words_with_21f(self):
        """Two of the like pairs have a sign that the corpus writes *21F"""
        x, y = self.d["all"], self.d["without_the_words_with_21F"]
        self.assertEqual((x["tested"] - y["tested"], x["like"] - y["like"]), (2, 2))

    def test_the_clear_readings(self):
        """The registered side count comes out again; the eleven words stand in it as clear ones, and one of them holds
        a tested pair"""
        x, y = self.d["clear_readings"]["as_registered"], self.d["clear_readings"]["without_the_eleven"]
        before = self.registered["beside_it"]["clear readings alone"]
        self.assertEqual([x[q] for q in ("words", "tested", "like", "others")],
                         [before[q] for q in ("words", "tested", "like", "others")])
        self.assertAlmostEqual(x["D"], before["D"], delta=.0006)
        self.assertEqual((x["words"] - y["words"], x["tested"] - y["tested"], x["like"] - y["like"]), (11, 1, 1))
        table = (ROOT / "data" / "external" / "zolden" / "underdots.tsv").read_text(encoding="utf-8")
        self.assertNotIn("*21F-RI-TU-QA", table.replace("QI-RI", "*21F-RI"))
        self.assertTrue(set(self.m.MARKS_MISSING) <= set(self.words))

    # ----------------------------------------------------------------------------------------------- families of words
    def test_families_by_hand(self):
        forms = "su-ki-ri-ta su-ki-ri-te-i-ja a-ki-ri-no"                      # ki-ri after su twice, once after a
        self.assertEqual(self.groups(forms, "close"), [["a-ki-ri-no"], ["su-ki-ri-ta", "su-ki-ri-te-i-ja"]])
        self.assertEqual(self.groups(forms, "every pair once"), [sorted(forms.split())])
        begin = "ki-re-ta ki-re-no i-ki-re-na"                                     # only the first two begin with ki-re
        self.assertEqual(self.groups(begin, "close"), [["i-ki-re-na"], ["ki-re-no"], ["ki-re-ta"]])
        self.assertEqual(self.groups(begin, "main"), [["i-ki-re-na"], ["ki-re-no", "ki-re-ta"]])
        # a special sign counts as the plain one, and the sign after the pair may be the last one of the word
        self.assertEqual(self.groups("a-pa-ra2-ne pa-ra-ne pa-sa-ne", "close"),
                         [["a-pa-ra2-ne", "pa-ra-ne"], ["pa-sa-ne"]])

    def test_three_words_are_one_case_if_the_middle_one_belongs_with_both(self):
        self.assertEqual(self.groups("su-ki-ri-ta na-ki-ri-no su-ki-ri-no", "close"),
                         [["na-ki-ri-no", "su-ki-ri-no", "su-ki-ri-ta"]])
        self.assertEqual(self.groups("su-ki-ri-ta na-ki-ri-no", "close"), [["na-ki-ri-no"], ["su-ki-ri-ta"]])

    def test_a_case_counts_once_among_all_pairs(self):
        d, x = self.d["each_family_once"], self.m.P.pairs(self.words)
        for rule, row in d.items():
            for kind, n in (("tested", row["tested"]), ("others", row["others"])):
                found = self.m.families(x[kind], rule)
                self.assertEqual((len(found), sum(map(len, found))), (n, len(x[kind])))
                self.assertTrue(all(len({p[:4] for p in g}) == 1 for g in found))           # the same two sounds in all
        self.assertTrue(d["close"]["tested"] >= d["main"]["tested"] >= d["every pair once"]["tested"])
        self.assertIn(["SU-KI-RI-TA", "SU-KI-RI-TE-I-JA"], d["main"]["taken_together"])

    # ---------------------------------------------------------------------------------------------------- what it fits
    def test_what_it_fits(self):
        """The trials agree with the known cases that the registration holds, where both have the same question"""
        known, fits = read("known_cases.json"), self.fits
        for state, found in fits["linear_b"].items():
            for archive, x in found.items():
                before = known["linear_b"]["samples"][archive][state]
                self.assertAlmostEqual(x["middle"], before["D"], delta=.03)
                self.assertLessEqual(x["as_low_or_lower"], before["0.15 or less"] + 3)
        x = fits["languages"]
        self.assertEqual(set(x["by_way"]), set(self.m.P.WAYS))
        self.assertEqual(sum(v["trials"] for v in x["by_the_rule_and_the_share_of_clusters"].values()),
                         x["by_way"]["linear_b"]["trials"])
        self.assertEqual(x["in_six_other_ways"]["trials"], sum(x["by_way"][way]["trials"] for way in self.m.P.SIX))
        y = self.m.near([.05, .09, .124, .16, .17], .124)
        self.assertEqual((y["near_it"], y["as_low_or_lower"], y["middle"]), (60, 60, .12))

    @unittest.skipUnless(os.environ.get("LINA_LINEARB_JS"), "needs the local copy of linearb.xyz")
    def test_a_few_samples_again(self):
        found = self.m.in_linear_b(self.fits["own"], random.Random(5), 40)
        self.assertEqual({k: set(v) for k, v in found.items()}, {k: set(v) for k, v in self.fits["linear_b"].items()})
        for archive, x in found[self.m.P.AS_IT_IS].items():
            self.assertLess(x["near_it"], 8, archive)

    def test_the_numbers_in_the_record(self):
        """Section 63 has the numbers of the report"""
        text = (ROOT / "docs" / "REEVALUATION_2026_09.md").read_text(encoding="utf-8")
        text = text[text.index("\n## 63. "):].split("\n## 64. ")[0]
        self.assertIn("\n".join(self.m.rows_for_the_record(self.fits)), text)
        text = re.sub(r"\s+", " ", text)
        self.assertIn(re.sub(r"\s+", " ", self.registered["sentence"]), text.replace(" > ", " "))
        for x in (self.d["without_doubtful_pairs"], self.d["each_family_once"]["main"],
                  self.d["without_the_words_with_21F"], *self.d["clear_readings"].values()):
            self.assertIn(f"{x['like']} of {x['tested']}", text)
            self.assertIn(f"D {x['D']:.2f}", text)


if __name__ == "__main__":
    unittest.main()
