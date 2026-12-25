"""The corpus of 25 December 2026 (R764): it is made again byte for byte, the older version is untouched, each change is
where the change log says and nothing else differs, the fields keep step, and the README names every changed record."""
import copy
import csv
import hashlib
import importlib.util
import io
import json
import re
import sys
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = "data/corpus_2026_12_25"
OLDER = "data/corpus_current/linear_a_current.json"
OLDER_SHA256 = "67fd117cac23382e04a9eeb3ae0105598a2d462c541c3cf32c729d037d388d17"
FIELD = "corrected_2026_12_25"
LISTS = ("transliteratedWords", "words", "translatedWords")
LOST, DIVIDER = "\U0001076b", "\U00010101"
# the sign (its name in Unicode follows the edition's number) that each part of a new label stands for
SIGN = {"*100": "A100-102", "I": "AB028", "*352": "A352", "JA": "AB057", "*86": "AB086", "KA": "AB077", "TELA": "AB054",
        "VIN": "AB131A", "GRA": "AB120", "SI": "AB041", "CYP": "A303", "*188": "AB188", "*308": "A308", "*301": "A301",
        "¹⁄₂": "A707 J", "¹⁄₄": "A704 E", "AU": "AB085", "RE": "AB027", "*364": "A364", "KE": "AB044", "MA": "AB080",
        "SE": "AB009"}
AS_ONE = {"QA2+[?]+PU": ["A510"], "*316+RO+VIN": ["A806", "AB131A"]}               # A806 is *316 with the stroke of RO


def load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def text_of(rel: str) -> str:
    """The text with line ends LF, so that a checkout with other line ends passes."""
    return (ROOT / rel).read_bytes().replace(b"\r\n", b"\n").decode("utf-8")


def log() -> list:
    return list(csv.DictReader(io.StringIO(text_of(f"{FOLDER}/changelog.tsv")), delimiter="\t", quoting=csv.QUOTE_NONE))


def number(glyphs: str) -> int:
    return sum((n % 9 + 1) * 10 ** (n // 9) for n in (ord(c) - 0x10107 for c in glyphs))


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("test_r764", "analysis/r764_corpus_2026_12_25.py")
        cls.old, cls.new = (json.loads(text_of(rel)) for rel in (OLDER, f"{FOLDER}/linear_a_2026_12_25.json"))
        cls.rows = log()
        cls.of = {}
        for r in cls.rows:
            if r["fields"] != "(none)":
                cls.of.setdefault(r["record"], []).append(r)


class TheVersion(Base):
    def test_made_again_byte_for_byte(self):
        text, report = self.m.build()
        self.assertTrue(text == text_of(f"{FOLDER}/linear_a_2026_12_25.json"), "the file is not the one that is made")
        self.assertEqual(json.loads(json.dumps(report)), json.loads(text_of("reports/r764/corpus_2026_12_25.json")))
        self.assertEqual(self.m.results(report, self.rows), text_of("analysis/r764_corpus_2026_12_25_results.txt"))
        self.assertEqual(hashlib.sha256(text.encode("utf-8")).hexdigest(), report["new_version"]["sha256_with_lf"])

    def test_the_older_version_is_untouched(self):
        self.assertEqual(hashlib.sha256(text_of(OLDER).encode("utf-8")).hexdigest(), OLDER_SHA256)
        self.assertEqual((self.m.OLD, self.m.OLD_SHA256), (OLDER, OLDER_SHA256))
        self.assertNotIn(OLDER, (self.m.NEW, self.m.OUT_JSON, self.m.OUT_RESULTS))

    def test_each_change_is_where_the_log_says(self):
        """Read again here, without the program: what stood there before and what stands there now."""
        cells = lambda cell, field: (["\n" if t == "/" else t for t in cell.split(" | ")] if field in LISTS
                                     else "" if cell == "(empty)" else cell.replace("/", "\n"))
        for name, rows in self.of.items():
            old, new, moved, strings = self.old[name], self.new[name], 0, {}
            for r in rows:                                                            # in the order of the tokens
                place = re.search(r"\(tokens? (\d+)", r["locus"])
                parts = [r[k].split("; ") for k in ("fields", "before", "after")]
                self.assertEqual(len({len(p) for p in parts}), 1, r)
                grown = 0
                for field, before, after in zip(*parts):
                    was, now = cells(before, field), cells(after, field)
                    if field in LISTS:
                        i = int(place[1])
                        self.assertEqual(old[field][i:i + len(was)], was, r)
                        self.assertEqual(new[field][i + moved:i + moved + len(now)], now, r)
                        grown = len(now) - len(was)
                    elif field in ("parsedInscription", "transcription"):
                        self.assertEqual(old[field].count(was), 1, r)
                        strings[field] = strings.get(field, old[field]).replace(was, now)
                    else:
                        self.assertEqual((old[field], new[field]), (was, now), r)
                moved += grown
            for field, now in strings.items():
                self.assertEqual(new[field], now, (name, field))

    def test_nothing_else_differs(self):
        self.assertEqual(list(self.old), list(self.new))
        for name, was in self.old.items():
            now = self.new[name]
            named = {f for r in self.of.get(name, []) for f in r["fields"].split("; ")}
            self.assertEqual({f for f in was if was[f] != now[f]}, named, name)
            self.assertEqual(list(now), [*was, *[FIELD] * (name in self.of)], name)     # the new field stands last
            self.assertEqual([FIELD in now, now.get(FIELD, [])], [name in self.of, [int(r["no"]) for r in
                                                                                    self.of.get(name, [])]], name)

    def test_the_fields_keep_step(self):
        for name in self.of:
            was, now = self.old[name], self.new[name]
            self.assertEqual(len({len(now[f]) for f in LISTS}), 1, name)
            for mark in ("\n", DIVIDER):
                self.assertEqual(len({tuple(t == mark for t in now[f]) for f in LISTS}), 1, (name, mark))
            joined = lambda rec: rec["parsedInscription"] == "".join(rec["words"])
            self.assertEqual(joined(was), joined(now), name)
            self.assertEqual(joined(now), name not in ("HT11a", "HT93a"), name)       # lost signs, from an older step

    def test_the_new_labels_and_the_signs_agree(self):
        for name, rows in self.of.items():
            now = dict(zip(LISTS, (self.new[name][f] for f in LISTS)))
            for label, glyphs in zip(*(now[f] for f in LISTS[:2])):
                in_log = any(label in r["after"].split("; ")[0].split(" | ") for r in rows if "Words" in r["fields"])
                if not in_log or label == "\n":
                    continue
                signs = glyphs.replace(LOST, "")
                if label.isdigit():
                    self.assertEqual(number(signs), int(label), (name, label))
                    continue
                want = AS_ONE.get(label) or [SIGN[p] for p in re.split(r"[-+]", label)]
                self.assertEqual([unicodedata.name(c) for c in signs], [f"LINEAR A SIGN {w}" for w in want], name)

    def test_breaks_stand_where_the_edition_has_them(self):
        at = lambda name, label: [g for t, g in zip(self.new[name]["transliteratedWords"], self.new[name]["words"])
                                  if t == label]
        self.assertEqual([g.index(LOST) for g in at("HT27b", "VIN+GRA")], [0, 0])                       # ]VIN+GRA
        self.assertEqual([at("HT131b", n)[0].count(LOST) for n in ("400", "52")], [1, 0])               # 400[ / 52
        self.assertEqual([at("HT94a", "11")[-1][0], at("HT43", "6")[0][-1]], [LOST, LOST])              # ]11 and 6[
        self.assertEqual([at(n, "AU+SI+RE")[0].find(LOST) for n in ("PH(?)31a", "PH(?)31b")], [-1, 2])  # AU+SI[+RE


class TheLog(Base):
    def test_its_form(self):
        self.assertEqual([r["no"] for r in self.rows], [str(n) for n in range(1, len(self.rows) + 1)])
        for r in self.rows:
            self.assertFalse([k for k, v in r.items() if not v or v != v.strip()], r)
            self.assertRegex(r["printed_source"], r"^GORILA (I|II|III|IV|V) \d", r)
            self.assertIn("Montecchi 2019, ", r["also"], r)
        self.assertEqual([r["record"] for r in self.rows if r["fields"] == "(none)"], ["HT21", "PH11"])
        self.assertEqual(self.m.change_log(text_of(f"{FOLDER}/changelog.tsv")), self.rows)

    def test_it_answers_the_24_rows_of_the_register(self):
        """Each row of class A has, for each of its records, a row in the log that cites one of its pages; and the log
        has no other records."""
        pages = lambda cell: {p for a, b in re.findall(r"(\d+)(?:-(\d+))?", cell)
                              for p in range(int(a), int(b or a) + 1)}
        lines = [x for x in text_of("reports/r762/montecchi_2019_readings.tsv").split("\n") if x and x[0] != "#"]
        register = [r for r in csv.DictReader(lines, delimiter="\t", quoting=csv.QUOTE_NONE) if r["class"] == "A"]
        self.assertEqual(len(register), 24)
        for r in register:
            for name in r["document"].split("; "):
                cited = [pages(re.search(r"Montecchi 2019, ([-\d, ]+)", x["also"])[1]) for x in self.rows
                         if x["record"] == name]
                self.assertTrue(any(c & pages(r["page"]) for c in cited), r)
        self.assertEqual({x["record"] for x in self.rows}, {n for r in register for n in r["document"].split("; ")})


class SmallCases(Base):
    ROW = dict(no="1", record="X", locus=".1 (tokens 1-2)", fields="transliteratedWords; words; translatedWords; "
               "parsedInscription", before="A | B; a | b; 1 | 2; ab", after="C | / | D; c | / | d; 3 | / | 4; c/d",
               printed_source="GORILA I 1", also="-", note="-")
    RECORD = {"transliteratedWords": ["K", "A", "B"], "words": ["k", "a", "b"], "translatedWords": ["0", "1", "2"],
              "parsedInscription": "kab", "transcription": "ka\nb", "context": ""}

    def row(self, **other):
        return {**self.ROW, **other}

    def test_a_change_takes_its_place(self):
        got = self.m.corrected(self.RECORD, [self.row()])
        self.assertEqual(got["transliteratedWords"], ["K", "C", "\n", "D"])
        self.assertEqual((got["words"], got["parsedInscription"]), (["k", "c", "\n", "d"], "kc\nd"))
        self.assertEqual((got[FIELD], self.RECORD["words"], FIELD in self.RECORD), ([1], ["k", "a", "b"], False))
        date = self.row(locus="(the record)", fields="context", before="(empty)", after="LMI")
        self.assertEqual(self.m.corrected(self.RECORD, [date])["context"], "LMI")

    def test_two_changes_in_one_record_keep_the_older_numbers(self):
        first = self.row(locus=".1 (token 0)", fields="words", before="k", after="x | y | z")
        second = self.row(no="2", fields="words", before="a | b", after="ab")
        for rows in ([first, second], [second, first]):
            self.assertEqual(self.m.corrected(self.RECORD, rows)["words"], ["x", "y", "z", "ab"])

    def test_what_does_not_fit_is_refused(self):
        for other in (dict(before="A | X; a | b; 1 | 2; ab"), dict(before="A | B; a | b; 1 | 2; ba"),
                      dict(locus=".1 (token 0)"), dict(locus=".1"), dict(fields="transliteratedWords; words"),
                      dict(fields="scribe", before="(empty)", after="1"),
                      dict(fields="context", before="LMI", after="1")):
            with self.assertRaises(SystemExit, msg=str(other)):
                self.m.corrected(self.RECORD, [self.row(**other)])
        for text in ("no\trecord\n1\tX\n", "\t".join(self.m.COLUMNS) + "\n" + "\t".join(["2"] * 9) + "\n"):
            with self.assertRaises(SystemExit):
                self.m.change_log(text)

    def test_a_stray_difference_is_seen(self):
        rows, new = self.rows, self.m.new_version(self.old, self.rows)
        self.m.checked(self.old, new, rows)
        for name, field, now in (("HT1", "context", "LMI"), ("HT43", "scribe", "HT Scribe 1"), ("HT21", "names", []),
                                 ("HT1", FIELD, [1])):
            broken = {**new, name: {**new[name], field: now}}
            with self.assertRaises(SystemExit, msg=(name, field)):
                self.m.checked(self.old, broken, rows)
        for field in LISTS:
            broken = {**new, "HT43": copy.deepcopy(new["HT43"])}
            broken["HT43"][field].append("X")
            with self.assertRaises(SystemExit, msg=field):
                self.m.checked(self.old, broken, rows)
        broken = {**new, "HT27b": copy.deepcopy(new["HT27b"])}
        broken["HT27b"]["translatedWords"][1] = "a divider's gloss"                             # the lists stay as long
        for other in (dict(reversed(new.items())), {**new, "HT43": {**new["HT43"], "parsedInscription": "-"}}, broken):
            with self.assertRaises(SystemExit):
                self.m.checked(self.old, other, rows)

    def test_another_older_version_is_refused(self):
        self.addCleanup(setattr, self.m, "OLD_SHA256", self.m.OLD_SHA256)
        self.m.OLD_SHA256 = "0" * 64
        with self.assertRaises(SystemExit):
            self.m.old_version()


class TheReadme(Base):
    def test_it_names_every_changed_record_and_its_rows(self):
        text = text_of(f"{FOLDER}/README.md")
        table = {}
        for rows, records in re.findall(r"^\| ([\d, ]+) \| ([^|]+) \|", text, re.MULTILINE):
            for n in rows.split(", "):
                table[n] = records.split(", ")
        self.assertEqual(set(table), {r["no"] for r in self.rows if r["fields"] != "(none)"})
        for r in self.rows:
            self.assertIn(r["record"], table.get(r["no"], text), r["no"])
        self.assertEqual({x for some in table.values() for x in some}, set(self.of))

    def test_its_numbers(self):
        text = " ".join(text_of(f"{FOLDER}/README.md").split())
        report = json.loads(text_of("reports/r764/corpus_2026_12_25.json"))
        new, changes = report["new_version"], report["change_log"]["changes"]
        for s in (new["sha256_with_lf"], "CC BY 4.0", FIELD,
                  f"{changes} changes in {new['records_changed']} of its {new['records']:,} records"):
            self.assertIn(s, text)
        self.assertLess(len(text.split()), 1150)                                      # two pages


if __name__ == "__main__":
    unittest.main()
