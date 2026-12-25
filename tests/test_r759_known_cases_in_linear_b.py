"""Five questions tried on Linear B (R759): the counts on small tables, the report made again, the text's numbers."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load():
    spec = importlib.util.spec_from_file_location("test_r759", ROOT / "analysis/r759_known_cases_in_linear_b.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["test_r759"] = mod
    spec.loader.exec_module(mod)
    return mod


def row(archive: str, step: int, between: str, what: str, formula: str = "") -> dict:
    return {"archive": archive, "step": str(step), "between": between, "what_it_counts": what, "formula": formula}


class SmallTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()

    def test_rows_without_a_sign(self):
        got = self.m.reach([row("KN", 1, "nothing", "goes on"), row("KN", 1, "nothing", "another sort", "yes"),
                            row("PY", 2, "nothing", "another thing, no word says so"),
                            row("PY", 3, "nothing", "not clear"), row("TH", 1, "blank+heading", "goes on")])
        self.assertEqual((got["rows_directly_below"], got["without_the_formula"]), (4, 3))
        self.assertEqual((got["the_good_goes_on"], got["after_a_heading"]), ([1, 2], [1, 1]))
        self.assertEqual((got["by_archive"]["Knossos"], got["by_step"]["further down"]), ([1, 1], [0, 0]))

    def test_a_line_between_small_and_large(self):
        case = lambda way, x: {"direction": way, "median": str(x)}
        got = self.m.by_a_line([case("in", 9), case("in", 5), case("in", 1), case("out", 2), case("out", 1)], "median",
                               lambda x: x > 2.45, sets=200)
        self.assertEqual(got["right_in_and_out"], [2, 3, 2, 2])
        self.assertEqual((got["right_share"], got["area"]), (0.83, 0.75))       # 4 pairs of 6, and one that is even
        far = self.m.by_a_line([case("in", x) for x in range(10, 18)] + [case("out", x) for x in range(8)], "median",
                               lambda x: x > 9, sets=2000)
        self.assertLess(far["p"], 0.01)

    def test_lists_of_ones(self):
        x = lambda one, kind, persons, others: {"archive": "KN", "list_of_ones": one, "kind_of_two_thirds": kind,
                                                "persons": str(persons), "other_kinds": str(others)}
        got = self.m.ones([x("yes", "persons", 6, 1), x("yes", "places", 0, 5), x("", "persons", 5, 0),
                           x("", "trades", 1, 7)])
        self.assertEqual((got["lists_of_ones"], got["of_these_name_persons"], got["their_words"]), (2, 1, [6, 12]))
        self.assertEqual([got["lists_of_persons_that_are_lists_of_ones"], got["other_lists_that_are"]],
                         [[1, 2], [1, 2]])

    def test_what_stands_first(self):
        x = lambda foods, whole="yes": {"archive": "KN", "beginning_whole": whole, "foods_in_order": foods}
        got = self.m.foods([x("HORD NI"), x("HORD VIN"), x("HORD NI OLE"), x("NI HORD", ""), x("NI CYP")])
        self.assertEqual(got["a_grain_first"], {"HORD at Knossos": [3, 3]})
        self.assertEqual((got["beginning_whole"], got["cyperus_first"]), (4, [0, 1]))


class TheReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()
        cls.d = json.loads(json.dumps(cls.m.build()))

    def test_made_again(self):
        self.assertEqual(self.d, json.loads(self.m.OUT_JSON.read_text(encoding="utf-8")))
        self.assertEqual(self.m.text(self.d), self.m.OUT_RESULTS.read_text(encoding="utf-8"))

    def test_the_line_that_holds_at_knossos_does_not_hold_at_pylos(self):
        size = self.d["directions"]["large_amounts_came_in"]
        self.assertLess(size["Knossos"]["p"], 0.01)
        self.assertGreater(size["Pylos"]["p"], 0.1)

    def test_the_documents_have_the_numbers(self):
        text = " ".join((ROOT / "docs/REEVALUATION_2026_09.md").read_text(encoding="utf-8").split())
        section = text[text.index("## 55. "):]
        r, a, o = self.d["reach"], self.d["directions"], self.d["lists_of_ones"]
        right = a["large_amounts_came_in"]["Pylos"]["right_in_and_out"]
        for words in ("{} of {}".format(*r["the_good_goes_on"]), "{} of {}".format(*o["their_words"]),
                      "{} of {}".format(*r["after_a_heading"]), "{} of the {}".format(right[0], right[1]),
                      "{} of the {}".format(right[2], right[3]),
                      "{} of {}".format(*a["a_rest_is_written"]["came_in"]), f"{o['of_these_name_persons']} of the "
                      f"{o['lists_of_ones']}"):
            self.assertIn(words, section)


if __name__ == "__main__":
    unittest.main()
