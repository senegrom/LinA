"""R753: the counts of the registered search for totals without the word KU-RO, on made-up tablets, and the committed
report made again (analysis/r753_totals_without_the_word.py)."""
import importlib.util
import json
import random
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r753_totals_without_the_word.py"
REPORT = ROOT / "reports" / "r753" / "totals_without_the_word.json"
RESULTS = ROOT / "analysis" / "r753_totals_without_the_word_results.txt"
LOST = "\U0001076b"


def tablet(text: str, support="Tablet", site="Haghia Triada", glyphs=None) -> dict:
    """A record from rows parted by '/'; every token stands for itself among the glyphs unless `glyphs` says else."""
    tokens = [t for row in text.split("/") for t in (*row.split(), "\n")][:-1]
    return {"transliteratedWords": tokens, "words": [(glyphs or {}).get(t, t) for t in tokens], "support": support,
            "site": site}


class TotalsWithoutTheWord(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r753", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.r527 = cls.m._load("t753_r527", "analysis/r527_arithmetic_error_typology.py")

    def lists(self, *tablets, joined=False, masked=False, **named):
        layer = {**{f"T{i}": t for i, t in enumerate(tablets)}, **named}
        return self.m.lists(self.m.faces(layer, self.r527, joined), masked)

    def whole(self, x):
        return [n / self.m.ONE for n in x["numbers"]]

    # ------------------------------------------------------------------------------------------------- the lists
    def test_a_plain_list(self):
        plain, closed = self.lists(tablet("A-DU \U00010101 / GRA 10 / KA-RA 4 / SA-RA / TA-NA 5 ¹⁄₂ / RI ¹⁄₂"))
        self.assertEqual((len(plain), closed), (1, []))
        self.assertEqual(self.whole(plain[0]), [10, 4, 5.5, 0.5])
        # a row without a number belongs to the number that follows it
        self.assertEqual(plain[0]["words"], [["A-DU", "GRA"], ["KA-RA"], ["SA-RA", "TA-NA"], ["RI"]])

    def test_where_a_list_ends(self):
        text = "KA-RA 4 / TA-NA 5 / RI-JA 1 / KU-RO 10 / SA-RA 2 / — / DI-DE 3 / DU-RI 1 / DU-RE 2"
        plain, closed = self.lists(tablet(text))
        # the list that KU-RO closes is not one without the word; SA-RA's has one number only
        self.assertEqual([self.whole(x) for x in plain], [[3, 1, 2]])
        self.assertEqual([self.whole(x) for x in closed], [[4, 5, 1, 10]])
        self.assertEqual(closed[0]["words"][-1], ["KU-RO"])
        grand = self.lists(tablet("KA-RA 4 / TA-NA 5 / PO-TO-KU-RO 9"))
        self.assertEqual([self.whole(x) for x in grand[1]], [[4, 5, 9]])
        # with the word taken for any other the ruled line alone ends a list
        masked = self.lists(tablet(text), masked=True)
        self.assertEqual([self.whole(x) for x in masked[0]], [[4, 5, 1, 10, 2], [3, 1, 2]])

    def test_what_is_not_whole(self):
        whole = "KA-RA 4 / TA-NA 5 / RI-JA 1"
        self.assertEqual(len(self.lists(tablet(whole))[0]), 1)
        for text in (whole.replace("5", "5 " + LOST), whole.replace("5", LOST + " 5"), whole + " / " + LOST,
                     whole.replace("5", "5 GRA 7"), "KA-RA 4 / TA-NA 5", whole + " / GRA " + LOST, whole + " / GRA[",
                     whole + " / GRA \U00010753", whole.replace("5", "5 \U00010746\U00010741"),
                     whole + " / " + LOST + " \U00010101", "KA-RA 4 / TA-NA[ 5 / RI-JA 1",
                     "KA-RA 4 / TA-NA 5 ]RI / RI-JA 1"):
            self.assertEqual(self.lists(tablet(text))[0], [], text)
        # a loss that shows in the glyphs only: inside a number, or at the end of a row without a number
        self.assertEqual(self.lists(tablet(whole, glyphs={"5": "\U0001010b" + LOST}))[0], [])
        self.assertEqual(self.lists(tablet(whole + " / SA-RU", glyphs={"SA-RU": "S" + LOST}))[0], [])
        self.assertEqual(self.lists(tablet(whole, glyphs={"TA-NA": "T" + LOST}))[0], [])
        # one at the far side of a word does not matter, nor an illegible sign, nor one that begins a row without number
        self.assertEqual(len(self.lists(tablet(whole, glyphs={"TA-NA": LOST + "T"}))[0]), 1)
        self.assertEqual(len(self.lists(tablet(whole.replace("TA-NA", "TA-[?]"), glyphs={"TA-[?]": "T" + LOST}))[0]), 1)
        self.assertEqual(len(self.lists(tablet(whole + " / SA-RU", glyphs={"SA-RU": LOST + "S"}))[0]), 1)
        self.assertEqual(self.lists(tablet(whole, support="Nodule"))[0], [])
        # a total that is not whole closes its list all the same, and the list does not count as one without the word
        self.assertEqual(self.lists(tablet(whole + " / KU-RO 10 " + LOST)), ([], []))
        self.assertEqual(self.lists(tablet(whole + " / KU-RO")), ([], []))

    def test_the_faces(self):
        faces = {"X1a": tablet("GRA 10 / KA-RA 4 / TA-NA 5"), "X1b": tablet("RI-JA 1 / DI 2 / DA 3"),
                 "X2a": tablet("KA 1 / KI 1 / KU 1"),
                 # the total of the next face may be the total of the last list of this one, not of the one before it
                 "X3a": tablet("KA 7 / KI 5 / KU 2 / — / KA 5 / KI 1 / KU 1"), "X3b": tablet("KU-RO 7"),
                 # but not if it has three numbers of its own to sum
                 "X4a": tablet("KA 6 / KI 1 / KU 1"), "X4b": tablet("KA 2 / KI 1 / KU 1 / KU-RO 4"),
                 # which a ruled line parts from the total
                 "X5a": tablet("KA 9 / KI 1 / KU 1"), "X5b": tablet("KA 8 / KI 1 / KU 3 / — / KU 1 / KU-RO 12")}
        self.assertEqual([(x["document"], self.whole(x)) for x in self.lists(**faces)[0]],
                         [("X1a", [10, 4, 5]), ("X1b", [1, 2, 3]), ("X2a", [1, 1, 1]), ("X3a", [7, 5, 2]),
                          ("X4a", [6, 1, 1]), ("X5b", [8, 1, 3])])
        joined = self.lists(**faces, joined=True)
        self.assertEqual({x["document"]: self.whole(x) for x in joined[0]},
                         {"X1": [10, 4, 5, 1, 2, 3], "X2a": [1, 1, 1], "X3": [7, 5, 2], "X5": [9, 1, 1, 8, 1, 3]})
        self.assertEqual([(x["document"], self.whole(x)) for x in joined[1]],
                         [("X3", [5, 1, 1, 7]), ("X4", [6, 1, 1, 2, 1, 1, 4])])

    # ------------------------------------------------------------------------------------------------- the count
    def test_the_steps(self):
        step = lambda *n: self.m.step([x * self.m.ONE for x in n])
        self.assertEqual([step(100, 200), step(50, 100), step(70, 30), step(15, 20), step(15, 21)], [100, 50, 10, 5, 1])
        self.assertEqual(self.m.step([5 * self.m.ONE + self.m.ONE // 2, 10 * self.m.ONE]), 1)

    def test_the_miss(self):
        one = self.m.ONE
        miss = lambda a, b, unit=1: self.m.miss(int(a * one), int(b * one), unit)
        self.assertEqual([miss(10, 10), miss(11, 10), miss(9, 10), miss(14, 10)], [0, 1, -1, 4])
        self.assertEqual([miss(10.5, 10), miss(9.5, 10), miss(9.75, 10), miss(10.75, 10)], [0, -1, 0, 1])
        self.assertEqual([miss(100, 70, 10), miss(100, 100, 10), miss(60, 100, 10)], [3, 0, -4])

    def test_the_chance_level_by_hand(self):
        got = self.m.spike([0, 0, 1, -1, 5, -5, 6, -40])
        self.assertEqual((got["cases"], got["within_five_steps"], got["fit"], got["expected"]), (8, 6, 2, 0.4))
        p = 1 - (10 / 11) ** 6 - 6 * (1 / 11) * (10 / 11) ** 5
        self.assertAlmostEqual(got["p"], p)
        self.assertEqual(self.m.spike([])["p"], 1.0)

    def test_heads_and_ends(self):
        found = self.lists(tablet("GRA 10 / KA-RA 4 / TA-NA 5 / RI-JA 1"), tablet("KA 2 / KI 1 / KU 1"),
                           tablet("KA-RA 30 / TA-NA 20 / DI-DE 40 / DA-RE 90"))[0]
        cases = lambda small: [(x["document"], which, number / self.m.ONE, rest / self.m.ONE, m)
                               for x, which, number, rest, m in self.m.heads_and_ends(found, small)]
        self.assertEqual(cases(False), [("T0", "HEAD", 10, 10, 0), ("T0", "END", 1, 19, -18),
                                        ("T2", "HEAD", 30, 150, -12), ("T2", "END", 90, 90, 0)])
        self.assertEqual(cases(True), [("T1", "HEAD", 2, 2, 0), ("T1", "END", 1, 3, -2)])

    # ----------------------------------------------------------------------------------------------- the outcome
    def corpus(self, totals: int) -> dict:
        """Thirty made-up lists that fit nowhere, `totals` of them with their sum at the head beside SA-RA or at the
        end beside DA-RE; one with a small sum, HT 8, and a tablet whose total has the word."""
        rng, out = random.Random(5), {}
        for i in range(30):
            ns = [rng.randint(3, 9) for _ in range(6)]                 # none comes near the sum of the other five
            row = [f"KA-RA {n}" for n in ns]
            if i < totals:
                rest = [f"KA-RA {n}" for n in ns[1:]]
                total = sum(ns[1:])
                row = [f"SA-RA {total}", *rest] if i % 2 == 0 else [*rest, "DA-RE", f"GRA {total}"]
            out[f"M{i}"] = tablet(" / ".join(row))
        return {**out, "S1": tablet("KA 2 / KI 1 / KU 1"), "HT8a": tablet("JE-DI 20 / KA 9 / KI 11"),
                "K1": tablet("KA 9 / KI 11 / KU 4 / KU-RO 24")}

    def test_the_outcome_of_a_made_up_corpus(self):
        none, some = (self.m.outcome(self.corpus(n), self.r527) for n in (0, 6))
        self.assertEqual((none["T1"]["label"], none["T1"]["fit"], none["T1"]["words_that_stand_with_totals"]),
                         ("NOT_SHOWN", 0, []))
        t1 = some["T1"]
        self.assertEqual((t1["label"], t1["fit"], len(t1["found"])), ("TOTALS_WITHOUT_THE_WORD", 6, 6))
        self.assertEqual(t1["words_that_stand_with_totals"], ["DA-RE", "SA-RA"])
        head, end = t1["found"][:2]
        self.assertEqual((head["document"], head["which"], head["words"]), ("M0", "HEAD", ["SA-RA"]))
        self.assertEqual((end["document"], end["which"], end["words"]), ("M1", "END", ["DA-RE", "GRA"]))
        self.assertEqual(head["number"], head["sum_of_the_others"])
        self.assertEqual(sum(map(int, head["numbers"][1:])), int(head["number"]))
        self.assertEqual([f["stand_there_without_a_fit"] for f in (head, end)], [{"SA-RA": 0}, {"DA-RE": 0}])
        # small sums and HT 8 stand beside, the tablet with the word nowhere
        self.assertEqual([f["document"] for f in some["beside"]["smaller sums"]["found"]], ["S1"])
        self.assertEqual(some["beside"]["smaller sums"]["cases"], 2)
        self.assertEqual(some["beside"]["HT 8"], [["HT8a", "HEAD", "20", "20", 0], ["HT8a", "END", "11", "29", -18]])
        self.assertNotIn("K1", json.dumps(some))

    def test_the_line_of_the_label(self):
        # three fits of eight that come near give a p between 0.01 and 0.05, which is not enough
        near = {f"N{i}": tablet(f"KA 20 / KI 4 / KU {14 if i < 3 else 13 - i % 3}") for i in range(5)}
        layer = {**near, "F1": tablet("KA 18 / KI 4 / KU 14"), "F2": tablet("KA 19 / KI 5 / KU 14"),
                 "F3": tablet("KA 17 / KI 4 / KU 13")}
        t1 = self.m.outcome(layer, self.r527)["T1"]
        self.assertEqual((t1["fit"], t1["within_five_steps"]), (3, 8))
        self.assertTrue(0.01 < t1["p"] < 0.05)
        self.assertEqual(t1["label"], "NOT_SHOWN")

    def test_words_that_miss_are_counted(self):
        layer = {"A1": tablet("SA-RA GRA 12 / KA 5 / KI 7"), "A2": tablet("SA-RA GRA 30 / KA 5 / KI 7"),
                 "A3": tablet("SA-RA 14 / KA 5 / KI 9"), "A3b": tablet("DA-RE 20 / KA 11 / KI 9")}
        t1 = self.m.outcome(layer, self.r527)["T1"]
        self.assertEqual([f["stand_there_without_a_fit"] for f in t1["found"]],
                         [{"SA-RA": 1}, {"SA-RA": 1}, {"DA-RE": 0}])
        self.assertEqual(t1["words_that_stand_with_totals"], ["SA-RA"])
        # the two faces of one tablet are one document
        faces = {"A1a": layer["A1"], "A1b": layer["A3"]}
        self.assertEqual(self.m.outcome(faces, self.r527)["T1"]["words_that_stand_with_totals"], [])

    # ----------------------------------------------------------------------------------------------- the corpus
    @unittest.skipUnless(REPORT.exists(), "before the registered run")
    def test_a_fresh_run_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(json.loads(json.dumps(self.m.build())), report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(report)) + "\n")

    def test_the_controls_and_the_calibration(self):
        layer = json.loads(self.m.CURRENT.read_text(encoding="utf-8"))
        got = self.m.design(layer, self.r527, random.Random(self.m.SEED), 200)
        self.assertEqual((got["faces"], got["lists"], got["cases"]), (460, 31, 44))
        own, blind = got["controls"]["its_own_numbers"], got["controls"]["the_word_taken_for_any_other"]
        self.assertEqual((own["cases"], own["fit"]), (12, 6))
        self.assertLess(own["p"], 0.001)
        self.assertLess(blind["p"], 0.01)
        self.assertEqual(blind["found"], ["HT104 END", "HT117a END", "HT11b END", "HT9b END"])
        self.assertLessEqual(got["power"]["0"]["exact"], 0.03)
        self.assertGreater(got["power"]["5"]["exact"], 0.9)
        self.assertLess(got["power"]["5"]["as_sloppy_as_ku_ro"], 0.5)


if __name__ == "__main__":
    unittest.main()
