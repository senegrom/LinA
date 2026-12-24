"""R754: how a word of Linear A fits a word of another language, by hand, and the committed report made again where the
dictionaries are at hand (analysis/r754_names_of_vessels.py)."""
import importlib.util
import json
import os
import random
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r754_names_of_vessels.py"
REPORT = ROOT / "reports" / "r754" / "names_of_vessels.json"
RESULTS = ROOT / "analysis" / "r754_names_of_vessels_results.txt"


class NamesOfVessels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r754", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)

    def fits(self, word, form, strict=False, consonants_only=False):
        return self.m.fits(self.m.of_linear_a(word), self.m.spellings(form, consonants_only), strict)

    def test_the_sounds_of_a_foreign_word(self):
        self.assertEqual(self.m.sounds("karpatu"), ["K", "v", "R", "P", "v", "T", "v"])
        self.assertEqual(self.m.sounds("šappu"), ["S", "v", "P", "v"])                     # double once
        self.assertEqual(self.m.sounds("ḫuluppaqqu"), ["K", "v", "R", "v", "P", "v", "K", "v"])
        self.assertEqual(self.m.sounds("ʾaganu"), ["v", "K", "v", "N", "v"])
        self.assertEqual(self.m.sounds("phiale"), ["P", "v", "v", "R", "v"])               # two letters, one sound

    def test_what_writing_may_leave_out(self):
        begins, shown, vowel = self.m.spellings("karpatu")
        self.assertEqual((begins, shown, vowel), (False, {"KRPT", "KPT"}, "a"))
        self.assertEqual(self.m.spellings("saplu")[1], {"SPR"})                            # p is not left out before l
        self.assertEqual(self.m.spellings("depas")[1:], ({"DPS", "DP"}, "i"))
        self.assertEqual(self.m.spellings("agannu"), (True, {"KN"}, "a"))
        # without vowels w and y may stand for one, but not at the beginning; the vowels are not known
        self.assertEqual(self.m.spellings("kws", True), (False, {"KWS", "KS"}, ""))
        self.assertEqual(self.m.spellings("ʾgn", True)[0], True)
        self.assertEqual(self.m.spellings("yrk", True)[1], {"JRK"})

    def test_the_words_of_linear_a(self):
        of = self.m.of_linear_a
        self.assertEqual(of("KA-RO-PA3"), (False, "KRP", "a"))
        self.assertEqual(of("QA-PA₃"), (False, "KP", "a"))                                 # Q is written for k as well
        self.assertEqual(of("A-KA-NU"), (True, "KN", "a"))
        self.assertEqual(of("pi-a2-ra"), (False, "PR", "i"))
        self.assertIsNone(of("U-*34-SI"))
        self.assertIsNone(of("A-I"))

    def test_which_words_fit(self):
        self.assertTrue(self.fits("KA-RO-PA3", "karpatu"))                                 # one consonant more
        self.assertFalse(self.fits("KA-RO", "karpatu"))                                    # not two
        self.assertFalse(self.fits("KA-RO-PA3-TA-NA", "karpatu"))
        self.assertTrue(self.fits("SU-PU", "sappu"))
        self.assertFalse(self.fits("SU-PU", "sappu", strict=True))
        self.assertTrue(self.fits("KA-RO-PA3", "karpatu", strict=True))
        self.assertTrue(self.fits("SU-PA3-RA", "spl", strict=True, consonants_only=True))  # no vowel known, none asked
        self.assertFalse(self.fits("KA-NU", "agannu"))                                     # one begins with a vowel
        self.assertFalse(self.fits("PA-TA-QE", "karpatu"))

    def test_the_chance_of_so_many(self):
        self.assertAlmostEqual(self.m.at_least(1, [0.5, 0.2]), 1 - 0.5 * 0.8)
        self.assertAlmostEqual(self.m.at_least(2, [0.5, 0.2]), 0.1)
        self.assertAlmostEqual(self.m.at_least(0, [0.5, 0.2]), 1.0)

    def test_the_two_chance_levels_by_hand(self):
        m, shown = self.m, self.m.spellings
        names = m.named(["SU-PU", "KA-RO-PA3"])
        vessels = {f: shown(f) for f in ("sappu", "karpatu")}
        others = {f: shown(f) for f in ("simu", "kalbatu", "supuru", "milku", "naruqu", "paritu")}
        words = {2: [m.of_linear_a(w) for w in ("SA-PA", "KA-RA", "TA-NA", "MA-RE")],
                 3: [m.of_linear_a(w) for w in ("KA-RU-PE", "TA-NA-TI")]}
        x = m.prepare(names, vessels, others, words, False)
        self.assertEqual(x["found"], {"SU-PU": ["sappu"], "KA-RO-PA3": ["karpatu"]})
        self.assertEqual(x["share"], {2: 0.25, 3: 0.5})
        # sappu has two consonants, karpatu four: simu stands for the one and kalbatu, which fits as well, for the other
        got = m.against(("SU-PU", "KA-RO-PA3"), x, random.Random(1), 50)
        self.assertEqual((got["fit"], got["other_words_expected"], got["p_other_words"]), (2, 0.75, 0.125))
        self.assertEqual((got["other_nouns_expected"], got["p_other_nouns"]), (1.0, round(1 / 51, 5)))
        self.assertEqual(m.against(("SU-PU",), x, random.Random(1), 50)["other_nouns_expected"], 0.0)
        # kalbatu, the only other noun with four consonants, fits as well as karpatu in every draw
        self.assertEqual(m.against(("KA-RO-PA3",), x, random.Random(1), 50)["p_other_nouns"], 1.0)

    @unittest.skipUnless(os.environ.get("LINA_LEXICA") and REPORT.exists(), "needs the dictionaries (LINA_LEXICA)")
    def test_a_fresh_run_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(json.loads(json.dumps(self.m.build())), report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(report)) + "\n")

    @unittest.skipUnless(REPORT.exists(), "before the run")
    def test_the_sentences_of_the_documents(self):
        loose = json.loads(REPORT.read_text(encoding="utf-8"))["loose"]
        five = loose["lists"]["Akkadian, 2nd millennium"]["the five"]
        self.assertEqual((five["fit"], five["entries"]), (4, 100))
        self.assertGreater(five["other_nouns_expected"], 3.3)
        self.assertGreater(five["p_other_nouns"], 0.4)
        self.assertGreater(five["share_of_other_words"]["2"], 0.45)
        self.assertEqual(loose["control"]["five_at_a_time"]["both_p_at_0.01_or_less"], 0)


if __name__ == "__main__":
    unittest.main()
