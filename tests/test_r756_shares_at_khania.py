"""R756: the places with a count and an amount below it, and the shares of one, by hand on made-up tablets, and the
committed report made again (analysis/r756_shares_at_khania.py)."""
import importlib.util
import json
import random
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r756_shares_at_khania.py"
REPORT = ROOT / "reports" / "r756" / "shares_at_khania.json"
RESULTS = ROOT / "analysis" / "r756_shares_at_khania_results.txt"
LOST = "\U0001076b"
GLYPH = {"J": "\U00010746", "E": "\U00010743", "B": "\U00010741", "K": "\U00010747", "L2": "\U00010749",
         "L6": "\U0001074c", "JE": "\U00010755"}


def tablet(text: str, site="Khania", support="Tablet") -> dict:
    """A record from rows by '/'. A fraction is written with its signs in <>, a lost sign as #."""
    tokens, words = [], []
    for row in text.split("/"):
        for t in row.split():
            if t.startswith("<"):
                glyphs = "".join(GLYPH.get(s, LOST) for s in t.strip("<>").split(","))
                tokens.append("fraction")
                words.append(glyphs)
            else:
                tokens.append(t.replace("#", LOST))
                words.append(t.replace("#", LOST))
        tokens.append("\n")
        words.append("\n")
    return {"transliteratedWords": tokens[:-1], "words": words[:-1], "site": site, "support": support}


class SharesAtKhania(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r756", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)

    def places(self, *texts) -> list:
        return self.m.places({f"T{i}": tablet(t) for i, t in enumerate(texts)})

    # ------------------------------------------------------------------------------------------------- the places
    def test_the_places(self):
        got = self.places("KA-RA VIR+KA 10 / CYP+D <J> / *306 4 / CYP <B> / SU 3 / CYP 1 <JE,L2> / NI 2 / *306 1 / "
                          "SI+CYP <K>")
        self.assertEqual([(p["counted"], p["count"], p["goods"], p["whole"], p["signs"], p["lost"]) for p in got], [
            ("KA-RA VIR+KA", 10, "CYP+D", 0, ("J",), False), ("*306", 4, "CYP", 0, ("B",), False),
            ("SU", 3, "CYP", 1, ("J", "E", "L2"), False), ("*306", 1, "SI+CYP", 0, ("K",), False)])

    def test_what_is_no_place(self):
        for text in ("*306 4 / DA-RE CYP <B>",               # the amount has a word of its own
                     "CYP 4 / NI <B>",                       # the count is an amount itself
                     "*306 <J> / CYP <B>",                   # no whole number
                     "*306 4 / SA-RA / CYP <B>",             # not in the next row
                     "KU-RO 4 / CYP <B>", "*306 4 / CYP", "*306 4 / *334 2"):
            self.assertEqual(self.places(text), [], text)
        self.assertEqual(self.m.places({"N": tablet("*306 4 / CYP <B>", support="Nodule")}), [])
        # a total counts what others have counted; KI-RO is no total
        self.assertEqual([(p["counted"], p["count"]) for p in self.places("KI-RO 4 / CYP <B>")], [("KI-RO", 4)])

    def test_what_is_broken(self):
        for text in ("*306 # 4 / CYP <B>", "*306 4 # / CYP <B>", "*306 4 / CYP <B,#>", "*306 4 / CYP # <B>"):
            self.assertEqual([p["lost"] for p in self.places(text)], [True], text)
        self.assertEqual([p["lost"] for p in self.places("# *306 4 / CYP <B>")], [False])        # not beside the number

    # ------------------------------------------------------------------------------------------------- the shares
    def test_the_shares(self):
        self.assertEqual(self.m.largest([10, 4, 2, 1, 2], [F(1, 2), F(1, 5), F(1, 2), F(1, 20), F(1, 3)]), 3)
        self.assertEqual(self.m.largest([], []), 0)
        some = self.places("VIR+KA 10 / CYP <J> / *306 4 / CYP <B> / SU 3 / CYP <K,L2> / SI 1 / CYP 7")
        got = self.m.shares(some)
        self.assertEqual(list(got), ["1/20", "7"])
        self.assertEqual(got["1/20"][2], "T0: 3 SU, K L2")

    def test_the_counts_dealt_anew(self):
        # two places: the shares agree as they stand, and never the other way round
        got = self.m.counts_dealt_anew(self.places("SU 4 / CYP 2 / SI 2 / CYP 1"), random.Random(1), 4000)
        self.assertEqual((got["places"], got["largest"], got["dealt_anew"]), (2, 2, 1.5))
        self.assertTrue(0.45 < got["p"] < 0.55)

    def test_like_entries_once(self):
        layer = {"KH7a": tablet("VIR+KA 10 / CYP <J>"), "KH4": tablet("*306 4 / CYP <B>"),
                 "KH11": tablet("*306 4 / CYP+E <B> / *306 4 / CYP <K>"), "KH70": tablet("SI 1 / CYP <B>")}
        self.assertEqual([p["tablet"] for p in self.m.once(self.m.places(layer))], ["KH4", "KH11", "KH70"])

    def test_the_rest_of_the_share(self):
        some = self.places("SU 3 / CYP <K,L2> / *336 2 / CYP <K> # / *306 4 / CYP <B> / SI 9 / CYP <E,L6>",
                           "VIR+KA 10 / CYP <J> / VIR+KA 24 / CYP 1 <B> / SI 14 / CYP <B>")
        self.assertEqual(self.m.rest_of_the_share(some), [
            ["T0", 3, "K L2", "K + L2", "3/20"], ["T0", 4, "B", "B", "1/5"], ["T0", 9, "E L6", "L6", "1/5"],
            ["T1", 24, "B", "B", "1/5"]])                            # KH 14's K is broken; 14/20 is more than a half

    # ------------------------------------------------------------------------------------------------- the corpus
    def test_a_fresh_run_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(json.loads(json.dumps(self.m.build())), report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(report)) + "\n")

    def test_the_sentences_of_the_documents(self):
        r = json.loads(REPORT.read_text(encoding="utf-8"))["current"]
        self.assertEqual((r["all"]["places"], r["all"]["largest"], r["khania"]["places"]), (47, 6, 20))
        self.assertEqual([x.split(",")[0] for x in r["shares"]["1/20"]], [
            "KH4: 4 *306", "KH7a: 10 E-NA-SI \U00010101 VIR+*313b", "KH7a: 4 QA-TI-KI VIR+*313b", "KH11: 3 SU",
            "KH11: 4 *306", "KH14: 2 *336"])
        self.assertTrue(0.02 < r["all"]["p"] < 0.04 < r["all_whole"]["p"] < 0.08)
        self.assertEqual((r["khania_once"]["places"], r["khania_once"]["largest"]), (12, 3))
        self.assertGreater(r["khania_once"]["p"], 0.1)
        self.assertEqual([x[3:] for x in r["rest_of_the_share"]], [["B", "1/5"], ["K + L2", "3/20"], ["B", "1/5"],
                                                                   ["K + L2", "1/20"]])


if __name__ == "__main__":
    unittest.main()
