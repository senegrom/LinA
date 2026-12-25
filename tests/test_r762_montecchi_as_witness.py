"""B. Montecchi's book of 2019 as a witness (R762): the registers are sound, the readings go into the text as they
should, the report is made again, and the documents have its numbers."""
import importlib.util
import json
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "analysis/r762_montecchi_as_witness.py"
COLLECTIVE = {"Haghia Triada, all tablets", "Haghia Triada, all hanging nodules", "all roundels", "all noduli"}
PAGES = re.compile(r"\d+(-\d+)?( n\. \d+)?(; \d+(-\d+)?( n\. \d+)?)*")


def load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


def pages(cell: str) -> set:
    return {p for a, b in re.findall(r"(\d+)(?:-(\d+))?", re.sub(r"n\. \d+", "", cell))
            for p in range(int(a), int(b or a) + 1)}


def change(documents: str, was: str, now: str, times: int = 1) -> dict:
    return {"documents": documents, "was": was, "now": now, "times": str(times)}


class Registers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("test_r762_registers", SCRIPT)
        cls.corpus = json.loads((ROOT / "data/corpus_current/linear_a_current.json").read_text(encoding="utf-8"))
        cls.tables = {n: cls.m.table(n) for n in ("readings", "purposes", "groups", "applied")}

    def test_every_document_stands_in_the_corpus_or_is_marked(self):
        for name, rows in self.tables.items():
            for r in rows:
                for d in self.m.names(r.get("document") or r["documents"]):
                    self.assertTrue(d in self.corpus or d in COLLECTIVE and name in ("readings", "purposes")
                                    or d.startswith("not in the corpus: "), (name, d))

    def test_every_row_has_a_page(self):
        for name, rows in self.tables.items():
            self.assertGreater(len(rows), 60, name)
            for r in rows:
                self.assertRegex(r["page"], re.compile(f"^{PAGES.pattern}$"), (name, r))
                self.assertTrue(pages(r["page"]) <= set(range(1, 432)), (name, r["page"]))
                self.assertFalse([k for k, v in r.items() if v is None or v != v.strip()], (name, r))

    def test_the_classes_mean_what_the_head_says(self):
        for r in self.tables["readings"]:
            self.assertIn(r["class"], self.m.CLASSES)
            self.assertIn(r["agrees_with_the_edition"], ("yes", "no", "open", "not looked up"))
            if r["class"] == "A":
                self.assertEqual(r["agrees_with_the_edition"], "yes", r)
            if r["class"] == "B":
                self.assertEqual(r["basis"], "autopsy", r)
            if r["class"] == "C":
                self.assertNotEqual(r["basis"], "autopsy", r)
        self.assertEqual({r["direction"] for r in self.tables["purposes"]},
                         {"in", "out", "owed or missing", "stock", "neither", "open"})

    def test_what_is_put_into_the_text_rests_on_a_row_of_the_register(self):
        rows = {}
        for r in self.tables["readings"]:
            for d in self.m.names(r["document"]):
                rows.setdefault((d, r["class"]), set()).update(pages(r["page"]))
        for r in self.tables["applied"]:
            for d in self.m.names(r["documents"]):
                self.assertTrue(rows.get((d, r["class"]), set()) & pages(r["page"]), (d, r["was"]))


class SmallCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("test_r762_small", SCRIPT)
        lost = cls.m.LOST
        cls.corpus = {
            "A1": {"transliteratedWords": ["WA", "¹⁄₄", "\n", "KA", "14", "¹⁄₂", "\n", "TE", "5"], "context": "MMII",
                   "words": ["𐘳", "𐝃", "\n", "𐘾", lost + "𐄐𐄊", "𐝆", "\n", "𐘃", "𐄋" + lost]},
            "B2": {"transliteratedWords": ["CYP", "KU"], "words": ["𐙋", "𐘂" + lost], "context": ""}}

    def test_numerals(self):
        self.assertEqual([self.m.number_glyphs(n) for n in (5, 11, 355, 1070)], ["𐄋", "𐄐𐄇", "𐄛𐄔𐄋", "𐄢𐄖"])
        self.assertEqual(self.m.amount([self.m.number_glyphs(1070), "𐝕", "𐝓"]),
                         Counter({"": 1070, "J": 1, "E": 1, "D": 2}))
        self.assertEqual(self.m.said(Counter({"": 159, "J": 4, "E": 1, "F": 1, "H": 1})), "161 3/8 + H")
        self.assertEqual((self.m.said(Counter({"X": 2})), self.m.said(Counter({"J": 1}))), ("0 + 2X", "1/2"))

    def test_a_reading_takes_the_place_of_the_tokens(self):
        put = lambda *rows: self.m.put_in(self.corpus, rows)
        got = put(change("A1", "14 | ¹⁄₂", "11 | / | CYP | ¹⁄₂"))["A1"]
        self.assertEqual(got["transliteratedWords"][3:9], ["KA", "11", "\n", "CYP", "¹⁄₂", "\n"])
        # the numeral is written anew, the break beside the old one stays, CYP gets the glyph that it has elsewhere
        self.assertEqual(got["words"][4:8], ["𐄐𐄇" + self.m.LOST, "\n", "𐙋", "𐝆"])
        self.assertEqual(self.corpus["A1"]["transliteratedWords"][4], "14")               # the corpus stays as it is
        got = put(change("A1", "WA", "TELA"), change("A1", "TE", "(nothing)"))["A1"]
        self.assertEqual((got["words"][0], got["transliteratedWords"][-2:]), ("𐘳", ["\n", "5"]))
        for now in ("TE | 6", "TE | 6*"):                         # a break of the old last token, or one that is new
            got = put(change("A1", "TE | 5", now))["A1"]
            self.assertEqual((got["transliteratedWords"][-1], got["words"][-1]), ("6", "𐄌" + self.m.LOST))
        self.assertEqual(put(change("A1", "/", "TE | /", 2))["A1"]["transliteratedWords"].count("TE"), 3)
        self.assertEqual(put(change("A1", "WA | ¹⁄₄", "KU | ¹⁄₄"))["A1"]["words"][:2], ["?", "𐝃"])  # KU is broken in B2
        self.assertEqual(list(put(change("B2", "CYP | KU", "(no record)"))), ["A1"])
        self.assertEqual(put(change("A1", "context: MMII", "context: LMIB"))["A1"]["context"], "LMIB")

    def test_a_reading_that_does_not_fit_the_text_is_refused(self):
        for row in (change("A1", "SI", "SU"), change("A1", "\N{SUPERSCRIPT ONE}⁄₂", "3", 2),
                    change("B2", "context: LMIB", "context: MMII")):
            with self.assertRaises(SystemExit):
                self.m.put_in(self.corpus, [row])

    def test_sums_of_rows(self):
        x = self.corpus["A1"]
        self.assertEqual(self.m.said(self.m.added(x, lambda first, ts: True)), "19 3/4")
        self.assertEqual(self.m.said(self.m.added(x, lambda first, ts: first == "KA")), "14 1/2")

    def test_the_buildings(self):
        some = ("HT9a", "HT9b", "HT42+59", "HT113ter", "HT154a", "HT154b", "HTWa1001", "KH7a")
        self.assertEqual(list(map(self.m.tablet, some)), ["9", "9", "42+59", "113ter", "HT154a", None, None, None])
        self.assertEqual([self.m.building(x) for x in ("9", "84", "85", "113ter", "HT154a")],
                         ["villa"] * 2 + ["casa del lebete"] * 3)

    def test_the_exact_test(self):
        self.assertAlmostEqual(self.m.fisher(0, 2, 2, 2), 1 / 3)          # of the six splits the two extreme ones
        self.assertAlmostEqual(self.m.fisher(1, 2, 1, 2), 1.0)


class TheReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("test_r762_report", SCRIPT)
        cls.old = json.loads(cls.m.OUT_JSON.read_text(encoding="utf-8"))
        cls.new = json.loads(json.dumps(cls.m.build(), ensure_ascii=False))

    def test_made_again(self):
        self.assertEqual(self.new, self.old)
        self.assertEqual(self.m.OUT_RESULTS.read_text(encoding="utf-8"), self.m.text(self.new))

    def test_the_corpus_as_it_is_gives_the_papers_numbers(self):
        paper = json.loads((ROOT / "reports/r750/short_paper_numbers.json").read_text(encoding="utf-8"))[
            "on_the_version_before"]                                   # the paper counts on a newer version since R764
        n, now = self.new, self.new["all_at_once"]["now"]
        self.assertEqual(now["totals"], [paper["totals"]["agree_with_the_list"], paper["totals"]["with_a_list"]])
        self.assertEqual(now["what_can_be_followed"][:2], [paper["understood"]["can_be_followed"][0],
                                                          paper["understood"]["everything_written"]])
        self.assertEqual(n["vowels_at_the_beginning"]["now"], paper["vowels_first"]["all"]["vowels"])
        self.assertEqual(n["words_of_account"]["now"]["haghia_triada"], paper["offices"]["haghia_triada"])
        kinds = paper["sealings"]["roundels_by_what_stands_on_them"]
        every = sum(kinds.values())
        self.assertEqual(n["cloth"]["now"]["roundels_with_goods"], [every - kinds["other"], every])
        self.assertEqual(now["signs_for_goods"]["roundels"], [every - kinds["other"], every])
        self.assertEqual(now["signs_for_goods"]["rows"], n["cloth"]["now"]["with_a_known_sign"])

    def test_the_main_results_stay(self):
        now, book = (self.new["all_at_once"][k] for k in ("now", "with_all_readings_of_the_book"))
        share = lambda x, *k: x[k[0]][0] / x[k[0]][1] if len(k) == 1 else x[k[0]][k[1]][0] / x[k[0]][k[1]][1]
        for key in (("what_can_be_followed",), ("word_before_goods",), ("words_of_account", "haghia_triada"),
                    ("words_of_account", "elsewhere"), ("fractions", "measured_goods"), ("vowels_first", "vowels")):
            self.assertLess(abs(share(now, *key) - share(book, *key)), 0.02, key)
        self.assertEqual(now["pairs_of_tablets_with_three_words"], book["pairs_of_tablets_with_three_words"])

    def test_the_documents_have_the_numbers(self):
        d, of = self.new, lambda x: f"{x[0]:,} of {x[1]:,}"
        section = re.search(r"## 56\. (.*?)(?=## 57\. |$)", flat("docs/REEVALUATION_2026_09.md"), re.S)[1]
        census, people, cloth = d["census"], d["people_and_animals"], d["cloth"]
        loom = cloth["with_the_loom_sign"]
        lists, alike = d["sums"]["lists_under_ku_ro [agree, exactly, all]"], d["words_written_alike"]
        whole, full = census["by_class"], census["printed_in_full_without_ht53"]
        book, house = d["all_at_once"]["with_all_readings_of_the_book"], d["the_two_buildings"]
        both = lambda w: f"{w} {house[w]['villa']} and {house[w]['casa del lebete']}"
        for s in (f"{census['readings']} readings", *(f"| {n} |" for n in whole.values()),
                  f"{full['signs_words_and_numbers']} signs, words and numbers",
                  f"{sum(full['read_otherwise'].values())} places",
                  *(of(x["people_and_animals"]) for x in people.values()),
                  *(of(x["signs_for_goods"]["rows"]) for x in (d["all_at_once"]["now"], book)), of(loom["cloth"]),
                  f"| {of(cloth['now']['roundels_with_goods'])} | {of(book['signs_for_goods']['roundels'])} |",
                  *map(of, list(d["vowels_at_the_beginning"].values())[:3]),
                  *(f"{x[0]} of {x[2]}" for x in lists.values()),
                  of(d["words_of_account"]["with_ku_ro_on_ht53"]["haghia_triada"]),
                  f"12 (p = {alike['with SA-MA-DA for SA-MA-RO']['p']})", of(book["what_can_be_followed"]),
                  of(book["word_before_goods"]), of(book["fractions"]["measured_goods"]),
                  d["sums"]["HT 93, all entries of the front, and the number on the back"][0],
                  d["sums"]["HT 123, the entries under KI-RO, and the KI-RO at the foot"]["book"][0],
                  *map(both, ("KU-RO", "SA-RA₂", "TE"))):
            self.assertIn(s, section)


if __name__ == "__main__":
    unittest.main()
