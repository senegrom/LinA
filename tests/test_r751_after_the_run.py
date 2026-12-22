"""R751 after the run: the five names of the accounts by R751's way of counting (analysis/r751_after_the_run.py)."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r751_after_the_run.py"
REPORT = ROOT / "reports" / "r751" / "after_the_run.json"
RESULTS = ROOT / "analysis" / "r751_after_the_run_results.txt"


class AfterTheRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r751_after", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)

    def test_a_fresh_run_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(self.m.build(), report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(report)) + "\n")
        self.assertEqual(report["names_of_either_list"]["found"],
                         ["DA-I-PI-TA", "I-TA-JA", "KI-DA-RO", "PA-RA-NE", "TA-NA-TI"])
        self.assertEqual(round(report["names_of_either_list"]["times_ratio"]), 1)

    def test_by_hand(self):
        r751 = self.m._load("t751_after", "analysis/r751_words_in_both_scripts.py")
        words = ["KA-RA-TO", "KA-NA-TI", "DI-RA-TO", "DI-NA-TI", "A-A-A-A"]
        got = self.m.against(words, {"KA-RA-TO", "DI-RA-TI", "MO-MO-MO"}, 2.0, r751)
        # each sign is half of its place: four words of three signs, an eighth KA-RA-TO and an eighth DI-RA-TI
        self.assertEqual((got["found"], got["own_signs_give"], got["times_ratio"]), (["KA-RA-TO"], 1.0, 2.0))
        self.assertEqual(got["p"], round(1 - 0.5 ** 4, 4))


if __name__ == "__main__":
    unittest.main()
