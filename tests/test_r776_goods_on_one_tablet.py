"""R776, the addition of 2 January 2027: how often does one tablet name different goods?
(analysis/r776_goods_on_one_tablet.py). The reading of rows in both scripts, the rule that a row without a sign takes
the one above, the states, the shares and the weights on small cases by hand, the committed report made again, and the
texts held to it."""
import importlib.util
import json
import os
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r776_goods_on_one_tablet.py"
RESULTS = ROOT / "analysis" / "r776_goods_on_one_tablet_results.txt"
REPORT = ROOT / "reports" / "r776" / "goods_on_one_tablet.json"


def rows(lines: list) -> list:
    """The signs for goods of the rows with a number"""
    return [line[0] for line in lines if line and line[1]]


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r776_goods_tested", SCRIPT)
        cls.m = sys.modules["r776_goods_tested"] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.m)
        cls.d = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.a, cls.b = cls.d["linear_a"], cls.d["linear_b"]


class TheTablets(Base):
    EWE, SHE_GOAT, ONE, BROKEN = "\U00010610", "\U00010613", "\U00010107", "\U0001076b"

    def side(self, text: str) -> dict:
        """A side of a tablet of Linear A; # is a lost sign, a dash a ruled line"""
        glyph = {"*21F": self.EWE, "*22F": self.SHE_GOAT}
        return {"site": self.m.HT, "support": "Tablet", "transliteratedWords": text.split(" "), "words": [
            "\n" if t == "\n" else self.ONE if t.isdecimal() else self.BROKEN if t == "#" else glyph.get(t, "x")
            for t in text.split(" ")]}

    def test_the_rows_of_linear_a(self):
        """A heading is no row; HT 901 has two sides; a sign that nobody understands and animals by their signs"""
        m, side = self.m, self.side
        corpus = {"HT901a": side("DA-RE GRA \n KU-NA 5 \n GRA 2 \n OLE+KI 3 VIR+KA 4"), "HT901b": side(
            "*21F 1 \n *22F 2 \n *304 1"), "HT902": side("NI 1 \n CYP 2 \n # 1")}
        got = m.tablets_of_a(corpus)
        one, two = got[m.HT, "HT901"], got[m.HT, "HT902"]
        self.assertEqual(rows(one["lines"]), [set(), {("grain", "GRA")}, {("oil", "OLE+KI"), ("people", "VIR+KA")}, {
            ("animals", "021")}, {("animals", "022")}, {(m.UNREAD + "*304", "*304")}])
        self.assertEqual((one["kinds"], one["whole"], two["whole"]), (4, True, False))
        self.assertEqual([x for row in rows(two["lines"]) for x in sorted(row)], [("figs", "NI"), ("spices", "CYP")])

    def test_a_row_without_a_sign_takes_the_one_above_in_linear_a(self):
        """The heading holds for two rows, also where a lost sign stands beside the number. KI by itself ends its reach,
        a man that of oil, a ruled line that of wine, a total that of figs, the end of the side that of cloth"""
        m = self.m
        front = ("DA-RE GRA \n KU-NA 5 \n # 3 \n KI 2 \n RA-TI 4 \n OLE 1 \n RU-MA 6 \n VIR+KA 1 \n RU-PA 2 \n VIN 1 "
                 "\n \N{EM DASH} \n DU-NA 2 \n NI 1 \n MA-RU 2 \n KU-RO 9 \n PA-TA 1 \n TELA 1")
        got = m.tablets_of_a({"HT901a": self.side(front), "HT901b": self.side("NE-KI 7 \n *304 1 \n TA-MU 2")})
        tablet = got[m.HT, "HT901"]
        self.assertEqual(tablet["lines"][3:5], [(set(), True, True, False), (set(), True, False, False)])
        fair = [{"grain"}, {"grain"}, {"oil"}, {"oil"}, {"wine"}, {"figs"}, {"figs"}, {"cloth"}]
        self.assertEqual([m.rows_of(tablet, x) for x in (m.MAIN, m.ABOVE, m.ABOVE_UNREAD)], [
            [{"oil"}, {"wine"}, {"figs"}, {"cloth"}], fair, fair + [{m.UNREAD + "*304"}] * 2])

    def test_a_row_without_a_sign_takes_the_one_above_in_linear_b(self):
        """The same: a heading at the end of a line; the notes of editors do not count, o by itself ends its reach, and
        so does a total"""
        m = self.m
        lines = [line.split() for line in (
            "wo-wo GRA", "sup. mut.", "ka-ma-e-we 5 [", "ne-wo • 2 vac. o 2 ka-ra-to 3", "OLE 1 a-pu-do-si S 2 V 3",
            "to-so 7 ke-ke 2", "VIR 1 ka-ko 2 NI T 1 ma-to 3")]
        tablet = m.tablets_of_b([("PY", "PY Un 1", lines)])[m.PYLOS, "PY Un 1"]
        self.assertEqual([m.rows_of(tablet, x) for x in (m.MAIN, m.ABOVE, m.ABOVE_UNREAD)], [
            [{"oil"}, {"figs"}], *[[{"grain"}, {"grain"}, {"oil"}, {"oil"}, {"figs"}, {"figs"}]] * 2])
        self.assertEqual(m.lines_of_b([["OLE", "44", "T", "2", "V", "["]]), [({("oil", "OLE")}, False, False, False)])

    def test_the_signs_of_linear_b(self):
        m = self.m
        self.assertEqual([m.sign_of_b(t) for t in ("OVIS:m", "CAPS", "CAP:f", "EQU", "OLE+WE", "*130", "AES", "*146")],
                         [("animals", "OVIS"), ("chariots and wheels", "CAPS"), ("animals", "CAP"), ("animals", "EQU"),
                          ("oil", "OLE"), ("oil", "*130"), ("metal", "AES"), ("cloth", "*146")])
        self.assertEqual([m.sign_of_b(t)[0] for t in ("ME±RI", "*189", "ARB")], ["ME±RI", "*189", "ARB"])
        for token in ("LUNA", "mut.", "to-so", "ZE", "T", "5", "RI", "*56-ko-we", "•", "O"):
            self.assertIsNone(m.sign_of_b(token), token)
        self.assertEqual(m.sign_of_b("RI", m.SYLLABLES), (m.SHORT + "RI", "RI"))

    def test_the_rows_of_linear_b(self):
        """A row ends where an amount ends, also an amount in measures; signs without a number make no row"""
        lines = self.m.lines_of_b([line.split() for line in (
            "ko-wo GRA 5 T 3 NI T 2 V 1", "OVIS:m 50 20 LANA", "VIR [ 2 ] MUL 1 BIG TUN 1")])
        self.assertEqual([sorted(k for k, _ in row) for row in rows(lines)], [
            ["grain"], ["figs"], ["animals"], [], ["people"], ["people"], ["chariots and wheels", "cloth"]])

    def test_the_tablets_of_linear_b(self):
        m = self.m
        ma = [["*146", "28", "RI", "28", "KE", "8", "SA", "3"]]
        got = m.tablets_of_b([("PY", "PY Ma 123", ma), ("PY", "PY Na 9", ma), (
            "KN", "KN Dc(1) 1117", [["OVIS:m", "9"], ["[", "x"]]), ("PY", "PY Wr 1", ma), ("MY", "MY Ge 602", ma)])
        self.assertEqual([*got], [(m.PYLOS, "PY Ma 123"), (m.PYLOS, "PY Na 9"), (m.KNOSSOS, "KN Dc(1) 1117")])
        names = [[x[1] for row in rows(t["lines"]) for x in row] for t in got.values()]
        self.assertEqual(names, [["*146", "RI", "KE", "SA"], ["*146", "SA"], ["OVIS"]])
        self.assertEqual([(t["kinds"], t["series"], t["whole"]) for t in got.values()],
                         [(1, "", True), (1, "", True), (1, "D", False)])


class TheCount(Base):
    def tablet(self, *rows, whole=True) -> dict:
        signs = {"o": ("olives", "OLIV"), "O": ("oil", "OLE"), "g": ("grain", "GRA"), "p": ("people", "VIR"),
                 "s": ("animals", "OVIS"), "c": ("animals", "CAP"), "m": ("metal", "AES"),
                 "u": (self.m.UNREAD + "*304", "*304"), "r": (self.m.SHORT + "RI", "RI")}
        return {"lines": [({signs[x] for x in row}, True, False, False) for row in rows], "whole": whole, "kinds": 1}

    def test_different_goods(self):
        """g, O, gO: one of three pairs has no good in common; people and rows without a sign are no rows with goods"""
        m = self.m
        self.assertEqual(m.different(self.tablet("g", "O", "gO", "p", "")), (1 / 3, 3))
        self.assertIsNone(m.different(self.tablet("g", "p", "")))

    def test_the_states(self):
        m, got = self.m, self.tablet("o", "O", "s", "c", "p", "m", "u", "r", whole=False)
        pairs = {state: x and (round(x[0] * x[1] * (x[1] - 1) / 2), x[1]) for state in m.STATES
                 for x in [m.different(got, state)]}
        self.assertEqual(pairs, {
            m.MAIN: (9, 5), m.ABOVE: (9, 5), m.ABOVE_UNREAD: (14, 6), m.OIL: (8, 5), m.APART: (10, 5),
            m.WITH_PEOPLE: (14, 6), m.SAME_KINDS: (5, 4),
            m.WITH_UNREAD: (14, 6), m.WITH_SYLLABLES: (14, 6), m.WHOLE: None})

    def test_the_mean_and_its_limits(self):
        m = self.m
        mean, low, high = m.with_95([[0, 1] * 50])                                    # 50 and twice 4.9 to either side
        self.assertTrue(mean == 50 and 39 <= low <= 41 and 59 <= high <= 61, (mean, low, high))
        self.assertEqual(m.with_95([[2, 2, 2]], digits=2), [2, 2, 2])
        self.assertEqual(m.with_95([[0.5] * 9, [1] * 3, [7]], [1, 3, 0]), [88, 88, 88])        # (0.5 + 3 x 1) / 4
        self.assertEqual(m.with_95([[0.9] * 4, [0.5] * 9], [1, -1]), [40, 40, 40])                        # a difference
        self.assertEqual(m.with_95([[1], [0], [0.5], [0.25]], [1, 3, -1, -3]), [-6, -6, -6])        # 1/4 less 5/16

    def test_as_long_as_haghia_triada(self):
        """Tablets with two rows never differ here, those with three always: as many of both, and three times as many"""
        m = self.m
        some = [self.tablet("g", "g")] * 6 + [self.tablet("g", "O", "s")] * 2 + [self.tablet(*"gOsm")] * 2 + [
            self.tablet(*"gOsmgOsm")] * 2
        got = m.measured(some, [self.tablet("g", "O")] + [self.tablet("g", "O", "s")] * 3)
        self.assertEqual(got[m.LONG], {"2": [0, 6], "3": [100, 2], "4 to 6": [100, 2], "7 or more": [86, 2]})
        self.assertEqual((got[m.AS_LONG], got[m.MAIN][::3]), ([75, 75, 75, 12], [48, 12]))
        ahead = got[m.LEAD]                                     # the first four always differ: 100 less 48, 100 less 75
        self.assertEqual([ahead[x][0] for x in (m.MAIN, m.ABOVE, f"{m.ABOVE}, tablets as long")], [52, 52, 25])
        self.assertTrue(ahead[m.MAIN][1] < 52 < ahead[m.MAIN][2] and m.LEAD not in m.measured(some))
        sheep = [t | {"series": x} for t, x in zip(some, "DDDDDDLLLLLL")]
        self.assertEqual(m.measured(sheep)[m.MAIN + m.NO_SHEEP][::3], [95, 6])


class TheReport(Base):
    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(self.m.build(self.b), self.d)
        self.assertEqual("\n".join(self.m.results_lines(self.d)) + "\n", RESULTS.read_text(encoding="utf-8"))

    @unittest.skipUnless(os.environ.get("LINA_LINEARB_JS"), "local copy of Linear B")
    def test_linear_b_is_counted_afresh(self):
        self.assertEqual(self.m.build(None), self.d)

    def test_without_the_local_copy_nothing_changes(self):
        before = REPORT.read_bytes()
        with mock.patch.dict(os.environ, {"LINA_LINEARB_JS": ""}):
            with self.assertRaisesRegex(SystemExit, "LINA_LINEARB_JS must name"):
                self.m.main(["--local"])
        with self.assertRaisesRegex(SystemExit, "Usage"):
            self.m.main(["--all"])
        self.assertEqual(REPORT.read_bytes(), before)

    def test_the_program(self):
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertLessEqual(text.count("\n"), 330)
        self.assertLessEqual(max(map(len, text.split("\n"))), 120)
        self.assertNotRegex(text, r"[A-Za-z]:[\\/]")
        used = set(re.findall(r"^(?:import|from) (\w+)", text, re.M))
        self.assertLessEqual(used, set(sys.stdlib_module_names) | {"__future__"})


class TheDocuments(Base):
    """What section 71 says, and the other texts"""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        text = flat("docs/REEVALUATION_2026_09.md")
        start = text.index("*Added on 2 January 2027: goods on one tablet.*")
        cls.section = text[start:text.index("*Nothing here gives a value", start)]
        cls.places = {name: x for some in (cls.a, cls.b) for name, x in some.items()}
        cls.fair = [cls.places[place][cls.m.ABOVE] for place in (cls.m.HT, cls.m.KHANIA, cls.m.PYLOS, cls.m.KNOSSOS)]
        cls.minus = staticmethod(lambda x: str(x).replace("-", "\N{MINUS SIGN}"))
        cls.ahead = lambda _, place, state, part="": cls.places[place][cls.m.LEAD + part][state]

    def test_the_addition_to_section_71(self):
        """What was said first, and the fair count"""
        m, x, (ht, khania, pylos, knossos) = self.m, self.places, self.fair
        first = [x[place][m.MAIN] for place in (m.HT, m.KHANIA, m.PYLOS, m.KNOSSOS)]
        kinds = [x[place][m.KINDS][0] for place in (m.HT, m.PYLOS, m.KNOSSOS)]
        over_b, over_sheep, over_pylos, as_long, unread = (self.ahead(*y) for y in (
            (m.KNOSSOS, m.ABOVE), (m.KNOSSOS, m.ABOVE, m.NO_SHEEP), (m.PYLOS, m.ABOVE), (
                m.PYLOS, f"{m.ABOVE}, tablets as long"), (m.PYLOS, m.ABOVE_UNREAD)))
        for sentence in (
                "We find {:.1f}, {:.1f} and {:.1f}".format(*kinds),
                "in {} of 100 cases at Haghia Triada (95%: {} to {}) and {} at Khania, in {} at Pylos and {} at".format(
                    *first[0][:3], *(y[0] for y in first[1:])),
                "{} of 100 at Haghia Triada ({} to {}) and {} at Khania ({} to {}), {} at Pylos ({} to {}) and {} at "
                "Knossos ({} to {}; {} without the sheep)".format(*(n for y in (ht, khania, pylos, knossos) for n in y[
                    :3]), x[m.KNOSSOS][m.ABOVE + m.NO_SHEEP][0]),
                "ahead of Knossos by {} ({} to {}; without the sheep by {}, {} to {})".format(*over_b, *over_sheep),
                "and of Pylos by {} ({} to {}), in the place of {}".format(
                    *map(self.minus, over_pylos), self.ahead(m.PYLOS, m.MAIN)[0]),
                "as many rows it is ahead of Pylos by {} ({} to {})".format(*as_long),
                "goods of their own by {} ({} to {})".format(*unread),
                f"At all places but Haghia Triada together it is {x[m.ELSEWHERE][m.ABOVE][0]}"):
            self.assertIn(sentence, self.section)

    def test_the_lists_that_fell_out(self):
        """HT 9, 13 and 95 have one good over more than two rows, and no two rows that name it"""
        m = self.m
        every = m.tablets_of_a(json.loads(m.R772.CORPUS.read_text(encoding="utf-8")))
        for name in ("HT9", "HT13", "HT95"):
            tablet = every[m.HT, name]
            self.assertIsNone(m.different(tablet), name)
            self.assertEqual(m.different(tablet, m.ABOVE)[0], 0, name)
        self.assertIn("HT 9, 13 and 95 among them", self.section)
        for state in (m.MAIN, m.ABOVE):
            self.assertEqual(self.a[m.HT][state][3], sum(
                m.different(t, state) is not None for (place, _), t in every.items() if place == m.HT))

    def test_what_stays_of_the_lead(self):
        """Over Knossos it is sure in every way, with the sheep and without; over Pylos the first count had it sure, the
        fair one has less than half of it, and not surely. Among tablets as long, or with the unread signs, it is"""
        m, fair = self.m, self.m.ABOVE
        for part in ("", m.NO_SHEEP):
            self.assertTrue(all(y[1] > 0 for y in self.places[m.KNOSSOS][m.LEAD + part].values()), part)
        pylos = self.places[m.PYLOS][m.LEAD]
        self.assertTrue(pylos[fair][1] <= 0 < pylos[fair][0] < pylos[m.MAIN][0] / 2 and pylos[m.MAIN][1] > 0)
        self.assertTrue(pylos[f"{fair}, tablets as long"][1] > 0 and pylos[m.ABOVE_UNREAD][1] > 0)
        for name, x in self.b.items():
            for state in (m.MAIN, fair, m.ABOVE_UNREAD):
                self.assertAlmostEqual(x[m.LEAD][state][0], self.a[m.HT][state][0] - x[state][0], delta=1.01, msg=name)

    def test_the_first_count_stood_in_every_state(self):
        """However the goods are told apart, Haghia Triada and Khania were ahead among rows that name one: the fault
        was not there"""
        m, x = self.m, self.places
        for state in (m.MAIN, *m.STATES[3:-1]):
            ahead = min(x[place][state][0] for place in (m.HT, m.KHANIA))
            self.assertGreater(ahead, 1.3 * max(x[place][state][0] for place in (m.PYLOS, m.KNOSSOS)), state)
            self.assertGreater(x[m.HT][state][1], x[m.PYLOS][state][2], state)              # their 95% do not meet

    def test_the_other_documents(self):
        """The fair count comes first"""
        m, (ht, khania, pylos, knossos) = self.m, (x[0] for x in self.fair)
        first = [self.places[place][m.MAIN][0] for place in (m.HT, m.PYLOS, m.KNOSSOS)]
        findings, state = flat("FINDINGS.md"), flat("STATE.md")
        for text, sentences in ((findings, (
                f"in {ht} of 100 cases at Haghia Triada (95%: {self.fair[0][1]} to {self.fair[0][2]}) and in {khania} "
                f"at Khania, in {pylos} at Pylos and {knossos} at Knossos, if a row without a sign goes with the one",
                "over Knossos is {} ({} to {}), over Pylos {} ({} to {}), among tablets as long {} ({} to {})".format(
                    *map(self.minus, (*self.ahead(m.KNOSSOS, m.ABOVE), *self.ahead(m.PYLOS, m.ABOVE), *self.ahead(
                        m.PYLOS, f"{m.ABOVE}, tablets as long")))),
                "{} to {} and {}".format(*first))), (state, (
                f"in {ht} of 100 cases at Haghia Triada, in {pylos} at Pylos and {knossos} at Knossos, if a row",
                "{}, {} and {})".format(*first)))):
            for sentence in sentences:
                self.assertIn(sentence, text)
        for rel in ("analysis/README.md", "STATE.md", "reports/r776/README.md"):
            self.assertIn("r776_goods_on_one_tablet.py", flat(rel), rel)


if __name__ == "__main__":
    unittest.main()
