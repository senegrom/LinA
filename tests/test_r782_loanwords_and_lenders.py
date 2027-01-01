"""R782: can loanwords tell who lent them? (analysis/r782_loanwords_and_lenders.py). The count on small cases by hand,
the reading of made-up tables of loans and of made-up entries of a dictionary, made-up recipients whose lender is found
and others without one, the results text and the documents against the committed report. No local file is needed."""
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
SCRIPT = ROOT / "analysis" / "r782_loanwords_and_lenders.py"
RESULTS = ROOT / "analysis" / "r782_loanwords_and_lenders_results.txt"
FOLDER = ROOT / "reports" / "r782"


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r782_tested", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        sys.modules["r782_tested"] = cls.m
        spec.loader.exec_module(cls.m)
        cls.report = json.loads((FOLDER / "known_cases.json").read_text(encoding="utf-8"))


class TheCount(Base):
    def test_the_places_of_a_word(self):
        """ka-ra-te: k is row 3, r row 8 of thirteen, a the first of four vowels; the last sign does not count"""
        cells = self.m.cells
        self.assertEqual(cells("ka-ra-te", "B"), [4 * 3, 52 + 4 * 8])
        self.assertEqual(cells("ka-ra-te", "D"), [3, 13 + 8])
        self.assertEqual(cells("wi-qe-qo-to", "D"), [0, 13 + 10, 13 + 6])      # w a plain vowel, qe as te, qo as po
        self.assertEqual(cells("wi-qe-qo-to", "B"), [2, 52 + 4 * 10 + 1, 52 + 4 * 6 + 3])
        self.assertEqual(cells("ku-ro", "B"), cells("ko-ra", "B"))                                     # o and u are one

    def test_the_make_of_a_list(self):
        """Two words with three first signs: (1 + 1/4) / (2 + 13/4) of the first consonants are k"""
        x = self.m.make(("ka-ra-te", "pa-ta"), "D") ** 2
        self.assertEqual(len(x), 26)
        self.assertAlmostEqual(x[3], 1.25 / 5.25)
        self.assertAlmostEqual(x[4], 0.25 / 5.25)
        self.assertAlmostEqual(x[13 + 8], 1.25 / 4.25)                                                # one inner sign
        self.assertAlmostEqual(x[:13].sum(), 1)
        self.assertEqual(len(self.m.make(("ka-ra-te",), "B")), 104)

    def test_nearer_is_the_distance_of_r761(self):
        own, loans = [f"ka-{x}-te" for x in ("ra", "ma", "na", "sa")], [f"pi-{x}-ti" for x in ("ti", "ki", "ri", "si")]
        near, far = self.m.nearer([tuple(loans[:2]), tuple(own[:2])], own, loans)
        self.assertTrue(near > 0 > far)
        want = [self.m.R765.distance(*(self.m.R765.Counted(x, False) for x in (loans[:2], y))) for y in (own, loans)]
        self.assertAlmostEqual(near, want[0] - want[1])

    def test_a_place_among_the_others(self):
        """Among five other languages a list that none passes has the place 1/6, one behind all 6/6. By the distance (A)
        languages with one to five words of the loans' make in six stand in their order"""
        others = [[(f"{c}a-{c}i-ta", f"{c}i-{c}a-ta")] for c in "mnrst"]
        out, _ = self.m.places([("ku-ku-ta", "ku-pu-ta"), ("pa-pi-ta", "pi-pa-ta")], ["pa-pi-to", "pi-pa-to"],
                               ["ku-ku-to", "ku-pu-to", "ku-ku-pu-to"], others)
        self.assertEqual({rule: [round(6 * x) for x in y] for rule, y in out.items()}, dict.fromkeys("ABD", [1, 6]))
        loans, own = [f"ku-{c}u-to" for c in "kmnrst"], [f"pa-{c}a-to" for c in "kmnrst"]
        steps = [[tuple(loans[:k] + own[k:])] for k in range(1, 6)]
        out, inside = self.m.places([tuple(loans), tuple(own)], own, loans, steps)
        self.assertEqual([round(6 * x) for x in out["A"]], [1, 6])
        self.assertEqual([round(5 * x) for x in inside["A"]], [5, 4, 3, 2, 1])

    def test_the_score_of_b_and_d_by_hand(self):
        """The cosine of a list, less the average of the others, with what this average leaves of the step from the own
        words to the loans; a language counts by the mean of its lists"""
        rng, dot = random.Random(3), lambda x, y: sum(a * b for a, b in zip(x, y))
        some = lambda: tuple("-".join(rng.choices(first, k=3)) for first in [rng.sample(signs, 6)] for _ in range(40))
        signs = [c + v for c in "kmnrst" for v in "aeiou"]
        own, loans, lists, others = some(), some(), [some() for _ in range(9)], [[some(), some()] for _ in range(12)]
        out, _ = self.m.places(lists, own, loans, others)
        for rule in "BD":
            at = lambda words: list(self.m.make(words, rule))
            every = [at(x) for y in others for x in y]
            mean = [sum(x) / len(every) for x in zip(*every)]
            less = lambda x, y, t=1.0: [a - t * b for a, b in zip(x, y)]
            step, lean = less(at(loans), at(own)), less(mean, at(own))
            left = less(step, lean, max(0.0, min(1.5, dot(step, lean) / dot(lean, lean))))
            score = lambda words: dot(less(at(words), mean), left) / dot(
                less(at(words), mean), less(at(words), mean)) ** 0.5 / dot(left, left) ** 0.5
            rest = [(score(a) + score(b)) / 2 for a, b in others]
            want = [(1 + sum(y >= score(x) for y in rest)) / 13 for x in lists]
            self.assertEqual([round(13 * x) for x in out[rule]], [round(13 * x) for x in want], rule)

    def test_what_every_language_would_do_is_taken_away(self):
        """The loans are nearer to every other language than the own words are; the lender is found by what is left"""
        rng = random.Random(1)
        word = lambda own, more: "-".join(rng.choices(own + 3 * more, k=3))
        own, common = ["pe", "te", "ke", "po", "to"], ["ka", "ta", "ra", "na"]
        lists = {x: tuple(word(common, [f"{c}{x}" for c in "mrs"]) for _ in range(300)) for x in "iuaeo"}
        loans = [word(own + common, [f"{c}i" for c in "mrs"]) for _ in range(300)]
        out, _ = self.m.places([lists["i"], lists["u"]], [word(own, []) for _ in range(300)], loans,
                               [[lists[x]] for x in "uaeo"])
        self.assertEqual(out["B"][0], 0.2)
        self.assertGreater(out["B"][1], 0.2)

    def test_found(self):
        self.assertEqual(self.m.found([0.01, 0.05, 0.051, 1]), 50)
        self.assertEqual(self.m.found([0.01, 0.05, 0.051, 1], 0.1), 75)
        self.assertEqual(self.m.found([]), 0)

    def test_e_and_o(self):
        self.assertEqual(self.m.e_and_o(["ka-re-to", "po-a-ko", "*47-da-ra"]), [False, True, True, False, False])


class TheLists(Base):
    def test_words_spelled_as_linear_b_would(self):
        spelled = self.m.spelled([list("kara"), list("stratos"), ["tʃ", "i", "a", "o"], list("an"), list("ʁala")])
        self.assertEqual(spelled, ["ka-ra", "ta-ra-to", "zi-ja-o", "", "ka-ra"])       # r and ʁ: here the ʁ is no r
        self.assertEqual(self.m.spelled([list("ʁala")]), ["ra-ra"])

    def test_no_word_on_both_sides(self):
        """Words that agree but for the last sign are one; of two signs both count"""
        got = self.m.without(["ka-ra-te", "ka-ra-to", "ka-ra", "pa-ta", "", "mu-ki-ta"], ["mu-ki-so", "pa-to"])
        self.assertEqual(sorted(got), ["ka-ra", "ka-ra-te", "pa-ta"])

    def tables(self, folder: Path, **some) -> str:
        for name, rows in some.items():
            (folder / f"{name}.csv").write_text("\n".join(",".join(r) for r in rows) + "\n", encoding="utf-8")
        return str(folder)

    def test_the_tables_of_loans_and_of_words(self):
        """A form with a plus is no word of WOLD, except where the parts of a compound make one word; NorthEuraLex has
        two words there. After a stroke stands the sound"""
        concepts = [["ID", "Concepticon_ID"], ["1-1", "965"], ["1-2", "7"]]
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            wold = self.tables(Path(a), parameters=concepts, languages=[
                ["ID", "Name", "Glottocode", "Family"], ["Tst", "Test", "test1", "F"], ["Thai", "Thai", "thai1", "T"]],
                forms=[["ID", "Language_ID", "Parameter_ID", "Segments", "Borrowed"],
                       ["f1", "Tst", "1-1", "k á/a r a", "1. clearly borrowed"],
                       ["f2", "Tst", "1-2", "p a t a + t a m a", "5. no"], ["f3", "Tst", "1-2", "ɓ o m o", "5. no"],
                       ["f4", "Thai", "1-1", "m a + n a", "4. very little evidence"]],
                borrowings=[["Target_Form_ID", "Source_languoid"], ["f1", "Spanish"], ["f1", "Latin"]])
            nel = self.tables(Path(b), parameters=concepts, languages=[
                ["ID", "Name", "Glottocode", "Family", "Subfamily"], ["tst", "Test here", "test1", "F", "S"]],
                forms=[["ID", "Language_ID", "Parameter_ID", "Segments"], ["n1", "tst", "1-1", "k a r a + m a t u"]])
            with mock.patch.dict(os.environ, {self.m.WOLD: wold, self.m.NEL: nel}):
                for x in (self.m.read, self.m.languages):
                    x.cache_clear()
                got, every = self.m.read(self.m.WOLD), self.m.languages()
            for x in (self.m.read, self.m.languages):
                x.cache_clear()
        self.assertEqual(got["Test"], ("F", "", "test1", [("ka-ra", "965", "1", {"Spanish", "Latin"}),
                                                          ("po-mo", "7", "5", set())]))
        self.assertEqual(got["Thai"][3], [("ma-na", "965", "4", set())])
        self.assertEqual(sorted(every), ["Test here", "Thai"])                        # the same number: one language
        self.assertEqual([w[0] for w in every["Test here"][3]], ["ka-ra", "ma-tu"])

    def test_what_a_dictionary_says_of_a_word(self):
        entry = lambda *templates, text="", pos="noun", tags=(), more="": {
            "pos": pos, "etymology_text": text, "senses": [{"tags": list(tags), "categories": [{"name": more}]}],
            "etymology_templates": [{"name": k, "args": {"1": "grc", "2": a, "3": b}} for k, a, b in templates]}
        pre, inh = ("der", "qsb-grc", ""), ("inh", "ine-pro", "*x")
        latin, akkadian = ("bor", "la", "caput"), ("der", "akk", "")
        for want, entries in {
                "pre-Greek": [entry(pre), entry(pre, ("der", "ine-pro", ""))],
                "inherited": [entry(inh), entry(("inh+", "grk-pro", "*x")), entry(("etymon", ":inh", "grk-pro:*x"))],
                "Latin": [entry(latin), entry(("ety", ":bor", "la:caput"))],
                "Semitic": [entry(("bor", "phn", ""), akkadian)],
                "": [entry(), entry(pre, akkadian), entry(latin, akkadian), entry(("bor", "peo", "")),
                     entry(inh, ("der", "qfa-sub", "")), entry(inh, text="Beekes thinks of Pre-Greek."),
                     entry(inh, ("af", "a", "b")), entry(("ety", ":af", "x")), entry(inh, pos="verb"),
                     entry(inh, tags=["form-of"]), entry(inh, more="Medieval Greek")]}.items():
            for e in entries:
                self.assertEqual(self.m.origin(e), want, e)


class MadeUpLanguages(Base):
    """Forty made-up languages, three lenders and six recipients; each has its own few common signs among the same
    fifty. Half of the signs in the loans of a taker are its lender's; those of the others are of their own make. Every
    lender has a near and a far relative, every taker a relative of the very make of its loans, and one language has the
    loans of the first taker themselves"""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        signs, rng = [c + v for c in ("", *"kmnprstdj") for v in "aeiou"], random.Random(782)

        def language(seed: int, n: int, other: int) -> list:
            """n words; every sign by lot from the signs of the one or of the other language"""
            weights = [[random.Random(f"{k}/{s}").paretovariate(1.1) for s in signs] for k in (seed, other)]
            return ["-".join(rng.choices(signs, weights[rng.random() < 0.5])[0] for _ in range(
                rng.choice((3, 3, 4, 5)))) for _ in range(n)]

        plain = lambda k, other=None: [(w, str(i % 7), "", set()) for i, w in enumerate(
            language(k, 500, k if other is None else other))]
        cls.words, cls.lenders, cls.wold = {f"L{k}": ("Other", "", f"l{k}", plain(k)) for k in range(40)}, {}, {}
        for k in range(3):
            family, lender = f"Lenders{k}", f"Lender{k}"
            cls.words |= {lender: (family, "near", lender, plain(90 + k)), f"Home{k}": (
                "Home", "", f"Home{k}", plain(70 + k, 90 + k)), f"Near{k}": (family, "near", "", plain(90 + k)),
                f"Far{k}": (family, "far", "", plain(50 + k))}
            cls.lenders[lender] = {"called": f"x|{lender}", "words": lender, "tried": "first", "names": ""}
            own = [(w, "2", "5", set()) for w in language(70 + k, 700, 70 + k)]
            for name, source in (("Taker", 90 + k), ("Alone", 70 + k)):
                loans = [(w, "3", "1", {lender}) for w in language(70 + k, 200, source)]
                cls.wold[f"{name}{k}"] = ("Home", "", f"{name}{k}", own + loans)
        cls.words["Copy"] = ("Other", "", "copy", cls.words["L0"][3][:300] + cls.wold["Taker0"][3][700:])

    def made_up(self, function, *args, languages: dict, wold: dict | None = None) -> dict:
        m = self.m
        m.samples.cache_clear()
        with mock.patch.object(m, "read", lambda _: wold or self.wold), mock.patch.object(
                m, "languages", lambda: languages), mock.patch.object(m, "LENDERS", self.lenders):
            out = function(*args)
        m.samples.cache_clear()
        return out

    def test_a_lender_is_found_and_where_there_is_none_nobody_is(self):
        rows = self.made_up(self.m.pairs, "words", languages=self.words)
        self.assertEqual(len(rows), 6)
        for name, row in rows.items():
            best, wrong = row["B"]["as it is"], row["B"]["a tenth wrong"]
            self.assertTrue(min(best[0], wrong[1]) >= 80 if "Taker" in name else max(best[1], wrong[1]) <= 15, row)
            self.assertTrue(40 <= row["languages"] <= 45 and row["tried"] == "first", row)       # no relative of a side
            (near, _, found, _), (far, _, rarely, _) = row["same branch"], row["another branch"]
            self.assertEqual((near, far), (1, 1))
            self.assertTrue(found >= 80 and rarely <= 20 or "Alone" in name, row)
        takers = [row for name, row in rows.items() if "Taker" in name]
        self.assertGreaterEqual(sum(row["half of the loans"][1] for row in takers) / 3, 65)
        second = [row[k]["as it is"] for row in takers for k in "AD"]
        self.assertTrue(any(first <= 10 and five >= 90 for first, five, _ in second), "the second is not the first")

    def test_what_no_list_may_have(self):
        """No word that is written like a loan or an own word, and none for a thing that was borrowed (concept 3)"""
        m, drawn, words, seen = self.m, self.m.drawn, [w for w, *_ in self.wold["Taker0"][3]], []

        def one_pair() -> dict:
            m.samples()                                                           # these are drawn from all words
            with mock.patch.object(m, "drawn", lambda some, *x: seen.append(some) or drawn(some, *x)):
                return m.one_pair("Taker0", "Lender0", m.without(words[700:]), m.without(words[:700]), {"3"}, "words")

        row = self.made_up(one_pair, languages=self.words)
        self.assertEqual({"Taker0 from Lender0": row}, self.made_up(
            m.pairs, "words", languages=self.words, wold={"Taker0": self.wold["Taker0"]}))
        every = {w for some in seen for w in some}
        self.assertGreaterEqual(len(seen), 40)
        self.assertEqual({m.GREEK.front(w) for w in every} & {m.GREEK.front(w) for w in m.without(words)}, set())
        rows = [(w, concept == "3") for x in self.words.values() for w, concept, *_ in x[3]]
        self.assertEqual(every & ({w for w, three in rows if three} - {w for w, three in rows if not three}), set())

    def test_words_chosen_by_their_vowels(self):
        """Languages without e and o come first if words with few of them are called loans, and by the consonants they
        do not (with a choice stricter than the program's, so that few trials show it)"""
        closed = lambda words: [(w.replace("e", "i").replace("o", "u"), *x) for w, *x in words]
        languages = {k: (*x[:3], closed(x[3])) if x[0] == "Other" and i % 4 == 0 else x
                     for i, (k, x) in enumerate(self.words.items())}
        with mock.patch.object(self.m, "RARER", 0.1):
            rows = self.made_up(self.m.no_lender, languages=languages).values()
        self.assertEqual(len(rows), 6)
        hits = {rule: [sum(x[rule][0][i] for x in rows) for i in (0, 1)] for rule in self.m.RULES}
        self.assertTrue(all(n >= 180 for _, n in hits.values()), hits)           # ten of them, in six times three cases
        self.assertGreater(hits["A"][0], 0.12 * hits["A"][1])
        self.assertLess(hits["D"][0], 0.08 * hits["D"][1])
        self.assertEqual([len(x["e and o"]) for x in rows], [3] * 6)
        for false, rest in (y for x in rows for y in x["e and o"]):
            self.assertLess(false, 0.6 * rest)


class TheReport(Base):
    def test_the_table_from_a_small_report(self):
        pair = lambda x, tried: {"tried": tried, **{k: {s: [x, x + 1, x + 2] for s in ("as it is", "a tenth wrong")}
                                                   for k in "ABD"}, "nearer": [x, 0, 0], "same branch": [x, 10, 20, 30],
                                 "another branch": [1, 0, 0, x], "half of the loans": [x, x, x] if x > 5 else None}
        some = {"a": pair(4, "first"), "b": pair(10, "kept")}
        d = {**dict.fromkeys(("words", "names", "names among words"), some), "no lender": {
            x: {"e and o": [[20, y], [10, y]], **{k: [[1, 20], [n, 40], [0, 10]] for k in "ABD"}}
            for x, y, n in (("r", 40, 2), ("s", 50, 4))}, "greek": {
            f"source of the {x}": {f"{k} words": dict.fromkeys("ABD", [1, n]) for k, n in (
                ("Latin", 90), ("Hebrew", 10), ("Hittite", 0))} for x in ("Latin", "Semitic")}}
        got = self.m.table(d)
        for row, want in (("words, as it is, first, all", [7] * 3), ("words, as it is, best five, kept", [11] * 3),
                          ("names, a tenth wrong, best ten, all", [9] * 3), ("relatives, same branch", [10, 20, 30]),
                          ("relatives, another branch", [0, 0, 7]), ("half of the loans", [10] * 3),
                          ("no lender, e and o in 25% or less", [8] * 3), ("nearer to the loans, all", 7),
                          ("no lender, e and o in the false loans, in the rest", [15, 45]),
                          ("Latin words of Greek, old lists that did not lend", [5] * 3),
                          ("Semitic words of Greek, old lists that did not lend", [45] * 3)):
            self.assertEqual(got[row], want, row)

    def test_the_results_text_is_made_from_the_report(self):
        with tempfile.TemporaryDirectory() as folder:
            text = Path(folder) / "text.txt"
            with mock.patch.object(self.m, "OUT_RESULTS", text), mock.patch("builtins.print"):
                self.m.main([])
            self.assertEqual(text.read_bytes().replace(b"\r\n", b"\n"), RESULTS.read_bytes().replace(b"\r\n", b"\n"))

    def test_a_run_of_one_part_keeps_the_others(self):
        """One row stands on one line; the table is made only if all parts are there"""
        with tempfile.TemporaryDirectory() as folder:
            report, text = Path(folder) / "report.json", Path(folder) / "text.txt"
            report.write_text(json.dumps({"two": {"old": 1}, "one": {"gone": 0}}), encoding="utf-8")
            parts = {"one": lambda: {"Zinacant\u00e1n": {"n": [1, 2]}, "b": 3}, "two": None, "three": None}
            with mock.patch.multiple(self.m, PARTS=parts, FILES={}, OUT_JSON=report, OUT_RESULTS=text), \
                    mock.patch("builtins.print"):
                self.m.main(["--local", "one"])
            self.assertEqual(report.read_text(encoding="utf-8").split("\n"), [
                "{", '"one": {', ' "Zinacant\u00e1n": {"n": [1, 2]},', ' "b": 3},', '"two": {', ' "old": 1}}', ""])
            self.assertEqual(text.read_text(encoding="utf-8").split("\n")[1:], [
                "", "ONE", '   Zinacant\u00e1n: {"n": [1, 2]}', "   b: 3", "", "TWO", "   old: 1", ""])

    def test_without_the_local_files_nothing_changes(self):
        before = [(p, p.read_bytes()) for p in (FOLDER / "known_cases.json", RESULTS)]
        with mock.patch.dict(os.environ, {k: "" for k in self.m.FILES}):
            with self.assertRaisesRegex(SystemExit, "nothing was counted.*LINA_R782_WOLD.*LINA_R782_AKKADIAN"):
                self.m.main(["--local", "words"])
        for wrong in (["--all"], ["--local", "linear a"], ["words"]):
            with self.assertRaisesRegex(SystemExit, "Usage"):
                self.m.main(wrong)
        self.assertEqual(before, [(p, p.read_bytes()) for p, _ in before])

    def test_the_report_is_whole(self):
        d, lenders = self.report, {k: x["tried"] for k, x in self.m.LENDERS.items() if x["tried"]}
        self.assertEqual(list(d), list(self.m.PARTS))
        self.assertEqual([len(d[k]) for k in ("words", "names", "names among words")], [48, 41, 41])
        self.assertEqual({k.split(" from ")[1]: x["tried"] for k, x in d["words"].items()}, lenders)
        self.assertEqual(sorted(lenders.values()), ["first"] * 10 + ["kept"] * 10)
        self.assertTrue(all(x["called"] and x["words"] for k, x in self.m.LENDERS.items() if k in lenders))
        self.assertTrue(all(x["names"] and not x["called"] for k, x in self.m.LENDERS.items() if k not in lenders))

    def test_the_false_loans_lack_e_and_o_as_the_pre_greek_nouns_do(self):
        odds = lambda some, rest: some / (100 - some) / (rest / (100 - rest))
        greek = self.report["greek"]["words that count, and e and o in per cent of their vowels"]
        pair = self.m.table(self.report)["no lender, e and o in the false loans, in the rest"]
        self.assertAlmostEqual(odds(*pair), odds(greek["pre-Greek nouns"][1], greek["inherited nouns"][1]), delta=0.05)

    def test_the_program(self):
        """Compact, plain, no path of a machine, and nothing of Linear A but the lengths of R761"""
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertLessEqual(text.count("\n"), 380)
        self.assertLessEqual(max(map(len, text.split("\n"))), 120)
        self.assertNotRegex(text, r"[A-Za-z]:[\\/]|corpus_20|corpus_current|towns_of_crete|account_words")
        used = set(re.findall(r"^(?:import|from) (\w+)", text, re.M))
        self.assertLessEqual(used - {"numpy"}, set(sys.stdlib_module_names) | {"__future__"})


class TheDocuments(Base):
    """Every number of the texts against the report"""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.table, cls.greek = cls.m.table(cls.report), cls.report["greek"]
        text = flat("docs/REEVALUATION_2026_09.md")
        start = re.search(r"## \d+\. Can the lender of the pre-Greek words in Greek be told\?", text).start()
        cls.section = re.split(r" ## \d+\. ", text[start:])[0]
        cls.number = re.match(r"## (\d+)", cls.section)[1]

    def test_the_table_of_the_section(self):
        bare = self.section.replace("**", "").replace("*", "")
        row = lambda what, state="as it is": [f"{a} ({b})" for a, b in zip(*(
            self.table[f"{what}, {state}, best five, {x}"] for x in ("all", "kept")))]
        two = lambda a, b: [f"{x}, {y}" for x, y in zip(self.table[a], self.table[b])]
        for head, cells in (("the lender, by its words", row("words")),
                            ("the same, a tenth of its signs misread", row("words", "a tenth wrong")),
                            ("by names, among names of other languages", row("names")),
                            ("by names, among words of other languages", row("names among words")),
                            ("relatives of the lender: of its branch, of another one",
                             two("relatives, same branch", "relatives, another branch")),
                            ("wrong: languages with few e and o, where nobody lent a word",
                             map(str, self.table["no lender, e and o in 25% or less"])),
                            ("wrong: old lists, for the Latin, for the Semitic words of Greek",
                             two("Latin words of Greek, old lists that did not lend",
                                 "Semitic words of Greek, old lists that did not lend"))):
            self.assertIn(f"| {head} | {' | '.join(cells)} |", bare)

    def test_the_sentences_of_the_section(self):
        t, g = self.table, self.greek
        words, near = t["words, as it is, best five, all"], g["nearer to the pre-Greek nouns"]
        few, like = (t[f"no lender, e and o in {x}"] for x in ("15% or less", "13 to 23%"))
        share = g["words that count, and e and o in per cent of their vowels"]
        rank = g["nearer by the vowels, rank correlation with their share of e and o"]
        for sentence in (
                f"a known lender is found in {words[0]} to {words[1]} of 100 cases",
                f"has {len(self.report['words'])} pairs of a recipient and a lender with 60 loans or more",
                f"({sum(self.m.R761.LENGTHS.values())}, §58)",
                f"By R761's distance {t['nearer to the loans, all']} of 100 unrelated lists lie nearer to the loans",
                f"of {g['other languages']} languages that are not Indo-European {near['all']} in 100 nearer",
                f"by the vowels {near['vowels']} (by a plainer count 91), by the consonants {near['consonants']}",
                f"they are {share['pre-Greek nouns'][1]}% of the vowels in the pre-Greek nouns, "
                f"{share['inherited nouns'][1]}% in the inherited", f"(rank correlation {-rank:.2f})",
                f"are found in {few[0]} (A) and {few[1]} (B) of 100 cases",
                f"(18%, Bourdeau) in {like[0]} and {like[1]}",
                f"find the other half in {t['half of the loans'][1]} of 100, by B"):
            self.assertIn(sentence, self.section)
        place = lambda source, name: source[name]["B"][0]
        akkadian = "Akkadian words of letters and accounts"
        pre, latin, sumerian = (*(g[f"source of the {x}"] for x in ("pre-Greek nouns", "Latin")),
                                self.report["akkadian"]["source of the loans"])
        self.assertEqual([place(pre, akkadian), place(latin, akkadian)], [1, 4])                 # "first", "fourth"
        self.assertEqual([place(latin, "Latin words"), place(sumerian, "Sumerian words")], [1, 1])
        self.assertEqual(place(sumerian, "Hurrian words"), 4)
        self.assertTrue(0.78 <= near["vowels"] / 100 <= 0.82)                                            # four in five
        self.assertLessEqual(max(few[2], t["no lender, e and o in 25% or less"][2]), 5)    # the consonants keep to 5
        self.assertTrue(words[2] < words[0] < words[1])                                           # and lose the lenders
        self.assertTrue(all(max(t[f"{x}, as it is, best five, all"]) < 70 for x in list(self.m.PARTS)[:3]))

    def test_the_other_documents(self):
        words, names = (sorted(x for k in parts for x in self.table[f"{k}, as it is, best five, all"][:2])
                        for parts in (("words",), ("names", "names among words")))
        span = f"in {words[0]} to {words[-1]} of 100 cases"
        state, findings = flat("STATE.md"), flat("FINDINGS.md")
        vowels = self.greek["nearer to the pre-Greek nouns"]["vowels"]
        self.assertIn(f"among the best five of a hundred languages {span} (asked: 70)", state)
        self.assertIn(f"those of {vowels} of 100 other lists. Section {self.number}", state)
        self.assertIn(f"{span} by its words, in {names[0]} to {names[-1]} by names", findings)
        for rel in ("analysis/r782_loanwords_and_lenders.py", "reports/r782/README.md"):
            self.assertIn(f"section {self.number}", flat(rel))
        for rel in ("analysis/README.md", "reports/r782/README.md"):
            self.assertEqual([name for name in self.m.FILES if name not in flat(rel)], [], rel)


if __name__ == "__main__":
    unittest.main()
