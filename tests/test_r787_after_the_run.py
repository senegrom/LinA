"""R787, after the run: the counts behind section 80, on small cases worked out by hand; the committed report comes from
the committed programs (analysis/r787_after_the_run.py, analysis/r787_second_count.py), and the section says what stands
in it; the registered outcome stands unchanged beside it."""
import importlib.util
import json
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports" / "r787"
LOST, DIVIDER, RULE = "\U0001076b", "\U00010101", "—"
read = lambda name: json.loads((FOLDER / f"{name}.json").read_text(encoding="utf-8"))
flat = lambda rel: " ".join((ROOT / rel).read_text(encoding="utf-8").replace("\n> ", " ").split())


def glyphs(text: str) -> str:
    """'KU-RO' as two signs, '35' as thirty and five, 'VIN' as one sign, '.' a divider, '#' a lost sign"""
    if text.isdigit():
        places = zip(reversed(range(len(text))), text)
        return "".join(chr(0x10107 + 9 * p + int(d) - 1) for p, d in places if d != "0")
    other = {".": DIVIDER, "#": LOST, "%": "\n", RULE: RULE, "VIN": chr(0x106A0)}
    return other.get(text) or "".join(chr(0x10600 + sum(map(ord, x)) % 60) for x in text.split("-"))


def record(words: str, *clay: str) -> dict:
    """A side from its tokens ('%' ends a row of the editors) and the lines of the clay"""
    names = {".": DIVIDER, "#": LOST, "%": "\n"}
    return {"words": [*map(glyphs, words.split())], "transliteratedWords": [names.get(x, x) for x in words.split()],
            "transcription": "\n".join("".join(map(glyphs, x.split())) for x in clay), "site": "Haghia Triada",
            "support": "Tablet"}


FIVE_LINES = record("DA-DA-DA 11 RE-RE 1 DA-DA VIN 1", "DA-DA-DA 10", "1 RE-RE", "1 DA", "DA VIN", "1")


class NoLot:
    """Lines as wide as they should be, and nothing is cut"""
    gauss, random = staticmethod(lambda middle, spread: middle), staticmethod(lambda: 0.9)


class AfterTheRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r787_after", ROOT / "analysis" / "r787_after_the_run.py")
        spec.loader.exec_module(m := importlib.util.module_from_spec(spec))
        cls.m, cls.R, cls.S = m, m.R, m.S
        cls.run_, cls.known, cls.d = map(read, ("entry_and_line", "known_cases", "after_the_run"))

    def side(self, rec: dict):
        return self.R.side("T1a", rec)

    # -------------------------------------------------------------------------------------------- the committed report
    def test_a_fresh_run_gives_the_committed_report(self):
        m, results = self.m, lambda name: (ROOT / "analysis" / f"{name}_results.txt").read_text(encoding="utf-8")
        d = m.build()
        self.assertEqual(d, self.d)
        self.assertEqual(self.R.as_json(d), m.OUT_JSON.read_text(encoding="utf-8"))
        self.assertEqual("\n".join(m.results_lines(d)) + "\n", results("r787_after_the_run"))
        self.assertEqual("\n".join(self.S.results_lines(d["the label"]["second program"])) + "\n",
                         results("r787_second_count"))

    def test_the_registered_numbers_come_out_again(self):
        run, mine = self.run_["decides"], self.d["the label"]["with more draws"]
        for k in ("line ends", "F", "F0", "W", "q", "label"):
            self.assertEqual(mine[k], run[k], k)
        for k in ("low", "high"):
            self.assertAlmostEqual(mine[k], run[k], delta=0.007)
        edge = self.d["at the edge"]["how the next line begins"]
        self.assertEqual({k: x[0] for k, x in edge.items()}, {k: run[k] for k in edge})
        first = [self.R.KINDS[k] for k in "Nf"]
        self.assertAlmostEqual(sum(edge[k][1] for k in first) / 269, run["F0"], delta=0.0005)
        for column in (1, 2):
            self.assertAlmostEqual(sum(x[column] for x in edge.values()), 269, delta=0.3)
        second = self.d["the label"]["second program"]
        for name, x in second.items():
            registered = run if name == self.R.HT else self.run_["beside it"][name]
            self.assertEqual([x[k] for k in ("line ends", "F", "W")], [registered[k] for k in ("line ends", "F", "W")])
            self.assertAlmostEqual(x["F0"], registered["F0"], delta=0.01)

    # --------------------------------------------------------------------------------------------- the second program
    def test_the_second_program_reads_a_side(self):
        s = self.S.read("T1a", FIVE_LINES)
        self.assertEqual((s.tablet, s.ends, [*s.first[s.ends]]), ("T1", [4, 7, 9, 11], [False, False, True, False]))
        self.assertEqual(s.piece, [0, 0, 0, 3, 3, 5, 5, 7, 8, 8, 10, 11])
        self.assertEqual(s.entry, [0] * 5 + [5] * 3 + [8] * 4)
        self.assertEqual([round(x, 3) for x in s.w], [1, .95, .95, .625, .525, 1, .95, .525, 1, .95, 1.1, .525])
        self.assertAlmostEqual(s.longest, 3.525)
        rec = record(f"DA-KU 10 # 3 RE-ZA 3 {RULE} SA-RO 2 TA-JA 1", "DA-KU 10 #", "3 RE-ZA 3", RULE, "SA-RO",
                     "2 TA-JA 1")
        s = self.S.read("T1", rec)
        self.assertEqual(s.ends, [9])                                     # not beside the break, not at the ruled line
        self.assertEqual([k for k in range(len(s.w)) if s.among[k] and not s.counts[k]], [3, 7])
        self.assertEqual((s.piece[3], s.entry[3], self.side(rec).begin[3]), (3, 3, 2))     # a break parts two numbers
        self.assertIsNone(self.S.read("T1", record("DA-KU RE", "DA-KU", "RE")))

    def test_the_second_programs_scribe(self):
        """Lines of 3.2 signs: as the registered program has them"""
        s = self.S.read("T1a", FIVE_LINES)
        s.longest = 3.2
        for q, begins in ((0.0, [3, 7, 10]), (1.0, [3, 5, 8, 11])):
            with mock.patch.multiple(self.S, SPREAD=0.0, CUT=0.0, COPIES=7):
                often = self.S.falls(s, q, np.random.default_rng(1))
            self.assertEqual({k: n for k, n in enumerate(often) if n}, dict.fromkeys(begins, 7))
        with mock.patch.multiple(self.S, SPREAD=0.0, CUT=1.0, COPIES=7):
            self.assertEqual([*np.flatnonzero(self.S.falls(s, 0.0, np.random.default_rng(1)))], [3, 7, 10])
            s.rule[5] = True                                            # a new line there, which does not count
            self.assertEqual([*np.flatnonzero(self.S.falls(s, 0.0, np.random.default_rng(1)))], [3, 8, 11])

    def test_chance_and_q(self):
        S, row = self.S, lambda first: np.array([[first, 12, 2, 4, 6, 8, 10]], float)
        self.assertAlmostEqual(S.tail(2, [0.5] * 3), 0.5)
        self.assertAlmostEqual(S.tail(1, [0.1, 0.2]), 1 - 0.9 * 0.8)
        for first, q in ((1, 0), (2, 0), (5, 0.375), (8, 0.75), (10, 1), (11, 1)):
            self.assertAlmostEqual(float(S.q_of(row(first))[0]), q)
            self.assertAlmostEqual(self.R.q_of(first, [2, 4, 6, 8, 10]), q)
        with mock.patch.object(S, "DRAWS", 10_000):
            drawn = S.draws(np.repeat(row(5), 3, axis=0))
        self.assertEqual((len(drawn), *np.unique(drawn.round(9))), (10_000, 0.375))

    # ----------------------------------------------------------------------------------------- the count after the run
    def test_told(self):
        """A hundred made-up tablets by a scribe who keeps all entries whole, and by a careless one"""
        for q, label in ((0.0, "CARELESS"), (1.0, "KEPT_WHOLE")):
            d = self.m.told(self.R.sides(self.R.made_up(q, 7)))
            self.assertEqual(d["label"], label)
            self.assertTrue(d["low"] <= d["q"] <= d["high"] and abs(d["q"] - q) < 0.1)

    def test_small_parts(self):
        m, s = self.m, self.side(record("DA-KU 15 RE-ZA 5", "DA-KU 15", "RE-ZA 5"))
        self.assertAlmostEqual(m.width(s, 3), 0.45 + 0.175 + 0.4 + 5 / 8)
        self.assertAlmostEqual(m.width(s, 1), 1.95)
        self.assertAlmostEqual(m.lighter([(True, 2.0), (True, 1.0), (False, 0.5)]), 1.0)
        for labels, clay, want in (("VIR+[?]", "x", False), ("QA2+[?]+PU KU-RO", "x", False), ("KU-RO[", "x", True),
                                   ("MA-[?]-I", "x", True), ("KU-RO", f"x\n{LOST}", True)):
            self.assertEqual(m.broken({"words": ["x"], "transliteratedWords": labels.split(), "transcription": clay}),
                             want, labels)

    def test_an_amount_is_pressed(self):
        """A word of 1.95 signs and a five of 1.025: lines of 2.5 signs take both, since half of the five can go"""
        s = self.side(record("DA-KU 5 RE-ZA 5", "DA-KU 5", "RE-ZA 5"))
        self.assertEqual(self.m.pressing(s, 2.5, NoLot), [3])
        self.assertEqual(self.m.pressing(s, 2.4, NoLot), [2, 3, 5])

    def test_what_stands_on_a_line(self):
        rec = record("# DA-KU 5 RE-ZA 3 # TA 1", "#", "DA-KU 5", "RE-ZA", "3 #", "TA 1")
        s = self.side(rec)
        self.assertEqual(s.ends, [3, 5])
        found = self.m.on_the_clay(s, rec)
        self.assertEqual({k: round(x, 3) for k, x in found.items()}, {3: 2.975, 5: 1.95})
        self.assertEqual([*self.m.on_the_clay(s, rec, both=True)], [3])

    def test_the_rows_of_the_editors(self):
        rec = record("KI-RO . % DA-KU 5 % RE-ZA 3", "KI-RO . DA-KU", "5 RE-ZA 3")
        s, t = self.side(rec), self.m.by_rows(self.side(rec), rec)
        self.assertEqual((s.entry, t.entry), ([0] * 5 + [5] * 3, [0, 0, 2, 2, 2, 5, 5, 5]))
        self.assertEqual((s.first[2], t.first[2], t.until), (False, True, [2, 2, 5, 5, 5, 8, 8, 8]))

    def test_by_luck(self):
        """All real line ends are dealt to the kinds; a scribe with q = 1 parts fewer entries"""
        s = self.side(FIVE_LINES)
        kinds = lambda s, k: self.R.kind(s, k)
        luck, moved = self.m.by_luck([s], kinds), self.m.by_luck([s], kinds, 1.0)
        self.assertAlmostEqual(sum(luck.values()), 4)
        self.assertAlmostEqual((luck["N"] + luck["f"]) / 4, self.R.expected(s, self.R.fullest(s))[0])
        self.assertGreater(moved["N"], luck["N"])

    def test_twenty_by_eye(self):
        rows = [x.split("\t")[:3] for x in (FOLDER / "twenty_by_eye.tsv").read_text(encoding="utf-8").splitlines()[1:]]
        self.assertEqual(len({(a, b) for a, b, _ in rows}), 20)
        self.assertTrue({x for *_, x in rows} <= {*self.R.KINDS.values()})

    # ------------------------------------------------------------------------------------------------------- the texts
    def section(self) -> str:
        text = (ROOT / "docs" / "REEVALUATION_2026_09.md").read_text(encoding="utf-8")
        return text[text.index("\n## 80. ") + 1:].split("\n## ")[0].rstrip("\n")

    def holds(self, text: str, *phrases) -> None:
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_the_form_of_the_section(self):
        lines = self.section().split("\n")
        self.assertLessEqual(len(lines), 60)
        self.assertLessEqual(max(map(len, lines)), 119)
        self.assertEqual(lines[-1], "*Nothing here gives a value to a sign or a meaning to a word.*")
        self.assertEqual(self.section().count("If one sentence is to be quoted from here"), 1)
        self.assertNotIn("—", self.section())

    def test_what_the_section_says(self):
        """Every number that the run or the programs make, in its sentence"""
        d, run, known = self.d, self.run_["decides"], self.known
        text = " ".join(self.section().replace("\n> ", " ").split())
        a, edge, w, r, t = (d[k] for k in ("the label", "at the edge", "whole sides", "for a reader", "on the lines"))
        beside, rows, two = self.run_["beside it"], d["the editors' rows"], lambda x: f"{x:.2f}"
        span = lambda x: f"{two(x['q'])} ({two(x['low'])} to {two(x['high'])})"
        begins, kinds = edge["how the next line begins"], self.R.KINDS
        split = 269 - run[kinds["N"]]
        self.holds(text, self.run_["for_the_record"], f"{split} of 269 line ends here split one "
                   f"({100 * split / 269:.0f} of 100), on {r['sides with one'][0]} of {r['sides with one'][1]} sides",
                   "here {} line ends cut one (careless scribe: {:.0f}).".format(*edge["words"]["a word is cut"][:2]),
                   f"really {100 * run['F']:.0f} of 100 times, by luck {100 * run['F0']:.0f} (F0)",
                   "(2 January 2027, 18:03 UTC). Of sixty line ends checked in print two were wrong.")
        self.assertEqual((self.run_["wrong"], self.run_["begin"][:16]), (2, "2027-01-02 18:03"))
        further = [sum(begins[kinds[k]][i] for k in "sac") for i in range(3)]
        for name, x in (("the end of an entry", begins[kinds["N"]]), ("a split further on", further),
                        ("a cut through its first piece", begins[kinds["f"]])):
            self.holds(text, f"| {name} | {x[0]} | {x[1]:.0f} | {x[2]:.0f} |")
        ways, less, wrong = a["other ways"].values(), a["without one hand or tablet"], a[
            "without the line end that is wrong"]
        second, is_open = a["second program"][self.R.HT], lambda some: sum(x["label"] == "OPEN" for x in some)
        self.assertEqual((is_open(ways), len(ways), is_open(less.values()), len(less)), (7, 11, 21, 45))
        self.assertEqual((wrong["label"], second["label"]), ("OPEN", "OPEN"))
        self.assertTrue(153 / 269 < run["F0"] < 154 / 269)
        self.holds(text, f"begins at {run['low']}, the line was 0.25", "seven of the eleven other ways",
                   f"{a['of 100 sets of 9,999 draws above 1/4']} of 100 other draws give KEPT_WHOLE",
                   "any one of 21 of the 45 hands", self.R.ENDS["more than small numbers"].format(p="p below 0.0001"))
        every = [*ways, *less.values(), wrong, second]
        self.assertLess(max(x["p"] for x in every), 0.0001)
        others = [x["q"] for x in every if x is not less["hand 9"]]
        self.holds(text, f"*q* is {two(less['hand 9']['q'])} without hand 9, else between {two(min(others))} and "
                   f"{two(max(others))}")
        small, wide = (edge["the amount at the edge"][k] for k in ("1, 2 or 10", "wider than a sign"))
        less_by, as_much = ([t[k][x] for k in ("amounts up to a sign wide squeezed in", "amounts pressed to half their "
                            "width")] for x in ("less by", "of 100 sets as much"))
        self.holds(text, f"{small[0]} are amounts of 1, 2 or 10, by luck {small[1]:.0f}, and {wide[0]} amounts wider "
                   f"than a sign, by luck {wide[1]:.0f}.", "would give {:.1f} or {:.1f}".format(*less_by),
                   "(as much in {} and {} of 100 made-up sets), mere luck {:.1f}.".format(
                       *as_much, t["careless"]["less by"]),
                   f"without them *q* is {span(beside['without line ends beside a heading or before a total'])}")
        self.assertAlmostEqual(t["real"]["less by"], 0.5, delta=0.05)                                    # half a sign
        of, lot, whole = w["whole tablets"], "of 100 sets of as many tablets by lot so low", w["whole"]
        self.assertAlmostEqual(w["broken, between two lines without a break"]["q"], w["broken"]["q"], delta=0.02)
        self.holds(text, f"{w['sides']} sides are whole, with *q* {two(whole['q'])} (0 to {two(whole['high'])}); the "
                   f"others have {two(w['broken']['q'])}", f"The {of['tablets']} whole tablets have {of['q']}; as many "
                   f"drawn by lot have so little in {of[lot]} of 100 cases")
        self.assertEqual(whole["low"], 0)
        later = beside["without line ends at an amount"]
        n, both = later["line ends"], (second["p without the amounts"], rows["second count"]["p"])
        self.holds(text, f"Of {n} line ends that are not at an amount {n * (1 - later['F']):.0f} part a later word or "
                   f"sign, by luck {n * (1 - later['F0']):.0f} (p {later['p']}; {both[0]:.3f} by the second program, "
                   f"{both[1]:.2f} if an entry is what the editors print as a row)",
                   f"of two pieces *q* is {span(beside['entries of two pieces alone'])}, in longer ones "
                   f"{span(beside['entries of three pieces or more'])}",
                   "{the list of one name goes on} of {a new entry} line ends behind one, read by eye".format(
                       **d["by eye"]))
        self.assertEqual(d["by eye"]["the same"], d["by eye"]["line ends"])
        (new, begun), (old, inside) = (r["places between two pieces"][k] for k in ("an entry begins",
                                                                                  "inside an entry"))
        self.holds(text, f"begins at {new} of {new + old} line ends and at {begun - new} of "
                   f"{begun - new + inside - old:,} other places", f"{run[kinds['a']]} stand at the head of a line")
        self.assertTrue(all(known[k]["whole"]["low"] > run["high"] for k in ("Pylos", "Knossos")))
        self.assertTrue(all(known[k]["whole"]["low"] < run["high"] for k in ("Mycenae", "Thebes")))

    def test_the_other_documents(self):
        d, run = self.d, self.run_["decides"]
        q, low, high = (f"{100 * run[k]:.0f}" for k in ("q", "low", "high"))
        whole, r = d["whole sides"], d["for a reader"]
        self.holds(flat("FINDINGS.md"), f"first of its entry in {100 * run['F']:.0f} of 100 cases",
                   f"next piece has {100 * run['F0']:.0f} (p below 0.0001)", f"as if {q} of 100 entries that overran "
                   f"had been moved whole to the next line (95% {low} to {high};", f"the range begins at {run['low']}",
                   "by seven of eleven other ways", f"the {whole['sides']} sides without a break do not show it by "
                   "themselves (as if {:.0f} of 100, 0 to {:.0f})".format(
                       *(100 * whole["whole"][k] for k in ("q", "high"))),
                   "43 of 100 line ends split an entry", "three times as often as inside one")
        self.assertEqual(round(r["times as often"]), 3)
        self.holds(flat("STATE.md"), "**R787 — did the scribes of Haghia Triada keep an entry whole on its line? "
                   "(registered, commit eeff18b;", f"as if *q* = {run['q']:.2f} of the entries that overran had been "
                   f"moved whole (95% {run['low']} to {run['high']:.3f}; the line was 0.25)",
                   "OPEN by seven of eleven other ways", "without any one of 21 of the 45 hands or tablets",
                   f"the {whole['sides']} whole sides show nothing by themselves (*q* {whole['whole']['q']:.2f})",
                   "(115 of 269)", "Section 80 of `docs/REEVALUATION_2026_09.md`")
        for rel, words in {
                "reports/r787/README.md": "8b8dbbb eeff18b 7da3999 after_the_run.json twenty_by_eye.tsv",
                "analysis/README.md": "r787_after_the_run.py r787_second_count.py",
                "docs/CORPUS_PROVENANCE.md": "LINA_R787_BOOKS"}.items():
            self.holds(flat(rel), *words.split())
        _, known, as_long = r["words that a line end cuts"]
        self.holds(flat("reports/r787/README.md"), f"a line end cuts {known} are known from another tablet, of other "
                   f"words as long {as_long} would be", "HT 7a, 12, 23a and 119 are whole. On HT 10a and 28b")
        self.assertEqual({*whole["called broken by the run"]}, {"HT7a", "HT12", "HT23a", "HT119"})
        self.assertEqual(whole["called whole by the run"], ["HT10a", "HT28b"])


if __name__ == "__main__":
    unittest.main()
