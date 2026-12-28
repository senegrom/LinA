"""R772, after the run: the counts behind the notes in section 68, on made-up tablets worked out by hand; the committed
report comes from the committed program (analysis/r772_after_the_run.py, which also reads the corpus as it was before 25
December 2026); the registered outcome stands unchanged beside it."""
import collections
import importlib.util
import itertools
import json
import random
import re
import statistics
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r772"
read = lambda name: json.loads((FOLDER / name).read_text(encoding="utf-8"))


class AfterTheRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r772_after", ROOT / "analysis" / "r772_after_the_run.py")
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.registered, cls.known, cls.d = (read(f"{name}.json") for name in (
            "scribes_and_goods", "known_cases", "after_the_run"))
        cls.ours = cls.m.our_tablets(cls.registered)

    def office(self, text: str) -> list:
        """Tablets written as 'hand:house:goods', the goods parted by '+'"""
        return [self.m.Tablet(f"T{n}", hand, house, frozenset(goods.split("+")))
                for n, (hand, house, goods) in enumerate(x.split(":") for x in text.split())]

    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(json.loads(json.dumps(self.m.build())), self.d)
        text = (ROOT / "analysis" / "r772_after_the_run_results.txt").read_text(encoding="utf-8")
        self.assertEqual(text, "\n".join(self.m.results_lines(self.d)) + "\n")

    def test_the_registered_count_comes_out_again(self):
        decides, rng = self.registered["decides"], random.Random(1)
        for key, some in (("all", self.ours), ("without_two", [t for t in self.ours if t.hand not in self.m.TWO])):
            x = self.m.count(some, rng, deals=4999)
            for k in "WCE":
                self.assertAlmostEqual(x[k], decides[key][k], places=5)
            self.assertAlmostEqual(x["p"], decides[key]["p"], delta=.01)
        for name, house in (("the villa alone", "villa"), ("the Casa del Lebete alone", "casa")):
            x = self.m.count([t for t in self.ours if t.place == house], rng, deals=0)
            self.assertAlmostEqual(x["E"], self.registered["beside_it"][name]["E"], places=5)
            self.assertAlmostEqual(self.d["what_it_fits"]["ours"][house], x["E"], places=5)
        self.assertAlmostEqual(self.d["what_it_fits"]["ours"]["all"], decides["all"]["E"], places=5)

    # ----------------------------------------------------------------------------------------------- the count by hand
    def test_pairs_and_their_weights(self):
        """A hand with three tablets, one with two, one with one: each of the five tablets that count weighs a fifth"""
        some = self.office("x:a:grain x:a:grain x:a:oil y:a:oil y:a:figs z:a:figs")
        pairs = {(i, j): round(k, 6) for i, j, k in self.m.pairs_of(some)}
        self.assertEqual(pairs, {(0, 1): .2, (0, 2): .2, (1, 2): .2, (3, 4): .4})
        self.assertEqual([p[:2] for p in self.m.pairs_of(some, lambda hand, number: number == 2)], [(3, 4)])
        self.assertAlmostEqual(self.m.count(some, random.Random(1), deals=0)["W"], .2)

    def test_p_against_every_deal(self):
        """Two hands with two tablets each in one house: x shares, y does not; all 24 deals counted by hand"""
        some = self.office("x:a:grain x:a:grain+oil y:a:oil y:a:figs")
        x, same = self.m.count(some, random.Random(2), deals=20000), self.m.alike(some)
        every = [(same[a][b] + same[c][d]) / 2 for a, b, c, d in itertools.permutations(range(4))]
        self.assertAlmostEqual(x["C"], statistics.mean(every), places=6)
        self.assertAlmostEqual(x["p"], sum(v >= x["W"] for v in every) / 24, delta=.02)
        self.assertEqual((x["W"], x["hands"], x["tablets"]), (.5, 2, 4))

    def test_the_deal_stays_inside_the_houses(self):
        """In each house every tablet names the same: the hands tell nothing, though all pairs share"""
        x = self.m.count(self.office("x:a:oil x:a:oil y:a:oil z:b:figs z:b:figs"), random.Random(3), deals=99)
        self.assertEqual((x["W"], x["C"], x["E"], x["p"]), (1, 1, 0, 1))

    def test_the_line_stops_the_dealing_and_changes_no_verdict(self):
        rest = [t for t in self.ours if t.hand not in self.m.TWO]
        self.assertGreaterEqual(self.m.count(rest, random.Random(4), deals=1999, line=.01)["p"], .01)
        self.assertLess(self.m.count(self.ours, random.Random(4), deals=1999, line=.01)["p"], .01)

    # ---------------------------------------------------------------------------------------------------- the two hands
    def test_who_carries_it(self):
        """x shares and y does not; of the six pairs four share: half of (1 - 2/3) and half of (0 - 2/3)"""
        x = self.m.who_carries_it(self.office("x:a:grain x:a:grain+oil y:a:oil y:a:figs+grain"))
        self.assertEqual(x["of_each_hand"], {"x": 16.7, "y": -33.3})
        self.assertEqual(x["surplus"], -16.7)
        d, all_ = self.d["who_carries_it"], self.registered["decides"]["all"]
        self.assertAlmostEqual(sum(d["of_each_hand"].values()), 100 * (all_["W"] - all_["C"]), delta=.6)
        self.assertEqual(d["their_share_of_100"], round(100 * d["of_9_and_6"] / d["surplus"]))

    def test_as_many_left_out(self):
        """All sets of whole hands with twelve tablets, but for 9 and 6 themselves, by another way of counting"""
        size = [n for h, n in collections.Counter(t.hand for t in self.ours).items() if n > 1]
        ways = collections.Counter({0: 1})
        for n in size:
            ways += collections.Counter({k + n: v for k, v in ways.items()})
        x = self.d["as_many_left_out"]
        self.assertEqual((x["tablets"], x["of"], x["sets_of_whole_hands"]), (12, 49, ways[12] - 1))
        self.assertLess(x["missed_without_whole_hands"], x["missed_without_any_tablets"])

    def test_all_in_the_deal(self):
        """W is that of the registered second count; C is another, since all tablets are dealt"""
        x, two = self.d["all_in_the_deal"], self.registered["decides"]["without_two"]
        self.assertAlmostEqual(x["W"], two["W"], places=5)
        self.assertLess(x["C"], two["C"])
        self.assertEqual(x["hands"], two["hands_of_two"])

    # -------------------------------------------------------------------------------------------------- small and large
    def test_small_and_large(self):
        some = self.office("x:a:grain x:a:oil x:a:figs y:a:oil y:a:oil z:a:oil")
        x = self.m.small_and_large(some, random.Random(5))
        self.assertEqual([(v["W"], v["hands"], v["tablets"]) for v in x.values()], [(1, 1, 2), (0, 1, 3)])
        self.assertAlmostEqual(x["hands with two tablets"]["C"], 6 / 15, places=6)
        for name, v in self.d["small_and_large"].items():
            self.assertGreater(v["hands with two tablets"]["E"], .6, name)
            self.assertLess(v["hands with three or more"]["E"], .3, name)

    def test_the_finer_count(self):
        """One good drawn from each: grain+oil and oil share a half; for all hands it is the registered side count"""
        some = self.office("x:a:grain+oil x:a:oil y:a:figs y:a:grain")
        x = self.m.count(some, random.Random(8), deals=0, how=self.m.P.drawn)
        self.assertEqual((x["W"], x["C"]), (.25, round(1 / 6, 6)))                     # a half in two of the six pairs
        self.assertEqual(self.m.who_carries_it(some, self.m.P.drawn)["surplus"], 8.3)
        mine, side = self.d["finer"]["all hands"], self.registered["beside_it"]["one good drawn from each tablet"]
        for k in "WCE":
            self.assertAlmostEqual(mine[k], side[k], places=5)
        self.assertAlmostEqual(mine["p"], side["p"], delta=.001)
        self.assertEqual([v["hands"] for v in self.d["finer"].values()], [15, 13, 9, 6, 1, 6])

    def test_the_shape_agrees_with_the_count(self):
        """E of all parts, for our tablets with goods exchanged by lot"""
        rng, shape = random.Random(6), self.m.Shape(self.ours)
        for _ in range(4):
            goods = rng.sample([t.goods for t in self.ours], len(self.ours))
            some, e = [t._replace(goods=g) for t, g in zip(self.ours, goods)], shape.e(self.m.as_bits(goods))
            for part, keep, house in (("all", lambda h, n: True, None), ("small", lambda h, n: n == 2, None),
                                      ("large", lambda h, n: n > 2, None), ("villa", lambda h, n: True, "villa"),
                                      ("casa", lambda h, n: True, "casa")):
                x = self.m.count([t for t in some if house in (None, t.place)], rng, keep, deals=0)
                self.assertAlmostEqual(e[part], x["E"], places=5, msg=part)

    # ----------------------------------------------------------------------------------------------------- what it fits
    def test_like_ours_by_hand(self):
        ours = {"all": .35, "small": .8, "large": .1, "villa": .1, "casa": .6}
        found = [{"all": .35, "small": .6, "large": .2, "villa": .6, "casa": .1},             # strong, weak, small, gap
                 {"all": .5, "small": .9, "large": .3, "villa": .3, "casa": .5},              # strong
                 {"all": .1, "small": .2, "large": 0, "villa": 0, "casa": 0},                 # weak
                 {"all": .2, "small": .7, "large": -.1, "villa": .9, "casa": .1}]             # weak, small, gap
        self.assertEqual(self.m.like_ours(found, ours), {
            "E": .28, "as strong": 50, "as weak": 75, "in the small hands alone": 50,
            "as wide a gap between the houses": 50})

    def test_offices_with_a_known_answer(self):
        """A field in all tablets gives E 1; nobody's field, and editors who do not mind the goods, give E 0"""
        fits = self.d["what_it_fits"]["offices"]
        for name, low, high in (("nobody has a field", -.05, .05), ("in all tablets", 1, 1)):
            for x in fits[name].values():
                self.assertTrue(low <= x["E"] <= high, name)
        shape = self.m.Shape(self.ours)
        for ease, low, high in ((1, -.04, .04), (8, .6, 1)):
            e = [x["all"] for x in self.m.joined_by_editors(self.ours, shape, ease, random.Random(7), 300)]
            self.assertTrue(low <= statistics.mean(e) <= high, (ease, statistics.mean(e)))

    def test_the_offices_go_with_the_registered_ones(self):
        """The registered table has E for offices with 62 of 76 tablets: the middle ones lie near ours"""
        rows = {r["case"]: r["E"][1] for r in self.known["offices"]["rows"]}
        fits = self.d["what_it_fits"]["offices"]
        rows["half of the scribes"] = rows["half of the scribes in all, the others in none"]
        for mine in ("in half", "in two thirds", "in four fifths", "half of the scribes"):
            for x in fits[mine].values():
                self.assertAlmostEqual(x["E"], rows[mine], delta=.08, msg=mine)

    # --------------------------------------------------------------------------------------- the print and small faults
    def test_the_doubted_goods(self):
        """Each of the five is a good that the run counted; without it the tablet keeps its other goods"""
        goods = {t.name: t.goods for t in self.ours}
        for name, (good, why) in self.m.DOUBTED.items():
            self.assertIn(good, goods[name])
            self.assertTrue(why)
        some = {t.name: t.goods for t in self.m.without_goods(self.ours, {"HT128": "people"})}
        self.assertEqual(some["HT128"], {"grain"})
        self.assertEqual({n for n in goods if some[n] != goods[n]}, {"HT128"})
        x = self.d["against_the_print"]
        self.assertEqual((x["goods"], x["tablets"]), (sum(map(len, goods.values())), len(goods)))

    def test_the_small_faults_stand_in_the_corpus(self):
        corpus = json.loads(self.m.P.CORPUS.read_text(encoding="utf-8"))
        tokens = lambda *names: {t for n in names for t in corpus[n]["transliteratedWords"]}
        self.assertTrue(any(re.match(r"GRA\+\*22M", t) for t in tokens("HT115a", "HT115b")))
        self.assertIn("VIR+[?]-*329", tokens("HT128a", "HT128b"))
        older = json.loads(self.m.OLDER.read_text(encoding="utf-8"))
        for name in ("HT16", "HT20"):                                       # the loom sign, a syllable in the older one
            self.assertIn("TELA", " ".join(corpus[name]["transliteratedWords"]))
            self.assertNotIn("TELA", " ".join(older[name]["transliteratedWords"]))

    def test_signs_that_nobody_understands(self):
        P = self.m.P
        side = P.made_up("*304 5 / GRA 3 / A-DU *305 2 / QA2+[?]+PU 1 / KI 4 / NI 2")
        self.assertEqual(self.m.not_understood([side]), {"*304", "*305", "QA2+?+PU"})
        x = self.d["small_faults"]["with_goods_that_nobody_understands"]
        self.assertGreater(x["tablets"], self.d["tablets"])
        self.assertEqual(x["label"], P.LESS)

    # ------------------------------------------------------------------------------------------------------ the record
    def test_the_numbers_in_the_record(self):
        """Section 68 has the registered sentence word for word, and every number of the report in its own phrase"""
        text = (ROOT / "docs" / "REEVALUATION_2026_09.md").read_text(encoding="utf-8")
        text = text[text.index("\n## 68. "):].split("\n## 69. ")[0]
        flat = re.sub(r"\s+", " ", text)
        self.assertIn(re.sub(r"\s+", " ", self.registered["sentence"]), flat.replace(" > ", " "))
        d, run, e, pc = self.d, self.registered, self.m.P.shown, self.m.P.of_100
        span, two = self.m.span, lambda x: f"{pc(x['W'])} and {pc(x['C'])}"
        decides, beside, left, rest = run["decides"], run["beside_it"], d["as_many_left_out"], d["all_in_the_deal"]
        small, large = d["small_and_large"]["the agreed hands"].values()
        nine = [v for v in run["hands_and_goods"].values() if len(v["tablets"]) == 2]
        self.assertEqual((len(nine), sum(v["that_share"] for v in nine), small["hands"], large["hands"]), (9, 8, 9, 6))
        long = {r["case"].split(",")[0]: r["E"][0] for r in self.known["long_tablets"]["rows"]}
        fits, prt, faults = d["what_it_fits"]["offices"], d["against_the_print"], d["small_faults"]
        alike = [x["as wide a gap between the houses"] for k in self.m.ALIKE_IN_BOTH_HOUSES for x in fits[k].values()]
        five, un = prt["without_the_five"], faults["with_goods_that_nobody_understands"]
        finer, one = d["finer"], faults["with_one_kind_of_these_alone"]
        self.assertEqual({part: x["label"] for part, x in one.items()}, {
            "*304": decides["label"], "*305": self.m.P.LESS, "QA2": self.m.P.LESS})
        old, letter = faults["on_the_corpus_before_25_december"], faults["by_the_letter_of_the_registration"]
        for x in (*prt["without_one"].values(), five, old, letter):
            self.assertEqual(x["label"], decides["label"])
        names = [name for name in fits if name not in self.m.EDITORS] + [next(iter(self.m.EDITORS))]
        of = lambda name, key: span([x[key] for x in fits[name].values()])
        phrases = [
            f"they bring {d['who_carries_it']['their_share_of_100']} of 100 of the surplus of W over C",
            f"the count loses {left['tablets']} of its {left['of']} tablets, and chance rises from "
            f"{pc(decides['all']['C'])} to {pc(decides['without_two']['C'])}",
            f"the count misses its line in {left['missed_without_whole_hands']} of 100 cases",
            f"only the pairs of the other hands are counted, it is {two(rest)} (p {rest['p']:.3f})",
            f"Of nine hands with two tablets eight share a good ({two(small)}, p {small['p']:.3f})",
            f"The six hands with three or more have {two(large)} (p {large['p']:.2f})",
            f"({two(finer['all hands'])}, p {beside['one good drawn from each tablet']['p']:.4f})",
            f"without hands 9 and 6 too ({two(finer['without hands 9 and 6'])}, p "
            f"{finer['without hands 9 and 6']['p']:.3f}), though by it these two bring "
            f"{d['who_carries_it']['their_share_by_the_finer_count']} of 100 of the surplus",
            f"the hands with three or more tablets share in it "
            f"({two(finer['hands with three or more'])}, p {finer['hands with three or more']['p']:.3f}; without the "
            f"five goods doubted below {finer['hands with three or more, without the doubted goods']['p']:.2f}), above "
            f"all hand 9 ({two(finer['hand 9 alone'])})",
            f"E is {e(beside['the villa alone']['E'])} in the villa and "
            f"{e(beside['the Casa del Lebete alone']['E'])} in the Casa",
            f"the gap is as wide in {span(alike)} of 100",
            f"We made offices with our {d['tablets']} tablets",
            *(f"| {name} | {of(name, 'as strong')} | {of(name, 'as weak')} | {of(name, 'in the small hands alone')} |"
              for name in names),
            f"95 of 100 have E {e(long['Knossos'])} or more, against our {e(decides['all']['E'])} (at Pylos "
            f"{e(long['Pylos'])} or more)",
            f"A reviewer compared all {d['with_a_hand_in_both_lists']} tablets with the edition. Of the {prt['goods']} "
            f"goods {prt['goods'] - len(prt['doubted'])} stand and five are doubted",
            f"Without the five it is {two(five['all'])} (p {five['all']['p']:.3f}), and without the two hands "
            f"{two(five['without_two'])} (p {five['without_two']['p']:.2f})",
            f"without the two hands too ({two(un['without_two'])}, p {un['without_two']['p']:.3f})",
            f"On the corpus before it E is {e(old['all']['E'])} and p {old['all']['p']:.3f}, just under the line: the "
            "same label",
            f"By the letter it is {two(letter['all'])} (p {letter['all']['p']:.3f}), with the same label",
            f"{d['with_a_hand_in_both_lists']} of the {d['tablets_of_haghia_triada']} tablets have a hand in both "
            "lists",
            f"grain stands on {d['casa']['with_grain']} of the {d['casa']['tablets']} tablets of the Casa"]
        self.assertEqual([p for p in phrases if flat.count(p) != 1], [])


if __name__ == "__main__":
    unittest.main()
