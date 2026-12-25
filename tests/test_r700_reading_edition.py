"""The committed reading edition: it is what r700 prints today, its marks and notes on the corrected corpus are counted
again here with other code, and the numbers of its preface are the paper's."""
import collections
import hashlib
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "CORPUS_TRANSLATION_2026_09.md"
LEDGER = ROOT / "reports" / "r700" / "reading_edition_ledger.json"
EDITION4 = ROOT / "CORPUS_TRANSLATION.md"
DIGITAL = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
LOST, DIVIDER = "\U0001076b", "𐄁"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def numbers(tokens) -> list:
    return [t for t in tokens if t.isascii() and t.isdigit()]


class ReadingEditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = MD.read_text(encoding="utf-8")
        cls.head, body = cls.text.split("\n---\n", 1)
        cls.ledger = load(LEDGER)
        cls.digital, cls.current = ({k: r["transliteratedWords"] for k, r in load(p).items()}
                                    for p in (DIGITAL, CURRENT))
        parts = re.split(r"(?m)^### (\S+)\n", body)
        # what stands above the apparatus: the line under the name, the reading and the notes
        cls.reading = {k: r.split("<details>")[0] for k, r in zip(parts[1::2], parts[2::2])}

    def test_every_edition4_record_has_a_reading(self):
        ids4 = re.findall(r"^### (\S+)$", EDITION4.read_text(encoding="utf-8"), flags=re.M)
        ids5 = re.findall(r"^### (\S+)$", self.text, flags=re.M)
        self.assertEqual(ids4, ids5)
        self.assertEqual(ids5, list(self.reading))
        self.assertEqual(len(ids5), self.ledger["records"])
        self.assertEqual(self.text.count("**Reading.**"), len(ids5))

    def test_header_states_the_ceiling_and_the_marks(self):
        for phrase in ("This edition gives the digital text as it stood before its correction",
                       "Linear A is not deciphered", "†", "‡", "R688", "R693", "R696",
                       "No numbered sign receives a value"):
            self.assertIn(phrase, self.head)
        for gone in ("61.5%", "where pinned", "Asherah; KU-NI-SU", "roughly 28 meanings"):
            self.assertNotIn(gone, self.head)

    def test_sample_readings(self):
        for rid, lines in {
                "HT13": ("RE-ZA (name) 5 1/2", "TOTAL 130 1/2", "Arithmetic:"),
                "HT34": ("KI-RO (owed?) 37", "PU (commodity-class word) ~1/8?",
                         "200, 2, 245, 100, 70, **30**; this text has 200, 2, 245, 100, 70, **37**."),
                "IOZa2": ("Inscription with words of the libation formula", "[formula, part 1] A-TA-I-*301-WA-JA",
                          "[formula, part 6] SI-RU-TE", "[after the formula] TA-NA-RA-TE-U-TI-NU"),
                "HTZf163": ("Inscription on a vessel, a wall or another object; what it was for is not known.",),
                "HTWa1022": ("Nodule with a single sign; its meaning is not known.", "(single sign)"),
                "HTWa1001": ("Nodule with a word; what it names is not known.", "(name)"),
                "HT88": ("people(+KA) 20", "KI-KI-NA† (name-slot word after the commodity sign"),
                "HT117a": ("U-MI-NA-SI (place: Amnisos?)",), "ZA21b": ("I-DA (word)",),
                "HT119": ("people(+unread-adjunct) 68", "corrected since, and here too")}.items():
            for line in lines:
                self.assertIn(line, self.reading[rid], rid)

    def test_no_value_claims_leak(self):
        body = self.text.split("\n---\n", 1)[1]
        for forbidden in ("Asherah", "sacred/divine", "= Semitic", "cognate with"):
            self.assertNotIn(forbidden, body)

    def test_no_label_that_says_more_than_is_known(self):
        """The labels replaced in edition 5.9 stand in the apparatus only."""
        readings = "\n".join(self.reading.values())
        for gone in ("Cult/libation", "personal-name", "identity tag", "WHAT label", "object label",
                     "Named-allocation", "muster", "dedicant", "gang", "occupation class", "personnel", "OWED/DEFICIT",
                     "divine-title", "invocation", "predicate", "petition", "disbursement", "(place)",
                     "hard linguistic frontier", "61.5%", "genre: ", "register: ", "{", " 1/8", " 5/8"):
            self.assertNotIn(gone, readings)

    def test_the_files_are_those_of_the_ledger(self):
        """A number changed by hand, or an input changed since the last run. The hashes are those of the texts with
        plain line ends, which a checkout on Windows may turn into others."""
        sha = lambda rel: hashlib.sha256((ROOT / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        self.assertEqual(hashlib.sha256(MD.read_bytes()).hexdigest(), self.ledger["output_sha256"])
        inputs = {"edition4": "CORPUS_TRANSLATION.md", "corpus": "data/lineara.xyz/inscriptions.json",
                  "corpus_current": "data/corpus_current/linear_a_current.json",
                  "r573_source": "analysis/r573_corpus_translation_v3.py",
                  "r693_shared_formants": "reports/r693/shared_formants.tsv",
                  "r696_stem_equations": "reports/r696/stem_equations.tsv",
                  "r708_collation": "reports/r708/collation.json",
                  "r709_collation": "reports/r709/plate_collation_errata.json"}
        self.assertEqual({k: sha(rel) for k, rel in inputs.items()}, self.ledger["input_hashes"])

    def test_the_script_prints_this_edition(self):
        """A label changed in r700 without a new run."""
        spec = importlib.util.spec_from_file_location("r700_test", ROOT / "analysis" / "r700_reading_edition.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        text, result = mod.build()
        self.assertTrue(text == self.text, "run analysis/r700_reading_edition.py again")
        self.assertEqual(json.loads(json.dumps(result)), self.ledger)

    # ------------------------------------------------------------------------------ this text and the corrected corpus
    def how(self, rid: str) -> str:
        """Counted without r700: a text is a list of tokens, a token its signs with what joins them; lost signs and
        brackets are left out. A + for a - is another text (one compound sign and not a word of two)."""
        def plain(tokens):
            out = []
            for t in tokens:
                signs = [(p[:1], p.strip("-+[]? ")) for p in re.findall(r"[-+]?[^-+]+", t.replace(LOST, ""))]
                signs = [(join, sign) for join, sign in signs if sign]
                if signs or t in ("\n", DIVIDER):
                    out.append([signs[0][1], *signs[1:]] if signs else t)
            return out
        old, new = self.digital[rid], self.current[rid]
        return "" if old == new else "damage" if plain(old) == plain(new) else "text"

    def test_a_record_says_where_it_was_corrected_since(self):
        count = collections.Counter()
        for rid, reading in self.reading.items():
            mark = re.search(r" · corrected since(?: \((text|damage)\)|, and here too)\*\*\n", reading)
            how = self.how(rid)
            count[how] += 1
            self.assertEqual(mark and (mark.group(1) or "text"), how or None, rid)
            self.assertEqual("and here too" in reading.split("\n", 1)[0], rid == "HT119")
        self.assertEqual((count["text"] + count["damage"], count["damage"]), (443, 243))
        # the edition speaks of the corrected corpus as it was before 25 December 2026 (R764)
        paper = load(ROOT / "reports" / "r750" / "short_paper_numbers.json")["on_the_version_before"]["corpus"]
        self.assertEqual((paper["text_corrected"], paper["by_marks_of_damage_alone"]), (443, 243))
        self.assertIn("reads 443 of the 1,721 records otherwise, 243 of them only by a break or a lost sign", self.head)

    def test_a_note_gives_every_corrected_whole_number(self):
        """24 records: HT 119 is corrected here too, and three of the 24 have no text at all in the corrected corpus."""
        rx = re.compile(r"^- The corrected corpus has (?:the whole numbers? ([\d, *]+)|no whole number); "
                        r"this text has ([\d, *]+|none)\.$", re.M)
        split = lambda s: re.findall(r"\d+", s or "")
        differ = [k for k in self.reading if numbers(self.digital[k]) != numbers(self.current[k])]
        self.assertEqual(len(differ), 25)
        self.assertIn("In 25 records a whole number differs", self.head)
        noted = {}
        for rid, reading in self.reading.items():
            for m in rx.finditer(reading):
                self.assertNotIn(rid, noted)
                noted[rid] = m
                self.assertEqual(split(m.group(1)), numbers(self.current[rid]), rid)
                self.assertEqual(split(m.group(2)), numbers(self.digital[rid]), rid)
                self.assertIn("**", m.group(0))
                bold = [collections.Counter(re.findall(r"\*\*(\d+)\*\*", g or "")) for g in m.groups()]
                here, there = (collections.Counter(numbers(d[rid])) for d in (self.digital, self.current))
                self.assertEqual((there - here, here - there), (bold[0] - bold[1], bold[1] - bold[0]), rid)
        empty = {k for k in differ if "The corrected corpus has no text here" in self.reading[k]}
        self.assertEqual(empty, {"HT86b", "MA4b", "PEZg5"})
        self.assertEqual(set(noted) | empty | {"HT119"}, set(differ))
        # one of three equal numbers is the erased one: that after *317 (GORILA III 9, .3)
        self.assertIn("this text has 3, 2, 2, **2**, 13, 2, 2, 2, 3.", self.reading["ARKH3a"])

    def test_records_without_a_text_of_their_own_and_find_places(self):
        has = lambda tokens: [t for t in tokens if t not in ("\n", DIVIDER, LOST, "None")]
        empty = [k for k in self.reading if has(self.digital[k]) and not self.current[k]]
        twice = {}
        for rid, reading in self.reading.items():
            m = re.search(r"^- The corrected corpus has no text here: (the signs are erased on the clay|"
                          r"the piece was entered twice, and (\S+) keeps the text)\.$", reading, re.M)
            self.assertEqual(bool(m), rid in empty, rid)
            if m and m.group(2):
                twice[rid] = m.group(2)
        self.assertEqual((len(empty), len(twice)), (12, 9))
        flags = {k: str((r.get("r710") or {}).get("flags")) for k, r in load(CURRENT).items()}
        for rid, other in twice.items():
            self.assertIn("duplicate_record", flags[rid])
            self.assertTrue(has(self.current[other]), (rid, other))
            self.assertIn(other, flags[rid].replace(" ", ""))
        old, new = load(DIGITAL), load(CURRENT)
        moved = {k: new[k]["site"] for k in old if old[k]["site"] != new[k]["site"]}
        place = re.compile(r"^- The find place(?:, which is missing here,)? is (.+?) in the corrected corpus", re.M)
        noted = {k: m.group(1) for k, r in self.reading.items() if (m := place.search(r))}
        self.assertEqual(noted, moved)
        fields = {k: r.split("\n", 1)[0].strip("*").split(" · ") for k, r in self.reading.items()}
        dates = [k for k, f in fields.items() if f[2] == "no period stamp" and new[k].get("context")]
        kinds = [k for k, f in fields.items() if f[1].split(" [")[0] != new[k]["support"]]
        self.assertIn(f"Besides, {len(moved)} find places are wrong or missing, {len(empty)} records hold nothing but "
                      f"erased signs or a piece that was entered twice, {len(dates)} dates are missing, and "
                      f"{len(kinds)} objects are of another kind there.", self.head)

    def test_the_words_that_may_be_incomplete(self):
        """Read from the printed edition: of the words marked as names and as words, those that the corrected corpus has
        at a break or with a lost sign, and no whole one like them left."""
        found = collections.Counter()
        for rid, reading in self.reading.items():
            left = collections.Counter()
            for t in self.current[rid]:
                bare = re.sub(r"-{2,}", "-", re.sub(r"\[[? ]\]|\[|\]", "", t)).strip("-+")
                left[bare, "[" in t or "]" in t] += 1
            lines = "\n".join(x for x in reading.split("\n") if x.startswith(">"))
            for word, label in re.findall(r"(?<!\S)([^\s†‡]+)[†‡]* \((name|word)\b", lines):
                found[label] += 1
                for broken in (False, True):
                    if left[word, broken]:
                        left[word, broken] -= 1
                        found[label, broken] += 1
                        break
        self.assertEqual((found["name"], found["name", True], found["word"], found["word", True]), (768, 235, 170, 59))
        self.assertIn("235 of the 768 words marked as names and 59 of the 170 marked as words stand at a break",
                      self.head)

    # -------------------------------------------------------------------------------------------- the sums in the notes
    def rows(self, rid: str) -> list:
        """The rows of the corrected text: the signs and words, and the number (whole numbers and halves)."""
        out, row = [], []
        for t in self.current[rid] + ["\n"]:
            if t != "\n":
                row.append(t)
                continue
            value = sum(map(int, numbers(row))) + 0.5 * row.count("¹⁄₂")
            out.append((" ".join(t for t in row if t not in (DIVIDER, "¹⁄₂") and t not in numbers(row)), value))
            row = []
        return out

    def test_the_sums_that_the_notes_give(self):
        add = lambda rid, wanted: [v for head, v in self.rows(rid) if wanted(head) and v]
        self.assertEqual(add("HT34", lambda h: h in ("SA+MU+KU", "PA₃", "KI-RO")), [100, 70, 30])
        self.assertEqual(add("HT118", lambda h: h not in ("KI", "KU-RO")), [15, 6, 4, 10])
        self.assertEqual(add("HT118", lambda h: h == "KI"), [10, 4, 1, 15])
        self.assertEqual(add("HT118", lambda h: h == "KU-RO"), [30])
        self.assertEqual(add("HT122a", lambda h: h in ("KU-RO", "KU-DA")), [31, 1])
        self.assertEqual(add("HT122b", lambda h: "KU-RO" in h), [65, 97])
        self.assertEqual(31 + 1 + 65, 97)
        rows = self.rows("HT127b")
        first = next(i for i, (h, _) in enumerate(rows) if h.startswith("KU-RO"))
        self.assertEqual((rows[-1][1], sum(v for _, v in rows[first:-1])), (292, 292 - 14))
        self.assertIn("14", numbers(self.digital["HT127b"]))
        a, b = [v for _, v in self.rows("ZA15a") if v], [v for _, v in self.rows("ZA15b") if v]
        self.assertEqual((sum(a[:5]), len(a[5:]), sum(a[5:]) + b[0], b[1:]), (78.5, 3, 17, [78, 17]))
        for sign, there, here in (("*304", 15, 15), ("OLE", 18, 17)):
            self.assertEqual(sum(add("HT116a", lambda h: h.split(" ")[-1].split("+")[0] == sign)), there)
            self.assertEqual(add("HT116b", lambda h: h.split("+")[0] == sign), [here])
        for rid, words in {"HT34": "100 less 70 is 30", "HT118": "together 35, where KU-RO has 30",
                           "HT122b": "The grand total, 97, is this total, 65", "HT127b": "too large by just this 14",
                           "ZA15b": "make 78 1/2", "HT116b": "its oil makes 18, where 17 stands here"}.items():
            self.assertIn(words, self.reading[rid])

    def test_the_dividers_that_were_taken_back(self):
        for rid in ("HT27b", "HT140", "HTW231c"):
            self.assertEqual(self.digital[rid].count(DIVIDER), self.current[rid].count(DIVIDER), rid)
        lines = " ".join(self.current["HT62+73"]).split(" \n ")
        self.assertEqual(lines[14], DIVIDER + " 1")
        self.assertIn(f"SI[ {DIVIDER} ]I-PI-NA-MA", " ".join(self.current["IOZa2"]))
        for rest in ("I-PI-NA-MA[ ]I-KU", "I-NA-JA-RE-TA[ ]QA"):
            self.assertIn(rest, " ".join(self.current["APZa2"]))
        self.assertEqual({k for k, r in self.reading.items() if "\n- Taken back" in r},
                         {"HT27b", "HT140", "HTW231c", "HT62+73", "IOZa2", "APZa2"})

    def test_the_numbers_of_the_preface_are_the_papers(self):
        paper = load(ROOT / "reports" / "r750" / "short_paper_numbers.json")["on_the_version_before"]
        t, u = paper["totals"], paper["understood"]
        self.assertEqual((t["with_a_list"], t["agree_with_the_list"], t["agree_with_the_list_exactly"],
                          len(t["damaged_lists_that_do_not"])), (23, 13, 9, 8))
        self.assertIn("23 totals close a list that can be added up; 13 of them agree with it within one unit, nine "
                      "exactly, and eight of the ten others have a damaged list", self.head)
        self.assertEqual(paper["order"]["word_first"], [112, 113])
        self.assertIn("the word comes first in 112 of 113", self.head)
        sides = u["by_support"]
        self.assertEqual((u["everything_written"], u["can_be_followed"][1], sides["tablets"][2],
                          sides["nodules and other sealings"][2], sides["roundels"][2]), (3932, 47, 65, 2, 37))
        self.assertIn("47% of everything written and not damaged (3,932 numbers, signs and words)", self.head)
        self.assertIn("on tablets it is 65%, on nodules and other sealings 2%, on roundels 37%", self.head)
        names = load(ROOT / "reports" / "r757" / "names_and_endings_again.json")
        p = {k: v["p"] for k, v in names["names_by_list"].items()}
        self.assertEqual([round(p[k], d) for k, d in (("second, as_printed", 3), ("joined, as_printed", 3),
                                                      ("first, six_entries_moved", 2))], [0.001, 0.015, 0.16])
        for words in ("0.001 with the second and 0.015 with both joined", "put among the other words, it is 0.16"):
            self.assertIn(words, self.head)
        real = names["real_names"].values()
        self.assertEqual((sum(x["samples"] for x in real), sum(x["p_below_0.01"] for x in real)), (32, 0))
        first = names["whole_names"]["the_first_rules"]
        self.assertEqual((len(first["found"]), round(first["p"], 2)), (3, 0.07))
        self.assertIn("by the rules before that it is three (p = 0.07, R757)", self.head)
        r688 = load(ROOT / "reports" / "r688" / "power_audit.json")
        self.assertEqual(sum(x["testable_with_same_length_comparand"] for x in r688["census"].values()), 5)
        self.assertIn("of 66 cases only five could have passed at all", self.head)


if __name__ == "__main__":
    unittest.main()
