"""R780: how far does a sign for goods reach? (analysis/r780_how_far_a_sign_reaches.py). The rows on made-up tablets,
the shares, p and the scale on small cases by hand, the test of the very good on tablets whose amounts are alike
whatever they count, a fresh run against the committed report, and the documents against the report."""
import importlib.util
import itertools
import json
import os
import random
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r780_how_far_a_sign_reaches.py"
REPORT = ROOT / "reports" / "r780" / "how_far_a_sign_reaches.json"
RESULTS = ROOT / "analysis" / "r780_how_far_a_sign_reaches_results.txt"
LOST = "\U0001076b"
GRAIN, OIL, PEOPLE, VESSEL = ("MEASURED", "grain"), ("MEASURED", "oil"), ("COUNTED", "people"), ("OTHER", "a vessel")
SCALE = "from another good (0) to the same (1), by the size"
MIXED = "tablets with both kinds (p: with and without HT 102)"
GOODS = "good by good [sign in the row, no known sign]"


def flat(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())


def rec(text: str) -> dict:
    """A made-up side: " / " between the rows, a ruled line as a row of its own, ~ a lost sign, by itself or beside a
    token (in the corpus the mark stands in the field `words` only)"""
    tokens = [t for row in text.split(" / ") for t in (*row.split(), "\n")][:-1]
    return {"transliteratedWords": [LOST if t == "~" else t.replace("~", "") for t in tokens],
            "words": [t.replace("~", LOST) for t in tokens], "support": "Tablet", "site": "Haghia Triada"}


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r780_tested", SCRIPT)
        cls.m = importlib.util.module_from_spec(spec)
        sys.modules["r780_tested"] = cls.m
        spec.loader.exec_module(cls.m)
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))

    def table(self, *sides: str, **named: str) -> dict:
        return self.m.table({f"HT{900 + i}": rec(x) for i, x in enumerate(sides)} | {
            k: rec(x) for k, x in named.items()})


class TheRows(Base):
    def above(self, text: str) -> dict:
        """{a row with a number and no known sign: the last known sign above it, in reach}"""
        return {r["text"]: r["above"] for r in self.table(text)["free"]}

    def test_the_sign_holds_until_something_ends_it(self):
        for text, want in (                                   # over a row without a number, and over an unread sign
                ("DA-RE GRA 5 / KU-PA 2 ¹⁄₂ / DA-ME / 7 / *304 3 / KI-DA 1", dict.fromkeys((
                    "KU-PA 2 ¹⁄₂", "7", "*304 3", "KI-DA 1"), GRAIN)),
                ("GRA 5 / — / KU-PA 3", {"KU-PA 3": None}),                                            # a ruled line
                ("GRA 5 / KU-PA 2 / KU-RO 7 / KI-DA 3", {"KU-PA 2": GRAIN, "KI-DA 3": None}),               # a total
                ("GRA 5 / KU-RO GRA 5 / KI-DA 3", {"KI-DA 3": None}),                          # also one with a sign
                ("GRA 5 / KI-RO 2 / KU-PA 3", {"KU-PA 3": None}),                                 # a word of account
                ("GRA 5 / SA-RA₂ / KU-PA 3", {"KU-PA 3": None}),
                ("GRA 5 / SA-RA₂ VIR 10 / KU-PA 3", {"KU-PA 3": PEOPLE}),                # one with a sign: a new one
                ("KU-PA 3 / GRA 5", {"KU-PA 3": None}),
                ("VIR 10 / KU-PA 3 / OLE+U 5 / DA-RE 1", {"KU-PA 3": PEOPLE, "DA-RE 1": OIL})):              # to each
            self.assertEqual(self.above(text), want, text)                                                  # its own

    def test_the_groups(self):
        t = self.table("DA-RE GRA / KU-PA 5 / OLE 2 / KI-DA 1 ¹⁄₂",
                       "KI-RO 4 / *304 3 / VIN 5 / KU-RO 12 / *410-VS 2 / 7")
        for key, want in (("headed", ["KU-PA 5"]), ("named", ["OLE 2", "VIN 5"]),
                          ("free", ["KI-DA 1 ¹⁄₂", "*304 3", "7"]),               # not the row of KI-RO, no total
                          ("reach", ["KI-DA 1 ¹⁄₂"]),                            # 7 stands below a drawn vessel
                          ("entries", ["KU-PA 5", "OLE 2", "KI-DA 1 ¹⁄₂", "KI-RO 4", "*304 3", "VIN 5",
                                       "*410-VS 2", "7"])):
            self.assertEqual([r["text"] for r in t[key]], want, key)
        self.assertEqual([r["above"] for r in t["headed"]], [GRAIN])                          # known by the heading
        self.assertEqual([r["far"] for r in self.table("GRA 5 / KU-PA 3 / 4 / DA-ME / 5 / 6")["reach"]], [1, 2, 3, 4])

    def test_a_word_of_account_beside_the_sign(self):
        """As on HT 85a and HT 88: A-DU ... VIR. The sign of such a row counts."""
        for text, key in (("OLE 2 / A-DU VIR / DA-RE 12 / KU-RO 14", "headed"), ("OLE 2 / A-DU VIR 20 / DA-RE 12",
                                                                                "reach")):
            self.assertEqual([(r["text"], r["above"]) for r in self.table(text)[key]], [("DA-RE 12", PEOPLE)])

    def test_what_stands_before_the_number(self):
        m = self.m
        for row, what in (("KU-PA 3", m.PLAIN), ("3", m.PLAIN), ("*304 KU-PA 3", m.PLAIN), ("KU-PA 3~", m.PLAIN),
                          ("*304 3", m.UNREAD), ("KU-PA DI 3", m.UNREAD), ("MI+JA+RU 3", m.UNREAD), ("~3", m.BROKEN),
                          ("KU-PA ~3", m.BROKEN), ("KU-PA~ 3", m.BROKEN), ("KU-PA ~ 3", m.BROKEN), ("~ 3", m.BROKEN),
                          ("KU-PA[ 3", m.BROKEN)):
            self.assertEqual([r["before"] for r in self.table(f"GRA 5 / {row}")["reach"]], [what], row)

    def test_words_that_stand_with_several_people(self):
        t = self.table("VIR 9 / KU-PA 3 / KI-DA 1 / DA-RE *304 4 / DA-ME 2 ¹⁄₂ / JA-MA~ 5 / 6 / GRA 5 / KA-RU 7",
                       "KI-RU 8 / VIR 2 / KU-PA 12", HT102="VIR 5 / MA-ZU 3")
        self.assertEqual(self.m.with_people(t), {"KU-PA": [["HT900", 3], ["HT901", 12]]})

    def test_the_side_and_the_tablet(self):
        t = self.table(HT901a="KU-PA 3 / *304 1 / VIR 5 / 2", HT901b="KI-DA 7", HT154a="GRA 5", HT154b="KU-PA 4")
        first = {r["text"]: r["first"] for r in t["rows"]}
        self.assertEqual([first[x] for x in ("KU-PA 3", "*304 1")], [PEOPLE, PEOPLE])
        self.assertEqual([first[x] for x in ("VIR 5", "2", "KI-DA 7", "GRA 5", "KU-PA 4")], [None] * 5)
        on = {r["text"]: (sorted(r["on_side"]), sorted(r["on_tablet"])) for r in t["rows"]}
        self.assertEqual(on["KI-DA 7"], ([], ["COUNTED"]))
        self.assertEqual(on["KU-PA 4"], ([], []))                          # the pieces of HT 154 are not one tablet
        got = self.m.sign_or_tablet(self.table(
            HT901a="VIR 5 / GRA 1 ¹⁄₂ / KU-PA ¹⁄₂ / VIR 3 / KI-DA 2", HT901b="7", HT902a="GRA 5",
            HT902b="3 ¹⁄₂", HT903a="KU-PA 8 / DA-RE 9 ¹⁄₂ / VIR 5", HT903b="4"))
        self.assertEqual(got["a known sign for another good than the one above"], [[0, 1], [1, 1]])
        self.assertEqual(got["of these name a measured good"], [0, 1])
        self.assertEqual(got[MIXED][:3], [1, [1, 1], [0, 1]])
        self.assertEqual(got["above the first sign of a side"], [[0, 0], [1, 2]])
        self.assertEqual(got["only the other side has signs, of one kind"][:2], [[1, 1], [0, 1]])
        self.assertEqual(got["no known sign on the side"], [1, 3])


class TheCount(Base):
    def test_the_share_and_the_rates(self):
        for rates, want in (([.4, .1, .4, .1], (1, 1, 0)), ([.2, .2, .4, 0], (0, .5, .5)), ([.4, .2, .5, .1], (
                .5, .75, .25))):
            for x, y in zip(self.m.share(rates), want, strict=True):
                self.assertAlmostEqual(x, y)
        rows = [{"above": a, "fraction": f} for a, f in (
            (GRAIN, True), (OIL, False), (PEOPLE, False), (None, True), (VESSEL, True))]
        self.assertEqual(self.m.both(rows), [[1, 2], [0, 1]])

    def test_p_against_all_ways_to_deal(self):
        """Six blocks of (rows with a fraction, rows): the exact p, over all ways to pick the first group"""
        rnd = random.Random(780)
        for size in (1, 2, 3, 4, 5, 2, 3, 4):
            blocks = [(rnd.randint(0, n), n) for n in (rnd.randint(1, 4) for _ in range(6))]
            rows = [(f"HT{i}", i < size, j < k) for i, (k, n) in enumerate(blocks) for j in range(n)]
            rate = lambda some: sum(blocks[i][0] for i in some) / sum(blocks[i][1] for i in some)
            gap = lambda some: rate(some) - rate(set(range(6)) - set(some))
            every = [gap(some) >= gap(range(size)) - 1e-9 for some in itertools.combinations(range(6), size)]
            self.assertAlmostEqual(self.m.dealt_anew(rows, "test", 8000), sum(every) / len(every), delta=.03)
        self.assertAlmostEqual(self.m.dealt_anew([("HT1", True, 1), ("HT1", False, 0)], "test", 4000), .5, delta=.03)

    def test_the_kinds_or_two_lists(self):
        rows = [{"tablet": f"HT{i}", "above": GRAIN if i < 5 else PEOPLE if i < 10 else VESSEL, "fraction": i < 5}
                for i in range(12)]
        with mock.patch.object(self.m, "dealt_anew", return_value=.1234567) as spied:
            self.assertEqual(self.m.p_of(rows, "x"), .12346)
            self.assertEqual(spied.call_args[0][0], [(f"HT{i}", i < 5, i < 5) for i in range(10)])
            self.m.p_of(rows[:1], "x", rows[5:6])
            self.assertEqual(spied.call_args[0][0], [("HT0", True, True), ("HT5", False, False)])

    def test_the_tablets_drawn_again(self):
        values = [(f"HT{i}", c, x) for i in range(40) for c, x in ((0, i % 2), (0, 1), (1, 2))]
        (mean, low, high), two = self.m.drawn_again(values, lambda x: (x[0], x[1]), "test")
        self.assertEqual((mean, two), (.75, [2, 2, 2]))
        self.assertTrue(.64 < low < .70 and .80 < high < .86, (low, high))                      # 0.75 +- 1.96 x 0.04

    def test_the_sums(self):
        t = self.table("KU-PA 4 / VIR 10 / *304 2 / KI-DA 3 / KU-RO 19", "GRA 5 / KU-PA 3 / KU-RO 8", "VIR 5 / KU-RO 5",
                       "VIR 7 / KU-PA 3 / — / VIR 2 / KU-PA 1 ¹⁄₂ / KU-RO 3 / KI-RO / KU-PA 1 / VIR 1 / KU-RO 2")
        self.assertEqual(self.m.sums(t["rows"]), [["HT900", 19, 19, 2], ["HT903", 3.5, 3, 1], ["HT903", 2, 2, 0]])

    def test_made_up_lists(self):
        t = self.m.table(json.loads(self.m.CORPUS.read_text(encoding="utf-8")))
        with mock.patch.object(self.m, "SETS", 80):
            for on in (0, .5, 1):
                middle, strong = self.m.made_up(t, on, 99)
                self.assertAlmostEqual(middle, on, delta=.15)
                self.assertEqual(strong, 0)                                                     # none is as high as 99
            self.assertGreater(self.m.made_up(t, 1, .9)[1], 20)


class TheVeryGood(Base):
    def tablets(self, rows: str) -> dict:
        """Sixty tablets, half of them with grain and large amounts, half with wine and small ones. G: that good, X:
        oil or figs, W: a word alone; +: an amount of the tablet's size, -: of the other size"""
        rnd, sides = random.Random(1), {}
        for i in range(60):
            large = bool(i % 2)
            who = {"G": "GRA" if large else "VIN", "X": "OLE" if large else "NI", "W": "KU-PA"}
            size = lambda way: rnd.choice((12, 40, 50, 60) if large == (way == "+") else (1, 2, 4))
            sides[f"HT{800 + i}"] = " / ".join(f"{who[w]} {size(way)}" for w, way in rows.split())
        return self.table(**sides)

    def test_it_is_misled_by_the_tablet_and_shows_it(self):
        """The amounts of a tablet are alike whatever they count. By them the good above goes on nearly everywhere, and
        so it does in the rows that name another good, where it has stopped: they prove nothing, and the report shows
        it."""
        got = self.m.very_good(self.tablets("G+ G+ X+ W+"))
        for name in ("no known sign", "another good"):
            self.assertGreaterEqual(got[name]["seems to go on, of 100"], 90, name)
            self.assertLess(got[name]["p by the size"], .001, name)

    def test_it_sees_a_good_that_goes_on(self):
        """The amounts go by the good. The rows without a sign have amounts like the good above, or unlike it."""
        got = self.m.very_good(self.tablets("G+ G+ W+ X- G+ X-"))
        self.assertGreaterEqual(got["no known sign"]["seems to go on, of 100"], 90)
        self.assertLess(got["no known sign"]["p by the size"], .001)
        self.assertEqual(got["another good"]["seems to go on, of 100"], 0)
        self.assertGreater(got["another good"]["p by the size"], .5)
        self.assertAlmostEqual(got[SCALE][0], 1, delta=.15)
        got = self.m.very_good(self.tablets("G+ G+ W- X- G+ X-"))
        self.assertGreater(got["no known sign"]["p by the size"], .5)
        self.assertAlmostEqual(got[SCALE][0], 0, delta=.15)
        self.assertEqual([got[x]["rows"] for x in ("no known sign", "another good", "the same good")], [60, 180, 60])

    def test_what_belongs_to_the_three_groups(self):
        """People below grain are no other measured good, and what stands below people does not belong here."""
        t = self.table("GRA 5 / GRA 4 / VIR 2 / GRA 3 / KU-PA 9 / OLE 1 / KU-PA 2", "VIR 5 / KU-PA 7 / OLE 2")
        with mock.patch.object(self.m, "drawn_again", return_value=[[0, 0, 0]]) as spied:
            got = self.m.very_good(t)
        self.assertEqual([got[x]["rows"] for x in ("no known sign", "another good", "the same good")], [2, 1, 1])
        self.assertEqual([i for _, i, _ in spied.call_args[0][0]], [0, 0, 1, 2])

    def test_the_row_s_own_tablet_does_not_count(self):
        t = self.table("GRA 40 / KU-PA 40", "GRA 1", "GRA 1", "VIN 1", "VIN 1")
        chance = self.m.likely(t["named"], "size")(t["reach"][0])
        for good, want in (("grain", .6 * .5 / 7.5), ("wine", .6 * .5 / 7.5), ("oil", .5 / 7.5)):      # (0 + 0.5) / (4
            self.assertAlmostEqual(chance[good], want)                       # + 0.5 x 7) for all, times 3 / (2 + 3)


class LinearB(Base):
    def test_the_labels_by_hand(self):
        goes, back, says, silent = ("goes on", "back to an earlier good", "another thing, a word says so",
                                    "another thing, no word says so")
        rows = [f"{place}\tX 1\ta\t{sign}\t1\t{between}\t{unit}\t{what}\t{formula}" for place in ("KN", "PY")
                for sign, unit, what, between, formula in (
                    ("OLE", "yes", goes, "nothing", ""), ("FAR", "yes", back, "nothing", ""),
                    ("OLE", "yes", says, "nothing", ""), ("GRA", "", says, "nothing", ""),
                    ("GRA", "yes", goes, "heading", ""), ("AES", "", silent, "nothing", ""),
                    ("VIR", "", goes, "nothing", ""), ("MUL", "", "another sort", "nothing", "yes"),
                    ("VIR", "", "not clear", "nothing", ""), ("TELA", "yes", silent, "nothing", ""))]
        head = "archive tablet side sign_above step between has_a_smaller_unit what_it_counts formula".split()
        rates = {"MEASURED": [8, 10], "COUNTED": [0, 9], "METAL AND WOOL": [10, 10]}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "labels.tsv"
            path.write_text("\n".join(["# a comment", "\t".join(head), *rows]) + "\n", encoding="utf-8")
            with mock.patch.object(self.m, "LABELS", path):
                got = self.m.linear_b({"KN": rates, "PY": rates})
        self.assertEqual(got["below foods and spices"], [8, 6, 8, 6, 2])        # both places; of four rows a place
        self.assertEqual(got["below people, animals, cloth"], [6, 2, 4, 2, 2])  # three go on by the label or the unit
        self.assertEqual(got["KN"], [round((3 / 4 - 1 / 3) / .8, 2), .25])                   # by the labels 3/4 - 1/2
        self.assertEqual(got["PY, metal and wool too"], [round((3 / 5 - 1 / 3) / .9, 2), .1])              # 3/5 - 1/2

    def test_the_rows_with_a_sign_by_hand(self):
        lines = ("GRA 5", "GRA T 2 V 3", "GRA 5 T 1 a-ko 3", "GRA [ 5", "GRA 5 [", "GRA 12 [ ]", "HORD T [",
                 "OVIS:m 100", "to-so VIR 5 OLE+PA S 1", "TELA;1+TE 3", "LANA M 2", "SA 5")
        entries = [["X", {"label": "KN X 1", "transliteratedWords": " \n ".join(lines).split(" ")}],
                   ["Y", {"label": "TH Y 1", "transliteratedWords": ["GRA", "5"]}]]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "LinearBInscriptions.js"
            path.write_text(f"var x = new Map({json.dumps(entries)})", encoding="utf-8")
            with mock.patch.dict(os.environ, {"LINA_LINEARB_JS": str(path)}):
                got = self.m.named_in_b()
        self.assertEqual(got, {"KN": {"MEASURED": [3, 4], "COUNTED": [0, 3], "METAL AND WOOL": [1, 1]}})
        with mock.patch.dict(os.environ, {"LINA_LINEARB_JS": ""}), self.assertRaises(SystemExit):
            self.m.named_in_b()
        with self.assertRaises(SystemExit):
            self.m.main(["--other"])


class TheReport(Base):
    def test_a_fresh_run_gives_the_committed_report(self):
        self.assertEqual(self.m.build(self.report["linear_b"]["rows with a sign"]), self.report)
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(self.m.results_lines(self.report)) + "\n")

    def test_the_parts_make_the_whole(self):
        d, r750 = self.report, ROOT / "reports" / "r750" / "short_paper_numbers.json"
        by_r750 = json.loads(r750.read_text(encoding="utf-8"))
        rows, parts, counted = d["rows"], d["fractions"], by_r750["counted_rows"]
        self.assertEqual([rows[k] for k in ("all", "sign in the row", "sign in the heading")], [
            counted[k] for k in ("rows_with_a_number", "a_known_sign_in_the_row", "in_the_heading_alone")])
        self.assertEqual(sum(n for k, n in rows.items() if k != "all"), rows["all"])
        self.assertEqual([[sum(parts[x][k][i] for x in (self.m.PLAIN, self.m.UNREAD, self.m.BROKEN)) for i in (0, 1)]
                          for k in (0, 1)], parts["no known sign"])
        self.assertEqual([x[1] for x in parts["no known sign"]], [
            rows[f"no known sign, {k} above"] for k in ("MEASURED", "COUNTED")])
        for i, name in enumerate(("sign in the row", "no known sign")):
            for k, kind in enumerate(("MEASURED", "COUNTED")):
                self.assertEqual([sum(d[GOODS][g][i][j] for g in self.m.R755.KINDS[kind]) for j in (0, 1)],
                                 parts[name][k])
        known = by_r750["committed"]["counted_or_measured"]["known_case"]                           # the paper's counts
        for k, kind in enumerate(("MEASURED", "COUNTED")):
            self.assertEqual([a + b for a, b in zip(parts["sign in the row"][k], parts["sign in the heading"][k])],
                             [known[kind]["with_a_fraction"], known[kind]["rows"]])


class TheDocuments(Base):
    def test_section_74(self):
        d, text, of = self.report, flat("docs/REEVALUATION_2026_09.md"), lambda x: f"{x[0]} of {x[1]}"
        section = text[text.index("## 74. "):].partition("*Nothing here gives a value to a sign or")[0]
        parts, rows, p, sign, good = (d[k] for k in ("fractions", "rows", "p", "sign or tablet", "the very good"))
        cells = lambda x: f" | {of(x[0])} | {of(x[1])} |"
        other, back = (sign[k] for k in ("a known sign for another good than the one above",
                                         "only the other side has signs, of one kind"))
        measured, counted = (rows[f"no known sign, {k} above"] for k in ("MEASURED", "COUNTED"))
        reach, known = measured + counted, rows["sign in the row"] + rows["sign in the heading"]
        (best, low, _), (_, _, high) = d["shares"]["measured below measured goods"], d["shares"]["below counted things"]
        far, mixed, scale, b = parts["fourth row and further down"], sign[MIXED], good[SCALE], d["linear_b"]
        one, two, people = good["no known sign"], good["another good"], d[GOODS]["people"]
        tablet, less = p["without the tablet that matters most"]
        lists = [x for x in d["sums"]["lists"] if x[0] in ("HT89", "HT94a", "HT119")]
        for words in (
                f"below a sign for people none of {people[1][1]} has one", f"in {reach} rows more, two of ten",
                f"a known sign in the row{cells(parts['sign in the row'])}",
                f"in the heading of the list{cells(parts['sign in the heading'])}",
                "| **{}** | **{}** |".format(*map(of, parts["no known sign"])),
                f"nothing before the number{cells(parts[self.m.PLAIN])}",
                f"nobody understands before it{cells(parts[self.m.UNREAD])}",
                f"something broken before it{cells(parts[self.m.BROKEN])}", f"than the one above{cells(other)}",
                f"(without {re.sub('(?<=[A-Z])(?=[0-9])', ' ', tablet)}, which matters most, p is {less:.4f})",
                f"{of(far[0])} and {of(far[1])}", f"{100 * best:.0f} of 100 rows below measured goods",
                f"(95%: {100 * low:.0f} or more)", f"(up to {100 * high:.0f})",
                f"where {of(sign['no known sign on the side'])} rows have a fraction",
                "(p {:.3f}; people alone {:.3f})".format(sign["below measured goods against these, p"],
                                                         sign["these against below people, p"]),
                "in {} of {} cases, and {} have a fraction".format(sign["of these name a measured good"][1],
                                                                   other[1][1], other[1][0]),
                f"On the {mixed[0]} tablets that name both kinds",
                f"({of(mixed[1])} and {of(mixed[2])}; p {mixed[3]:.3f}, without HT 102 {mixed[4]:.3f})",
                "({} and {})".format(*map(of, sign["above the first sign of a side"])),
                f"({of(back[0])} and {of(back[1])}, p {back[2]:.2f})",
                f"(p {one['p by the size']:.3f}), as if it went on in {one['seems to go on, of 100']} of 100 rows",
                f"But {two['rows']} rows below a measured good have a sign of their own",
                f"in {two['seems to go on, of 100']} of 100 (by the fractions p {two['p by the fraction']:.4f})",
                f"at {scale[0]:.1f}, and anywhere from −{-scale[1]:.1f} to {scale[2]:.1f}",
                *(f"{own:.0f} for {total:.0f}" for _, own, total, _ in lists),
                "{1} of {0} such rows below foods and spices".format(*b["below foods and spices"]),
                "Knossos {:.1f} for {:.1f}, Pylos {:.1f} for {:.1f}".format(*b["KN"], *b["PY"]),
                "{:.1f} for {:.2f}".format(*b["PY, metal and wool too"]),
                "in {3} of {2} clear rows, the very good in {4}".format(*(
                    x + y for x, y in zip(b["below foods and spices"], b["below people, animals, cloth"]))),
                f"Of {rows['all']:,} rows {rows['sign in the row']} have a known sign",
                f"and {rows['sign in the heading']} stand under one", f"{known}, or {100 * known / rows['all']:.0f}%",
                f"In {reach} more, {100 * reach / rows['all']:.0f}%", f"{measured} measured, {counted} counted"):
            self.assertIn(words, section)
        more = {w: x for w, x in d["words that stand with several people by this rule"].items() if w != "DA-RE"}
        old = json.loads((ROOT / "reports/r755/counted_or_measured.json").read_text(encoding="utf-8"))["with_people"]
        self.assertEqual((len(more), len(old), set(old) & set(more), "DA-RE" in old), (14, 16, set(), True))
        for w, ((where, n), *rest) in more.items():
            self.assertFalse(rest)
            listed = section[section.index("**Words beside several people.**"):]
            self.assertRegex(listed, re.escape(w.replace("*", "\\*")) + rf" \({n}\)[^;.]* on {where[:2]} {where[2:].rstrip('ab')}")
        # what stands in words, and the bounds
        self.assertEqual((people[1][0], sum(x[-1] for x in lists), len(d["sums"]["lists"]) - len(lists)), (0, 11, 4))
        self.assertEqual(b["below people, animals, cloth"][:2], [30, 2])
        nothing, half = (d["made-up lists"][f"{x} goes on"] for x in ("nothing", "half"))
        for value, low, high in ((p["no known sign"], .00005, .00015), (p["Haghia Triada"], .0005, .0015),
                                 (p[self.m.PLAIN], .0145, .0155), (p["sign in the heading"], .015, .025),
                                 (p["HT 102 below barley"], 0, .0005), (reach / rows["all"], .15, .25),
                                 (nothing[0], -.05, .05), (half[0], .45, .55), (nothing[1], 0, 0), (half[1], 5, 14)):
            self.assertTrue(low <= value <= high, (value, low, high))

    def test_the_other_documents(self):
        d, parts, of = self.report, self.report["fractions"], lambda x: f"{x[0]} of {x[1]}"
        (measured, counted), people = map(of, parts["no known sign"]), d[GOODS]["people"]
        paper, state, findings = map(flat, ("PAPER.md", "STATE.md", "FINDINGS.md"))
        self.assertIn(f"Below a sign for measured goods {measured} have one, below people and animals two of "
                      f"{parts['without cloth'][1][1]} (p below 0.001)", paper)
        self.assertTrue(parts["without cloth"][1][0] == 2 and d["p"]["without cloth"] < .001)
        self.assertIn(f"in {measured} cases below measured goods, in {counted} below people, animals and cloth", state)
        self.assertIn(f"in {measured} cases below measured goods, in none of {people[1][1]} below people; the rows "
                      f"that name them in {of(parts['sign in the row'][0])} and {of(people[0])}", findings)


if __name__ == "__main__":
    unittest.main()
