"""R750: the short paper (PAPER.md) says what its numbers say, and no number stands in it without a source; the front
page keeps the user's decisions of 2026-12-22 (analysis/r750_short_paper_numbers.py)."""
import collections
import importlib.util
import json
import random
import re
import types
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r750_short_paper_numbers.py"
REPORT = ROOT / "reports" / "r750" / "short_paper_numbers.json"
RESULTS = ROOT / "analysis" / "r750_short_paper_numbers_results.txt"
PAPER = ROOT / "PAPER.md"
HEADLINE = "The accounts can be followed; most words cannot be read"
LOST = "\U0001076B"                                                  # the digital text's mark for a lost sign
# a work named in the text, with its year: "(Davis 2013)", "Steele and Meißner (2017)", "D. W. Packard (1974)"
CITED = re.compile(r"\b([A-Z][a-zß]+)(?: and (?:others|[A-Z][a-zß]+))? \(?((?:19|20)\d\d)\b")
MONTHS = {"September", "October", "December"}
# what looks like a count in the paper's text and is none: tablets, signs, rounds, dates, works, sections
NO_COUNT = re.compile(r"HT \d+|ZA \d+|\\\*\d{3}|\b[Rr]\d{3}(?=\b|_)|22 December 2026|September 2026|1800 to 1450 BC"
                      r"|the small 2|about 1450 BC|read in 1952|before us \(2026\)|[Ss]ection \d|## \d\.|"
                      + CITED.pattern)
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

    def test_every_sentence_stands_in_the_paper(self):
        self.assertEqual(missing(self.paper, self.report["sentences"]), [])
        self.assertNotIn("NOT SO ANY MORE", RESULTS.read_text(encoding="utf-8"))
        self.assertEqual(self.m.say("x", False), "NOT SO ANY MORE: x")

    def test_every_number_of_the_paper_has_a_source(self):
        self.assertEqual(without_source(self.paper, self.report["sentences"]), [])

    def test_a_wrong_or_a_new_number_is_seen(self):
        s = self.report["sentences"]
        for old, new in (("Twelve of these totals", "Thirteen of these totals"), ("| 765 | 16.4% |", "| 765 | 16.5% |"),
                         ("in six of the nine lists", "in seven of the nine lists"),
                         ("by chance (p below 0.02)", "by chance (p below 0.01)"),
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
        self.assertGreater(len(sources), 70)
        self.assertEqual([x for x in sources if not re.fullmatch(r"R\d{3}(, R\d{3})*|Steele and Meißner 2017", x)], [])
        for path in re.findall(r"`([\w/]+(?:\.(?:py|txt|md)|/))`", self.paper):
            self.assertTrue((ROOT / path).exists(), path)

    def test_the_works_cited_stand_in_the_list(self):
        text, works = self.paper.split("\n## Works cited", 1)
        entries = [flat(x) for x in works.split("\n- ")[1:]]
        cited = {(name, year) for name, year in CITED.findall(flat(text)) if name not in MONTHS}
        self.assertEqual(sorted(cited), [
            ("Bennett", "1950"), ("Bennett", "2026"), ("Corazza", "2021"), ("Davis", "2013"), ("Gordon", "1966"),
            ("Hallager", "1996"), ("Mino", "2026"), ("Montecchi", "2017"), ("Packard", "1974"), ("Steele", "2017"),
            ("Weingarten", "1987")])
        for name, year in cited | {("Bourdeau", "2026")}:            # as an entry's first author, with the year
            self.assertEqual(sum(name in x[:25] and year in x for x in entries), 1, name)
        for x in entries:                                            # a work that was not at hand is named in the text
            if x.startswith("\\*"):
                self.assertTrue(any(name in x[:40] for name, _ in cited), x[:60])
        names = [re.sub(r"^(\\\*)?([A-Z]\.[- ]?)*", "", x).lower() for x in entries[:-1]]
        self.assertEqual(names, sorted(names))

    # --------------------------------------------------------------------------------------------- the counts by hand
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
        self.assertEqual(got["undamaged_with_a_lost_sign_beside"], 2)     # ZA 1's word and ZA 2's number, not A-RU[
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
        layer = {"HT89": rec("A-SA 2 / JU 3 / KU-RO 5 / CYP 9"), "HT34": rec("E 200 / MI 9 / PA 4 / KI-RO 5 / PU 1"),
                 "HT88": rec("RE-ZA 6 / NI KI-KI-NA 7 / NI / KU-RO 13"),
                 "HT104": rec("TA-PA / DA-KU 4 ¹⁄₂ / I-DU 2 ¹⁄₂ / KU-RO 7", words=["x", j, j]),
                 "HT122a": rec("A 1 / KU-RO 31 / KU-DA 1"), "HT122b": rec("KU-RO 65 / PO-TO-KU-RO 97")}
        got = self.m.examples(layer, self.r527, self.r490)
        self.assertEqual((got["HT 89, entries"], got["HT 89, KU-RO"]), (["2", "3"], "5"))
        self.assertEqual((got["HT 34, before KI-RO"], got["HT 34, KI-RO"], got["HT 88, after the sign for figs"]),
                         (["9", "4"], "5", ["KI-KI-NA"]))
        self.assertEqual([got[f"HT 104, {k}"] for k in ("words and whole numbers", "sum of the whole numbers", "KU-RO",
                                                        "J")], [[("DA-KU", 4), ("I-DU", 2)], 6, "7", 2])
        self.assertEqual((got["HT 122, KU-RO"], got["HT 122, after the first KU-RO"], got["HT 122, PO-TO-KU-RO"]),
                         (["31", "65"], ["1"], "97"))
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

    def test_the_order_by_hand(self):
        layer = {"HT901": rec("DA-RE GRA 5 / GRA DA-RE 2 / DA-RE 4 / GRA 4"),
                 "KH901": rec("DA-RE GRA 5", site="Khania"), "PH901": rec("GRA 5", site="Phaistos"),
                 "ZA901": rec("DA-RE GRA 5 / A-DA KU OLE 1", "4-sided bar", "Zakros"),
                 "KH902": rec("KA[ GRA DA-RE 5", site="Khania"), "HT902": rec("MI-DA-NI PA-JA 2 / MI-DA-NI NI 3"),
                 "HT903": rec("DA-RE GRA A-DA 1"), "KHWc1": rec("GRA DA-RE", "Roundel", "Khania")}
        got = self.m.order(layer, self.r490, self.m.Signs(layer, self.r490))
        self.assertEqual({k: v for k, v in got.items() if k != "by_r478s_rule"}, {
            "word_first": [5, 7], "outside_haghia_triada": [3, 3], "sites_outside": {"Khania": 1, "Zakros": 2},
            "not_word_first": ["HT901", "HT903"]})
        self.assertEqual(got["by_r478s_rule"], [82, 86])

    def test_the_counted_rows_by_hand(self):
        layer = {"HT901": rec("GRA / DA-RE 5 / A-DA 1 / A-RU / DA-RE 2 / KU-RO 8"),   # a heading, till the next one
                 "HT902": rec("DA-RE GRA 5 / *411-VS 1 / NI 2 / PO-TO-KU-RO GRA 8"),  # in the row; no totals
                 "HT903": rec("DA-RE 5 / OLE"), "HT904": rec("DA-RE 5"),              # and it ends with its tablet
                 "HTWa1": rec("KU 1", "Nodule")}
        self.assertEqual(self.m.counted_rows(layer, self.r490, self.m.Signs(layer, self.r490)), {
            "rows_with_a_number": 8, "a_known_sign_in_the_row": 3, "in_the_heading_alone": 2, "pct": 62})
        both = {"HT1": rec("GRA / DA-RE OLE 5")}
        self.assertEqual(self.m.counted_rows(both, self.r490, self.m.Signs(both, self.r490))["in_the_heading_alone"], 0)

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
        self.assertEqual(self.m.shared({"T1": {"a", "b"}, "T2": {"a", "b", "c"}, "T3": {"c"}}),
                         {("T1", "T2"): 2, ("T2", "T3"): 1})

    def test_what_is_understood_by_hand(self):
        layer = {"HT901": rec("KU-RO 5 / PO-TO-KU-RO 3 / KI-RO 1 / PA-I-TO GRA 2 / NI 1 / *21F 1 / *131B 2 / DA-RE 4 / "
                              "GRA 2"), "KHWc1": rec("*411-VS", "Roundel", "Khania"),
                 **{f"HTWa{i}": rec(t, "Nodule") for i, t in enumerate(self.m.SIX)}}
        # the class part: NI, *21F, *131B, *411-VS, the six and two more
        line = {"numerals": [9], "read": [6], "assigned_to_a_class": [12], "plain_words_in_an_entry": [1],
                "plain_words_elsewhere": [0], "opaque": [3]}
        r572 = {"everything_written": 31}
        was = {"shares": {"everything_written": line}, "function_tier": {
            "plain_words": {"types": 1, "types_ever_in_an_entry": 1}, "r572": r572}}
        run = lambda: self.m.with_rule(self.m, "report", lambda rel: was, lambda: self.m.understood(
            layer, self.r490, 6, self.m.Signs(layer, self.r490)))
        got = run()
        self.assertEqual({k: v[0] for k, v in got["parts"].items()}, {
            "numbers": 9, "goods_and_people": 6, "words_for_totals": 2, "places": 1, "read_by_habit": 1,
            "six_signs_on_sealings": 6, "kind_suggested": 2, "words_not_read": 1, "nothing_known": 3})
        self.assertEqual((got["can_be_followed"], got["numbers_among_them_pct"], got["read_by_habit"]),
                         ([17, 55], 53, {"KI-RO": 1}))
        self.assertEqual(got["signs_for_goods_and_people"], {"read": 2, "figs": 1, "animals": 1,
                                                             "wine_and_olives_by_number": 1, "vessels": 1})
        line["opaque"] = [4]
        with self.assertRaisesRegex(SystemExit, "not the whole"):
            run()
        line["opaque"], line["read"], r572["everything_written"] = [3], [7], 32
        with self.assertRaisesRegex(SystemExit, "not R747's"):
            run()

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
        self.assertEqual(got["roundels_by_what_stands_on_them"], {"goods": 1, "man": 1, "other": 2, "vessel": 1})

    def test_the_fraction_signs_by_hand(self):
        j, e = self.m.J_SIGN, "\U00010743"
        layer = {"A": rec("1", words=[j]), "B": rec("1", site="Khania", words=[j + e]),
                 "C": rec("1", words=["\U00010756"]), "D": rec("1", site="Zakros", words=["\U00010740"])}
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
        self.assertLess(len(body(self.paper).split()), 3600)         # the table with it
        for words in ("Which language this is remains unknown.", "No specialist has checked this paper.",
                      "an AI system made by Anthropic", "D. Bourdeau saw this before us (2026)", "as others have shown",
                      "he found, Linear A has five times", "that reviewer was a separate run of the same AI system"):
            self.assertIn(words.lower(), flat(self.paper).lower())
        self.assertIsNone(re.search(r"\b(corrected in place|withdrawn by R|see the preface)\b", self.paper))


if __name__ == "__main__":
    unittest.main()
