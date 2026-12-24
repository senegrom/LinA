"""R755: what a fraction says of a row without a sign for goods, by hand on made-up tablets, and the committed report
made again (analysis/r755_counted_or_measured.py)."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r755_counted_or_measured.py"
REPORT = ROOT / "reports" / "r755" / "counted_or_measured.json"
RESULTS = ROOT / "analysis" / "r755_counted_or_measured_results.txt"


class CountedOrMeasured(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r755", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.r750 = cls.m._load("t755_r750", "analysis/r750_short_paper_numbers.py")
        cls.r490 = cls.r750.r747._load("t755_r490", "analysis/r490_decipherment_scorecard.py")
        cls.layer = cls.r750.prepared(json.loads(cls.r750.r747.CURRENT.read_text(encoding="utf-8")), cls.r490)
        cls.signs = cls.r750.Signs(cls.layer, cls.r490)

    def table(self, text: str, support="Tablet") -> list:
        tokens = [t for row in text.split("/") for t in (*row.split(), "\n")][:-1]
        return self.m.table({"X": {"transliteratedWords": tokens, "words": tokens, "support": support}}, self.r490,
                            self.r750, self.signs)

    def test_a_fresh_run_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(json.loads(json.dumps(self.m.build())), report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(report)) + "\n")
        # the rows are those of the paper's sentence "in about four of ten rows"
        paper = report["by_r750"]
        self.assertEqual(report["rows"], paper["rows_with_a_number"])
        self.assertEqual(report["with_a_known_sign"], paper["a_known_sign_in_the_row"] + paper["in_the_heading_alone"])
        # the sentences of the documents
        known, left = report["known_case"], report["rest"]
        self.assertEqual((known["MEASURED"]["with_a_fraction"], known["COUNTED"]["with_a_fraction"]), (172, 4))
        self.assertEqual((left["rows"], left["with_a_fraction"], left["of_these_could_be_counted"]), (861, 196, 36))
        self.assertEqual(left["within_the_limits_of_the_rate"], [10, 90])
        several = report["with_people"]
        self.assertEqual((len(several), sum(bool(x["elsewhere"]) for x in several.values())), (16, 7))
        self.assertEqual(max(n for x in several.values() for _, n, _ in x["people"]), 82)
        self.assertEqual(sum(all(where == "heading" for *_, where in x["people"]) for x in several.values()), 9)

    def test_the_kinds(self):
        kind = self.m.kind_of
        self.assertEqual([kind(s) for s in ("VIR+KA", "*21F", "*22M+X", "TELA+KU")],
                         [("COUNTED", "people"), ("COUNTED", "animals"), ("COUNTED", "animals"), ("COUNTED", "cloth")])
        self.assertEqual([kind(s)[1] for s in ("GRA", "OLE+DI", "VINb", "*131B", "NI", "OLIV", "CYP+E")],
                         ["grain", "oil", "wine", "wine", "figs", "olives", "spices"])
        self.assertEqual([kind(s)[0] for s in ("*415-VS-SU-PU", "NIX", "GRAIN", "*304", "DA-RE")], ["OTHER"] * 5)
        # goods in a later place of a compound, the first that is one
        self.assertEqual([kind(s)[1] for s in ("I+GRA+PA", "SA+VIN", "*348+CYP", "*306+VIR+*307", "QI", "AU", "MU")],
                         ["grain", "wine", "spices", "people", "animals", "animals", "animals"])

    def test_the_fractions(self):
        has = self.m.has_a_fraction
        for row in (["GRA", "5", "¹⁄₂"], ["¹⁄₁₆"], ["≈ ¹⁄₆"], ["5", "\U00010753"], ["2", "double mina"], ["1/2"], ["⅝"],
                    ["13/20"], ["1", ".3"]):
            self.assertTrue(has(row), row)
        for row in (["GRA", "5"], ["SA-RA₂", "5"], ["PA₃-NI", "12"], ["*304", "3"]):
            self.assertFalse(has(row), row)

    def test_the_rows(self):
        got = self.table("A-DU / VIR+KA / KA-RA 5 / TA-NA GRA 3 ¹⁄₂ / DI-DE 1 / KU-RO 9 ¹⁄₂ / DU-RA 2 ¹⁄₂ / — / "
                         "SA-RU 1")
        # the grain ends the heading; so would the total and the ruled line, each of which opens a new list
        none = lambda part, fraction: (part, None, "", fraction)
        self.assertEqual([r[1:] for r in got], [(0, "COUNTED", "people", False), (0, "MEASURED", "grain", True),
                                                none(0, False), none(1, True), none(2, False)])
        for total in ("KU-RO", "PO-TO-KU-RO"):
            self.assertEqual([r[1:3] for r in self.table(f"VIR+KA / KA-RA 5 / {total} 5 / VIR+KA / DI-DE 2")],
                             [(0, "COUNTED"), (1, "COUNTED")], total)
        # a heading that names nothing known takes the last one away, as in R750
        self.assertEqual([r[2] for r in self.table("VIR+KA / KA-RA 5 / A-DU / TA-NA 3")], ["COUNTED", None])
        self.assertEqual(self.table("KA-RA 5", support="Nodule"), [])

    def test_the_words_with_people(self):
        def rec(text, support="Tablet"):
            tokens = [t for row in text.split("/") for t in (*row.split(), "\n")][:-1]
            return {"transliteratedWords": tokens, "words": tokens, "support": support}
        layer = {"A": rec("A-DU VIR+KA / KA-RA 5 / TA-NA 1 / DI-DE GRA 7 / KU-RO 13"),
                 "B": rec("KA-RA GRA 2 / DA-RE VIR+KA 3"), "C": rec("A-DU VIR+KA 20 / DU-RA 2 ¹⁄₂ / SA-MA 4"),
                 "D": rec("DA-RE VIR+KA 9", support="Nodule")}
        r527 = self.m._load("t755_r527", "analysis/r527_arithmetic_error_typology.py")
        got = self.m.with_people(layer, self.r490, self.r750, self.signs, r527)
        # TA-NA has one, DI-DE grain, DU-RA a fraction and no heading; SA-MA stands under no heading either
        self.assertEqual(got, {"DA-RE": {"people": [["B", 3, "row"]], "elsewhere": []},
                               "KA-RA": {"people": [["A", 5, "heading"]], "elsewhere": ["B"]}})

    def test_the_limits_of_a_rate(self):
        low, high = self.m.limits(4, 95)                       # as tables give them: 1.2% and 10.4%
        self.assertAlmostEqual(low, 0.0116, places=3)
        self.assertAlmostEqual(high, 0.1043, places=3)
        self.assertEqual((self.m.limits(0, 10)[0], self.m.limits(10, 10)[1]), (0.0, 1.0))
        self.assertAlmostEqual(self.m.limits(0, 10)[1], 0.3085, places=3)

    def test_the_rest(self):
        rows = [("A", 0, "COUNTED", "people", False)] * 9 + [("A", 0, "COUNTED", "people", True)] + [
            ("B", 0, "MEASURED", "oil", True), ("C", 0, None, "", True), ("C", 0, None, "", False),
            ("C", 1, None, "", False), ("D", 0, None, "", False)] + [("E", 0, None, "", False)] * 6
        known = self.m.known_case(rows)
        self.assertEqual((known["COUNTED"]["rows"], known["COUNTED"]["with_a_fraction"]), (10, 1))
        self.assertEqual(known["MEASURED"]["goods"]["oil"], [1, 1])
        self.assertEqual(self.m.rest(rows, known), {
            "rows": 10, "with_a_fraction": 1, "of_these_could_be_counted": 1, "within_the_limits_of_the_rate": [0, 4],
            "rows_in_one_list_with_a_fraction": 2,
            "lists": 4, "lists_with_a_fraction": 1})


if __name__ == "__main__":
    unittest.main()
