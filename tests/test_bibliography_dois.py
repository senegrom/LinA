"""The DOIs of the bibliographies and of the paper's list, held against a table of what the registries say (R757).

On 23 December 2026 eleven of the 26 DOIs of bibliography_complete.md led nowhere or to another work, and four led to
the right work under another author's name. data/provenance/bibliography_dois.tsv has each DOI with the first author,
the year and the title that Crossref, DataCite or the publisher gives. A new DOI has to be looked up and entered there.
"""
import csv
import re
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "data" / "provenance" / "bibliography_dois.tsv"
LISTS = ("PAPER.md", "bibliography.md", "bibliography_complete.md")
DOI = re.compile(r"\b10\.\d{4,9}/[^\s,;|]+")
NOT_FOUND, NOT_CONFIRMED = "[not found, 23 December 2026]", "[not confirmed, 23 December 2026]"


def plain(text):
    text = unicodedata.normalize("NFKD", text.replace("ß", "ss")).encode("ascii", "ignore").decode().lower()
    return re.findall(r"[a-z0-9]+", text)


def table():
    with open(TABLE, encoding="utf-8", newline="") as handle:
        return {row["doi"].lower(): row for row in csv.DictReader(handle, delimiter="\t")}


def faults(name, text, known):
    """DOIs that are not in the table, or whose first author does not stand before them on the line."""
    found = []
    for number, line in enumerate(text.split("\n"), 1):
        for match in DOI.finditer(line):
            doi, before = match.group(0).rstrip(".)"), line[: match.start()]
            entry = before[max(before.rfind(NOT_FOUND), 0):]
            row = known.get(doi.lower())
            if row is None:
                found.append((name, number, doi, "not looked up"))
            elif not set(plain(row["first_author"])) <= set(plain(entry)):
                found.append((name, number, doi, "the registry has " + row["first_author"]))
    return found


class BibliographyDoiTests(unittest.TestCase):
    def test_each_doi_was_looked_up_and_has_its_first_author(self):
        known = table()
        bad = [f for name in LISTS for f in faults(name, (ROOT / name).read_text(encoding="utf-8"), known)]
        self.assertEqual(bad, [])

    def test_the_check_sees_a_wrong_author_and_an_unknown_doi(self):
        known = table()
        wrong = ('- **Revesz, Peter Z.** (2024). "Minoan Cryptanalysis." *Information* 15(2), 73. '
                 'DOI: 10.3390/info15020073.')
        self.assertEqual([f[3] for f in faults("x", wrong, known)], ["the registry has Nepal"])
        self.assertEqual([f[3] for f in faults("x", "- DOI: 10.1017/9781009520027.", known)], ["not looked up"])

    def test_the_note_at_the_head_counts_its_marks(self):
        text = (ROOT / "bibliography_complete.md").read_text(encoding="utf-8")
        head, _, body = text.partition("\n## 1. ")
        entries = [line for line in body.partition("\n## Notes on Conventions")[0].split("\n") if line.startswith("- ")]
        number = lambda pattern: int(re.search(pattern, head).group(1))
        self.assertEqual(number(r"- (\d+) could not be found"), sum(NOT_FOUND in line for line in entries))
        self.assertEqual(number(r"- (\d+) could not be confirmed"), sum(NOT_CONFIRMED in line for line in entries))
        parts = [int(n) for n in re.findall(r"^- (\d+) ", head, re.M)] + [number(r"in the other (\d+) no mistake")]
        self.assertEqual(sum(parts), number(r"all of its (\d+) entries"))
        self.assertEqual(number(r"all of its (\d+) entries") + number(r"(\d+) works have been added"), len(entries))
        self.assertIn(f"**Coverage**: {len(entries)} entries", text)


if __name__ == "__main__":
    unittest.main()
