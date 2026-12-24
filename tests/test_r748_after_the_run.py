"""R748 after its registered run: the numbers that the documents quote, the post hoc ones among them, are counted here
from the committed report (reports/r748/other_languages_control.json)."""
import json
import re
import statistics
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r748" / "other_languages_control.json"
GREEK = "ell"


def flat(rel: str) -> str:
    return re.sub(r"\s+", " ", (ROOT / rel).read_text(encoding="utf-8"))


class AfterTheRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.tested = {k: x for k, x in cls.d["languages"].items() if x["result"]}
        cls.counted = {k: x for k, x in cls.tested.items() if k != GREEK}
        cls.section = flat("docs/REEVALUATION_2026_09.md").split("## 44. ", 1)[1].split("## 45. ", 1)[0]

    def mean(self, key, field):
        return statistics.fmean(s[field] for s in self.tested[key]["result"]["samples"])

    def test_the_scatter_of_the_samples(self):
        z = [s["z"] for x in self.counted.values() for s in x["result"]["samples"]]
        self.assertEqual((len(self.counted), len(z)), (92, 460))
        self.assertAlmostEqual(statistics.pstdev(z), 1.45, delta=0.005)
        self.assertEqual([round(100 * sum(x > 2.326 for x in z) / 460, 1),
                          round(100 * sum(x < -2.326 for x in z) / 460, 1)], [5.9, 5.7])
        for words in ("standard deviation of 1.45", "5.9% lie above 2.33 and 5.7% below −2.33"):
            self.assertIn(words, self.section)

    def test_who_reaches_linear_as_value(self):
        line = self.d["verdict"]["linear_as_z"]
        high = [x["name"] for x in self.counted.values() for s in x["result"]["samples"] if s["z"] >= line]
        self.assertEqual(sorted(high), ["Buryat", "Sakha"])
        self.assertLess(max(self.mean(k, "z") for k in self.counted), line)
        self.assertIn("two samples of 460, one of Buryat and one of Sakha", self.section)
        lower = self.d["by_the_baseline"]["linear_as_z"]
        self.assertEqual(sum(s["z"] >= lower for x in self.counted.values() for s in x["result"]["samples"]), 4)
        self.assertIn("four the baseline's 3.32", self.section)

    def test_greek(self):
        meet = sorted(self.tested, key=lambda k: -self.mean(k, "meet"))
        self.assertEqual([self.tested[k]["name"] for k in meet[:2]], ["Modern Greek", "Standard Arabic"])
        self.assertEqual([round(self.mean(k, "meet"), 2) for k in meet[:2]], [0.70, 0.61])
        self.assertEqual((round(self.mean(GREEK, "surplus"), 3), round(self.mean(GREEK, "z"), 1)), (0.041, 1.3))
        self.assertIn("+0.041 (z 1.3)", self.section)
        self.assertIn("(70%; the next, Standard Arabic, 61%)", self.section)

    def numbers(self) -> dict:
        """What the documents quote, from the report."""
        v, b, again = self.d["verdict"], self.d["by_the_baseline"], self.d["r704_again"]
        base, now = again["the baseline corpus"], again["the current corpus"]
        self.assertEqual((v["verdict"], b["verdict"]), ("OTHER_LANGUAGES_DO_NOT_LEAN",) * 2)
        self.assertEqual((base["r704s_rule_gives"], now["r704s_rule_gives"]),
                         ("INDETERMINATE", "FORMANT_LINK_CALIBRATED"))
        power = [x["power_at_that_line"] for x in (base, now)]
        first = [min(f for f in x if x[f] >= 0.80) for x in power]                # the published f80 is 0.25
        self.assertEqual((first, [round(100 * x["0.3"]) for x in power]), (["0.3", "0.4"], [81, 79]))
        return {"p": [f"{x['largest_calibrated_p']:.3f}" for x in (base, now)],
                "false": [f"{100 * x['models']['F1']['share_with_p_below_0.01']:.1f}%" for x in (base, now)],
                "quarter": [f"{100 * x['0.25']:.0f}" for x in power],
                "size": [f"{x['size']:.2f}" for x in (b, v)],
                "share": [f"{100 * x['share_with_linear_as_z']:.1f}%" for x in (v, b)],
                "contrast": [f"{self.d['contrast'][c]['p']:.3f}"
                             for c in ("the current corpus", "the baseline corpus")]}

    def test_the_numbers_of_the_report(self):
        self.assertEqual(self.numbers(), {
            "p": ["0.025", "0.009"], "false": ["7.9%", "7.7%"], "quarter": ["65", "63"], "size": ["0.20", "0.24"],
            "share": ["0.5%", "1.9%"], "contrast": ["0.028", "0.058"]})
        v = self.d["verdict"]
        self.assertEqual([round(v["mean_surplus"], 3), round(v["linear_as_surplus"], 3), round(v["linear_as_z"], 2)],
                         [-0.004, 0.115, 3.93])

    def test_every_registered_consequence_in_its_place(self):
        """The registration names the documents: each passage has the calibrated p of both corpora, what R704's rule
        gives on the baseline and both sizes; where the verdict is told, Greek and the wrong spellings are beside it."""
        state = (ROOT / "STATE.md").read_text(encoding="utf-8").split("\n")
        entry = lambda k: next(x for x in state if x.startswith(f"- **{k} — "))
        findings = next(x for x in (ROOT / "FINDINGS.md").read_text(encoding="utf-8").split("\n")
                        if x.startswith("- **Six structural questions about the language"))
        cut = lambda text, a, b: text.split(a, 1)[1].split(b, 1)[0]
        reevaluation = flat("docs/REEVALUATION_2026_09.md")
        passages = {
            "STATE, R748": entry("R748"), "FINDINGS": findings, "section 44": self.section,
            "section 8.1": cut(reevaluation, "*Corrected on 2026-12-22 (R748, §44).*", "### 8.2"),
            "analysis/README": cut(flat("analysis/README.md"), "R701 replaces R693's defective", "R705 asks"),
            "README": cut(flat("docs/HISTORY.md"), "calibrated the onomastic bridge", "built a current corpus"),
            "the edition": cut(flat("CORPUS_TRANSLATION_2026_09.md"), "- **†** marks a name-slot word", "- **")}
        n = self.numbers()
        for name, text in {**passages, "STATE, R704": entry("R704")}.items():
            for x in (*n["p"], "INDETERMINATE", *(n["size"] if name != "README" else ())):
                self.assertIn(x, text, name)
        for name, text in passages.items():
            self.assertRegex(text, r"common words of (92|unrelated|other)", name)
            self.assertRegex(text, r"[Ww]rong spellings (would )?work towards", name)
            self.assertRegex(text, r"Greek (words|did|was)|\*\* Greek", name)
        for name in ("STATE, R748", "FINDINGS", "section 44", "section 8.1"):
            self.assertIn(n["false"][0], passages[name], name)
        self.assertIn("calibrated by R748 0.025 and 0.004 (on the current corpus 0.009 and 0.0009)", entry("R701"))
        self.assertIn("by the baseline's lines as well", entry("R748"))
        self.assertIn("not of 25%", entry("R704"))                                             # the published f80
        self.assertIn("(published p = 0.0005, calibrated 0.003)", passages["analysis/README"])

    def test_the_sentences_of_section_44(self):
        n = self.numbers()
        for words in ("the three p of the baseline are 0.025, 0.004 and 0.003", "the largest is 0.009",
                      f"found in {n['quarter'][0]} of 100 sets on the baseline and in {n['quarter'][1]} on the current",
                      "a layer of 30% on the baseline and, on R704's grid, of 40% on the current corpus, where 30% "
                      "gives 79",
                      f"p = {n['contrast'][0]} ({n['contrast'][1]} on the baseline)",
                      f"a planted layer of about a quarter ({n['size'][1]})",
                      f"{n['share'][0]} of the samples reach Linear A's z of 3.93",
                      f"as means over the families {n['share'][0]} and {n['share'][1]}"):
            self.assertIn(words, self.section)
        models = self.d["r704_again"]["the baseline corpus"]["models"]
        self.assertEqual([f"{models[f]['calibrated_p']:.3f}" for f in ("F1", "F2", "F3")], ["0.025", "0.004", "0.003"])


if __name__ == "__main__":
    unittest.main()
