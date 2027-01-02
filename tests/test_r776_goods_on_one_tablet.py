"""R776, the addition of 2 January 2027: how often does one tablet name different goods?
(analysis/r776_goods_on_one_tablet.py). The reading of rows in both scripts, the states, the shares and the weights on
small cases by hand, the committed report made again, and the texts held to it."""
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

    def test_the_rows_of_linear_a(self):
        """A heading is no row; HT 901 has two sides; a sign that nobody understands and animals by their signs"""
        m, glyph = self.m, {"*21F": self.EWE, "*22F": self.SHE_GOAT}
        side = lambda text: {"site": m.HT, "support": "Tablet", "transliteratedWords": text.split(" "), "words": [
            "\n" if t == "\n" else self.ONE if t.isdecimal() else self.BROKEN if t == "#" else glyph.get(t, "x")
            for t in text.split(" ")]}
        corpus = {"HT901a": side("DA-RE GRA \n KU-NA 5 \n GRA 2 \n OLE+KI 3 VIR+KA 4"), "HT901b": side(
            "*21F 1 \n *22F 2 \n *304 1"), "HT902": side("NI 1 \n CYP 2 \n # 1")}
        got = m.tablets_of_a(corpus)
        one, two = got[m.HT, "HT901"], got[m.HT, "HT902"]
        self.assertEqual(one["rows"], [set(), {("grain", "GRA")}, {("oil", "OLE+KI"), ("people", "VIR+KA")}, {
            ("animals", "021")}, {("animals", "022")}, {(m.UNREAD + "*304", "*304")}])
        self.assertEqual((one["kinds"], one["whole"], two["whole"]), (4, True, False))
        self.assertEqual([x for row in two["rows"] for x in sorted(row)], [("figs", "NI"), ("spices", "CYP")])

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
        rows = self.m.rows_of_b([line.split() for line in (
            "ko-wo GRA 5 T 3 NI T 2 V 1", "OVIS:m 50 20 LANA", "VIR [ 2 ] MUL 1 BIG TUN 1")])
        self.assertEqual([sorted(k for k, _ in row) for row in rows], [
            ["grain"], ["figs"], ["animals"], [], ["people"], ["people"], ["chariots and wheels", "cloth"]])

    def test_the_tablets_of_linear_b(self):
        m = self.m
        ma = [["*146", "28", "RI", "28", "KE", "8", "SA", "3"]]
        got = m.tablets_of_b([("PY", "PY Ma 123", ma), ("PY", "PY Na 9", ma), (
            "KN", "KN Dc(1) 1117", [["OVIS:m", "9"], ["[", "x"]]), ("PY", "PY Wr 1", ma), ("MY", "MY Ge 602", ma)])
        self.assertEqual([*got], [(m.PYLOS, "PY Ma 123"), (m.PYLOS, "PY Na 9"), (m.KNOSSOS, "KN Dc(1) 1117")])
        names = [[x[1] for row in t["rows"] for x in row] for t in got.values()]
        self.assertEqual(names, [["*146", "RI", "KE", "SA"], ["*146", "SA"], ["OVIS"]])
        self.assertEqual([(t["kinds"], t["series"], t["whole"]) for t in got.values()],
                         [(1, "", True), (1, "", True), (1, "D", False)])


class TheCount(Base):
    def tablet(self, *rows, whole=True) -> dict:
        signs = {"o": ("olives", "OLIV"), "O": ("oil", "OLE"), "g": ("grain", "GRA"), "p": ("people", "VIR"),
                 "s": ("animals", "OVIS"), "c": ("animals", "CAP"), "m": ("metal", "AES"),
                 "u": (self.m.UNREAD + "*304", "*304"), "r": (self.m.SHORT + "RI", "RI")}
        return {"rows": [{signs[x] for x in row} for row in rows], "whole": whole, "kinds": 1}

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
            m.MAIN: (9, 5), m.OIL: (8, 5), m.APART: (10, 5), m.WITH_PEOPLE: (14, 6), m.SAME_KINDS: (5, 4),
            m.WITH_UNREAD: (14, 6), m.WITH_SYLLABLES: (14, 6), m.WHOLE: None})

    def test_the_mean_and_its_limits(self):
        m = self.m
        mean, low, high = m.with_95([[0, 1] * 50])                                    # 50 and twice 4.9 to either side
        self.assertTrue(mean == 50 and 39 <= low <= 41 and 59 <= high <= 61, (mean, low, high))
        self.assertEqual(m.with_95([[2, 2, 2]], digits=2), [2, 2, 2])
        self.assertEqual(m.with_95([[0.5] * 9, [1] * 3, [7]], [1, 3, 0]), [88, 88, 88])        # (0.5 + 3 x 1) / 4

    def test_as_long_as_haghia_triada(self):
        """Tablets with two rows never differ here, those with three always: as many of both, and three times as many"""
        m = self.m
        some = [self.tablet("g", "g")] * 6 + [self.tablet("g", "O", "s")] * 2 + [self.tablet(*"gOsm")] * 2 + [
            self.tablet(*"gOsmgOsm")] * 2
        got = m.measured(some, [1, 3, 0, 0])
        self.assertEqual(got[m.LONG], {"2": [0, 6], "3": [100, 2], "4 to 6": [100, 2], "7 or more": [86, 2]})
        self.assertEqual((got[m.AS_LONG], got[m.MAIN][::3]), ([75, 75, 75, 12], [48, 12]))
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

    def test_the_addition_to_section_71(self):
        m, x = self.m, self.places
        said = lambda place: "{} at {} ({}{} to {}".format(
            x[place][m.MAIN][0], place, "95%: " * (place == m.HT), *x[place][m.MAIN][1:3])
        self.assertIn(f"They do in {x[m.HT][m.MAIN][0]} of 100 cases at Haghia Triada (95%: "
                      "{} to {})".format(*x[m.HT][m.MAIN][1:3]), self.section)
        for place in (m.KHANIA, m.PYLOS, m.KNOSSOS):
            self.assertIn(said(place), self.section)
        kinds = [x[place][m.KINDS][0] for place in (m.HT, m.PYLOS, m.KNOSSOS)]
        for sentence in (
                "We find {:.1f}, {:.1f} and {:.1f}".format(*kinds),
                f"; {x[m.KNOSSOS][m.MAIN + m.NO_SHEEP][0]} without the sheep)",
                f"it is {x[m.PYLOS][m.AS_LONG][0]} at Pylos and {x[m.KNOSSOS][m.AS_LONG][0]} at Knossos",
                f"with two such rows, have as much ({x[m.PYLOS][m.LONG]['2'][0]})"):
            self.assertIn(sentence, self.section)

    def test_the_first_two_stay_ahead(self):
        """In every way to tell the goods apart, and among tablets as long; only Pylos's shortest have as much"""
        m, x = self.m, self.places
        for state in m.STATES[:-1]:
            ahead = min(x[place][state][0] for place in (m.HT, m.KHANIA))
            self.assertGreater(ahead, 1.3 * max(x[place][state][0] for place in (m.PYLOS, m.KNOSSOS)), state)
            self.assertGreater(x[m.HT][state][1], x[m.PYLOS][state][2], state)              # their 95% do not meet
        for name in (m.AS_LONG, m.AS_LONG + m.NO_SHEEP, m.MAIN + m.NO_SHEEP):
            self.assertGreater(x[m.HT][m.MAIN][1], x[m.KNOSSOS][name][2], name)
        self.assertGreater(x[m.HT][m.MAIN][1], x[m.PYLOS][m.AS_LONG][2])
        short = {k: x[m.PYLOS][m.LONG][k][0] >= x[m.HT][m.LONG][k][0] for k in m.LENGTHS}
        self.assertEqual(short, {"2": True, "3": False, "4 to 6": False, "7 or more": False})

    def test_the_other_documents(self):
        m, x = self.m, self.places
        ht, khania, pylos, knossos = (x[place][m.MAIN][0] for place in (m.HT, m.KHANIA, m.PYLOS, m.KNOSSOS))
        long = [x[place][m.AS_LONG][0] for place in (m.PYLOS, m.KNOSSOS)]
        self.assertIn(f"in {ht} of 100 cases at Haghia Triada and in {khania} at Khania, in {pylos} at Pylos and "
                      f"{knossos} at Knossos; among tablets as long as at Haghia Triada in {long[0]} and {long[1]}",
                      flat("FINDINGS.md"))
        self.assertIn(f"in {ht} of 100 cases at Haghia Triada, in {pylos} at Pylos and {knossos} at Knossos",
                      flat("STATE.md"))
        for rel in ("analysis/README.md", "STATE.md", "reports/r776/README.md"):
            self.assertIn("r776_goods_on_one_tablet.py", flat(rel), rel)


if __name__ == "__main__":
    unittest.main()
