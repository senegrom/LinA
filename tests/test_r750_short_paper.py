"""R750: the short paper (PAPER.md) says what its numbers say, and no number stands in it without a source; the front
page keeps the user's decisions of 2026-12-22 (analysis/r750_short_paper_numbers.py)."""
import ast
import collections
import copy
import importlib.util
import json
import random
import re
import sys
import types
import unicodedata
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r750_short_paper_numbers.py"
REPORT = ROOT / "reports" / "r750" / "short_paper_numbers.json"
RESULTS = ROOT / "analysis" / "r750_short_paper_numbers_results.txt"
PAPER = ROOT / "PAPER.md"
HEADLINE = "The accounts can be followed; most words cannot be read"
LOST = "\U0001076B"                                                  # the digital text's mark for a lost sign
# a work named in the text, with its year: "(Davis 2013)", "Steele and Meißner (2017)", "D. W. Packard (1974)"
CITED = re.compile(r"\b([A-Z][a-zßé]+)(?: and (?:others|[A-Z][a-zßé]+))? \(?((?:19|20)\d\d)\b")
MONTHS = {"January", "September", "October", "December"}
# what looks like a count in the paper's text and is none: tablets, signs, rounds, dates, works, sections
NO_COUNT = re.compile(r"HT (?:Wc )?\d+(?:\+\d+)?|ZA \d+|PH\(\?\) 31|\\\*\d{3}|\b[Rr]\d{3}(?=\b|_)|2[24] December 2026"
                      r"|22 December|of 25 December(?: 2026| to 2 January 2027)?|corpus_2026_12_25"
                      r"|1800 to 1450 BC|the small 2|about 1450 BC|deciphered in 1952|below 0\.01\. A"
                      r"|book of 2026|Schoep \(1999, 2002\)|(?:Davis|Duhoux), 20\d\d|numbered to 791|[Ss]ection \d"
                      r"|## \d\.|" + CITED.pattern)
NUMBER = re.compile(r"\d[\d,.]*\d|\d")


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def body(paper: str) -> str:
    """The paper without its list of works and the table of rounds."""
    text, mark, _ = paper.partition("\n## Works cited")
    if not mark:
        raise ValueError("the paper has no list of works")
    return flat("\n".join(x for x in text.split("\n") if not re.match(r"\| [A-Z][^|]*\| (R\d{3}|Rounds)", x)))


def missing(paper: str, sentences: list) -> list:
    return [s["words"] for s in sentences if s["words"] not in flat(paper)]


def without_source(paper: str, sentences: list) -> list:
    """The numbers in the paper's text that stand in none of the sentences and are counts."""
    text = body(paper)
    taken = [m.span() for m in NO_COUNT.finditer(text)]
    for s in sentences:
        taken += [m.span() for m in re.finditer(re.escape(s["words"]), text)]
    return [text[max(0, m.start() - 25):m.end() + 15] for m in NUMBER.finditer(text)
            if not any(a <= m.start() and m.end() <= b for a, b in taken)]


def asks_for(program: Path, known: set) -> tuple[set, set]:
    """(what it imports at its top beside the standard library, the programs of ours that it names outside its notes)"""
    tree = ast.parse(program.read_text(encoding="utf-8"))
    tops = {n.split(".")[0] for x in tree.body if isinstance(x, (ast.Import, ast.ImportFrom))
            for n in ([a.name for a in x.names] if isinstance(x, ast.Import) else [x.module])}
    notes = {id(x.value) for x in ast.walk(tree) if isinstance(x, ast.Expr)}
    names = {Path(x.value).stem for x in ast.walk(tree) if isinstance(x, ast.Constant) and isinstance(x.value, str)
             and id(x) not in notes and re.fullmatch(r"(?:analysis/)?r\d+\w*(?:\.py)?", x.value)}
    return tops - set(sys.stdlib_module_names), names & known


def rec(rows: str, support="Tablet", site="Haghia Triada", words=None, lost=(), context="LMIB"):
    """A record: rows by '/', tokens by blanks; `lost` names the tokens beside which a lost sign is marked."""
    text = [t for row in rows.split("/") for t in [*row.split(), "\n"]][:-1]
    return {"transliteratedWords": text, "words": words or [t + LOST if t in lost else t for t in text],
            "support": support, "site": site, "context": context}


class ShortPaper(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r750_numbers", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.paper = PAPER.read_text(encoding="utf-8")
        load = lambda n, stem: cls.m.r747._load(f"t750_{n}", f"analysis/{stem}.py")
        cls.r490 = load("r490", "r490_decipherment_scorecard")
        cls.r527 = load("r527", "r527_arithmetic_error_typology")
        cls.r547 = load("r547", "r547_damage_survivorship_audit")

    # ------------------------------------------------------------------------------------------- the paper's numbers
    def test_a_fresh_run_gives_the_committed_report(self):
        got = json.loads(json.dumps(self.m.build(), ensure_ascii=False))
        self.assertEqual(got, self.report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(self.report)) + "\n")

    def test_its_program_needs_python_alone(self):
        """Section 7 of the paper says so, and GitHub runs it before anything is installed. On 2027-01-01 it had loaded a
        program that asks for numpy, and no test here could see it."""
        known = {p.stem: p for p in (ROOT / "analysis").glob("r*.py")}
        seen, todo = {SCRIPT.stem}, [SCRIPT.stem]
        while todo:
            more, names = asks_for(known[name := todo.pop()], set(known))
            self.assertEqual(more, set(), name)
            todo += names - seen
            seen |= names
        self.assertLessEqual({"r747_headline_claims_reread", "r490_decipherment_scorecard",
                              "r782_loanwords_and_lenders", "r765_what_sounds_can_tell"}, seen)
        self.assertEqual(asks_for(ROOT / "analysis" / "r777_standing_round.py", set(known))[0], {"numpy"})

    def test_every_sentence_stands_in_the_paper(self):
        self.assertEqual(missing(self.paper, self.report["sentences"]), [])
        self.assertNotIn("NOT SO ANY MORE", RESULTS.read_text(encoding="utf-8"))
        self.assertEqual(self.m.say("x", False), "NOT SO ANY MORE: x")

    def test_every_number_of_the_paper_has_a_source(self):
        self.assertEqual(without_source(self.paper, self.report["sentences"]), [])

    def test_a_wrong_or_a_new_number_is_seen(self):
        s = self.report["sentences"]
        for old, new in (("Thirteen of these totals", "Twelve of these totals"), ("| 771 | 19.6% |", "| 771 | 16.6% |"),
                         ("agree eight have a damaged", "agree nine have a damaged"),
                         ("not quite shown (p = 0.016)", "not quite shown (p = 0.006)"),
                         ("and ZE stand mostly", "and SI stand mostly")):
            self.assertIn(old, self.paper)
            self.assertEqual(len(missing(self.paper.replace(old, new), s)), 1, old)
        for new in (" It holds in 61% of the cases.", " There are 2,995 of them.", " HT 13 has 131 of them.",
                    " Of these 3.5 are left."):
            self.assertEqual(len(without_source(self.paper.replace("\n## 2.", new + "\n\n## 2."), s)), 1, new)
        with self.assertRaises(ValueError):
            body("no list")

    def test_the_verdicts_behind_the_sentences(self):
        c = self.report["committed"]
        self.assertEqual(c["endings"]["labels"], ["ORTHOGRAPHIC_VARIATION_FAVOURED", "Q6_GENRE_ROBUST"])
        self.assertEqual(c["names"]["r704s_rule"], ["FORMANT_LINK_CALIBRATED", "INDETERMINATE"])
        self.assertEqual({k: v["as_r687"]["signs"] - v["grid"]["signs"] for k, v in self.report["sounds"].items()
                          if "grid" in v}, {"linear_a": 2, "linear_b": 2})             # AU and NWA
        # R696's made-up words copy the tested ones; counted whole, the words of the accounts stand out
        whole = self.report["whole_names"]
        self.assertGreater(whole["of_these_copied_pct"], 75)
        self.assertEqual((whole["r696s_matches"], len(whole["whole"]), whole["sets_with_as_many"][0]), (8, 5, 0))

    def test_the_rounds_and_files_named_in_the_paper_exist(self):
        sources = [s["source"] for s in self.report["sentences"]]
        for n in sorted(set(re.findall(r"\bR(\d{3})\b", " ".join([self.paper, *sources])))):
            self.assertTrue(list((ROOT / "analysis").glob(f"r{n}_*.py")), n)
        self.assertGreater(len(sources), 80)
        self.assertEqual([x for x in sources if not re.fullmatch(
            r"R\d{3}(, R\d{3})*( \(reports/r75[78]/[a-z_]+\.tsv\))?"
            r"|(Steele and Meißner|Anastasiadou|Gurdzhi|Zolden|Packard|Vrancianu) (19|20)\d\d",
            x)], [])
        for path in re.findall(r"`([\w/]+(?:\.(?:py|txt|md)|/))`", self.paper):
            self.assertTrue((ROOT / path).exists(), path)

    def test_the_works_cited_stand_in_the_list(self):
        text, works = self.paper.split("\n## Works cited", 1)
        entries = [flat(x) for x in works.split("\n- ")[1:]]
        cited = {(name, year) for name, year in CITED.findall(flat(text)) if name not in MONTHS}
        self.assertEqual(sorted(cited), [
            ("Anastasiadou", "2025"), ("Bennett", "1950"), ("Bennett", "1980"), ("Bennett", "2026"), ("Bourdeau", "2026"),
            ("Corazza", "2021"), ("Correll", "2026"),
            ("Davis", "2013"), ("Davis", "2018"), ("Davis", "2025"), ("Dellert", "2020"), ("Duhoux", "1978"), ("Duhoux", "2001"),
            ("Firth", "2016"), ("Freo", "2024"), ("Frostbyrne", "2026"), ("Godart", "1984"), ("Goi", "2026"),
            ("Gordon", "1966"), ("Gurdzhi", "2026"),
            ("Hallager", "1996"), ("Hooker", "1975"), ("Killen", "1964"), ("Killen", "1969"),
            ("Lejeune", "1958"), ("Militello", "1989"), ("Mino", "2026"),
            ("Montecchi", "2019"),
            ("Packard", "1974"), ("Palaima", "1994"),
            ("Palmer", "1995"), ("Pluta", "2003"), ("Pope", "1960"), ("Schoep", "1999"), ("Schoep", "2002"), ("Schoep", "2025"),
            ("Steele", "2017"), ("Tsipopoulou", "1996"), ("Tsirkas", "2026"), ("Uchitel", "2003"),
            ("Valério", "2020"), ("Vrancianu", "2026"),
            ("Weingarten", "1987"), ("Zolden", "2026")])
        for name, year in cited | {("Duhoux", "2020"), ("Davis", "2026")}:     # an entry's first author, with the year
            many = 2 if (name, year) in {("Davis", "2026"), ("Correll", "2026")} else 1    # two works of one year
            self.assertEqual(sum(name in x[:25] and year in x for x in entries), many, name)
        for x in entries:                                            # a work that was not at hand is named in the text
            if x.startswith("\\*"):
                self.assertTrue(any(name in x[:40] for name, _ in cited), x[:60])
        plain = lambda x: "".join(c for c in unicodedata.normalize("NFD", x) if not unicodedata.combining(c))
        names = [plain(re.sub(r"^(\\\*)?([A-Z]\.[- ]?)*", "", x)).lower().split(",")[0] for x in entries]
        self.assertEqual(names, sorted(names))

    # --------------------------------------------------------------------------------------------- the counts by hand
    def test_the_corpus_is_prepared_by_hand(self):
        """A number is told by its glyphs, a word with a lost sign is damaged, a word of account beside a break is the
        word; everything else, and the glyphs, stay as they are."""
        five, b, l_sign = "\U0001010B", "\U00010741", "\U00010748"
        layer = {"HT1": {"transliteratedWords": ["KU-RO[", "5", "?", "L", b + LOST, "A-[?]-DA", "VIR+[?]", "QA+[?]+PU",
                                                 "]KI-RO", "DA-RE[", "PO-TO-KU-RO[", "]SA-RA₂", "\n", "?", "KU-RO-DA["],
                         "words": ["x" + LOST, five, b + b, l_sign + LOST, b + LOST, "y" + LOST, "v" + LOST, "q" + LOST,
                                   LOST + "z", "w" + LOST, "p", "s", "\n", "?", "k"], "support": "Tablet"}}
        want = ["KU-RO", "5", b + b, l_sign, b, "A-[?]-DA[", "VIR+[?]", "QA+[?]+PU[", "KI-RO", "DA-RE[", "PO-TO-KU-RO",
                "SA-RA₂", "\n", "?", "KU-RO-DA["]
        got = self.m.prepared(layer, self.r490)["HT1"]
        self.assertEqual((got["transliteratedWords"], got["words"]), (want, layer["HT1"]["words"]))
        table = self.m.prepared(layer, self.r490, accounts=False)["HT1"]["transliteratedWords"]
        self.assertEqual([x for x, y in zip(table, want) if x != y], ["KU-RO[", "]KI-RO", "PO-TO-KU-RO[", "]SA-RA₂"])
        # with `breaks` whatever stands beside a break is damaged: the fraction L, the sign B and VIR+[?] here
        torn = self.m.prepared(layer, self.r490, accounts=False, breaks=True)["HT1"]["transliteratedWords"]
        self.assertEqual([(x, y) for x, y in zip(table, torn) if x != y],
                         [(l_sign, l_sign + "["), (b, b + "["), ("VIR+[?]", "VIR+[?][")])

    def test_one_rule_for_what_stands_beside_a_break(self):
        """GRA and a 3 beside a break had counted as undamaged where a word there had not. Three texts: KU-RO 5, GRA 2
        with the break beside GRA, and A-DU 3 with a break beside both."""
        raw = {"HT1": rec("KU-RO 5 / GRA 2 / DA-RE[ 4", lost=("GRA", "DA-RE[")), "HTWc1": rec("GRA", "Roundel"),
               "HT2": rec("DA-RU 3 / — / 𐄁", lost=("3", "—", "𐄁"))}
        table = self.m.prepared(raw, self.r490, accounts=False, breaks=True)
        self.assertEqual(table["HT1"]["transliteratedWords"], ["KU-RO", "5", "\n", "GRA[", "2", "\n", "DA-RE[", "4"])
        self.assertEqual(table["HT2"]["transliteratedWords"], ["DA-RU", "3[", "\n", "—", "\n", "𐄁"])  # no structure
        layer = self.m.prepared(raw, self.r490)
        signs = self.m.Signs(layer, self.r490)
        self.assertEqual(self.m.followed_by_support(table, self.r490, signs), {
            "tablets": [4, 5, 80], "nodules and other sealings": [0, 0, 0], "roundels": [1, 1, 100], "the rest": [
                0, 0, 0]})                                       # KU-RO, 5, 2 and 4 of these and DA-RU
        self.assertEqual(self.m.with_the_damaged(layer, self.r490, signs), [7, 9, 78])   # and GRA, 3; DA-RE is unread
        got = self.m.corpus(table, raw, self.r490, raw)
        self.assertEqual((got["damaged_and_left_out"], got["signs_and_words"]), (3, 3))  # GRA[, DA-RE[, 3[
        self.assertEqual([self.m.legible(x) for x in ("[?]", "[?]-[?][", LOST, "A-[?]", "5")], [False] * 3 + [True] * 2)

    def test_the_words_of_account_beside_a_break(self):
        """HT 85 a had been missed: its total stands beside a break (step H of the layer writes KU-RO[)."""
        layer = self.m.prepared({"HT901": rec("A-DA 2 / A-RA 3 / KU-RO[ 5", lost=("KU-RO[",)),
                                 "HT902": rec("DA-RE 5 / ]KU-RO 5"), "HT903": rec("DA-RE 5")}, self.r490)
        got = self.m.totals(layer, self.r527, self.r547, self.r490)
        self.assertEqual((got["with_a_list"], got["agree_with_the_list_exactly"]), (2, 2))
        self.assertEqual(self.m.offices(layer, self.r490, self.r547)["haghia_triada"], [2, 3])
        signs = self.m.Signs(layer, self.r490)
        self.assertEqual(self.m.counted_rows(layer, self.r490, signs)["rows_with_a_number"], 4)   # no total among them
        real = self.report["totals"]
        self.assertIn("HT85a", real["damaged_lists_that_agree"])

    def test_the_texts_by_hand(self):
        self.assertEqual(self.m.LOST, LOST)
        now = {"HT1": rec("KU-RO 5 / DA-RE 1"), "KH1": rec("DA-RE[ 2", site="Khania"), "XX1": rec(LOST, site="Thera"),
               "HTWa1": rec("KU", "Nodule"), "HTWa2": rec("KU KA", "Nodule"), "HT3": rec("GRA 3"),
               "HT4": rec("SI-RU-[?] VIR+[?] [?] [?]-DA"), "ZA1": rec("A-RU 1", site="Zakros", lost=("A-RU",)),
               "ZA2": rec("A-RU[ 7", site="Zakros", lost=("A-RU[", "7"))}
        was = {**now, "KH1": rec("DA-RE 2", site="Khania"), "HT3": rec("GRA 4"), "HT4": rec("SI-RU VIR DA")}
        got = self.m.corpus(now, was, self.r490)
        # undamaged words and single signs: KU-RO, DA-RE, KU twice, KA, GRA, HT 4's four, A-RU
        self.assertEqual({k: got[k] for k in ("records", "with_text", "find_places_with_text", "text_corrected",
                                              "by_marks_of_damage_alone", "nodules_with_text",
                                              "nodules_with_one_sign_or_word")},
                         {"records": 9, "with_text": 8, "find_places_with_text": 3, "text_corrected": 3,
                          "by_marks_of_damage_alone": 2, "nodules_with_text": 2, "nodules_with_one_sign_or_word": 1})
        only = self.m.corpus({"HT1": rec("[?]"), "HTWa1": rec("[?]-[?]", "Nodule")}, {"HT1": rec(""), "HTWa1": rec("")},
                             self.r490)
        self.assertEqual((only["with_text"], only["nodules_with_text"]), (0, 0))      # nothing of it can be read
        self.assertEqual(got["damaged_and_left_out"], 2)                  # DA-RE[ and A-RU[
        self.assertEqual((got["different_signs_and_words"], got["of_these_once"], got["signs_and_words"],
                          got["from_haghia_triada"]), (10, 9, 11, 10))

    def test_the_totals_by_hand(self):
        layer = {"HT901": rec("A-DA 2 / A-RA 3 / KU-RO 5"),                       # the list, exact
                 "HT902": rec("A-DA 2 / A-RA 3 / KU-RO 6"),                       # one unit off
                 "HT903": rec("GRA 4 / OLE 9 / A-DA GRA 2 / GRA / KU-RO 6"),      # one kind of goods
                 "HT904": rec("A-DA 2 / A-RA 3 / KU-RO 90"),                      # too large, undamaged
                 "HT905": rec("A-DA 2 / A-RA 3 / KU-RO 90 / DA[ 1"),              # too large, damaged elsewhere
                 "HT906": rec("A-DA 20 / A-RA 30 / KU-RO 5 / DA[ 1"),             # too small, damaged elsewhere
                 "HT907": rec("A-DA 1 / KU-RO 1"),                                # a single entry
                 "HT908": rec(f"A-DA{LOST} 2 / A-RA 3 / KU-RO 5")}                # damaged in its entries: not testable
        got = self.m.totals(layer, self.r527, self.r547, self.r490)
        self.assertEqual({k: got[k] for k in ("testable", "agree", "exactly", "with_a_list", "agree_with_the_list",
                                              "agree_with_the_list_exactly", "agree_by_one_kind_of_goods", "disagree")},
                         {"testable": 7, "agree": 4, "exactly": 3, "with_a_list": 7, "agree_with_the_list": 3,
                          "agree_with_the_list_exactly": 2, "agree_by_one_kind_of_goods": 1, "disagree": 3})
        self.assertEqual(got["too_large_on_a_damaged_tablet"], ["HT905"])
        self.assertEqual(got["agree_with_a_single_entry"], ["HT907"])
        self.assertEqual(got["without_a_broken_edge"], [4, 7])
        # of 2, 3 and 5 the 5 alone is the sum of the others; of 1 and 1 each is; of HT 903's list 4, 2 and 6 the 6
        # is, of the whole of it (4, 9, 2 and 6) none; nor of the lists with 90, nor of 20, 30 and 5
        self.assertEqual(got["chance_pct"], round(100 * (3 * (1 / 3) + 1) / 7, 1))
        self.assertEqual(got["chance_of_the_lists_pct"], round(100 * (2 * (1 / 3) + 1) / 7, 1))
        # the totals 5, 6, 6, 90, 90, 5 and 1 against the sums 5, 5, 15, 5, 5, 50 and 1 of the others
        sums, totals = [5, 5, 15, 5, 5, 50, 1], [5, 6, 6, 90, 90, 5, 1]
        hits = sum(abs(a - b) <= 1 for i, a in enumerate(sums) for j, b in enumerate(totals) if i != j)
        self.assertEqual(got["the_totals_exchanged_pct"], round(100 * hits / 42, 1))
        known = self.m.totals(layer, self.r527, self.r547, self.r490, whole={"HT901", "HT902", "HT904"})
        self.assertEqual(known["whole_lists"], {"lists": 3, "agree": 2, "exactly": 1, "disagree": ["HT904"]})
        self.assertEqual((known["damaged_lists_that_agree"], known["damaged_lists_that_do_not"]), (["HT907"], {
            "HT903": "smaller", "HT905": "the total is larger", "HT906": "smaller"}))
        more = self.m.totals({"HT911": rec("GRA 4 / OLE 19 / KU-RO GRA 4 / KU-RO OLE 19"),   # the second: no entry
                              "HT912": rec("A-DA 2 / KU-RO 2 / A-RA 3 / KU-RO 5")},           # adds the first total
                             self.r527, self.r547, self.r490)
        self.assertEqual([more[k] for k in ("testable", "agree", "with_a_list", "agree_with_the_list",
                                            "without_a_whole_list")], [4, 4, 3, 1, 2])
        self.assertEqual(more["chance_of_the_lists_pct"], round(100 / 3, 1))     # 2 and 2; not 3 and 5, nor 4, 19, 4
        self.assertEqual(more["a_lost_sign_beside_a_number_of_the_list"], {"agree": [0, 1], "disagree": [0, 2]})
        broken = self.m.totals({"HT901": layer["HT901"], "HT909": rec("A-DA[ 2 / A-RA 3 / KU-RO 9"),
                                "HT910": rec("A-DA-[?] 2 / A-RA 3 / KU-RO 5")}, self.r527, self.r547, self.r490)
        self.assertEqual((broken["agree"], broken["testable"], broken["without_a_broken_edge"]), (2, 3, [2, 2]))
        self.assertFalse(self.r527.is_damaged(["A-DA["]))                         # the round's own rules are put back
        self.assertEqual(self.r527.first_commodity(["GRA", "4"]), "GRA")

    def test_the_totals_by_one_plain_rule_by_hand(self):
        layer = {"HT1": rec("A-DA 2 / A-RA 3 / KU-RO 5"),                         # exact
                 "HT2": rec("A-DA 2 / A-RA 3 ¹⁄₂ / KU-RO 6"),                     # within one unit
                 "HT3": rec("A-DA 5 / KU-RO 5"),                                  # one entry is no list
                 "HT4": rec("A-DA 2 / — / A-RA 3 / DA-RE 4 / KU-RO 7"),           # from the ruled line on, exact
                 "HT5": rec("GRA 2 / OLE 3 / KU-RO GRA 5"),                       # no number right after KU-RO
                 "HT6": rec("DA-RE 9 / KI-RO / A-DA 2 / A-RA 3 / KU-RO 90"),      # from KI-RO on, too large
                 "HT7": rec("DA 2 / TA 3 / KU-RO 5 / RA 1 / RU 1 / KU-RO 2"),     # two lists, both exact
                 "HTWa1": rec("A-DA 2 / A-RA 3 / KU-RO 5", "Nodule")}
        self.assertEqual(self.m.plain_totals(layer, self.r527, self.r490), [6, 5, 4])

    def test_the_lost_signs_beside_a_number_by_hand(self):
        layer = {"HT921": rec("A-DA 2 / A-RA 3 / KU-RO 9", lost=("2",)),          # beside an entry's number
                 "HT922": rec("A-DA 2 / A-RA 3 / KU-RO 9", lost=("A-DA", "KU-RO")),   # beside words only
                 "HT923": rec("A-DA 2 / A-RA 3 / KU-RO 5", lost=("5",)),          # beside the total
                 "HT924": rec("A-DA 1 / — / A-RA 3 / KU-RO 3", lost=("1",)),      # before the line that opens the list
                 "HT925": rec("GRA 4 / OLE 9 / KU-RO GRA 4", lost=("9",)),        # in another kind of goods
                 "HT926": rec("GRA 4 / OLE 9 / KU-RO GRA 5", lost=("5",))}
        got = self.m.totals(layer, self.r527, self.r547, self.r490)
        self.assertEqual((got["agree"], got["disagree"], got["agree_by_one_kind_of_goods"]), (4, 2, 2))
        self.assertEqual(got["a_lost_sign_beside_a_number"], {"agree": 2, "disagree": 1})
        # by the whole list HT 925 does not agree, and the 9 with the lost sign is one of its numbers; so with HT 926
        self.assertEqual(got["a_lost_sign_beside_a_number_of_the_list"], {"agree": [1, 2], "disagree": [3, 4]})
        # a list under its own total: the earlier totals count where the later one adds them up
        grand = rec("A-DA 2 / KU-RO 2 / A-RA 3 / PO-TO-KU-RO 5", lost=("2",))
        s = {"kuro_line": 3, "model": "grand", "kuro_comm": None}
        self.assertTrue(self.m.lost_beside_a_number(grand, s, self.r527, self.r490))
        self.assertFalse(self.m.lost_beside_a_number(grand, {**s, "model": "local"}, self.r527, self.r490))

    def test_the_examples_by_hand(self):
        j = self.m.J_SIGN
        one, two_, e = "\U00010107", "\U00010108", "\U00010743"
        layer = {"HT9b": rec("A-SA 2 / JU 3 / KU-RO 5 / CYP 9"), "HT34": rec("E 200 / MI 9 / PA 4 / KI-RO 5 / PU 1"),
                 "HT118": rec("MA-DI 9 / KI 4 / A-RI 2 / KI 1 / KU-RO 10 / KI 5"),
                 "HT127b": rec("DA 1 / KU-RO 7 / KU 2 / MI 3 / KU-RO 20"),
                 "ZA15a": rec("A-DA VIN / DA-RE 5 / A-RU 2 ¹⁄₂"), "ZA15b": rec("KA-DI VIN 3 / KU-RO VIN 7 / VIN+RA 3"),
                 "HT116a": rec("GRA 5 / *304 2 / OLE+DI 1 / OLE 4"), "HT116b": rec("KU-RO GRA 5 / *304 2 / OLE 5"),
                 "HTZd157+156": rec("NE 1 NE 1 ¹⁄₂ DI 2 ¹⁄₄ DA 3 ³⁄₈ TA-JA ¹⁄₁₆ 5", words=[
                     "x", one, "x", one, j + LOST, "x", two_, e, "x", "\U00010109", e + "\U00010744", "y", "z", "v"]),
                 "PKZa1": rec("A-DI-KI-TE-[?]", "Stone vessel", "Palaikastro"), "HT87": rec("A-DI-KI-TE 1"),
                 "HT30": rec("SA-RA₂ CYP / 14 / NI 7 ¹⁄₅ / *23M 1 / KI-RO CYP 8 / NI ¹⁄₂ / *23M 1 / VIN 3"),
                 "HT123+124a": rec("KI-TA-I OLIV 31 / *308 8 / SA-RU OLIV 2 ¹⁄₂ / KU-RO OLIV 33 ¹⁄₂"),
                 "HT88": rec("RE-ZA 6 / NI KI-KI-NA 7 / NI / KU-RO 13"),
                 "HT104": rec("TA-PA / DA-KU 4 ¹⁄₂ / I-DU 2 ¹⁄₂ / KU-RO 7", words=["x", j, j]),
                 "PE1": rec("KU-PA VIR 5 / GRA 2 ¹⁄₂ / E-KA VIR 8 / GRA 4", words=["x", j], site="Petras"),
                 "HT122a": rec("A 1 / KU-RO 31 / KU-DA 1"), "HT122b": rec("KU-RO 65 / PO-TO-KU-RO 97"),
                 "HT110a": rec("SI-DU CYP+E 20 / KU-PA 1 / KU-RO 100 / NI 15", lost=("100",)),
                 "HT9a": rec("PA-DE 5 / DI-NA 4 / KU-RO 10"), "HT13": rec("RE-ZA 5 ¹⁄₂ / TE-TU 6 / KU-RO 11"),
                 "HT94a": rec("KA-PA VIR+KA 62"), "HT102": rec("KA-PA[ / SA-RA₂ GRA 5"),
                 "HT8a": rec("JE-DI OLE+KI 10 / DA-RE 4 / TE ¹⁄₂"),               # the list goes on on the back
                 "HT8b": rec("A-RU 5 / — / 5 / KA-PA 2 / PA-JA 3 / MA ¹⁄₂ / ¹⁄₂"), "KH1": rec("KA-PA 1", site="Khania")}
        got = self.m.examples(layer, self.r527, self.r490, self.m.Signs(layer, self.r490))
        self.assertEqual((got["HT 9 b, entries"], got["HT 9 b, KU-RO"]), (["2", "3"], "5"))
        self.assertEqual(got["PE 1, people and grain by turns, J as 1/2"], ["5", "5/2", "8", "4"])
        self.assertIs(got["PE 1, J"], True)
        self.assertEqual(got["HT 8, the head of each list and what its entries make, the second without its last"],
                         [["10", "19/2"], ["5", "5"]])                        # 4 + ½ + 5, and 2 + 3
        self.assertIs(got["HT 110 a, a break after the 100"], True)
        self.assertEqual([got[f"HT 118, {k}"] for k in ("names", "KI beside the names", "KU-RO and KI after it")],
                         [["9", "2"], ["4", "1"], ["10", "5"]])
        self.assertEqual(got["HT 127 b, the total less what stands above it"], "8")
        self.assertEqual((got["ZA 15 a, entries"], got["ZA 15 b, before and after KU-RO"]),
                         (["5", "5/2"], ["3", "7", "3"]))
        self.assertEqual((got["HT 116 a, entries"]["OLE"], got["HT 116 b, totals"]["OLE"]), (["1", "4"], ["5"]))
        self.assertEqual(got["HT Zd 157+156, the first four numbers"], ["1", "1 J", "2 E", "3 E F"])
        self.assertEqual(got["HT Zd 157+156, each against the one before"], ["3/2", "3/2", "3/2"])
        self.assertEqual((got["PO-TO-KU-RO stands on"], got["the forms of JA-DI-KI-TU"]), (["HT 122"], ["PKZa1"]))
        self.assertEqual(got["HT 123+124 a, olives and their total"], ["67/2", "67/2"])
        self.assertEqual(got["HT 30, the goods after KI-RO with both amounts"], [3, True])      # not the wine
        more = rec("CYP 4 / NI 1 / KI-RO CYP 8 / NI 1 ¹⁄₂")
        self.assertEqual(self.m.again_after_kiro(self.m.rows(more, self.r490), self.r490,
                                                 self.m.Signs(layer, self.r490)),
                         [2, False])
        self.assertEqual((got["HT 34, before KI-RO"], got["HT 34, KI-RO"], got["HT 88, after the sign for figs"]),
                         (["9", "4"], "5", ["KI-KI-NA"]))
        self.assertEqual([got[f"HT 104, {k}"] for k in ("words and whole numbers", "sum of the whole numbers", "KU-RO",
                                                        "J")], [[("DA-KU", 4), ("I-DU", 2)], 6, "7", 2])
        self.assertEqual((got["HT 122, KU-RO"], got["HT 122, after the first KU-RO"], got["HT 122, PO-TO-KU-RO"]),
                         (["31", "65"], ["1"], "97"))
        self.assertEqual([got[k] for k in ("HT 110 a, entries and KU-RO", "KA-PA at the head of",
                                           "the total less the entries, HT 9 a and HT 13")],
                         [["20", "1", "100"], 2, ["1", "-1/2"]])
        self.assertEqual([self.m.word(n) for n in (1, 2, 20, 21, 1200)], ["one", "two", "twenty", "21", "1,200"])

    def test_words_and_goods_by_hand(self):
        tokens = ("DA-RE MI-DA-NI A-*301-DA DA-RA₂ *21F-TU-NE KU-RO SA-RA₂ KI-RO *411-VS VIR+KA *21F-*118 *188-*308 "
                  "KU-VIN KU NI NI+RE GRA GRA+PA *21F *22M+KI *131B *OLIV *118 DA-RE[ 5").split()
        s = self.m.Signs({"HT1": rec(" ".join(tokens))}, self.r490)
        self.assertEqual([t for t in tokens if s.word(t)], ["DA-RE", "MI-DA-NI", "A-*301-DA", "DA-RA₂",
                                                                "*21F-TU-NE"])
        goods = ["VIR+KA", "NI", "NI+RE", "GRA", "GRA+PA", "*21F", "*22M+KI", "*131B", "*OLIV"]
        self.assertEqual([t for t in tokens if s.goods(t)], goods)
        self.assertEqual([t for t in tokens if s.known(t)], ["*411-VS", *goods])
        # a vessel by its glyph, whatever the label says; and a sign for goods in the second place of a compound
        cup, more = "\U000106B2", ["*815", "I+GRA+PA", "*348+CYP", "*304+PA", "A-SE+GRA"]
        s = self.m.Signs({"HT1": rec(" ".join(more), words=[cup, "x", "y", "z", "w"])}, self.r490)
        self.assertEqual([t for t in more if s.known(t)], ["*815", "I+GRA+PA", "*348+CYP"])
        self.assertEqual([t for t in more if s.vessel(t)], ["*815"])
        # sheep, pigs and wool by their glyph, by themselves or in a compound, and not in a word
        herd = ["QI", "QI+SI", "AU", "*559+ME", "MU", "QI-DA", "TE", "KI+MU", "MU["]
        s = self.m.Signs({"HT1": rec(" ".join(herd), words=["\U0001060F", "\U000106BD", "\U00010644", "\U000106E2x",
                                                            "\U00010615", "\U0001060Fx", "x", "\U000106D6",
                                                            "\U00010615" + LOST])}, self.r490)
        self.assertEqual([t for t in herd if s.goods(t)], herd[:5])
        self.assertEqual([t for t in herd if s.known(t)], herd[:5])        # KI+MU is one glyph, a sign of its own

    def test_the_order_by_hand(self):
        layer = {"HT901": rec("DA-RE GRA 5 / GRA DA-RE 2 / DA-RE 4 / GRA 4"),
                 "KH901": rec("DA-RE GRA 5", site="Khania"), "PH901": rec("GRA 5", site="Phaistos"),
                 "ZA901": rec("DA-RE GRA 5 / A-DA KU OLE 1", "4-sided bar", "Zakros"),
                 "KH902": rec("KA[ GRA DA-RE 5", site="Khania"), "HT902": rec("MI-DA-NI PA-JA 2 / MI-DA-NI NI 3"),
                 "HT903": rec("DA-RE GRA A-DA 1"), "KHWc1": rec("GRA DA-RE", "Roundel", "Khania"),
                 "HT904": rec("DA-DU GRA / DA-ME 5 / GRA / — / DA-ME 2"),           # headings, and a ruled line
                 "PH(?)31a": rec("DA-RE GRA 5", site="Phaistos"),          # two tablets that cannot show it elsewhere
                 "PH10": rec("GRA DA-RE 5", site="Phaistos")}
        got = self.m.order(layer, self.r490, self.m.Signs(layer, self.r490))
        self.assertEqual({k: v for k, v in got.items() if k != "by_r478s_rule"}, {
            "word_first": [7, 10], "outside_haghia_triada": [4, 5],
            "sites_outside": {"Khania": 1, "Phaistos": 2, "Zakros": 2},
            "outside_without_two_doubtful_tablets": [3, 3, 2],
            "not_word_first": ["HT901", "HT903", "PH10"], "in_the_text_between_two_numbers": {
                "word first": 6, "goods before a word in one row": 3, "goods in a row without a number": 1}})
        self.assertEqual(got["by_r478s_rule"], [7, 13])                       # R478's own rule on the same rows

    def test_the_counted_rows_by_hand(self):
        layer = {"HT901": rec("GRA / DA-RE 5 / A-DA 1 / A-RU / DA-RE 2 / KU-RO 8"),   # a heading, till the next one
                 "HT902": rec("DA-RE GRA 5 / *411-VS 1 / NI 2 / PO-TO-KU-RO GRA 8"),  # in the row; no totals
                 "HT903": rec("DA-RE 5 / OLE"), "HT904": rec("DA-RE 5"),              # and it ends with its tablet
                 "HT905": rec("*304 2 / DA-RE KU+PA 1 / TE 3 / *304[ 1 / 7"),          # three signs that say it, unread
                 "HTWa1": rec("KU 1", "Nodule")}
        self.assertEqual(self.m.counted_rows(layer, self.r490, self.m.Signs(layer, self.r490)), {
            "rows_with_a_number": 13, "a_known_sign_in_the_row": 3, "in_the_heading_alone": 2, "pct": 38,
            "before_the_number_in_the_others": {"none": 4, "a compound or a sign without a sound": 2,
                                                "a sign of the syllabary": 1, "a broken sign or word": 1},
            "a_sign_not_understood": 3, "a_sign_not_understood_pct": 23.1})
        both = {"HT1": rec("GRA / DA-RE OLE 5")}
        self.assertEqual(self.m.counted_rows(both, self.r490, self.m.Signs(both, self.r490))["in_the_heading_alone"], 0)

    def test_the_headings_by_hand(self):
        signs = self.m.Signs({"HT1": rec("GRA GRA+PA OLE VIR+KA NI")}, self.r490)
        said = lambda text, **k: [(row[0], sign, where) for _, row, sign, where in
                                  self.m.counted(rec(text, **k), self.r490, signs)]
        # an entry of other goods ends the heading, one of the same goods does not; so do a ruled line and a total
        self.assertEqual(said("GRA / DA-RE 5 / A-DA GRA+PA 1 / A-RU 2 / TA-NA OLE 1 / DI-DE 3"), [
            ("DA-RE", "GRA", "heading"), ("A-DA", "GRA+PA", "row"), ("A-RU", "GRA", "heading"), ("TA-NA", "OLE", "row"),
            ("DI-DE", None, None)])
        self.assertEqual(said("GRA / DA-RE 5 / — / A-RU 2"), [("DA-RE", "GRA", "heading"), ("A-RU", None, None)])
        self.assertEqual(said("GRA / DA-RE 5 / KU-RO 5 / A-RU 2"), [("DA-RE", "GRA", "heading"), ("A-RU", None, None)])
        # a row that breaks off behind its sign is no heading; a bare number after it belongs to the sign
        self.assertEqual(said("A-SI VIR+KA / 5 / DA-RE 2", lost=("VIR+KA",)), [("5", "VIR+KA", "heading"),
                                                                                    ("DA-RE", None, None)])
        # a total for several goods goes on without a word; the next word begins an entry
        self.assertEqual(said("KU-RO GRA 9 / OLE 3 / DA-RE OLE 2"), [("DA-RE", "OLE", "row")])
        self.assertEqual(said("KU-RO 9 / OLE 3"), [("OLE", "OLE", "row")])

    def test_the_offices_by_hand(self):
        layer = {"HT901": rec("DA-RE 5 / KU-RO 5"), "HT902": rec("DA-RE 5"), "HT903": rec("DA-RE[ 5 / SA-RA₂ 1"),
                 "HT904": rec("KU-RO"), "HTWa901": rec("KU 1", "Nodule"),
                 "KH901": rec("DA-RE 5", site="Khania"), "KH902": rec("DA-RE 5 / KU-RO 5", site="Khania"),
                 "PH901": rec("DA-RE 5", site="Phaistos", context="MMII"), "PH902": rec("O 5", "Roundel", "Phaistos"),
                 "PH903": rec("DA-RE[ 5 / A-DA 1", site="Phaistos", context="MMII")}
        got = self.m.offices(layer, self.r490, self.r547)
        # intact at Haghia Triada: one of two has a word of account, so would half of the three intact ones elsewhere;
        # of the damaged ones the one there has one, so would the one elsewhere
        self.assertEqual(got, {"haghia_triada": [2, 3], "elsewhere": [1, 4], "elsewhere_which": ["KH902"],
                               "expected_elsewhere": 2.5, "date_of_haghia_triadas_tablets": ("LMIB", 3),
                               # of the sides with one number none has such a word, of those with two both have
                               "expected_by_the_length_of_the_side": 2.0,
                               "elsewhere_of_the_same_date": [1, 2], "expected_of_the_same_date": 1.0})

    def test_the_words_that_recur_by_hand(self):
        layer = {"HT901a": rec("DA-RE 5 / A-DA 1 / KU-RO 6"), "HT901b": rec("DA-RE 5 / MI-NU 1"),
                 "HT902": rec("DA-RE GRA 2 / A-DA 3 / KU-RO 5 / MI-NU 1 / A-TA 1 / KA[ 1"),
                 "HTWa901": rec("A-TA", "Nodule"),
                 "HT903": rec("A-RU 1 / SI-RU 1 / KI-DA 1 / TE-TU 1"),
                 "KH901": rec("A-DA 1 / MI-NU[ 2", site="Khania")}
        got = self.m.recurring(layer, self.r490, self.m.Signs(layer, self.r490), 300)
        self.assertEqual((got["words"], got["on_more_than_one_tablet"]), (8, 3))
        self.assertEqual((got["pairs_with_three_or_more"], got["the_first_two_share"]),
                         ([["HT901", "HT902", 3]], ["A-DA", "DA-RE", "MI-NU"]))
        # three words stand twice or more, so that there is one such pair at most, and rarely
        self.assertEqual(got["most_such_pairs"], 1)
        self.assertEqual(got["sets_without_such_a_pair_pct"], round(100 * (1 - got["such_pairs_when_dealt_anew"])))
        self.assertTrue(0 < got["such_pairs_when_dealt_anew"] < 0.3)
        # every way to deal a, a, b and c to a tablet of two words and two of one, none twice on a tablet
        on = {"T1": {"a", "b"}, "T2": {"a"}, "T3": {"c"}}
        seen = collections.Counter(tuple("".join(sorted(x[t])) for t in ("T1", "T2", "T3"))
                                   for x in self.m.words_dealt_anew(on, random.Random(1), 4000))
        self.assertEqual(set(seen), {("ab", "a", "c"), ("ab", "c", "a"), ("ac", "a", "b"), ("ac", "b", "a"),
                                     ("bc", "a", "a")})
        # and with T3 at another place its word stays where it is
        stay = {"".join(sorted(x["T3"])) for x in self.m.words_dealt_anew(on, random.Random(1), 200,
                                                                          {"T1": "HT", "T2": "HT", "T3": "KH"})}
        self.assertEqual(stay, {"c"})
        self.assertEqual(self.m.shared({"T1": {"a", "b"}, "T2": {"a", "b", "c"}, "T3": {"c"}}),
                         {("T1", "T2"): 2, ("T2", "T3"): 1})

    def test_what_is_understood_by_hand(self):
        cup, b, five = "\U000106B2", "\U00010741", "\U0001010B"
        raw = {"HT901": rec("KU-RO 5 / PO-TO-KU-RO 3 / KI-RO 1 / PA-I-TO GRA 2 / NI 1 / *21F 1 / *131B 2 / DA-RE 4 / "
                            "GRA 2"),
               "HT902": rec("A-[?]-DA QE ? *815 I+GRA+PA KU", words=["x" + LOST, "q", b, cup, "y", "k"]),
               "KHWc1": rec("*411-VS", "Roundel", "Khania"),
               **{f"HTWa{i}": rec(s, "Nodule") for i, s in enumerate(self.m.SIX)}}
        table, layer = self.m.prepared(raw, self.r490, False, True), self.m.prepared(raw, self.r490)
        # by R490's rules: read KU-RO, PO-TO-KU-RO, KI-RO, PA-I-TO, GRA twice; plain DA-RE; classed *21F, *411-VS, *301,
        # I+GRA+PA; the rest opaque, of which later rounds moved NI, *131B, *815 and the five tags on sealings
        self.assertEqual(self.m.coverage_line(raw, self.r490), {
            "line": {"read": 6, "assigned_to_a_class": 12, "opaque": 3, "plain_words": 1},
            "plain": {"types": 1, "types_ever_in_an_entry": 1}})
        got = self.m.understood(raw, table, layer, self.r490, self.m.Signs(table, self.r490))
        # A-[?]-DA goes out, the two signs B behind '?' come in as a number; QE and the KU on a tablet stay unknown
        self.assertEqual({k: v[0] for k, v in got["parts"].items()}, {
            "numbers": 10, "goods_and_people": 8, "words_for_totals": 2, "places": 1, "read_by_habit": 1,
            "six_signs_on_sealings": 6, "kind_suggested": 0, "words_not_read": 1, "nothing_known": 2})
        self.assertEqual((got["everything_written"], got["left_out_since_r757"], got["vessels_among_the_goods"]),
                         (31, {"opaque": 1}, 2))
        self.assertEqual((got["can_be_followed"], got["numbers_among_them_pct"], got["read_by_habit"]),
                         ([20, 65], 50, {"KI-RO": 1}))
        self.assertEqual(got["without_the_numbers"], [10, 21, 48])
        self.assertEqual(got["words_not_read"], {"different": 1, "by_r747s_rule": 1,
                                                 "ever_with_a_number_behind_them_in_their_row": 1})       # DA-RE 4
        self.assertEqual(got["if_what_is_damaged_counts_too"], [20, 32, 62])                   # A-[?]-DA with the rest
        self.assertEqual(got["by_support"], {"tablets": [19, 24, 79], "nodules and other sealings": [0, 6, 0],
                                             "roundels": [1, 1, 100], "the rest": [0, 0, 0]})
        self.assertEqual(self.m.fractions_among_the_numbers(table, self.r490), {"fractions": 1, "j_alone": 0})
        # on the version that R747 read, the line has to be the one of its report
        was = copy.deepcopy(self.m.report("r747/headline_claims_reread.json"))
        was["shares"]["everything_written"]["read"][0] += 1
        with self.assertRaisesRegex(SystemExit, "not R747's line"):
            self.m.with_rule(self.m, "report", lambda rel: was, lambda: self.m.line_is_r747s(self.r490))

    # ------------------------------------------------ rules that no case had tried (a reviewer's, 2026-12-24, R757)
    def test_a_label_with_a_number_in_its_glyphs_is_no_number(self):
        layer = {"HT1": {"transliteratedWords": ["GRA"], "words": ["x\U00010107"], "support": "Tablet"}}
        self.assertEqual(self.m.prepared(layer, self.r490)["HT1"]["transliteratedWords"], ["GRA"])

    def test_after_kiro_each_amount_is_compared(self):
        signs = self.m.Signs({"HT1": rec("CYP NI VIN")}, self.r490)
        said = lambda text: self.m.again_after_kiro(self.m.rows(rec(text), self.r490), self.r490, signs)
        self.assertEqual(said("CYP 4 / NI 1 / KI-RO CYP 3 / NI 1 ¹⁄₂"), [2, False])   # one of two is larger, by ½
        self.assertEqual(said("CYP 4 / NI 1 / KI-RO CYP 3 / NI 1"), [2, True])
        self.assertEqual(said("CYP 4 / KI-RO CYP 5 / CYP 1"), [1, False])             # the first amount counts

    def test_a_whole_list_agrees_by_its_own_sum_only(self):
        layer = {"HT912": rec("A-DA 2 / A-NA 5 / KU-RO 7 / A-RA 3 / A-RU 1 / KU-RO 11")}   # the second adds the first
        got = self.m.totals(layer, self.r527, self.r547, self.r490, whole={"HT912"})
        self.assertEqual((got["whole_lists"]["lists"], got["whole_lists"]["agree"]), (2, 1))

    def test_the_headings_that_no_case_had_tried(self):
        signs = self.m.Signs({"HT1": rec("GRA OLE VIR+KA NI")}, self.r490)
        said = lambda text, **k: [(row[0], sign, where) for _, row, sign, where in
                                  self.m.counted(rec(text, **k), self.r490, signs)]
        # the last word breaks off in the text, without a lost sign in the glyphs
        self.assertEqual(said("VIR+KA DA-RE[ / KA-RA 5"), [("KA-RA", None, None)])
        # a torn heading's sign goes to the next row alone, and only if that is a bare number
        self.assertEqual(said("A-SI VIR+KA / 5 / DA-RE 2 / 3", lost=("VIR+KA",)),
                         [("5", "VIR+KA", "heading"), ("DA-RE", None, None), ("3", None, None)])
        self.assertEqual(said("A-SI VIR+KA / DA-RE 2", lost=("VIR+KA",)), [("DA-RE", None, None)])
        # a total for several goods ends at a word and at a ruled line
        self.assertEqual(said("KU-RO GRA 9 / OLE 3 / DA-RE 2 / OLE 4"), [("DA-RE", None, None), ("OLE", "OLE", "row")])
        self.assertEqual(said("KU-RO GRA 9 / OLE 3 / — / NI 4"), [("NI", "NI", "row")])

    def test_four_rules_that_change_nothing_on_the_corpus(self):
        """The corpus has no case that shows an error in them, so that planted errors went by."""
        # a grand total is no entry of the list that goes on below it
        grand = {"HT1": rec("DA 1 / KA 2 / PO-TO-KU-RO 3 / RA 4 / TA 5 / KU-RO 9")}
        self.assertEqual(self.m.plain_totals(grand, self.r527, self.r490), [1, 1, 1])
        # a sign beside a break has its place among the goods, and *131C is wine
        order = self.m.goods_order({"HT1": rec("GRA[ 5 / OLE 1"), "KH1": rec("NI 1 / *131C 2", site="Khania")},
                                   self.r490, None)
        self.assertEqual((order["grain before oil"], order["figs before wine"]), ([1, 1], [1, 1]))
        layer = {"HT31": rec("*815 40", words=["\U000106B2", "40"]), "HT1": rec("*131C 4")}
        self.assertEqual(self.m.sums(layer, self.r490, self.r527, self.m.Signs(layer, self.r490))["by_these_rows"],
                         {"vessels": 40, "wine": 4})
        # the bands of damage are those of the corpus as it stands, not of the prepared one
        raw, seen = {"HT1": rec("KU-RO[ 5", lost=("KU-RO[",))}, []
        with mock.patch.object(self.r547, "census_doc", lambda rid, r: seen.append(r) or {"band": "UNDAMAGED"}), \
                mock.patch.object(self.r547, "BAND_ORDER", ("UNDAMAGED",)):
            self.m.offices(self.m.prepared(raw, self.r490), self.r490, self.r547, raw)
        self.assertEqual([r["transliteratedWords"][0] for r in seen], ["KU-RO["])

    def test_all_three_by_hand(self):
        layer = {"HT1": rec("DA-RE GRA 5 / GRA 2 / A-DA 3 / GRA / A-RU 4 / *304-*305 GRA 1")}
        self.assertEqual(self.m.all_three(layer, self.r490, self.m.Signs(layer, self.r490)), 20.0)       # one of five

    def test_a_word_beside_a_lost_sign_is_not_whole(self):
        self.assertEqual(set(self.m.whole_words({"HT1": rec("DA-RE A-DA", lost=("A-DA",))})), {"DA-RE"})

    def test_the_conditions_hold_what_the_sentences_say(self):
        """Some numbers stand in words in a sentence, held by a condition. Each value is set to one that the words
        exclude; the sentence has to be marked."""
        d = {k: v for k, v in self.report.items() if k != "sentences"}
        line = "seen in pct of cases, by the test's line and by the pairs' own"
        cases = [("counted_rows/pct", 60, "in about four of ten rows"),
                 ("understood/by_support/tablets/2", 75, "about two in three of the undamaged"),
                 ("understood/numbers_among_them_pct", 40, "are numbers; without the numbers"),
                 ("corpus/from_haghia_triada", 1700, "Seven in ten of all signs"),
                 ("order/outside_without_two_doubtful_tablets/0", 30, "at five sites"),
                 ("examples/HT 110 a, a break after the 100", False, "100 or more"),
                 ("examples/HT 8, the head of each list and what its entries make, the second without its last/1/1",
                  "6", "which gave us the idea"),
                 ("examples/HT 118, KI beside the names/0", "9", "with their own 15, 6 and 4"),
                 ("committed/again/by_one_length/4 signs/p", 0.2, "probably the same words"),
                 ("committed/names/verdict", "OTHER_LANGUAGES_LEAN_TOO", "hardly ever do so as clearly"),
                 ("committed/again/real_names/first list, KN against PY/p_below_0.01", 2, "found only at Knossos"),
                 ("committed/again/first_test/second list, half names and half other words", [30, 40], "among as many"),
                 ("committed/readings/passed", 1, "No reading of an unread word"),
                 ("lists_of_ones/closed_with_the_number_of_the_entries", ["HT88"], "those under KI-RO"),
                 ("understood/by_support/nodules and other sealings/0", 40, "one in fifty"),
                 ("counted_rows/a_sign_not_understood_pct", 20, "In about one of seven"),
                 ("examples/HT Zd 157+156, each against the one before/2", "4/3", "the first four numbers"),
                 ("examples/KA-PA at the head of", 3, "KA-PA, which heads"),
                 ("examples/PO-TO-KU-RO stands on", ["HT 122"], "Two words are understood"),
                 ("examples/the forms of JA-DI-KI-TU", ["PKZa8"], "the forms of JA-DI-KI-TU"),
                 ("committed/tried_on_linear_b/the_good_goes_on", [100, 143], "in half of the cases"),
                 ("committed/places_of_crete/all_sounds/as_near_as_it_is", 3, "trials comes as near"),
                 ("committed/places_of_crete/the_last_sign_alone", 300, "as unlike as unrelated languages"),
                 ("committed/tried_on_linear_b/large_amounts_came_in/Pylos", 0.004, "fails at Pylos"),
                 ("committed/montecchi/sums/HT 131, PO-TO-KU-RO/book", "300", "it has 400 or more"),
                 ("committed/montecchi/sums/HT 123, the entries under KI-RO, and the KI-RO at the foot/book",
                  ["6", "6"], "do not make the last one"),
                 ("committed/places_of_crete/persons_at_knossos", 900, "have it too (distance"),
                 ("committed/places_of_crete/usual_distances/related", [700, 900], "of related ones at"),
                 ("committed/places_of_crete/places_that_count", 79, "two more are counted here"),
                 ("committed/with_a_for_eta/p", 0.004, "for every eta of the mainland"),
                 ("committed/near_to_made_up_accounts/Akkadian, 75% names | Sumerian (ePSD2)", 20,
                  "another language of the same land"),
                 ("committed/near_to_made_up_accounts/Hittite, 75% names | Hattic", 30, "of the same land"),
                 ("committed/later_stage_found/as messy as ours", [21, 60], "later Eteocretan inscriptions"),
                 ("committed/accounts_of_knossos/recognised_as_greek/recognised", 35, "names hide it"),
                 ("committed/accounts_of_knossos/by_the_rule_of_r761/Knossos, a fifth misread/Greek words",
                  [67, 393, 1500], "The samples lie at"),
                 ("committed/accounts_of_knossos/by_the_consonants_alone/Knossos, as they stand/Greek words",
                  [-15, 57, 700], "By the consonants alone"),
                 ("committed/fractions_by_goods/p", 0.004, "serve dry goods and liquids alike"),
                 ("committed/two_consonants/label", "NO_TRACE", "or write them otherwise"),
                 ("committed/two_consonants/expected", 9.4, "or some vowels are misread"),
                 ("committed/sounds_inside/elsewhere", 0.004, "outside Haghia Triada the consonants"),
                 ("committed/sounds_inside/the_places_come_back", [3e-05, 0.02], "they prefer the same places"),
                 ("committed/lenders_found", [29, 75], "lent Greek its pre-Greek words"),
                 ("committed/places_with_other_vowels/found_and_by_lot", [[8, 2.1, 0.003]] * 3, "but other vowels"),
                 ("committed/sounds_inside/a_plain_vowel_follows", [[30, 395], [47, 498]], "a plain vowel seldom follows"),
                 ("committed/sounds_inside/without_the_habit", 0.004, "a plain vowel seldom follows"),
                 ("committed/sounds_inside/vowels_clearer", [60, 20], "The vowels show more weakly"),
                 ("committed/sounds_inside/labels", ["HOLD", "OPEN"], "the vowels only in part"),
                 ("committed/e_and_i_o_and_u/without_them", 0.004, "But this hangs on six"),
                 ("committed/beginnings_and_ends/E", -0.38, "articles or frequent name parts"),
                 ("committed/hands_and_goods/small_and_large_hands", [0.4, 0.3], "mostly in hands with two tablets"),
                 ("committed/hands_and_goods/label", "ONE_MATTER", "Whether each kept to certain goods"),
                 ("committed/round_numbers/still_allowed_of_100", 80, "up to half of such lists"),
                 ("committed/phaistos_disk/words", ["for", "for", "neither"], "the test hangs on two readings"),
                 ("committed/phaistos_disk/lost", ["ma-ra2"], "the test hangs on two readings"),
                 ("committed/signs_beside_a_sign/8", [79, 50], "A fourth, by the signs beside them"),
                 ("committed/signs_beside_a_sign/8", [90, 80], "A fourth, by the signs beside them"),
                 ("committed/recounted/by_size/the same by tablets/p", 0.02, "from large to small amounts"),
                 ("committed/recounted/by_size/without/p", 0.05, "from large to small amounts"),
                 ("committed/recounted/by_names/names/the same by tablets/p", 0.02, "For lists of names alone"),
                 ("committed/recounted/by_names/draws of as few lists from all that show the difference, of 100", 80,
                  "too few lists"),
                 ("committed/recounted/in_linear_b/middle 95 of 100", [15, 44], "of the accounts are"),
                 ("committed/recounted/known_places/words of the accounts", 90, "is such a name"),
                 ("committed/names_at_knossos/pairs/others", ["A", "B", "C", "D", "E", "F", "G"], "stand at Knossos with"),
                 ("committed/names_at_knossos/names/in_r", 5, "are persons there"),
                 ("committed/names_at_knossos/languages, spelled by a reviewer", {"all": 0.8}, "only a lead"),
                 ("committed/below_a_sign/p", 0.004, "Below a sign for measured goods"),
                 ("committed/below_a_sign/kind_goes_on", [0.4, -0.1, 0.9], "still tells the kind of thing"),
                 ("committed/below_a_sign/measured", [30, 60], "in two more rows of ten"),
                 ("committed/below_a_sign/same_good", [0.7, 0.2, 1.2], "That it is the same good is not shown"),
                 ("committed/round_numbers/without_the_doubtful_one", [3, "NOT_THE_RULE"], "up to half of such lists"),
                 ("committed/again/names_by_list/second, as_printed/p", 0.02, "hardly ever do so as clearly"),
                 ("committed/again/favourite_last_vowel/as_much_or_more", 30, "need not be unusual"),
                 ("committed/series_of_d/known/l", [40, 2], "for a Minoan *l*"),
                 ("committed/entry_and_line/low", 0.31, "was only just reached"),
                 ("committed/entry_and_line/whole_sides", [0.5, 0.3, 0.7], "was only just reached"),
                 ("committed/entry_and_line/no_entry_split", 0.8, "four of ten line ends"),
                 ("committed/rare_i_and_u/as_written", [30, 228, 12, 167], "before another vowel"),
                 ("committed/rare_i_and_u/worst_case", [30, 297, 20, 225], "that excludes no language"),
                 ("committed/rare_i_and_u/languages_as_low", [3.1, 2.0, 4.4, 1.9], "that excludes no language"),
                 ("committed/series_of_d/both_numbers", False, "for a Minoan *l*"),
                 ("committed/other_sounds/a hundred languages", [51, 40, 30, 12, 2, 0], "a third of the signs or more"),
                 ("committed/above_a_third", [25, 8], "a third of the signs or more"),
                 ("committed/haghia_triada_is_ahead/Knossos", [26, 15, 36, 9, -1, 20], "are of different goods in"),
                 ("committed/haghia_triada_is_ahead/Pylos", [15, 4, 26], "are of different goods in"),
                 ("committed/corrected_since_it_was_held_against_the_print", [], "one is corrected now"),
                 ("committed/counted_or_measured/known_case/COUNTED/goods/cloth", [4, 0], "Cloth is in neither group"),
                 ("totals/whole_lists/disagree", ["HT118"], "In two the list is whole"),
                 ("committed/clear/in_print/PO-TO-KU-RO on HT 122", ["97", "tens"], "In the edition the 7 is doubtful"),
                 ("committed/clear/counts_clear/word_before_goods", [70, 82], "but the main results are the same"),
                 ("committed/again/first_test/second list, other words", [9, 40], "among as many"),
                 ("committed/places_in_linear_b", ["PA-I-TO"], "is free of doubt"),
                 ("lists_of_ones/lists", [], "such lists with five entries"),
                 ("totals/damaged_lists_that_do_not", {"HT11a": "smaller"}, "that do not agree"),
                 ("recurring/most_such_pairs", 6, "If the words are dealt anew"),
                 ("committed/counted_or_measured/rest/of_these_could_be_counted", 150, "without a known sign"),
                 (f"committed/again/second_test/lb, a and o alone: {line}", [90, 88], "in four to six of ten")]
        for path, new, words in cases:
            x, keys = copy.deepcopy(d), path.split("/")
            node = x
            for key in keys[:-1]:
                node = node[int(key) if isinstance(node, list) else key]
            node[int(keys[-1]) if isinstance(node, list) else keys[-1]] = new
            marked = [w for _, w, _ in self.m.sentences(x) if "NOT SO ANY MORE" in w and words in w]
            self.assertGreaterEqual(len(marked), 1, (path, words))

    def test_the_daggers_stand_where_the_sentences_have_them(self):
        """A dagger marks a count that was designed after the data had been seen; it belongs to the sentence."""
        first = lambda s: s["words"].count("†")
        self.assertEqual(self.paper.partition("\n## Works cited")[0].count("†"),
                         1 + sum(map(first, self.report["sentences"])))
        self.assertGreater(sum(map(first, self.report["sentences"])), 30)

    # ------------------------------------------------------------------------------------ what R757 added, by hand
    def test_the_order_of_the_goods_by_hand(self):
        layer = {"HT1": rec("DA-RE GRA 5 / OLE 1 / NI 2"), "HT2": rec("OLE+DI 1 / GRA 4 / OLE 2"),
                 "KH1": rec("CYP 1 / NI 2 / VIN 1"),
                 "HT3": rec("OLIV 2 / GRA 1"), "HTWa1": rec("OLE GRA", "Nodule"), "HT4": rec("KU-NI-SU 2 / GRA 3"),
                 "KH2": rec("VINb+WI 2 / NI 1", site="Khania")}
        self.assertEqual(self.m.goods_order(layer, self.r490, None), {
            "grain before oil": [1, 2], "grain before figs": [1, 1], "grain before wine": [0, 0],
            "CYP before figs": [1, 1], "figs before wine": [1, 2], "figs before wine, at Haghia Triada": [1, 1],
            "figs before wine, elsewhere": [0, 1]})

    def test_the_lists_of_ones_by_hand(self):
        layer = {"HT1": rec("A-DU / DA 1 / KA 1 / RA 1 / TA 1 / SA 1 / KU-RO 5"),
                 "HT2": rec("DA 1 / KA 1 / RA 1 / TA 1"),
                 "HT3": rec("DA 1 / KA 1 / RA 2 / TA 1 / SA 1"), "HT4": rec("DA 1 / KA 1 / — / RA 1 / TA 1 / SA 1"),
                 "HT5": rec("GRA 20 / KI-RO / DA 1 / KA 1 / RA 1 / TA 1 / SA 1 / KU-RO 6"),
                 "KH1": rec("DA 1 / KA 1 / RA 1 / TA 1 / SA 1 / MA 1", site="Khania"),
                 "HT6": rec("DA 1 ¹⁄₂ / KA 1 / RA 1 / TA 1 / SA 1")}
        self.assertEqual(self.m.lists_of_ones(layer, self.r490), {
            "lists": [["HT1", "Haghia Triada", 5, "5", False], ["HT5", "Haghia Triada", 5, "6", True],
                      ["KH1", "Khania", 6, None, False]],
            "at_haghia_triada": 2, "closed_with_the_number_of_the_entries": ["HT1"]})
        # a heading holds till the next one and no further than its list
        layer = {"HT7": rec("A-DU KI-RO / DA 1 / KA 1 / RA 1 / TA 1 / SA 1 / KU-RO 5 / — / "
                            "DA 1 / KA 1 / RA 1 / TA 1 / SA 1")}
        self.assertEqual([x[4] for x in self.m.lists_of_ones(layer, self.r490)["lists"]], [True, False])

    def test_people_and_food_by_hand(self):
        layer = {"HT1": rec("DA-RE VIR+KA 5 / KU-RO 5 / CYP 2 / NI 1 / VIN 3"),
                 "HT2": rec("DA-RE VIR+KA 5 / KU-RO 5 / SA-RA₂ CYP 2 / NI 1 / DA-RU 4"),
                 "HT3": rec("DA-RE VIR+KA 5 / KU-RO 5 / DA-RU CYP 2"),
                 "HT4": rec("DA-RE GRA 5 / KU-RO 5 / CYP 2 / NI 1"),
                 "HT5": rec("DA-RE VIR+KA 5 / KU-RO 5")}
        between = {"HT1": rec("DA-RE VIR+KA 5 / KU-RO 5 / GRA 1 / CYP 2 / NI 1")}                 # not right after them
        self.assertEqual(self.m.people_and_food(between, self.r490, self.m.Signs(between, self.r490)), {
            "followed_by_food": {}, "after_sa_ra2": [], "others": ["HT1"]})
        self.assertEqual(self.m.people_and_food(layer, self.r490, self.m.Signs(layer, self.r490)), {
            "followed_by_food": {"HT1": ["CYP", "NI", "VIN"], "HT2": ["CYP", "NI"]}, "after_sa_ra2": ["HT2"],
            "others": ["HT3", "HT5"]})

    def test_the_sums_by_hand(self):
        cup = "\U000106B2"
        layer = {"HT1": rec("DA-RE GRA 5 / A-RU 2 / GRA+PA 1 ¹⁄₂ / KU-RO 8"),
                 "HT31": rec("*815 40 / *815-SU-PA₃ 30", words=[cup, "40", "\n", cup + "s", "30"]),
                 "HT2": rec("KU-RO GRA 9 / OLE 3"), "KH1": rec("GRA 35", site="Khania"), "HT3": rec("VIR+KA 7 / NI 2")}
        got = self.m.sums(layer, self.r490, self.r527, self.m.Signs(layer, self.r490))
        self.assertEqual(got, {"by_these_rows": {"vessels": 70, "people": 7, "grain": 6, "figs": 2},
                               "largest_number": [40, "HT31", "*815"], "largest_number_beside_a_vessel": True,
                               "vessels_of_ht31": 70})
        layer["KH1"] = rec("GRA 100", site="Khania")                  # the largest number of all may stand elsewhere
        got = self.m.sums(layer, self.r490, self.r527, self.m.Signs(layer, self.r490))
        self.assertEqual((got["largest_number"], got["largest_number_beside_a_vessel"]), ([100, "KH1", "GRA"], False))

    def test_the_vowels_by_hand(self):
        words = "A-KA-RA A-DA A-TA-I A-SA A-NA KA-RA KA-TA DA-KA RA-KA TA-KA SA-RA DA-RA".split()
        layer = {f"HT{i}": rec(w) for i, w in enumerate(words)} | {"HT99": rec("A-RU[ I-DA", lost=("I-DA",))}
        got = self.m.vowels_first(layer, 4000)["all"]
        # A five times, always first; KA six times, twice first; RA five times, once: the only signs with five places
        self.assertEqual((got["vowels"], got["vowel_signs"], got["others"], got["other_signs"]),
                         ([5, 5], 1, [3, 11], 2))
        self.assertAlmostEqual(got["p"], 1 / 3, delta=0.03)
        self.assertEqual((got["all_others"], got["mean_share_of_the_vowels_pct"]), ([7, 20], 100))
        tablets = {"HT1": rec("KA-RA-TE A-RE-TA A-DA KU-RO"), "KH1": rec("I-DA A-DA RU-MA", site="Khania")}
        self.assertEqual(self.m.bare_vowels(tablets), {"haghia_triada": [2, 3], "elsewhere": [2, 3],
                                                       "elsewhere_only": [1, 2]})
        got = self.m.last_vowels(tablets)["linear_a_e"]
        self.assertEqual(got, [1, 2, 50, 25])                         # KA-RA-TE of the two; RE is one of four others

    def test_what_the_search_looks_at(self):
        """R753's control covers the word: seven of the numbers it then tests are KU-RO's own."""
        self.assertEqual(self.report["totals_where_the_search_looks"], 7)

    def test_the_sealings_by_hand(self):
        layer = {"HTWa1": rec("KU", "Nodule"), "HTWa2": rec("*301", "Nodule"), "HTWa3": rec("KU KA", "Nodule"),
                 "KHWc1": rec("KU 3", "Roundel"), "KHWc2": rec("O", "Roundel"), "HT1": rec("KU 3"), "HT2": rec("KU"),
                 "KHWc3": rec("GRA", "Roundel", "Khania"), "KHWc4": rec("*411-VS O", "Roundel", "Khania"),
                 "KHWc5": rec("VIR+KA GRA", "Roundel", "Khania"), "KHWc6": rec(LOST, "Roundel", "Khania"),
                 "HT3": rec(LOST), "ZA1": rec("GRA 3", "4-sided bar", "Zakros")}
        got = self.m.sealings(layer, self.r490, self.m.Signs(layer, self.r490))
        self.assertEqual({k: v for k, v in got["alone_on_nodules"].items() if v}, {"KU": 1, "*301": 1})
        self.assertEqual((got["on_the_w_documents"], got["with_a_number"]),
                         (5, {"roundels": [1, 5], "sides_of_tablets": [2, 3]}))
        self.assertEqual(got["roundels_by_what_stands_on_them"], {"goods or animal": 1, "other": 2, "person": 1,
                                                                  "vessel": 1})
        herd = {"KNWc1": rec("*22M", "Roundel", "Knossos"), "HTWc2": rec("*304+PA+CYP", "Roundel"),
                "KNWc3": rec("[?]", "Roundel", "Knossos"), "GOWc1a": rec("A-SA-SU", "Roundel", "Gournia"),
                "GOWc1b": rec("*23M 5", "Roundel", "Gournia")}                       # one disc with two sides
        self.assertEqual(self.m.sealings(herd, self.r490, self.m.Signs(herd, self.r490))[
            "roundels_by_what_stands_on_them"], {"goods or animal": 3})

    def test_the_fraction_signs_by_hand(self):
        j, e = self.m.J_SIGN, "\U00010743"
        layer = {"A": rec("1", words=[j]), "B": rec("1", site="Khania", words=[j + e]),
                 "C": rec("1", words=["\U00010755"]), "D": rec("1", site="Zakros", words=["\U00010740"])}
        self.assertEqual(self.m.fraction_signs(layer), {"different": 3, "sites_with_j": 2})
        with self.assertRaises(SystemExit):
            self.m.fraction_signs({**layer, "E": rec("1", words=[e * 3])})

    def test_the_pairs_dealt_anew_by_hand(self):
        edges, ends = [("a", "b"), ("a", "b"), ("c", "d"), ("c", "d"), ("a", "c")], "aaabbcccdd"
        label = {"a": 1, "b": 1, "c": 2, "d": 2}

        def dealt(left):                                             # every way to pair the ends, none with itself
            if not left:
                yield 0
            for i in range(1, len(left)):
                if left[0] != left[i]:
                    for rest in dealt(left[1:i] + left[i + 1:]):
                        yield rest + (label[left[0]] == label[left[i]])
        every = list(dealt(ends))
        mean, as_many = Fraction(sum(every), len(every)), Fraction(sum(x >= 4 for x in every), len(every))
        got = self.m.dealt_anew(edges, {"x": label, "all": dict.fromkeys("abcd", 0)}, random.Random(1), 6000)
        self.assertEqual(got["x"]["found"], 4)
        self.assertAlmostEqual(got["x"]["times_chance"], float(4 / mean), delta=0.05)
        self.assertAlmostEqual(got["x"]["p"], float(as_many), delta=0.02)
        self.assertEqual(got["all"], {"found": 5, "times_chance": 1.0, "p": 1.0})
        # one sign in every pair: nothing can be dealt anew; and few sets give no p
        self.assertEqual(self.m.dealt_anew([("a", x) for x in "bcd"], {"x": label}, random.Random(1), 20),
                         {"x": {"found": 1, "times_chance": 1.0}})

    def test_the_words_written_alike_by_hand(self):
        words, other = {"A-KA-RA", "PA-I-TO", "KA-RU-*301"}, {"A-KA-RA", "PA-I-TO", "RU-RU-RU"}
        values = {"KA": ("K", "A"), "RA": ("R", "A"), "PA": ("P", "A"), "TO": ("T", "O"), "RU": ("R", "U"),
                  "A": ("", "A"), "I": ("", "I")}
        got = self.m.written_alike(words, other, values, random.Random(1), 6000)
        # KA, RA and PA in six orders: PA-I-TO stays in two of them, A-KA-RA in one of the two
        self.assertEqual(got["found"], ["A-KA-RA", "PA-I-TO"])
        self.assertEqual(got["mean_of_the_sets"], 0.5)
        self.assertAlmostEqual(got["p"], 1 / 6, delta=0.02)
        self.assertLessEqual({"PA-I-TO", "SU-KI-RI-TA"}, self.m.linear_b("lexicon"))
        self.assertTrue(any("₂" in t for t in self.m.linear_b("lexicon")))
        self.assertIn("KI-DA-RO", self.m.linear_b("name_slots"))
        self.assertNotIn("WORD", self.m.linear_b("lexicon"))

    def test_the_made_up_words_that_copy_by_hand(self):
        split = lambda ts: [t.split("-") for t in ts.split()]
        made_up, tested = split("TA-NA-TI-PA TA-NA-TI TA-NA-RO KI-DA-RO"), split("TA-NA-TI A-RA-NA-RE")
        self.assertEqual(self.m.copied(made_up, tested), 2)

    def test_a_rule_is_put_back_by_hand(self):
        thing = types.SimpleNamespace(rule=1)
        self.assertEqual(self.m.with_rule(thing, "rule", 2, lambda: thing.rule), 2)
        self.assertEqual(thing.rule, 1)
        with self.assertRaises(ZeroDivisionError):
            self.m.with_rule(thing, "rule", 0, lambda: 1 / thing.rule)
        self.assertEqual(thing.rule, 1)

    # ---------------------------------------------------------------------------------- the decisions of 2026-12-22
    def test_the_front_page_keeps_the_decisions(self):
        """The headline, in the documents that carry it and in the paper; and no number for a language family on the
        front page or in the paper."""
        old = re.compile(r"function\s+recovered,?\s+language\s+mostly\s+not", re.I)
        beside = re.compile(r"before it stood|in place of|until December 2026|is replaced by", re.I)
        for name in ("README.md", "ABSTRACT.md", "FINDINGS.md", "STATE.md", "PAPER.md",
                     "CORPUS_TRANSLATION_2026_09.md"):
            text = flat((ROOT / name).read_text(encoding="utf-8"))
            self.assertIn(HEADLINE.lower(), text.lower(), name)
            for m in old.finditer(text):
                self.assertTrue(name != "README.md" and beside.search(text[max(0, m.start() - 200):m.end()]),
                                (name, text[max(0, m.start() - 60):m.end()]))
        number = re.compile(r"\b16\s?(%|%25|per cent)|0\.05\s?(–|-|--|to|and|,)\s?0\.30|prior-dominated", re.I)
        for name in ("README.md", "PAPER.md"):
            self.assertIsNone(number.search((ROOT / name).read_text(encoding="utf-8")), name)
        self.assertIn("(PAPER.md)", (ROOT / "README.md").read_text(encoding="utf-8")[:4000])
        self.assertIn("(PAPER.md)", (ROOT / "PAPER_admin_system.md").read_text(encoding="utf-8")[:900])

    def test_the_paper_is_short_and_says_what_it_is(self):
        # with the table; 3600 until R757, 5800 until R762, 6000 until R761, 6200 until R763, 6400 until R765, 6600 until
        # R767 (each time raised before the run of the round)
        self.assertLess(len(body(self.paper).split()), 6800)
        for words in ("Which language they belong to is unknown.", "No specialist has checked it.",
                      "an AI system made by Anthropic", "D. F. Gurdzhi (2026) had counted the sums before us",
                      "D. Bourdeau (2026) had drawn the conclusion about the owners",
                      "as others have shown", "Packard found, Linear A has five times",
                      "Zolden (2026) had published the same",
                      "marks a count that we designed after we had seen the data",
                      "All reviewers were separate runs of the same AI system"):
            self.assertIn(words.lower(), flat(self.paper).lower())
        self.assertIsNone(re.search(r"\b(corrected in place|withdrawn by R|see the preface)\b", self.paper))


if __name__ == "__main__":
    unittest.main()
