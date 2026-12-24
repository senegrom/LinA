"""The counts behind the notes in the older documents (R757): the report is made again, the documents have the numbers
that it gives, each count is tried on a small input, and the pages at the top that a script writes are what the script
writes."""
import contextlib
import importlib.util
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "analysis/r757_counts_behind_the_notes.py"
PAGES = {   # script: (the page's name in it, the names of its other outputs)
    "analysis/r655_clean_core_reader.py": ("OUT", ("OUT_RESULTS", "OUT_JSON")),
    "analysis/r656_clean_core_recurrence_audit.py": ("OUT_MD", ("OUT_RESULTS", "OUT_JSON", "OUT_TSV")),
    "analysis/r659_numbered_sign_ecology_priority.py": ("OUT_MD", ("OUT_RESULTS", "OUT_JSON", "OUT_TSV", "OUT_PRED")),
    "analysis/r663_star118_function_dossier.py": ("OUT_MD", ("OUT", "OUT_JSON", "OUT_TSV", "OUT_PRED")),
}


def load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def flat(rel: str) -> str:
    """A document in one line, without the marks of a quotation at the beginning of lines."""
    text = (ROOT / rel).read_text(encoding="utf-8")
    return " ".join(re.sub(r"(?m)^> ?", "", text).split())


def record(site: str, support: str, *pairs) -> dict:
    return {"site": site, "support": support, "transliteratedWords": [a for a, _ in pairs],
            "words": [b for _, b in pairs]}


class TheCounts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load("r757_counts_test", SCRIPT)
        cls.d = cls.m.build()

    def test_the_report_is_made_again(self):
        self.assertEqual(json.loads(self.m.OUT_JSON.read_text(encoding="utf-8")), json.loads(json.dumps(self.d)))
        self.assertEqual(self.m.OUT_RESULTS.read_text(encoding="utf-8"), self.m.text(self.d))

    def test_what_the_long_paper_says(self):
        paper, d = flat("PAPER_admin_system.md"), self.d
        a, core, alike = d["animals"], d["clean_core"], d["written_alike"]
        by = a["after_the_sign"]
        self.assertIn(f"come to {by['sheep']} sheep, {by['goats']} goats, {by['cattle']} cattle and {by['pigs']} pig",
                      paper)
        self.assertEqual(sorted(a["after_a_compound"].values()), [2, 11])
        self.assertIn("11 sheep on ZA 9 and 2 goats on PH(?) 31a stand after a compound", paper)
        self.assertEqual((a["at_zakros"]["ZA22"], a["at_zakros"]["ZA26a"], a["at_zakros"]["ZA26b"]), (102, 13, 7))
        self.assertAlmostEqual(d["formula"]["with_a_main_word"], 35, delta=1)
        self.assertIn("stand on about 35 records, all from Crete", paper)
        self.assertLessEqual(set(d["formula"]["find_places"]), {
            "Iouktas", "Palaikastro", "Syme", "Knossos", "Apodoulou", "Kophinas", "Platanos", "Poros Herakleiou",
            "Prassa", "Psykhro", "Troullos", "Vrysinas", "Zakros"})
        r = d["roundels"]["what_stands_on_them"]
        self.assertEqual((d["roundels"]["with_a_text"], r["vessel"], r["person"], r["animal"] + r["helmet"]),
                         (92, 25, 8, 4))
        self.assertNotIn("goods", r)
        self.assertIn("of the 92 roundels of Khania with a text 25 have the sign of a vessel, eight that of a person "
                      "and four", paper)
        self.assertIn(f"{core['marked_as_broken_in_the_uncorrected_glyphs']} of the 93 are marked as broken in the "
                      f"corpus itself, and {core['the_same_and_whole']} stand unchanged and whole", paper)
        self.assertEqual((len(alike["words"]), len(alike["places"])), (11, 3))
        self.assertIn(f"place-like words are {alike['place_like_among_them']} of the 1,835 compared (p = "
                      f"{alike['p_of_so_many_places']}, counted afterwards)", paper)
        self.assertEqual((d["first_words"]["roundels"], d["first_words"]["other_records"]), ([4, 61], [77, 499]))
        self.assertIn("four of their 61 first words begin with `A-` and 77 of 499 elsewhere", paper)
        offices = d["offices_by_r547"]
        self.assertEqual([offices[k]["expected_elsewhere"] for k in ("exact_words", "marks_of_a_break_taken_off")],
                         [20.0, 31.1])
        self.assertIn("31 expected and 2 found", paper)

    def test_what_the_pages_and_the_documents_of_august_say(self):
        d = self.d
        state = d["clean_core"]["in_the_corrected_corpus"]
        self.assertEqual(state, {"the same": 65, "broken": 14, "gone": 2, "read otherwise": 12})
        self.assertIn("28 of the 93 no longer stand as clean, whole tokens: 14 are broken, two are gone, and twelve "
                      "read otherwise", flat("CLEAN_CORE.md"))
        s = d["scales"]
        self.assertEqual((s["alone"], s["before_a_number"], s["in_words_or_compounds"]), (6, 6, 20))
        self.assertEqual([len(s[k]) for k in ("both", "tablets_with_it_alone", "tablets_with_wool_or_cloth")],
                         [3, 4, 5])
        self.assertIn("the sign stands alone six times and not three, each time with a number, and 20 times in words",
                      flat("STAR118_DOSSIER.md"))
        self.assertEqual([d["usable_words"][k] for k in ("with_16_or_more", "the_others", "signs")],
                         [["*301"], [2, 14], 22])
        self.assertIn("the other 21 signs stand in 2 to 14 usable ones", flat("SIGN_PRIORITY.md"))
        cut = d["cut_fractions"]
        for page in ("docs/R684_TYPED_OPAQUE_FRONTIER.md", "docs/SEMANTIC_FRAME_EDITION.md",
                     "docs/SEMANTIC_FRAME_EDITION_V2.md", "docs/SEMANTIC_FRAME_EDITION_V3.md"):
            self.assertIn(f"{cut['cut_in_two']} of the {cut['fractions']} fractions", flat(page), page)
        rows = d["review_rows"]
        self.assertIn(f"{rows['marks_of_doubt']} are only marks of doubt, {rows['codes_not_in_our_table']} hang on two "
                      "signs", flat("docs/R679_SOURCE_FAMILY_ALIGNMENT.md"))
        self.assertIn(f"agree in {rows['agree_without_the_first_three']} of {rows['slots']} slots, 94%",
                      flat("docs/R679_SOURCE_FAMILY_ALIGNMENT.md"))
        alike = d["written_alike"]
        self.assertEqual((len(alike["in_slots_of_names"]), len(alike["of_these_by_the_first_rules"])), (6, 4))
        self.assertIn("by the rules before that it is four of eight",
                      flat("docs/R683_ONOMASTIC_SELECTIVITY_CALIBRATION.md"))

    def test_what_state_and_findings_say(self):
        d, state, findings = self.d, flat("STATE.md"), flat("FINDINGS.md")
        je, places, kinds = d["terminal_je"], d["nodules"], d["kinds_of_signs"]
        self.assertEqual((len(je["words"]), [n for *_, n in je["words"]]), (5, [False] * 5))
        said = f"None of the five has a number after it (p = {je['p_that_none_has_a_number']:.2f})"
        self.assertIn(said, state)
        self.assertIn(said, findings)
        self.assertEqual([sum(x[i] for x in places.values()) for i in (0, 1)], [883, 759])
        self.assertIn(f"{places['Haghia Triada'][1]} of these at Haghia Triada", findings)
        self.assertIn(f"{kinds['different']}: {kinds['read']}, {kinds['assigned to a class']}, {kinds['plain words']} "
                      f"and {kinds['opaque']}, R757)", state)

    def test_the_counts_by_hand(self):
        ewe, ram, she_goat = "\U00010610", "\U00010611", "\U00010613"
        self.assertEqual([self.m.names(x) for x in (ewe, ram, she_goat)], [["AB021F"], ["AB021M"], ["AB022F"]])
        layer = {"ZA1": record("Zakros", "Tablet", ("*21F", ewe), ("7", "x"), ("*21M", self.m.LOST + ram), ("2", "x"),
                               ("*22F", she_goat), ("\n", "\n"), ("5", "x"), ("KU-*21F", "\U00010632" + ewe),
                               ("9", "x"))}
        got = self.m.animals(layer)
        self.assertEqual((got["after_the_sign"], got["at_zakros"]), ({"sheep": 9}, {"ZA1": 9}))
        two = {"IOZa1": record("Iouktas", "Stone vessel", ("JA-SA-SA-RA-ME", "x")),
               "HT1": record("Haghia Triada", "Tablet", ("SI-RU-TE", "x")),
               "THEZb1": record("Thera", "Clay vessel", ("A-RE-SA-NA", "x"))}
        self.assertEqual(self.m.formula(two), {"records_that_are_no_tablet_or_sealing": 2, "with_a_main_word": 1,
                                               "find_places": {"Iouktas": 1}})
        # four whole words, one of them before a number; one in -JE, without a number: one of the three others in four
        je = {"T1": record("Thera", "Clay vessel", ("A-JE", "x"), ("KA-RA", "x"), ("5", "x"), ("KA-RU", "x"),
                           ("\n", "\n"), ("RA-TA", "x"), ("KA-JE", "x" + self.m.LOST))}
        self.assertEqual(self.m.terminal_je(je), {"words": [["T1", "A-JE", False]], "all_whole_words": 4,
                                                  "of_these_before_a_number": 1, "p_that_none_has_a_number": 0.75})
        two = {"W1": record("Khania", "Nodule", ("KU", "x")), "W2": record("Khania", "Nodule", ("KU", "x"), ("5", "x")),
               "W3": record("Khania", "Nodule", ("[?]", "x")), "W4": record("Khania", "Roundel", ("KU", "x"))}
        self.assertEqual(self.m.nodules(two, lambda t: t != "[?]"), {"Khania": [2, 1]})
        self.assertAlmostEqual(self.m.tail(1, 1, 1, 4), 0.25)
        self.assertAlmostEqual(self.m.tail(2, 2, 2, 4), 1 / 6)


class ThePagesAreWhatTheScriptsWrite(unittest.TestCase):
    """A note put into such a page by hand is lost at the next run (R655's was, until R757)."""

    def test_every_page_is_made_again(self):
        same = lambda p: p.read_bytes().replace(b"\r\n", b"\n")
        for rel, (page, others) in PAGES.items():
            mod = load("r757_page_" + Path(rel).stem[:4], rel)
            with self.subTest(script=rel), tempfile.TemporaryDirectory() as tmp:
                real = {name: getattr(mod, name) for name in (page, *others)}
                for name, path in real.items():
                    setattr(mod, name, Path(tmp) / path.name)
                shutil.copy(real[page], getattr(mod, page))        # two of the scripts keep what stands below a mark
                with contextlib.redirect_stdout(io.StringIO()):
                    mod.main()
                for name, path in real.items():
                    self.assertEqual(same(getattr(mod, name)), same(path), path.name)


if __name__ == "__main__":
    unittest.main()
