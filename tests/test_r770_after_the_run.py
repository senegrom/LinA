"""R770, after the run: the counts behind the notes in section 66, on made-up words worked out by hand; the committed
report comes from the committed program; the registered outcome stands unchanged beside it."""
import importlib.util
import itertools
import json
import math
import os
import random
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r770"
read = lambda name: json.loads((FOLDER / name).read_text(encoding="utf-8"))
words_of = lambda text: [tuple(w.split("-")) for w in text.split()]


class AfterTheRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r770_after", ROOT / "analysis" / "r770_after_the_run.py")
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.registered, cls.known, cls.d, cls.lists = (read(f"{name}.json") for name in (
            "beginnings_and_ends", "known_cases", "after_the_run", "two_ends_of_known_lists"))
        cls.mine, cls.words = cls.m.corpus_words()
        cls.corpus = json.loads(cls.m.P.CORPUS.read_text(encoding="utf-8"))

    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(json.loads(json.dumps(self.m.build())), self.d)
        text = (ROOT / "analysis" / "r770_after_the_run_results.txt").read_text(encoding="utf-8")
        self.assertEqual(text, "\n".join(self.m.results_lines(self.d, self.lists)) + "\n")

    def test_the_registered_count_comes_out_again(self):
        x, beside, d = self.registered["decides"], self.registered["beside_it"], self.d
        self.assertEqual((x["label"], x["words"], round(x["E"], 6)), ("OPEN", d["words"], d["E"]))
        for name, y in d["two_places"].items():
            if name in beside:
                self.assertEqual((beside[name]["words"], round(beside[name]["E"], 6)), (y["words"], y["E"]))
        self.assertEqual(sum(name in beside for name in d["two_places"]), 2)
        for place, key in ((0, "first_signs"), (-1, "last_signs")):
            self.assertEqual(dict(self.m.signs(self.words, place)),
                             {k.lower(): n for k, n in self.registered[key].items()})

    # ------------------------------------------------------------------------------------------- the two ends, by hand
    def test_two_ends(self):
        """Two first signs, equally common: 1 bit; four last ones: 2 bits"""
        some = words_of("a-ra-ta a-re-ti pa-ra-te pa-ra-to")
        x = self.m.two_ends(some)
        self.assertEqual((x["first"], x["last"], x["first_as_so_many"], x["last_as_so_many"]), (1, 2, 2, 4))
        self.assertEqual((x["commonest_first"], x["of_100_words"], x["five_with_a_consonant"]), ("A", 50, 100))
        self.assertEqual(self.m.without_the_commonest(some), 1)                    # pa- twice, and the ends te and to
        self.assertEqual(self.m.e_of(some), 1)

    def test_the_five_commonest_first_signs(self):
        """ka, ke, ki, ko, ku, ta once to six times: the five commonest take 20 of 21; words in a vowel do not count"""
        some = [(s, "ra", f"n{v}") for n, s in enumerate("ka ke ki ko ku ta".split(), 1) for v in "aeiouaeiou"[:n]]
        self.assertAlmostEqual(self.m.five_commonest(some + words_of("a-ra-na i-ra-na a-ra-ne")), 100 * 20 / 21)

    def test_one_sign_less(self):
        """Without the word in A two words are left with one first sign and one last sign"""
        some = words_of("a-ra-ta pa-ra-te pa-re-te")
        x = self.m.one_sign_less(some)
        self.assertEqual((x["without_A"], x["words_in_A"], x["signs_tried"]), (0, 1, 4))
        d = self.d["one_sign_less"]
        self.assertAlmostEqual(d["without_A"], self.m.P.edges([w for w in self.words if w[0] != "a"]), places=6)
        self.assertEqual(d["words_in_A"], self.registered["first_signs"]["A"])

    # ------------------------------------------------------------------------------------------------------ two places
    def places(self, here: list, there: list, deals: int = 400) -> dict:
        site = self.m.P.R761.HT
        mine = {**{w: {site} for w in here}, **{w: {"elsewhere"} for w in there}}
        return self.m.two_places(mine, list(mine), random.Random(3), deals)

    def test_two_places_against_every_way_to_part_them(self):
        """Seven words, three here: the deals give the share that all 35 ways have, counted with the registered E"""
        here, there = words_of("ta-ra-ta ta-ra-te ta-ra-ti"), words_of("te-ra-ta ti-ra-ta to-ra-te a-ra-to")
        for vowels_apart in (False, True):
            apart = lambda some: abs(self.m.P.edges([w for w in here + there if w not in some]) - self.m.P.edges(some))
            ways = [some for some in itertools.combinations(here + there, 3) if not vowels_apart or some.count(
                there[-1]) == 0]
            exact = sum(apart(some) >= apart(here) - 1e-9 for some in ways) / len(ways)
            self.assertTrue(0 < exact < 1)
            key = "p_with_the_shares_of_vowels_kept" if vowels_apart else "p"
            self.assertAlmostEqual(self.places(here, there, 4000)[key], exact, delta=.03)

    def test_two_places_that_differ(self):
        """Here one first sign and many last ones, there the reverse: no deal does that"""
        many = [c + v for c in "dkmnpr" for v in "aeiu"]
        x = self.places([("ta", "ra", s) for s in many], [(s, "ro", "ta") for s in many])
        self.assertEqual(x["p"], round(1 / 401, 4))
        self.assertEqual(x["Haghia Triada"]["words"], 24)
        self.assertGreater(x["Haghia Triada"]["E"], 4)
        self.assertLess(x["found only elsewhere"]["E"], -4)

    def test_two_places_that_differ_by_their_plain_vowels_alone(self):
        """The words with a consonant have the same first and last signs in both places; only there are words in A"""
        many, rng = [c + v for c in "dkmnpr" for v in "aeiu"], random.Random(11)
        ends = [(rng.choice(many), rng.choice(many)) for _ in range(100)]
        same = lambda middle: list(dict.fromkeys((a, middle, b) for a, b in ends))
        x = self.places(same("ra"), same("ro") + [("a", rng.choice(many), rng.choice(many)) for _ in range(120)])
        self.assertEqual(x["Haghia Triada"]["without_them"], x["found only elsewhere"]["without_them"])
        self.assertLess(x["p"], .02)
        self.assertGreater(x["p_with_the_shares_of_vowels_kept"], .3)

    def test_the_two_places_of_the_corpus(self):
        x = self.d["two_places"]
        here = [w for w in self.words if self.m.P.R761.HT in self.mine[w]]
        self.assertEqual(x["Haghia Triada"]["with_a_plain_vowel"], sum(w[0] in "aeiou" for w in here))
        self.assertLess(x["p"], .01)
        self.assertGreater(x["p_with_the_shares_of_vowels_kept"], .1)

    # -------------------------------------------------------------------------- a word without an edition, small faults
    def test_the_word_without_an_edition(self):
        """It stands in the corpus once, on KH Zc 106, and two pairs of the run hang on it"""
        at = [name for name, r in self.corpus.items() if "SA-SA-RA-ME" in r["transliteratedWords"]]
        self.assertEqual(at, ["KHZc106"])
        x, pairs = self.d["without_the_cup"], self.registered["pairs"]
        with_it = [p for p in pairs["the_front_pairs"] if "SA-SA-RA-ME" in p.split(" / ")]
        self.assertTrue(x["stood_in_the_corpus"])
        self.assertEqual((len(with_it), x["front"], x["end"]), (2, pairs["front"] - 2, pairs["end"]))

    def test_the_small_faults(self):
        """The three words with a sign for a vessel, the four with *21F at an end, and the token with a plain 3"""
        tokens = [(name, t) for name, r in self.corpus.items() for t in r["transliteratedWords"] if "-" in t]
        vessel = {t for name, t in tokens if "*815" in t.split("-")}
        self.assertEqual(vessel, {"*815-QA-PA₃", "*815-SU-PA₃-RA", "*815-PA-TA-QE"})
        self.assertEqual({name for name, t in tokens if "*815" in t.split("-")}, {"HT31"})
        self.assertFalse([t for _, t in tokens if "QI" in t.split("-")])                   # no other sign is read as QI
        ends = {w for w in self.words if "qi" in (w[0], w[-1])}
        self.assertEqual(ends, set(words_of("qi-tu-ne qi-ri-tu-qa u-nu-qi a-se-tu-qi")))
        self.assertEqual([name for name, t in tokens if t == "TO-PA3-DI"], ["PKZb26"])
        x = self.d["small_faults"]
        self.assertEqual((x["words_with_a_sign_for_a_vessel"], x["words_that_hang_on_21F"], x["TO-PA3-DI_was_read"]),
                         (3, 4, False))
        for key in ("E_without_them", "E_with_it"):
            self.assertLess(abs(x[key] - self.d["E"]), .02)

    def test_a_pair_that_davis_names(self):
        """KI-DA-RO is a word of the corpus, A-KI-DA-RO is not; with it there is one pair more at the front"""
        x, pairs = self.d["a_pair_of_davis"], self.registered["pairs"]
        self.assertEqual((x["KI-DA-RO_is_there"], x["A-KI-DA-RO_is_there"]), (True, False))
        self.assertEqual(x["with_it"], [pairs["front"] + 1, pairs["end"]])
        self.assertEqual(x["with_it_and_without_the_cup"], [pairs["front"] - 1, pairs["end"]])
        few = self.m.a_pair_of_davis({w: set() for w in words_of("ki-da-ro sa-sa-ra-me a-sa-sa-ra-me ki-da-ro-ta")})
        self.assertEqual((few["with_it"], few["with_it_and_without_the_cup"]), ([2, 1], [1, 1]))

    def test_the_sign_a_itself(self):
        """Two of four words begin with A by the reading rules, one of them with the sign A itself"""
        raw = ["a-ra-ta", "au-ra-ta", "a3-ra-te", "ta-ra-te", "te-ra-te"]
        words = [w for w in dict.fromkeys(map(self.m.P.plain, raw))]
        self.assertEqual(len(words), 4)                                              # a-ra-ta and au-ra-ta are one word
        self.assertEqual(self.m.in_a(words), 50)
        self.assertEqual(self.m.a_alone(raw, words), 25)
        for name, share in self.d["with_the_sign_A_itself"].items():
            self.assertLessEqual(share, self.d["two_ends"][name]["of_100_words"], name)

    # ----------------------------------------------------------------------------------------------- the known lists
    def test_what_fits_goes_with_the_registered_cases(self):
        """The lists by name have together the share that the registered table gives"""
        standing = self.m.P.standing(self.d["E"], self.known)
        for kind, some in self.d["what_fits"]["as_high"].items():
            n = len(self.m.P.lists_of(self.known, kind, self.m.P.WITHOUT))
            self.assertAlmostEqual(sum(some.values()) / n, standing[kind][self.m.P.WITHOUT], delta=.05)
        for kind, some in self.d["what_fits"]["little_inflection"].items():
            self.assertAlmostEqual(sum(some.values()) / len(some), standing[kind][self.m.P.LITTLE], delta=.05)
        whole = self.d["what_fits"]["ancient_lists_whole"]
        self.assertEqual(len(whole), 7)
        self.assertEqual({name for name, e in whole.items() if e >= self.d["E"]},
                         {"Lycian names", "Akkadian names of persons"})

    def test_the_table_of_known_lists(self):
        """It is made for Linear A's own numbers, for every list that the registered table has"""
        x = self.d["two_ends"]["Linear A"]
        self.assertEqual(self.lists["own"], {
            "first": x["first"], "last": x["last"], "five": x["five_with_a_consonant"], "in_a": x["of_100_words"],
            "without": self.d["one_sign_less"]["without_A"]})
        self.assertEqual(set(self.lists["kinds"]), set(self.m.P.FOUR))
        for kind, sides in self.lists["kinds"].items():
            for side, row in sides.items():
                self.assertEqual(row["lists"], len(self.m.P.lists_of(self.known, kind, side)), (kind, side))
        self.assertEqual(set(self.lists["ancient"]), set(self.d["what_fits"]["ancient_lists_whole"]))

    def test_the_ancient_lists_are_less_varied_at_equal_length_too(self):
        cut, ancient = self.d["as_short_as_the_ancient_lists"], self.lists["ancient"]
        self.assertEqual(set(cut), {name for name, x in ancient.items() if x["words"] < len(self.words)})
        whole = self.d["two_ends"]["Linear A"]
        for name, x in ancient.items():
            for end in ("first", "last"):
                self.assertLess(x[end], cut.get(name, whole)[end], (name, end))
        few = self.m.cut_short(words_of("a-ra-ta a-ra-ta"), {"one": {"words": 1}}, random.Random(1), 3)
        self.assertEqual(few, {"one": {"words": 1, "first": 0, "last": 0}})

    def made_up(self) -> dict:
        """Two languages: in the one most names begin with one sign, in the other most end with one"""
        spread, rng = [c + v for c in "dkmnprst" for v in "aeiu"], random.Random(5)
        long = lambda head, tail: [[rng.choice(head)] + [rng.choice(spread) for _ in range(k)] + [rng.choice(tail)]
                                   for k in (1, 2, 3) for _ in range(400)]
        few, sides = ["wa"] * 32 + spread, (self.m.P.WITH, self.m.P.WITHOUT)
        lists = {name: {"seed": name, "class": side, "words": sorted({"-".join(w) for w in long(*ends)})}
                 for name, side, ends in zip(("one", "two"), sides, ((few, spread), (spread, few)))}
        return {"persons": lists, "places": lists, "ancient": {}, "mixtures": {
            name: {"seed": name, "class": x["class"], "persons": name, "text": x["words"][:500]}
            for name, x in lists.items()}}

    def test_known_lists_on_two_made_up_languages(self):
        own = {"first": 4.5, "last": 4.5, "without": .1, "five": 30, "in_a": 1}
        found = self.m.known_lists(own, self.made_up(), 6)["kinds"]
        for kind, sides in found.items():
            a, b = sides[self.m.P.WITH], sides[self.m.P.WITHOUT]
            self.assertEqual((a["lists"], b["lists"]), (1, 1))
            self.assertLess(a["first"], a["last"], kind)
            self.assertGreater(b["first"], b["last"], kind)
            self.assertEqual([(row["words in A"], row["A begins as many"]) for row in (a, b)], [(0, 0), (0, 0)])
            three = [[row[key] for key in ("first signs as little varied", "last signs as varied",
                                           "five first signs take as few")] for row in (a, b)]
            self.assertEqual(three, [[100, 100, 0], [0, 0, 100]], kind)
            for row in (a, b):
                self.assertGreaterEqual(row["E as high without the commonest first sign"]
                                        + row["E as low without the commonest first sign"], 100)

    @unittest.skipUnless(os.environ.get("LINA_R770_LISTS"), "needs the spelled lists, which are not in the repository")
    def test_a_few_draws_again(self):
        """Twenty draws of each list (ten of the mixtures) give the committed table but for the luck of the draws; the
        ancient lists and the places of Fiji, which are not drawn, give the same numbers"""
        found = self.m.known_lists(self.lists["own"], self.m.P.the_lists(), 20)
        self.assertEqual({k: found[k] for k in ("ancient", "places of Fiji in na-")},
                         {k: self.lists[k] for k in ("ancient", "places of Fiji in na-")})
        for kind, sides in found["kinds"].items():
            for side, row in sides.items():
                luck = 150 / math.sqrt(row["lists"] * (20 if kind in ("persons", "places") else 10))
                for key, x in self.lists["kinds"][kind][side].items():
                    delta = .05 if key in ("first", "last") else 1 if key == "words in A" else luck
                    self.assertAlmostEqual(row[key], x, delta=delta, msg=(kind, side, key))

    def test_the_numbers_in_the_record(self):
        """Section 66 has the registered sentence word for word, and every number of the report in its own phrase"""
        text = (ROOT / "docs" / "REEVALUATION_2026_09.md").read_text(encoding="utf-8")
        text = text[text.index("\n## 66. "):].split("\n## 67. ")[0]
        flat = re.sub(r"\s+", " ", text)
        self.assertIn(re.sub(r"\s+", " ", self.registered["sentence"]), flat.replace(" > ", " "))
        d, P, kinds, run = self.d, self.m.P, self.lists["kinds"], self.registered
        e, a = P.shown, d["two_ends"]["Linear A"]
        b = [d["two_ends"][f"Linear B, names of persons, {site}"] for site in P.SITES]
        itself = [d["with_the_sign_A_itself"][f"Linear B, names of persons, {site}"] for site in P.SITES]
        to = lambda some: f"{round(min(some))} to {round(max(some))}"
        of = lambda side, key: to([k[side][key] for k in kinds.values()])
        near = lambda name, side: to([k[side] for k in d["what_fits"]["within_0.10"][name].values()])
        as_many = lambda kind, side, families: "{:.0f}".format(P.of_rows(
            P.lists_of(self.known, kind, side), lambda r: r["as many at the front"], families))
        both = lambda kind: " | ".join(f"{as_many(kind, side, False)} ({as_many(kind, side, True)})"
                                       for side in (P.WITH, P.WITHOUT))
        named = lambda side, key: to([P.of_rows(P.lists_of(self.known, k, side), lambda r: r[key]) for k in P.FOUR])
        one, two, cup, small, fits = (d[k] for k in (
            "one_sign_less", "two_places", "without_the_cup", "small_faults", "what_fits"))
        here, there, beside = two["Haghia Triada"], two["found only elsewhere"], run["beside_it"]
        first, last, all_words = "first signs as little varied", "last signs as varied", run["words"]["all"]
        old = self.lists["ancient"].values()
        self.assertLess(one["changes_by"], .08)
        far = [(a["last"] - k["last"]) / (a["last"] - k["last"] + k["first"] - a["first"])
               for k in (sides[P.WITHOUT] for sides in kinds.values())]
        self.assertTrue(.48 < min(far) < .52 and .81 < max(far) < .85, far)                      # half to five sixths
        modern = [kinds[kind][side]["words in A"] for kind in ("persons", "places") for side in (P.WITH, P.WITHOUT)]
        self.assertTrue(all(7.5 <= x < 8.7 for x in modern), modern)                                          # some 8%
        little = fits["little_inflection"].values()
        of_little = lambda *names: [k[name] for k in little for name in names if name in k]
        self.assertEqual((to(of_little("Fiji", "Madagascar")), max(of_little("Samoa")),
                          max(of_little("Tonga", "Cambodia", "Senegal"))), ("30 to 100", 30, 0))
        phrases = [
            *(f"| {name} | {both(kind)} |" for name, kind in (
                ("names of persons", "persons"), ("names of places", "places"),
                ("three quarters names, a quarter of a text", "mixed"), ("words of a text", "texts"))),
            f"ahead, {as_many('mixed', P.WITH, False)} to {as_many('mixed', P.WITHOUT, False)}, but not if every",
            f"in the {run['decides']['words']} words of three signs or more with a known sound at both ends. The",
            f"FEW_BEGINNINGS: E is {e(P.UP)} or more, also without", f"VOWELS_FIRST: E is {e(P.UP)} or more, but not",
            f"FEW_ENDS: E is {e(P.DOWN)} or less.",
            f"as in {named(P.WITH, P.BEGINNINGS)} of 100 modern lists from languages with prefixes",
            f"as in {named(P.WITHOUT, P.ENDS)} of 100 suffixing lists",
            f"we have {fits['hattic']['words']} words that count, too few for this test; they have "
            f"{e(fits['hattic']['E'])}.)",
            f"there are {cup['front']} at the front and {cup['end']} at the end",
            "With it there would be {} and {}.".format(*d["a_pair_of_davis"]["with_it_and_without_the_cup"]),
            f"Of the places in Fiji {self.lists['places of Fiji in na-']:.0f} of 100 begin with *na-*, and lists from "
            "Fiji and Madagascar are as high in 30 to 100 of 100 cases",
            f"Three of the {run['pairs']['front'] + run['pairs']['end']} pairs exist only if",
            "lists from Samoa are as high in at most 30 cases, those from Tonga, Cambodia and Senegal in none",
            f"Without the {one['words_in_A']} words that begin with A the value is {e(one['without_A'])};",
            f"{of(P.WITHOUT, 'E as high without the commonest first sign')} of 100 suffixing ones are as high, and "
            f"{of(P.WITH, 'E as low without the commonest first sign')} of those with prefixes as low",
            f"The first signs have {a['first']:.2f} bits: they are as varied as if {a['first_as_so_many']:.0f} signs",
            f"last ones have {a['last']:.2f} bits, as if there were {a['last_as_so_many']:.0f}.",
            f"| of 100 modern lists with prefixes | {of(P.WITH, first)} | {of(P.WITH, last)} |",
            f"| of 100 modern suffixing lists | {of(P.WITHOUT, first)} | {of(P.WITHOUT, last)} |",
            f"| of the seven ancient lists of names | {sum(x['first'] <= a['first'] for x in old)} | "
            f"{sum(x['last'] >= a['last'] for x in old)} |",
            f"| of the two lists of persons in Linear B | {sum(x['first'] <= a['first'] for x in b)} | "
            f"{sum(x['last'] >= a['last'] for x in b)} |",
            f"have {b[0]['last']:.2f} bits at Knossos and {b[1]['last']:.2f} at Pylos",
            f"it begins {a['of_100_words']:.0f}% of the words",
            f"In Linear B *a* begins {itself[0]:.0f} and {itself[1]:.0f}% of the names of persons",
            f"({b[0]['of_100_words']} and {b[1]['of_100_words']}% with the signs for",
            f"in the seven ancient lists {to([x['words in A'] for x in old])}%.",
            f"the five commonest first signs take {a['five_with_a_consonant']:.0f}%; so small a share is found in "
            f"{of(P.WITH, 'five first signs take as few')} of 100 lists with prefixes and in "
            f"{of(P.WITHOUT, 'five first signs take as few')} suffixing ones",
            f"({e(here['E'])} and {e(there['E'])}) differ by more than chance (p = {two['p']:.4f})",
            f"here {here['with_a_plain_vowel']} of {here['words']}, there {there['with_a_plain_vowel']} of "
            f"{there['words']}",
            f"the values are {e(here['without_them'])} and {e(there['without_them'])}, and if the shares are kept, "
            f"p is {two['p_with_the_shares_of_vowels_kept']:.2f}",
            "In modern lists of names it is some 8% on average", f"lie between 0 and {e(P.UP)} too",
            f"two countries of {len(P.lists_of(self.known, 'places', P.WITHOUT))}, Ethiopia and Armenia",
            f"which have {e(P.ancient(self.known)['Akkadian names of persons']['E'])} in lists as long as ours",
            f"near by this number ({e(P.ancient(self.known)['Lycian names']['E'])})",
            f"Within 0.10 of our value lie {near('every language once', P.WITH)} of 100 lists with prefixes and "
            f"{near('every language once', P.WITHOUT)} suffixing ones, with every family counted once "
            f"{near('every family once', P.WITH)} and {near('every family once', P.WITHOUT)}",
            f"have {e(fits['ancient_lists_whole']['Akkadian names of persons'])} all together",
            f"{e(beside['clear readings alone']['E'])} for clear readings alone",
            f"{e(beside['every sign, also without a known sound']['E'])} for every sign, also those without",
            f"{e(beside['each family of words once']['E'])} if like words",
            f"there are {all_words - small['words_with_a_sign_for_a_vessel']} different words and not {all_words}",
            f"with every sign the value is {e(small['E_of_every_sign_without_them'])} instead of "
            f"{e(beside['every sign, also without a known sound']['E'])}",
            f"(four words; without them {e(small['E_without_them'])})",
            f"with it the value is {e(small['E_with_it'])}",
            f"chance gives ({run['pairs']['front_by_chance']:.1f})"]
        self.assertEqual([p for p in phrases if flat.count(p) != 1], [])


if __name__ == "__main__":
    unittest.main()
