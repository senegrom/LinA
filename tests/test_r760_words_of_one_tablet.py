"""R760 (do the words of one tablet end alike?): what counts as a word, the count, the label and the sentences on
made-up tablets, the known cases, the design and the report (analysis/r760_words_of_one_tablet.py)."""
import importlib.util
import itertools
import json
import random
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r760_words_of_one_tablet.py"
REPORT = ROOT / "reports" / "r760" / "words_of_one_tablet.json"
RESULTS = ROOT / "analysis" / "r760_words_of_one_tablet_results.txt"
LISTS = ROOT / "reports" / "r760" / "linear_b_lists.tsv"             # not in the repository: no licence
LOST, DOT, SYLLABLE, ONE = "\U0001076b", "\U00010101", "\U00010600", "\U00010107"
SIGNS = [c + v for c in "DKMNPRST" for v in "AEIU"]


def load():
    spec = importlib.util.spec_from_file_location("test_r760", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["test_r760"] = mod
    spec.loader.exec_module(mod)
    return mod


def record(text: str, site="Haghia Triada", support="Tablet", findspot="Casa Room 7", scribe="", line=None) -> dict:
    """A record from rows parted by '/'. A number has as many strokes as it says, a word one glyph for each sign, a
    bracket stands for a lost sign. `line`: the line of text, if it is to have a break that the words do not show."""
    tokens = [t for row in text.split(" / ") for t in (*row.split(), "\n")][:-1]
    glyph = lambda t: (t if t in ("\n", DOT, LOST) else ONE * int(t) if t.isdigit() else
                       LOST * t.startswith("]") + SYLLABLE * (t.count("-") + 1) + LOST * t.endswith("["))
    glyphs = [glyph(t) for t in tokens]
    return {"transliteratedWords": tokens, "words": glyphs, "parsedInscription": line or "".join(glyphs),
            "support": support, "site": site, "findspot": findspot, "scribe": scribe}


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()

    def words(self, *texts, **named) -> dict:
        corpus = {**{f"X{i}": record(t) for i, t in enumerate(texts, 1)}, **named}
        return {x.name: ["-".join(w) for w in x.words] for x in self.m.lists(corpus)}


class TheReader(Base):
    def test_the_only_word_of_a_row_with_a_number(self):
        text = f"KA-NU 3 / DI-NA-U TA-RA 2 / MI-MI / TE 4 / GRA 7 / RA₂-TI {DOT} GRA 5 / {DOT} / 9"
        self.assertEqual(self.words(text), {"X1": ["KA-NU", "RA₂-TI"]})
        # a word that comes back counts once
        self.assertEqual(self.words("KA-NU 3 / PA-I 1 / KA-NU 5"), {"X1": ["KA-NU", "PA-I"]})

    def test_a_broken_word(self):
        self.assertEqual(self.words("PA-DE[ 1 / ]SA-RA 2 / KA-NU 3"), {"X1": ["KA-NU"]})
        # it does not count, but its row has two words
        self.assertEqual(self.words("TA-RA PA-DE[ 1 / KA-NU 3"), {"X1": ["KA-NU"]})
        # a sign that cannot be read
        self.assertEqual(self.words("TA-[?]-RA 1 / [?]-DE 2 / KA-NU 3"), {"X1": ["KA-NU"]})

    def test_a_word_beside_a_break(self):
        # the lost sign shows in the glyphs of the word only
        x = record("TA-RA 1 / KA-NU 3")
        x["words"][0] += LOST
        self.assertEqual(self.words(X=x), {"X": ["KA-NU"]})
        # or in the line of text only, before the word or after it
        for torn in (LOST + SYLLABLE * 2 + ONE, SYLLABLE * 2 + LOST + ONE):
            y = record("TA-RA 1 / KA-NU 3", line=torn + "\n" + SYLLABLE * 2 + ONE * 3)
            self.assertEqual(self.words(X=y), {"X": ["KA-NU"]})
        # a break at another place of the row does no harm
        self.assertEqual(self.words(f"TA-RA {DOT} 1 {LOST} / KA-NU 3"), {"X1": ["TA-RA", "KA-NU"]})

    def test_words_of_account_and_totals(self):
        text = ("A-DU 3 / KI-RO 4 / SA-RA₂ 1 / KU-RA 130 / KU-RO 9 / KU-RO TE-TE 9 / KU-RO[ TE-TE 9 / "
                "PO-TO-KU-RO DA-DA 9 / KA-NU 3 / KU-RE 1")
        self.assertEqual(self.words(text), {"X1": ["KA-NU", "KU-RE"]})

    def test_what_is_no_word(self):
        text = "*21-*118 3 / SI-VIN 2 / SA-AROM 6 / *402-VS 1 / DA+RE-NA 1 / *301-NA 2 / NA-*301 5"
        self.assertEqual(self.words(text), {"X1": ["*301-NA", "NA-*301"]})

    def test_the_sides_of_a_tablet(self):
        got = self.words(HT901a=record("KA-NU 3 / PA-I 1"), HT901b=record("KA-NU 1 / TA-RA 2"),
                         HT154a=record("DI-RA 1"), HT154b=record("DI-RE 1"), HT902=record("KA-NU 2"))
        # a word on two tablets stands on both; the pieces of HT 154 are no sides of one tablet
        self.assertEqual(got, {"HT901": ["KA-NU", "PA-I", "TA-RA"], "HT154a": ["DI-RA"], "HT154b": ["DI-RE"],
                               "HT902": ["KA-NU"]})

    def test_tablets_bars_and_lames_alone(self):
        kinds = {"A": "Nodule", "B": "3-sided bar", "C": "Lames (short thin tablet)", "D": "Roundel", "E": "Tablet"}
        got = self.words(**{k: record("KA-NU 3", support=support) for k, support in kinds.items()})
        self.assertEqual(sorted(got), ["B", "C", "E"])

    def test_the_tablets_that_are_left_out(self):
        some = {k: record("KA-NU 3") for k in ("HT104", "HT9b", "HT86a", "HT10a")}
        self.assertEqual([x.name for x in self.m.lists(some)], ["HT10"])
        self.assertEqual([x.name for x in self.m.lists(some, without=())], ["HT104", "HT9", "HT86", "HT10"])
        self.assertEqual(len(self.m.SEEN), 13)

    def test_the_find_place_and_the_hand(self):
        some = {"HT1a": record("KA-NU 3", scribe="HT Scribe 9"), "HT1b": record("KA-RE 3", scribe="HT Scribe 9"),
                "HT2a": record("KA-NU 3", scribe="HT Scribe 9"), "HT2b": record("KA-RE 3", scribe="HT Scribe 2"),
                "ZA1": record("KA-NU 3", site="Zakros", findspot="a house")}
        self.assertEqual([(x.site, x.place, x.hand) for x in self.m.lists(some)],
                         [("Haghia Triada", "Casa Room 7", "HT Scribe 9"), ("Haghia Triada", "Casa Room 7", ""),
                          ("Zakros", "", "")])

    def test_words_set_aside(self):
        x = {"X1": record("KA-NU 3 / TA-RA 1")}
        self.assertEqual([t.words for t in self.m.lists(x, aside={"X1": {0}})], [(("TA", "RA"),)])
        # the word that is set aside still keeps its row from having one word only
        y = {"X1": record("KA-NU TA-RA 1 / PA-I 2")}
        self.assertEqual([t.words for t in self.m.lists(y, aside={"X1": {0}})], [(("PA", "I"),)])


class TheCount(Base):
    def tablets(self, *rows, place="p") -> list:
        """(name, 'A-B-C D-E-F') or (name, words, find place)"""
        signs = lambda text: tuple(tuple(w.split("-")) for w in text.split())
        return [self.m.Tablet(name, "X", rest[0] if rest else place, "", signs(text)) for name, text, *rest in rows]

    def test_one_word_in_two_forms(self):
        same = lambda a, b, q=-1: self.m.one_word_twice(tuple(a.split("-")), tuple(b.split("-")), q)
        # the same without the last sign; one sign apart; a sign put before it
        self.assertTrue(same("KU-PA-NU", "KU-PA-TU") and same("KU-RO", "KU-RA"))
        self.assertTrue(same("KU-PA-NU", "KU-RA-NU") and same("A-KU-PA-NU", "KU-PA-NU"))
        # two signs apart, or words of two signs that begin otherwise
        self.assertFalse(same("KU-PA-NU", "DI-RA-NU") or same("KA-NU", "PA-NU") or same("PA-NU", "KA-PA-NU"))
        # the sign that is held is not looked at: the answer is the same whatever it is
        for a, b in itertools.product(("KU-PA-NU", "DA-ME", "SA-RA-DU-TI"), ("KU-PI-RE", "DA-MI", "RA-DU-TA")):
            answers = {same(a.rsplit("-", 1)[0] + "-" + x, b.rsplit("-", 1)[0] + "-" + y)
                       for x, y in itertools.product(("NU", "TI"), repeat=2)}
            self.assertEqual(len(answers), 1, (a, b))
        # the same for the first sign and the last but one
        self.assertTrue(same("KU-PA-NU", "DI-PA-NU", 0) and same("KU-PA-NU", "KU-RA-NU", -2))

    def test_a_small_case_by_hand(self):
        """Tablet A has three words in -TI, tablet B two in -RE, all of one length. A has three pairs of half a vote, B
        one pair of a whole one: V = 2.5, and 4 of 4 pairs are alike. The five signs can be dealt in ten ways: once as
        here (2.5), six times two -TI on A (0.5), three times one (0.5 on A, 1 on B). So the mean is 1.0, the spread
        the root of 0.45, z = 2.24 and p = 1/10. Two words share a sign with the chance (3 x 2 + 2 x 1) / (5 x 4)."""
        some = self.tablets(("A", "KA-NU-TI DE-MA-TI PU-SI-TI"), ("B", "TA-ME-RE NI-DU-RE"))
        got = self.m.measure(some, deals=6000)
        self.assertEqual((got["words"], got["pairs"], got["alike"], got["expected"]), (5, 4, 4, 1.6))
        self.assertEqual((got["votes"], got["votes_expected"]), (2.5, 1.0))
        self.assertAlmostEqual(got["z"], 2.24, delta=0.1)
        self.assertAlmostEqual(got["p"], 0.1, delta=0.02)
        self.assertEqual(got["surplus"], {"A": 0.9, "B": 0.6})
        self.assertEqual((self.m.strongest(got), self.m.strongest(got, 3)), (["A"], ["A", "B"]))

    def test_a_pair_counts_once_on_the_shorter_tablet(self):
        some = self.tablets(("A", "KA-NU-TI DE-MA-TI PU-SI-RE"), ("B", "DE-MA-TI KA-NU-TI"))
        x = self.m.Pairs(some)
        self.assertEqual(sorted((v, name) for _, _, v, name in x.pairs), [(0.5, "A"), (0.5, "A"), (1.0, "B")])
        self.assertEqual([(v, name) for _, _, v, name in x.alike()], [(1.0, "B")])

    def test_what_is_dealt(self):
        """The signs move among the words of one find place and one length; the two words that stand at p and at q go
        with those of p, which has more."""
        some = self.tablets(("A", "KA-NU-TI DE-MA-RE KA-TA", "p"), ("B", "PU-SI-NA TA-ME-DU NI-SA", "p"),
                            ("C", "MI-DU-PA RA-KU-SE", "q"), ("D", "SI-SA-KI TE-NE-MU", "q"),
                            ("E", "SI-SA-KI TE-NE-MU", "p"))
        x = self.m.Pairs(some)
        self.assertEqual(sorted(sorted("-".join(x.words[i]) for i in g) for g in x.groups),
                         [["DE-MA-RE", "KA-NU-TI", "PU-SI-NA", "SI-SA-KI", "TA-ME-DU", "TE-NE-MU"],
                          ["KA-TA", "NI-SA"], ["MI-DU-PA", "RA-KU-SE"]])
        for signs in x.deals(50, 1):
            for g in x.groups:
                self.assertEqual(sorted(signs[i] for i in g), sorted(x.signs[i] for i in g))
        self.assertEqual(x.signs, [w[-1] for w in x.words])                          # the true ones have not changed

    def test_the_order_of_the_tablets_does_not_matter(self):
        rng = random.Random(3)
        some = self.tablets(*((f"T{i}", " ".join("-".join(rng.choice(SIGNS) for _ in range(3)) for _ in range(4)))
                              for i in range(12)))
        first = self.m.measure(some, deals=300)
        self.assertEqual(first, {**self.m.measure(some[::-1], deals=300), "surplus": first["surplus"]})
        self.assertEqual(self.m.measure([], deals=3)["p"], 1.0)

    def test_the_rule_of_the_label(self):
        m, last = self.m, lambda p, z=5.0: {"p": p, "z": z}
        rest = [last(0.5, 1.0), last(0.001, 2.67)]
        self.assertEqual(m.label(last(0.0101), last(0.001), rest), m.NOT_FOUND)
        self.assertEqual(m.label(last(0.01), last(0.0501), rest), m.SINGLE)
        self.assertEqual(m.label(last(0.01), last(0.05), rest), m.ENDINGS)                  # 5.00 - 2.67 = 2.33
        self.assertEqual(m.label(last(0.01), last(0.05), [last(0.5, 2.68), last(0.5, 0)]), m.OPEN)


class MadeUpCorpora(Base):
    """Thirty tablets of five words of three signs, at one find place."""

    def corpus(self, word, tablets: int = 30) -> dict:
        rng = random.Random(8)
        return {f"T{i}": record(" / ".join(word(rng, i, j) + f" {j + 1}" for j in range(5))) for i in range(tablets)}

    def label(self, word) -> str:
        return self.m.decide(self.m.lists(self.corpus(word)), 999)["label"]

    def test_endings_that_go_with_the_list(self):
        def word(rng, i, j):                          # three words of five have the ending of their tablet
            return "-".join((rng.choice(SIGNS), rng.choice(SIGNS), SIGNS[i % 15] if j < 3 else rng.choice(SIGNS)))
        self.assertEqual(self.label(word), self.m.ENDINGS)

    def test_endings_at_random(self):
        self.assertEqual(self.label(lambda rng, i, j: "-".join(rng.choice(SIGNS) for _ in range(3))), self.m.NOT_FOUND)

    def test_words_alike_at_every_place(self):
        def word(rng, i, j):                          # the same likeness at the first, the middle and the last place
            return "-".join(SIGNS[(i + q) % 15] if rng.random() < 0.5 else rng.choice(SIGNS) for q in range(3))
        self.assertEqual(self.label(word), self.m.OPEN)

    def test_one_tablet_alone(self):
        def word(rng, i, j):
            return "-".join((rng.choice(SIGNS), rng.choice(SIGNS), "ZU" if i == 0 else rng.choice(SIGNS)))
        found = self.m.decide(self.m.lists(self.corpus(word, tablets=12)), 999)
        self.assertEqual((found["label"], found["strongest"]), (self.m.SINGLE, "T0"))

    def test_two_words_that_share_an_ending_and_two_spellings(self):
        """The tablets on which words end alike, with the words; two spellings of one word are no pair."""
        some = self.m.lists({"HT1": record("KA-NU-TI 1 / DE-MA-TI 2 / PU-SI-RE 1"),
                             "HT2": record("SA-ME-DU 1 / SA-MI-DU 1"), "HT3": record("NI-TA 1 / DE-KU 1")})
        got = self.m.carriers(some, self.m.measure(some, deals=50), 50)
        self.assertEqual((got["tablets"], got["of"]), (1, 2))
        self.assertEqual((got["found"][0]["tablet"], got["found"][0]["alike"]),
                         ("HT1", {"TI": ["DE-MA-TI", "KA-NU-TI"]}))


@unittest.skipUnless(LISTS.exists(), "the lists of Linear B are a local file")
class TheKnownCases(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.archives, cls.persons = cls.m.linear_b()
        cls.known = json.loads(cls.m.KNOWN_JSON.read_text(encoding="utf-8"))

    def test_whole_archives(self):
        """Knossos and Pylos show it, Mycenae and Thebes do not, and the counts are those of the report."""
        for name, some in (("Knossos", self.archives["KN"]), ("Pylos", self.archives["PY"]),
                           ("Mycenae and Thebes", self.archives["MY"] + self.archives["TH"])):
            got, want = self.m.decide(some, 499), self.known["whole_archives"][name]
            self.assertEqual((got["label"], got["strongest"]), (want["label"], want["strongest"]))
            for sign in self.m.PLACES:
                self.assertEqual([got[sign][k] for k in ("pairs", "alike", "expected")],
                                 [want[sign][k] for k in ("pairs", "alike", "expected")])
        labels = [x["label"] for x in self.known["whole_archives"].values()]
        self.assertEqual(labels, [self.m.ENDINGS, self.m.ENDINGS, self.m.NOT_FOUND])

    def test_the_bar(self):
        """Found in 80 of 100 samples or more where it is known; the full label hardly ever where it is false."""
        found = {k: 1 - v[self.m.NOT_FOUND] for k, v in self.known["samples"].items()}
        self.assertGreaterEqual(min(found["Knossos"], found["Pylos"]), 0.8)
        for name, x in self.known["samples"].items():
            if name.endswith("names of persons only"):
                self.assertGreaterEqual(x[self.m.NOT_FOUND], 0.97, name)
        self.assertLessEqual(self.known["samples"]["made-up words, alike at all three places"][self.m.ENDINGS], 0.05)

    def test_a_sample_has_the_sizes_of_linear_a(self):
        whole = self.m.lists(json.loads(self.m.CURRENT.read_text(encoding="utf-8")))
        wanted, rng = self.m.shape(whole), random.Random(4)
        self.assertEqual(self.known["sizes_of_linear_a"]["lists"], self.m.sizes(whole))
        some = self.m.drawn(self.archives["PY"], wanted, rng)
        self.assertEqual([len(x.words) for x in some], [n for n, _, _ in wanted])
        self.assertEqual(len({x.name for x in some}), len(some))
        words = {w for x in self.m.as_rare(some, rng) for w in x.words}
        ends = [w[-1] for w in words]
        share = sum(ends.count(e) - 1 for e in ends) / len(ends) / (len(ends) - 1)
        self.assertTrue(0.02 < share <= 0.026, share)

    def test_words_cut_to_other_lengths_keep_their_endings(self):
        rng = random.Random(5)
        some = self.m.drawn(self.archives["KN"], [(6, "X", "p")] * 30, rng)
        short = self.m.as_short(some, {2: 1, 3: 1, 4: 2}, rng)
        self.assertEqual([[w[-1] for w in x.words] for x in short], [[w[-1] for w in x.words] for x in some])
        old, new = {w for x in some for w in x.words}, [w for x in short for w in x.words]
        self.assertEqual(max(map(len, new)), max(map(len, old)))
        self.assertGreater(sum(len(w) == 2 for w in new), sum(len(w) == 2 for x in some for w in x.words))


class TheWholeCountOnOtherWords(Base):
    """All that the run does, on the tablets of Linear A with other words: every whole word has signs drawn
    at random, so that nothing of it is left but its place and its length."""

    def other_words(self, favourite: float) -> dict:
        """The last sign of a word is, with the chance `favourite`, the one that its tablet likes."""
        rng, corpus = random.Random(11), json.loads(self.m.CURRENT.read_text(encoding="utf-8"))
        for rid, rec in corpus.items():
            likes = random.Random(self.m.tablet_of(rid)).choice(SIGNS)
            words = rec["transliteratedWords"]
            for i, token in enumerate(words):
                if self.m.countable(token):
                    signs = [rng.choice(SIGNS) for _ in token.split("-")]
                    signs[-1] = likes if rng.random() < favourite else signs[-1]
                    words[i] = "-".join(signs)
        return corpus

    def run_on(self, corpus: dict) -> dict:
        real = self.m.uncorrected
        try:                                          # the real uncorrected text would show the real words
            self.m.uncorrected = lambda x: x
            return json.loads(json.dumps(self.m.count(corpus, deals=499, fewer=49), ensure_ascii=False))
        finally:
            self.m.uncorrected = real

    def test_it_runs_to_the_end_and_finds_what_was_put_in(self):
        for favourite, want in ((0.0, self.m.NOT_FOUND), (0.6, self.m.ENDINGS)):
            d = self.run_on(self.other_words(favourite))
            x, t = d["decides"], d["tablets_on_which_words_end_alike"]
            self.assertEqual(x["label"], want)
            self.assertIn("{alike} of {pairs} pairs".format(**self.m.spoken(x["last"])), d["sentence"])
            self.assertEqual((d["sizes"]["tablets"], len(d["beside"]), len(t["found"])), (104, 9, t["tablets"]))
            self.assertEqual(t["found"], sorted(t["found"], key=lambda f: (-f["surplus"], f["tablet"])))
            lines = self.m.results_lines(d)
            self.assertIn(f"LABEL: {want}", lines)
            self.assertEqual(lines[-1], d["sentence"])
            self.assertNotIn("surplus", x["last"])
        # with the endings put in, a tablet that adds much has words with the sign that it likes
        first = t["found"][0]
        self.assertIn(random.Random(first["tablet"]).choice(SIGNS), first["alike"])


class TheReportAndTheDesign(Base):
    def test_it_refuses(self):
        for argv in (["--run"], ["--registered"]):
            with self.assertRaises(SystemExit) as stop:
                self.m.main(argv)
            self.assertIn("nothing was counted", str(stop.exception))

    def test_the_design_has_the_sentences_and_the_numbers(self):
        flat = lambda t: " ".join(t.replace("> ", " ").split())
        text = flat(self.m.DESIGN.read_text(encoding="utf-8"))
        for name, template in (*self.m.SENTENCES.items(), *self.m.ADDED.items()):
            at = 0
            for part in filter(None, map(flat, re.split(r"\{\w+\}", template))):
                self.assertIn(part, text[at:], name)
                at = text.index(part, at) + len(part)
        known = json.loads(self.m.KNOWN_JSON.read_text(encoding="utf-8"))
        for name, x in known["samples"].items():
            if "sizes of Mycenae" not in name:
                self.assertIn("| " + " / ".join(f"{100 * x[k]:.0f}" for k in self.m.LABELS) + " |", text, name)
        for x in known["whole_archives"].values():
            said = self.m.spoken(x["last"])
            self.assertIn(f"{said['alike']} of {said['pairs']}", text)
        n = known["sizes_of_linear_a"]["lists"]
        self.assertIn(f"{n['tablets']} tablets with {n['words_on_tablets']} words, "
                      f"{n['tablets_with_two_or_more']} of them with two words or more, "
                      f"and {n['pairs_on_tablets']} pairs", text)

    def test_every_label_has_its_sentence(self):
        count = {"alike": 40, "pairs": 900, "expected": 25.1, "p": 0.0002}
        other = {**count, "p": 0.2}
        d = {"decides": {"last": count, "strongest": "HT10", "without_the_strongest": other},
             "tablets_on_which_words_end_alike": {"tablets": 30, "of": 66, "expected": 20.5},
             "beside": {k: count for k in self.m.ADDED}}
        for name in self.m.LABELS:
            d["decides"]["label"] = name
            got = self.m.sentence(d)
            self.assertNotRegex(got, r"[{}]")
            self.assertIn("40 of 900 pairs", got)
        d["decides"]["label"], plain = self.m.ENDINGS, self.m.SENTENCES[self.m.ENDINGS]
        self.assertTrue(self.m.sentence(d).endswith(plain[-40:]))
        d["beside"]["clear readings"] = other                                     # not found again on clear readings
        self.assertTrue(self.m.sentence(d).endswith("(40 of 900 pairs, 25.1 expected, p = 0.2)."))

    def test_a_fresh_run_gives_the_committed_report(self):
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(self.m.build(), report)
        self.assertEqual((report["post_hoc"], report["decides"]["label"]), (True, self.m.NOT_FOUND))
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(report)) + "\n")

    def test_the_documents_have_the_numbers(self):
        x = self.m.spoken(json.loads(REPORT.read_text(encoding="utf-8"))["decides"]["last"])
        text = " ".join((ROOT / "docs/REEVALUATION_2026_09.md").read_text(encoding="utf-8").split())
        section = text[text.index("## 57. "):]
        self.assertIn("{alike} of {pairs} pairs".format(**x), section)
        self.assertIn("{expected} expected".format(**x), section)


if __name__ == "__main__":
    unittest.main()
