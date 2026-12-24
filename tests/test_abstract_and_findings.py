"""The abstract keeps to the paper's numbers, and FINDINGS.md ends with the lists of what was withdrawn, as the paper
says that it does (R757)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NUMBER = re.compile(r"\d[\d,.]*\d|\d")
read = lambda name: (ROOT / name).read_text(encoding="utf-8")


class TheShortDocuments(unittest.TestCase):
    def test_every_number_of_the_abstract_stands_in_the_paper(self):
        text = read("ABSTRACT.md").split("## Abstract", 1)[1].split("## Where to read on", 1)[0]
        text = re.sub(r"\bR\d{3}\b|\\\*\d+", "", text)                 # rounds, and signs without a sound
        self.assertEqual(sorted(set(NUMBER.findall(text)) - set(NUMBER.findall(read("PAPER.md")))), [])
        self.assertLess(len(text.split()), 1000)
        self.assertIn("an AI system made by Anthropic", read("ABSTRACT.md").split("## Abstract", 1)[0])

    def test_the_numbers_in_words_are_the_papers_too(self):
        """'Two thirds of all signs and words' had stayed in the abstract when the paper had 'Seven in ten'."""
        abstract, paper = (" ".join(read(name).lower().split()) for name in ("ABSTRACT.md", "PAPER.md"))
        for words in ("seven in ten of all signs and words come from one place, haghia triada",
                      "fewer than one row in ten has all three", "in about four of ten rows with a number",
                      "thirteen of these totals agree with the sum within one unit, nine of them exactly",
                      "closes 23 lists that can be added up",
                      "of the 66 cases that we tried only five could have passed"):
            self.assertIn(words, abstract)
            in_paper = "closes a list that can be added up" if words.startswith("closes 23") else words
            self.assertIn(in_paper, paper)

    def test_findings_ends_with_what_was_withdrawn(self):
        heads = re.findall(r"^## (.+)$", read("FINDINGS.md"), re.M)
        first = next(i for i, h in enumerate(heads) if h.startswith("Corrected / retired by the R410"))
        for h in heads[first:]:
            self.assertRegex(h, r"^(Corrected|Withdrawn)", h)
        self.assertEqual(heads[-2:], ["Corrected by R757 (24 December 2026)", "Withdrawn or corrected by other rounds"])


if __name__ == "__main__":
    unittest.main()
