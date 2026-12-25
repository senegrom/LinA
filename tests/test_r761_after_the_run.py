"""R761 after its run: dealing the sounds anew, what the registered count leaves out, the report and the documents
(analysis/r761_after_the_run.py)."""
import importlib.util
import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("test_r761_after", "analysis/r761_after_the_run.py")
        cls.r761 = load("test_r761_design", "analysis/r761_words_and_towns.py")
        cls.report = json.loads(cls.m.OUT_JSON.read_text(encoding="utf-8"))


class Parts(Base):
    def test_signs_first_and_inside(self):
        """The last sign does not count, nor a sign without a known sound."""
        self.assertEqual(self.m.signs_of(["ka-ta-ka", "ta-no", "*301-ka-ti"], self.r761),
                         {"ka": [1, 1], "ta": [1, 1]})

    def test_among_which_signs_the_sounds_are_dealt(self):
        sounds = [self.r761.sound(s) for s in ("ka", "ke", "ta", "te", "a")]
        groups = lambda kind: sorted(sorted(g) for g in self.m.groups_of(sounds, [5, 4, 3, 2, 1], kind))
        self.assertEqual(groups("all sounds"), [[0, 1, 2, 3, 4]])
        self.assertEqual(groups("the vowels, inside each row of one consonant"), [[0, 1], [2, 3], [4]])
        self.assertEqual(groups("the consonants, inside each vowel"), [[0, 2, 4], [1, 3]])

    def test_o_and_u_apart(self):
        vowel = lambda sign: self.m.sound_of(sign, self.r761)[1]
        self.assertNotEqual(vowel("ko"), vowel("ku"))
        self.assertEqual(self.r761.sound("ko"), self.r761.sound("ku"))
        self.assertIsNone(self.m.sound_of("*301", self.r761))

    def test_a_plain_vowel_at_the_beginning(self):
        self.assertEqual(self.m.without_first_vowel(["a-ka-ru", "a-ka", "ka-a-ru"], self.r761), ["ka-ru", "a-ka", "ka-a-ru"])

    def test_the_deals_see_what_was_put_in(self):
        """Words made with the places' own signs stop being near when the sounds are dealt anew; words of another make are
        no nearer by their sounds than by others."""
        places, rng = self.r761.linear_b()["towns"], random.Random(5)
        signs = [s for p in places for s in p.split("-")[:-1] if self.r761.sound(s)]
        same = list({"-".join(rng.choice(signs) for _ in range(3)) + "-ta" for _ in range(300)})
        base = self.m.can_be_told_apart(same, list(places), self.r761, rng, 300)
        got = self.m.sounds_dealt_anew(same, list(places), self.r761, base, rng, 400)
        self.assertLess(got["all sounds"]["p"], 0.01)
        self.assertGreater(got["all sounds"]["middle"], got["distance"] + 300)


class TheReport(Base):
    def test_the_distance_is_the_registered_one(self):
        run = json.loads((ROOT / "reports/r761/words_and_towns.json").read_text(encoding="utf-8"))
        self.assertIn(f"(distance {37};", run["sentence"])
        self.assertLessEqual(abs(self.report["can_be_told_apart"]["distance"] - 37), 3)
        self.assertEqual(self.report["words"], 382)

    def test_a_shorter_run_gives_the_same_picture(self):
        got = self.m.build(deals=2000)
        for part in ("left_out", "two_parts"):
            for (name, a), b in zip(got[part].items(), self.report[part].values()):
                for x, y in zip(a.values() if isinstance(a, dict) else [a], b.values() if isinstance(b, dict) else [b]):
                    if isinstance(x, list):
                        self.assertEqual(x, y)
                    else:
                        self.assertLess(abs(x - y), 40, name)
        old, new = (d["sounds_dealt_anew"] for d in (self.report, got))
        self.assertEqual(new["all sounds"]["as_near_as_it_is"], 0)
        for kind in self.m.KINDS:
            self.assertLess(abs(old[kind]["at_600_or_less_pct"] - new[kind]["at_600_or_less_pct"]), 5, kind)

    def test_the_documents_have_the_numbers(self):
        text, d = flat("docs/REEVALUATION_2026_09.md"), self.report
        section = text[text.index("## 58. "):]
        vowels = d["sounds_dealt_anew"]["the vowels, inside each row of one consonant"]
        for words in (f"{vowels['as_near_as_it_is']} of 100,000 do (p = {vowels['p']:.4f})",
                      f"{d['left_out']['the_last_sign_alone']['towns']:,}, as far as unrelated languages",
                      f"lie at {d['two_parts']['haghia_triada_against_the_rest']} from each other",
                      "none of 100,000 trials comes as near"):
            self.assertIn(words, section)
        self.assertIn(json.loads((ROOT / "reports/r761/words_and_towns.json").read_text(encoding="utf-8"))["sentence"],
                      flat("PAPER.md"))


if __name__ == "__main__":
    unittest.main()
