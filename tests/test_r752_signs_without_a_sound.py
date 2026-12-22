"""R752: the model of the partners and the two other counts on small cases, and the committed report made again
(analysis/r752_signs_without_a_sound.py)."""
import importlib.util
import json
import math
import random
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r752_signs_without_a_sound.py"
REPORT = ROOT / "reports" / "r752" / "signs_without_a_sound.json"
RESULTS = ROOT / "analysis" / "r752_signs_without_a_sound_results.txt"


class PartnerRoute(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r752", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)

    def test_a_fresh_run_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(json.loads(json.dumps(self.m.build())), report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(report)) + "\n")
        # the sentences of the documents: the partners carry something, R691's control fails still, and at Linear A's
        # size it is little but guessing
        rows = report["result"]["consonant"]
        whole, small = rows["the whole list"], rows["as many words as Linear A, of the same lengths"]
        self.assertGreater(whole["right"], 6 * whole["by_guessing"])
        self.assertLess(small["right"], 2 * small["by_guessing"])
        self.assertEqual(small["told"], 0)
        self.assertEqual([c["passes"] for c in report["r691s_control"].values()], [False, False])
        self.assertEqual((whole["right"], whole["signs"], whole["told"], whole["told_and_right"]), (31, 55, 16, 14))
        self.assertEqual((whole["told_at_0.6"], whole["told_at_0.6_and_right"]), (24, 19))
        # one near-equal pair, by one scribe; and no longer word with an unknown sign meets a word of Linear B
        self.assertEqual(report["near_words"]["found"], [["U-*325-ZA", "U-DE-ZA", 4, "HT122", "HT85"]])
        longer = {n: x for n, x in report["counterparts_in_linear_b"].items() if int(n) >= 4}
        self.assertEqual((sum(x["words"] for x in longer.values()), [x["meet"] for x in longer.values() if x["meet"]]),
                         (33, []))

    def test_r691s_rule_by_hand(self):
        row = {"signs": 20, "told": 10, "told_and_right": 8, "told_at_0.6": 16, "told_at_0.6_and_right": 12}
        self.assertEqual(self.m.control(row), {"0.8": {"right": 0.8, "untold": 0.5, "passes": True},
                                               "0.6": {"right": 0.75, "untold": 0.2, "passes": False}})
        silent = {**row, "told": 9, "told_and_right": 9, "told_at_0.6": 0, "told_at_0.6_and_right": 0}
        self.assertEqual([c["passes"] for c in self.m.control(silent).values()], [False, False])

    def test_the_pairs_by_hand(self):
        r687 = self.m._load("t752_r687", "analysis/r687_grid_consistency_minimal_pairs.py")
        got = self.m.pairs_of(["ka-ra", "ka-ru", "a-ra", "to-ka-ra", "to-ki-ra"], r687)
        # a-ra against ka-ra has a vowel alone, which has no consonant to share
        self.assertEqual(sorted(tuple(sorted(p)) for p in got), [("ka", "ki"), ("ra", "ru")])

    def test_the_expected_share_by_hand(self):
        ends, kind = {"ka": 1, "ki": 1, "ta": 2}, {"ka": "k", "ki": "k", "ta": "t"}
        # ka and ki, a quarter of the ends each, meet the other one in one case of three; ta has nobody of its kind
        self.assertAlmostEqual(self.m.expected_same(ends, kind, 1.0), 1 / 6)
        # with the odds of three to one the other one stands against ta's two: 3 / (3 + 2)
        self.assertAlmostEqual(self.m.expected_same(ends, kind, 3.0), 0.5 * 3 / 5)

    def test_the_tilt_gives_back_what_it_was_fitted_on(self):
        kind = {s: s[0] for s in ("ka", "ki", "ku", "ta", "ti", "tu", "ra", "ri")}
        pairs = [("ka", "ki"), ("ka", "ku"), ("ta", "ti"), ("ta", "tu"), ("ra", "ri"), ("ka", "ta"), ("ki", "ra")]
        rho = self.m.fit(pairs, kind)
        ends = {s: sum(s in p for p in pairs) for s in kind}
        self.assertGreater(rho, 1)
        self.assertAlmostEqual(self.m.expected_same(ends, kind, rho), 5 / 7, places=6)
        self.assertEqual(self.m.fit([("ka", "ta"), ("ki", "ra")], kind), 1.0)      # fewer than chance: no tilt

    def test_the_odds_by_hand(self):
        kind = {s: s[0] for s in ("ka", "ki", "ku", "ta", "ti", "tu")}
        rest = [("ka", "ki"), ("ka", "ku"), ("ta", "ti"), ("ta", "tu"), ("ki", "ti")]
        rho = self.m.fit(rest, kind)
        odds = self.m.posterior(["ka", "ki", "ta"], rest, kind)
        z = 1 + (rho - 1) * 0.5                                      # each consonant has half of the ends
        k, t = rho ** 2 / z ** 3, rho / z ** 3
        self.assertAlmostEqual(odds["k"], k / (k + t))
        self.assertAlmostEqual(sum(odds.values()), 1)
        self.assertAlmostEqual(self.m.posterior([], rest, kind)["k"], 0.5)

    def made_up(self, keeps: float, n: int) -> list:
        rng, signs = random.Random(1), [c + v for c in "kstrn" for v in "aeiou"]
        out = []
        for _ in range(n):
            a = rng.choice(signs)
            same = rng.random() < keeps
            out.append((a, rng.choice([s for s in signs if s != a and (s[0] == a[0] or not same)])))
        return out

    def test_the_signs_of_made_up_pairs(self):
        kind = {c + v: c for c in "kstrn" for v in "aeiou"}
        good, none = (self.m.leave_one_out(self.made_up(k, 600), kind) for k in (0.6, 0.0))
        self.assertEqual((good["signs"], good["pairs"]), (25, 600))
        self.assertAlmostEqual(good["by_guessing"], 5)
        self.assertGreater(good["right"], 23)
        self.assertGreater(good["told_and_right"], 20)
        self.assertLess(none["right"], 11)
        self.assertLessEqual(good["told_and_right"], good["told"])

    def test_signs_that_tell_nothing_share_the_point(self):
        kind = {"ka": "k", "ta": "t", "ra": "r", "sa": "s"}
        got = self.m.leave_one_out([("ka", "ta"), ("ra", "sa")], kind)      # no pair of one kind: every kind as likely
        self.assertEqual((got["signs"], got["right"], got["told"]), (4, 1.0, 0))
        self.assertTrue(math.isclose(got["by_guessing"], 1.0))

    def test_the_draws(self):
        words = ["ka-ra", "ka-ru", "ki-ra", "ka-ra-ta", "ki-ra-ta", "ka-ra-ta-na"]
        got = self.m.drawn(words, {2: 2, 3: 5, 4: 1}, random.Random(1))
        self.assertEqual(sorted(len(w.split("-")) for w in got), [2, 2, 3, 3, 4])
        self.assertEqual(len(set(got)), 5)
        self.assertEqual(self.m.mean_of([{"right": 1, "tilt": 1.0}, {"right": 2, "tilt": 1.25}]),
                         {"draws": 2, "right": 1.5, "tilt": 1.12})


    def test_the_near_words_by_hand(self):
        r750 = self.m._load("t752_r750", "analysis/r750_short_paper_numbers.py")
        on = {"T1": {"A-A-A", "B-B", "C-C", "U-*1-ZA"}, "T2": {"A-A-A", "B-B", "C-C", "U-DE-ZA", "U-DI-ZO"},
              "T3": {"A-A-A", "U-DO-ZA"}}
        near = self.m.one_sign_other(set().union(*on.values()))
        self.assertEqual(near["U-*1-ZA"], {"U-DE-ZA", "U-DO-ZA"})
        self.assertNotIn("B-B", near)                                         # words of two signs are not compared
        self.assertEqual(self.m.near_words(on, near, r750), [["U-*1-ZA", "U-DE-ZA", 3, "T1", "T2"]])
        self.assertEqual(len(self.m.near_words(on, near, r750, 1)), 3)
        self.assertEqual(self.m.same_length(on), 10)                          # five words of three signs

    def test_the_counterparts_by_hand(self):
        got = self.m.counterparts(["U-*34-SI", "*34-*47-TA", "DA-*301", "QA-*310-I-JA", "KA-RA-TA"],
                                  {"U-TE-SI", "U-WA-SI", "U-SI", "QA-DA-I-JO"})
        self.assertEqual(got, {"3": {"words": 1, "meet": {"U-*34-SI": ["U-TE-SI", "U-WA-SI"]}},
                               "4": {"words": 1, "meet": {}}})


if __name__ == "__main__":
    unittest.main()
