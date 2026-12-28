"""R773, after the run: the counts behind the notes in section 69, on small cases worked out by hand; the committed
report comes from the committed program (analysis/r773_after_the_run.py); the registered outcome stands unchanged beside
it."""
import importlib.util
import json
import os
import random
import re
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r773"
read = lambda name: json.loads((FOLDER / name).read_text(encoding="utf-8"))


class AfterTheRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r773_after", ROOT / "analysis" / "r773_after_the_run.py")
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.P = cls.m.P
        cls.run_, cls.known, cls.d = (read(f"{name}.json") for name in ("round_wholes", "known_cases", "after_the_run"))

    def sides(self, **texts) -> dict:
        return self.P.read({name: self.P.record(text) for name, text in texts.items()})

    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(self.m.build(self.d["linear_b"]), self.d)
        text = (ROOT / "analysis" / "r773_after_the_run_results.txt").read_text(encoding="utf-8")
        self.assertEqual(text, "\n".join(self.m.results_lines(self.d)) + "\n")

    @unittest.skipUnless(all(map(os.environ.get, ("LINA_LINEARB_JS", "LINA_R772_DAMOS"))), "local copies of Linear B")
    def test_linear_b_is_counted_afresh(self):
        self.assertEqual(self.m.totals_of_linear_b(random.Random(f"{self.m.SEED} 4")), self.d["linear_b"])

    def test_the_registered_numbers_come_out_again(self):
        first, second, beside = self.run_["first"], self.run_["second"], self.run_["beside_the_first"]
        main, x, y = self.d["first"]["main_rule"], self.d["first"], self.d["second"]["as_in_the_run"]
        self.assertEqual((main["lists"], main["add_up"]), (first["lists"], first["tens"]))
        self.assertEqual(first["label"], "NOT_THE_RULE")
        self.assertEqual(x["all_lists_round_amounts_too"]["lists"], first["lists_that_pass"])
        for mine, name in ((x["as_designed"], self.P.RULES[0]), (x["whole_sides"], "a whole side, whatever the goods")):
            self.assertEqual((mine["lists"], mine["add_up"]), (beside[name]["lists"], beside[name]["tens"]))
            self.assertAlmostEqual(mine["by_chance"], beside[name]["by_chance"], delta=.05)
        self.assertEqual(y["label"], second["label"])
        for mine, registered in ((y["all"], second["all"]), (y["inside_goods"], second["inside_goods"]),
                                 (y["not_known_before"], second["not_known_before"])):
            self.assertAlmostEqual(mine["W"], registered["W"], places=4)
            self.assertAlmostEqual(mine["p"], registered["p"], delta=.006)
        totals, registered = self.d["totals"]["all"], self.run_["written_totals"]
        self.assertEqual((totals["totals"], totals["round"]), (registered["totals"], registered["tens"]))
        self.assertAlmostEqual(totals["as_in_the_run"]["by_chance"], registered["by_chance"], delta=.1)

    # ---------------------------------------------------------------------------------------------- by hand: the lists
    def test_how_many_divided_wholes_are_still_allowed(self):
        """Lists that never add up by chance: none of four in (1 - f)^4 of all cases, one or none of two in 1 - f^2"""
        self.assertAlmostEqual(self.m.allowed([0, 0, 0, 0], 0), 1 - .05 ** .25, places=6)
        self.assertAlmostEqual(self.m.allowed([0, 0], 1), .95 ** .5, places=6)
        self.assertAlmostEqual(self.m.allowed([.1, .1], 0), 1 - .05 ** .5 / .9, places=6)

    def test_sums_against_every_deal(self):
        """3, 7, 2 and 4 can be paired in three ways, and one of these gives a ten"""
        x = self.m.sums_of([[13, 17], [12, 14]], random.Random(1))
        self.assertEqual((x["lists"], x["add_up"], x["so_few_by_chance_of_100"]), (2, 1, 100))
        self.assertAlmostEqual(x["by_chance"], 1 / 3, delta=.03)

    def test_the_four_lists(self):
        """Four sides with two irregular amounts each, one of them KH 7b; HT 5 has round amounts alone, HT 6 one that is
        not"""
        two = "KA-PA 13 / KA-PA 4"
        sides = self.sides(KH7b=two, HT2=two, HT3=two, HT4=two, HT5="KA-PA 20 / KA-PA 10", HT6="KA-PA 20 / KA-PA 11")
        x = self.m.four_lists(sides, {int(n): most for n, most in self.known["line"].items()}, random.Random(1))
        self.assertEqual((x["main_rule"]["lists"], x["main_rule"]["add_up"]), (4, 0))
        self.assertEqual(x["without_KH7b"], {"lists": 3, "label": "OPEN"})
        self.assertEqual((x["all_lists_round_amounts_too"]["lists"], x["all_lists_round_amounts_too"]["which"],
                          x["one_irregular_amount"]), (6, ["HT5"], 1))
        # 3 and 4 stay apart, since they are of two sizes: 3 + 4 is no ten in any deal
        comes = x["main_rule"]["comes_of_100_if_so_many_are_wholes"]
        self.assertEqual(comes, {"none": 100, "three in ten": 24, "half": 6})

    # -------------------------------------------------------------------------------------------- by hand: the tablets
    def test_amounts_taken_out(self):
        tablets = self.P.tablets_of(self.sides(HT1="GRA 20 / GRA 31 / GRA 42", HT2="GRA 20 / GRA 31"))
        left = self.m.without_amounts(tablets, {"HT1": (31,), "HT2": (20,), "HT3": (5,)})
        self.assertEqual({t: [m.number[0] for m in v] for t, v in left.items()}, {"HT1": [20, 42]})
        entries = self.m.single_entries(self.sides(HT1="GRA 20 / OLE 31 / OLE 5 / GRA 40 1/2 / GRA 12~ / KU-RO 90"))
        self.assertEqual(entries, [("grain", 20), ("oil", 31)])

    def test_the_amounts_open_in_print_stand_in_the_corpus(self):
        tablets = self.P.tablets_of(self.P.read(json.loads(self.P.CORPUS.read_text(encoding="utf-8")), True))
        for tablet, some in self.m.OPEN_IN_PRINT.items():
            self.assertLessEqual(set(some), {m.number[0] for m in tablets[tablet]})

    # --------------------------------------------------------------------------------------------- by hand: the totals
    def test_the_two_chances(self):
        """20 + 30 stays round by the fairer chance, unless the list is not whole; 13, 17, 12 and 11 give one ten in one
        of three pairings"""
        lists, rng = [[20, 30], [13, 17], [12, 11]], random.Random(1)
        for broken, want in (([False] * 3, 4 / 3), ([True, False, False], .1 + 1 / 3)):
            self.assertAlmostEqual(self.m.by_chance(lists, 2, rng, True, broken)["by_chance"], want, delta=.07)
        x = self.m.by_chance([[20, 31]], 1, rng)                         # both of one size: 0 + 1 is no ten in any deal
        self.assertEqual(x, {"by_chance": 0.0, "p": .0001})
        x = self.m.by_chance([[20, 31], [40, 29]], 1, rng)          # 0, 1, 0, 9: 0 + 0 beside 1 + 9, in one of three
        self.assertAlmostEqual(x["by_chance"], 2 / 3, delta=.07)
        self.assertAlmostEqual(x["p"], 1 / 3, delta=.03)

    def test_the_lists_under_the_totals(self):
        sides = self.sides(HT1="GRA 20 / GRA 5 / KU-RO 25 / GRA 7 / KU-RO 30 / KU-RO 40", HT2="GRA 20 / KU-RO 20~")
        self.assertEqual(self.m.lists_under_totals(sides), [("HT1", 25, [20, 5]), ("HT1", 30, [7])])

    def test_the_table_of_the_print(self):
        table = self.m.printed()
        kinds = [r["counted"] for r in table.values()]
        self.assertEqual({k: kinds.count(k) for k in kinds}, {"run": 20, "left out": 3, "further goods": 3, "KU-RA": 1})
        self.assertEqual({r["end"] for r in table.values()}, {"clear", "doubtful", "broken off"})
        for (record, n), r in table.items():
            self.assertEqual(r["round"], "yes" if n % 10 == 0 else "no", record)
            self.assertTrue(r["page"].isdigit(), record)
            self.assertIn(re.sub(r"\D", "", r["print"]), str(n))
            self.assertEqual("[" in r["print"], record in ("HT102", "HT39"), record)
            self.assertFalse("[" in r["print"] and r["end"] == "clear", record)
        clear = lambda *some: sum(r["end"] == "clear" and r["counted"] in some for r in table.values())
        z = self.d["totals"]
        self.assertEqual([z[k]["totals"] for k in ("of_the_run_with_a_clear_end", "all_with_a_clear_end",
                                                   "and_of_further_goods", "and_KU_RA")],
                         [clear("run"), clear("run", "left out"), clear("run", "left out", "further goods"),
                          clear("run", "left out", "KU-RA")])
        corpus = json.loads(self.P.CORPUS.read_text(encoding="utf-8"))
        found = {x[:2]: sum(x[2]) for x in self.m.lists_under_totals(self.P.read(corpus, True))}
        self.assertEqual(found, {k: int(r["entries"]) for k, r in table.items() if r["counted"] == "run"})
        for record, n in table:                                      # all of them stand behind the word in the corpus
            before, *after = " ".join(corpus[record]["transliteratedWords"]).split("KU-R")
            self.assertIn(str(n), re.findall(r"\d+", " ".join(after)), record)
            if record == "HT85a":
                self.assertEqual(sum(map(int, re.findall(r"(?<=[A-Z\d] )\d+(?= )", before))), n)

    def test_the_two_totals_with_a_fraction(self):
        """31 3/4 over entries that make 31, and 130 1/2 over 131"""
        corpus, value = json.loads(self.P.CORPUS.read_text(encoding="utf-8")), {"³⁄₄": .75, "¹⁄₂": .5, "¹⁄₄": .25}
        for record, (total, entries) in self.m.WITH_A_FRACTION.items():
            numbers = [float(x) if x.isdigit() else value[x] for x in " ".join(
                corpus[record]["transliteratedWords"]).split("KU-RO")[0].split() if x.isdigit() or x in value]
            self.assertEqual(sum(numbers), float(entries), record)
            whole, part = total.split()
            last = " ".join(corpus[record]["transliteratedWords"]).split("KU-RO")[1].split()
            self.assertEqual([last[0], value[last[1]]], [whole, float(Fraction(part))], record)

    def test_the_totals_of_linear_b_are_read(self):
        """A total with its list above it, one with its list below it; one over a single entry, one that is broken and
        one under ten do not count"""
        record = lambda label, text: [label, {"label": label, "transliteratedWords": [
            "\n" if t == "/" else t for t in text.split()]}]
        some = [record("PY Vn 10", "AXIS 50 / AXIS 50 / to-so AXIS 100 / AXIS 7 / to-so AXIS 17"),
                record("KN As 40", "to-so VIR 12 / VIR 5 / VIR 7"),
                record("KN As 41", "VIR 5 / VIR 7 / to-so VIR 12 ["),
                record("KN As 42", "VIR 1 / VIR 2 / to-so VIR 3"), record("KH X 1", "VIR 5 / VIR 7 / to-so VIR 12"),
                record("KN As 43", "VIR 4 / VIR 6 / to-so VIR 10")]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "texts.js"
            path.write_text(f"var x = new Map({json.dumps(some)});", encoding="utf-8")
            found = self.m.totals_of_b(path, Path(folder))
        self.assertEqual([(site, n, sorted(near)) for site, _, n, near in found],
                         [("PY", 100, [50, 50]), ("KN", 12, [5, 7]), ("KN", 10, [4, 6])])

    # --------------------------------------------------------------------------------------------------- the documents
    def test_the_numbers_in_the_record(self):
        """Section 69 has the registered sentences word for word, and the numbers of the report in their own phrases"""
        text = (ROOT / "docs" / "REEVALUATION_2026_09.md").read_text(encoding="utf-8")
        text = text[text.index("\n## 69. "):].split("\n## 70. ")[0]
        flat = re.sub(r"\s+", " ", text)
        for which in ("first", "second"):
            self.assertIn(self.run_["texts"][which], flat.replace(" > ", " "))
        x, y, z, b = (self.d[k] for k in ("first", "second", "totals", "linear_b"))
        comes, all_ = x["main_rule"]["comes_of_100_if_so_many_are_wholes"], z["all"]
        ours, clear, more, kura = (z[k] for k in ("of_the_run_with_a_clear_end", "all_with_a_clear_end",
                                                  "and_of_further_goods", "and_KU_RA"))
        goods, run, words = y["round_by_goods"], self.run_["written_totals"], ("none", "one", "two", "three", "four",
                                                                               "five", "six", "seven", "eight", "nine")
        third = lambda key: f"{y[key]['not_known_before']['p']:.3f}"
        phrases = [
            f"So few come in {comes['none']} of 100 cases if none of the lists is a divided whole, in "
            f"{comes['three in ten']} if three in ten are, in {comes['half']} if half are",
            f"0 of {x['as_designed']['lists']} lists and 0 of {x['whole_sides']['lists']} whole sides, leave",
            f"*All {x['all_lists_round_amounts_too']['lists']} lists that pass the rule say a little more.* "
            f"{words[x['one_irregular_amount']].capitalize()} of them have one irregular amount",
            f"Two of the {x['all_lists_round_amounts_too']['lists']} add up, HT 18 and KH 10",
            f"where chance gives {words[round(x['all_lists_round_amounts_too']['by_chance'])]}",
            f"p was {self.run_['second']['not_known_before']['p']:.3f}, and under 0.05 was needed",
            f"Without them p is {third('without_those_open_in_print')}, without those that Younger marks as doubtful "
            f"as well {third('nor_those_marked_as_doubtful')}, and by the rule the label would then be OPEN",
            "(E is {:.2f} to {:.2f} without any one of them)".format(*y["E_without_any_one_tablet"]),
            f"the {y['elsewhere']['tablets']} tablets from elsewhere show nothing by themselves (p "
            f"{y['elsewhere']['p']:.2f})",
            "Of all single entries {} of {} with people are round, {} of {} with olives and {} of {} with oil, but {} "
            "of {} with grain and {} of {} with wine".format(*(n for k in ("people", "olives", "oil", "grain", "wine")
                                                            for n in goods[k])),
            f"{words[run['tens']]} of {run['totals']} are multiples of ten, where the sums of their entries, dealt "
            f"anew, give {run['by_chance']:.1f} (p {run['p']:.4f})",
            f"Of these twenty 16 have a clear end, and {words[ours['round']]} of them are round. Dealt as in the run "
            f"it would be {ours['as_in_the_run']['by_chance']} (p {ours['as_in_the_run']['p']:.3f})",
            f"it would be {ours['fairer']['by_chance']} (p {ours['fairer']['p']:.3f})",
            f"of all {clear['totals']} {words[clear['round']]} are, by the fairer chance "
            f"{clear['fairer']['by_chance']} (p {clear['fairer']['p']:.2f})",
            f"with these it is {more['round']} of {more['totals']} (p {more['fairer']['p']:.2f})",
            f"{kura['round']} of {kura['totals']} (p {kura['fairer']['p']:.3f})",
            "Without any one of {} of the {} left it would be 0.05 or more".format(
                *y["third_condition_fails_without_one_of"]),
            "single entries are ({} of {})".format(*z["single_entries"]),
            f"it has only {b['lists']} sound totals over two entries or more, and {words[b['round']]} of these are "
            "round, by chance two or three"]
        self.assertEqual([p for p in phrases if flat.count(p) != 1], [])
        self.assertEqual(all_["round"], run["tens"])
        self.assertEqual(x["without_KH7b"]["label"], "OPEN")
        self.assertEqual(y["nor_those_marked_as_doubtful"]["label"], "OPEN")
        for some in (x["as_designed"], x["whole_sides"], x["all_lists_round_amounts_too"]):
            self.assertAlmostEqual(some["still_allowed_of_100"], 20, delta=1)                     # "about a fifth"
        self.assertTrue(1.5 < b["as_in_the_run"]["by_chance"] < 2.5 < b["fairer"]["by_chance"] < 3.5)
        self.assertEqual(z["round_ones_by_agreement_with_a_whole_list"], {"agree": [2, 7], "miss": [3, 5]})
        self.assertIn("So of the seven that agree two are round, and of the five that miss their list three", flat)
        cells = {"clear": "clear", "doubtful": "in doubt", "broken off": "broken off"}
        for end, name in cells.items():
            row = next(line for line in text.split("\n") if line.startswith(f"| {name} |"))
            numbers = re.findall(r"\d+(?=[\[,;|( ]|$)", re.sub(r"HT |\b\d+(?:\+\d+)?[ab]? (?=\d)", "", row))
            want = [re.sub(r"\D", "", k.split()[1]) for kind in z["ends"][end].values() for k in kind]
            self.assertEqual(sorted(want, key=int), sorted((n for n in numbers if n in want), key=int), name)


if __name__ == "__main__":
    unittest.main()
