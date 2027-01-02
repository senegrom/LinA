"""R788: the deal against all orders by hand, what the seals foretell, the pieces without a seal, p and the label on
their lines, the reading of Halbherr's table with every kind of doubt, every sentence for every outcome, the registered
run in a made-up repository, the refusals, and the registration, the sheet for the readers and the two tables held
against program, files and known cases (analysis/r788_by_sign_or_by_seal.py).

The ban: before the registration was published nobody of us had opened the article of 1903. No test needs its numbers:
where the program needs Halbherr's table, it gets a made-up one."""
import collections
import contextlib
import functools
import importlib.util
import io
import itertools
import json
import math
import os
import random
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(os.environ.get("LINA_ROOT") or Path(__file__).resolve().parents[1])
PROGRAM = Path(os.environ.get("LINA_R788_PROGRAM") or ROOT / "analysis" / "r788_by_sign_or_by_seal.py")
REGISTRATION = Path(os.environ.get("LINA_R788_TEXT") or ROOT / "docs" / "R788_BY_SIGN_OR_BY_SEAL_REGISTRATION.md")
SHEET = ROOT / "reports" / "r788" / "how_to_read.md"
# the rows of the table of made-up rooms in the registration, and their names in the file of the known cases
ROWS = {"the seal alone": ["the seal alone"],
        "the same, a tenth of the signs misread": ["the seal alone, a tenth misread"],
        "the same, 20 SI counted as RO": ["the seal alone, 20 SI taken for RO"],
        "the same, batches of three entries": ["the seal alone, batches of three entries"],
        "the same, one seal and sign one batch": ["the seal alone, one seal and sign one batch"],
        "two signs against two, {} and {}": [f"two against two, pull {z}" for z in (0.5, 0.75, 1.0)],
        "one sign alone, {} or {}, the others {}": ["one of the four alone, pull 3"]}


def load(path: Path = PROGRAM, name: str = "t788"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def article(numbers: dict, reader: str = "1", how: dict | None = None) -> list:
    """A made-up table of Halbherr's: {sign: pieces}; None: no number"""
    return [{"reader": reader, "column": "46", "heading": str(i + 1), "shape": "made up", "sign": s,
             "pieces": "" if k is None else str(k), "how": "none" if k is None else (how or {}).get(s, "figures")}
            for i, (s, k) in enumerate(numbers.items())]


def rounded(counts: collections.Counter, m) -> dict:
    """A made-up room as Halbherr could have counted it: 475 pieces, those without a sign as the last"""
    out = {s: counts[s] for s in (*m.NINE, m.SEEN) if counts[s]}
    out["other"] = sum(k for s, k in counts.items() if s not in (*m.NINE, m.SEEN, "-"))
    return out | {"-": m.PIECES - sum(out.values())}


class TestR788(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()
        cls.known = json.loads(cls.m.KNOWN_JSON.read_text(encoding="utf-8"))

    def count(self, table, classes, pieces, draws=4_000, **more):
        return self.m.Count(table, [frozenset(x) for x in classes], np.random.default_rng(3), pieces, draws, **more)

    # ---------------------------------------------------------------------------------------------------- the deal
    def test_the_deal_against_all_orders(self):
        """Three entries, every order and every place to begin: the same shares as by lot, for one q and for many"""
        entries = [("KA", 3), ("KU", 1), ("RO", 2)]
        for q, picked in ((2, slice(None)), (np.tile([0, 2, 6], 40_000), slice(1, None, 3))):
            want = collections.Counter()
            for order in itertools.permutations(entries):
                flat = [s for s, k in order for _ in range(k)]
                for a in range(6):
                    went = collections.Counter(flat[(a + i) % 6] for i in range(2))
                    want[went["KA"], went["KU"], went["RO"]] += 1 / 36
            draws = 40_000 if isinstance(q, int) else len(q)
            x = self.m.ring(entries, q, {"KA": 0, "KU": 1, "RO": 2}, 3, draws, np.random.default_rng(1))
            got = collections.Counter(map(tuple, x[picked].astype(int).tolist()))
            self.assertEqual(set(got), set(want))
            for k, share in want.items():
                self.assertAlmostEqual(got[k] / 40_000, share, delta=0.012, msg=str(k))
        self.assertEqual((x[::3].max(), {tuple(y) for y in x[2::3]}), (0, {(3.0, 1.0, 2.0)}))

    def test_what_is_foretold(self):
        """By hand: lumps without a sign and with two are in the pool, the doubtful lumps are KU or SI"""
        lumps = [{"seal": "1", "sign": s, "entries": e} for s, e in (
            ("KA", "4 2"), ("KU/SI", "3"), ("KU", "1"), ("ZE", "5"), ("DA-KA", "1"), ("I-RA2", "4"))]
        lumps += [{"seal": "2", "sign": "RO", "entries": "1 1"}, {"seal": "3", "sign": "SI", "entries": "7"}]
        room = [{"seal": "1", "room 13": "10", "all": "25"}, {"seal": "2", "room 13": "1", "all": "2"}]
        for doubt, want in (("KU", [2.4, 1.6, 1.0, 0.0]), ("SI", [2.4, 0.4, 1.0, 1.2])):
            c = self.count(self.m.today(doubt, lumps, room), self.m.APART, 5)
            self.assertEqual(c.first.round(9).tolist(), want)
            self.assertEqual((c.fill, c.room.tolist(), c.left.round(9).tolist()), (1.0, [10, 1, 0], [6.0, 1.0, 7.0]))
        c = self.count(self.m.today("KU", lumps, room), self.m.THREE, 11)
        self.assertEqual(c.first.round(9).tolist(), [2.4, 1.0, 1.6])
        self.assertEqual((c.room.round(6).tolist(), round(c.fill, 6)), ([22.5, 2.0, 0.0], 2.25))       # seal 2 has two

    def test_the_pieces_without_a_seal(self):
        """They are drawn by lot like the recognised ones, each seal harder or easier to recognise; a seal without a
        recognised lump has its share; nobody gets more than there is"""
        m, table = self.m, {"1": ([("KA", 1)] * 200, 60), "2": ([("RO", 1)] * 200, 30), "3": ([("KU", 1)] * 4, 3),
                            "4": ([("SI", 1)] * 50, 0)}
        c = self.count(table, m.APART, 150, 20_000)
        self.assertEqual(c.room.round(1).tolist(), [97.3, 48.7, 4.0, 0.0])              # 57 more, in the same measure
        self.assertAlmostEqual(c.fill, 146 / 90, places=6)
        hard = m.as_hard(np.random.default_rng(5), 50_000)
        self.assertTrue(1 / 3 <= hard.min() < 0.34 and 2.95 < hard.max() <= 3)
        self.assertAlmostEqual(np.log(hard).std(), math.log(3) / math.sqrt(3), delta=0.01)
        shares = c.foretold * 150
        self.assertTrue(85 < shares[0] < 100 and 45 < shares[2] < 60 and 3 < shares[1] <= 4.2 and 0.3 < shares[3] < 2,
                        shares)
        with mock.patch.object(m, "HARD", 1.0):
            even = self.count(table, m.APART, 150, 20_000)
        self.assertLess(2.5 * even.spread[0], c.spread[0])                              # the lot of the seals spreads
        self.assertEqual(self.count(table, m.APART, 10, 100).room.tolist(), [60, 30, 3, 0])             # never fewer

    def test_as_suits_best(self):
        """No plain search over whole pieces finds a smaller distance, and the bounds hold"""
        m, table = self.m, {a: ([(s, 1) for s, k in some.items() for _ in range(k)], q) for a, some, q in (
            ("1", {"KA": 8, "KU": 2}, 5), ("2", {"KU": 6, "RO": 6}, 6), ("3", {"SI": 5, "RO": 5}, 0))}
        c = self.count(table, m.APART, 17)
        for n in ([9, 4, 2, 2], [5, 4, 4, 4], [2, 9, 6, 0], [0, 0, 9, 8], [4, 4, 3, 0]):
            u, distance = c.nearest(n)
            more = sum(n) - 11
            plain = min(float(((((c.first + c.part @ np.array(w)) / sum(n) - np.array(n) / sum(n)) / c.spread) ** 2
                               ).sum()) for w in itertools.product(range(6), range(7), range(11)) if sum(w) == more)
            self.assertLessEqual(distance[0], plain + 1e-6)
            self.assertTrue((u[0] >= -1e-6).all() and (u[0] <= c.left + 1e-6).all())
            self.assertAlmostEqual(u[0].sum(), more, places=4)
        self.assertLessEqual(c.nearest([9, 4, 2, 2])[1][0], c.far([9, 4, 2, 2])[0])

    def test_p_and_the_label(self):
        """p by a plain count; each label on its line; one doubtful reading is enough for OPEN; a yes does not ask KU
        and SI apart, a no does"""
        c = object.__new__(self.m.Count)
        c.sums = np.array([1.0, 2.0, 2.0, 5.0])
        self.assertEqual(c.p([0.5, 2.0, 2.1, 9.0]).tolist(), [1.0, 0.8, 0.4, 0.2])
        for three, apart, want in (
                ([0.0099, 0.001], [0.5], "BY_SIGN_TOO"), ([0.01, 0.001], [0.001], "OPEN"),
                ([0.1, 0.9], [0.1], "SEAL_ALONE"), ([0.0999, 0.9], [0.9], "OPEN"), ([0.9], [0.9, 0.0999], "OPEN"),
                ([0.001, 0.9], [0.9], "OPEN")):
            self.assertEqual(self.m.label(three, apart), want)

    def test_what_undoes_a_yes(self):
        """The smallest number of pieces that, read as another sign, take p over the line: by a plain search"""
        m, rows = self.m, [[90, 60, 90], [60, 20, 180], [45, 30, 75], [30, 70]]
        c = self.count(m.today(), m.THREE, 300, 10_000)
        two = self.count(m.today(), m.THREE[:2], 100, 10_000)
        for n in rows:
            x = c if len(n) == 3 else two
            want = next(k for k in range(300) if any(
                x.p(x.far(y))[0] >= m.YES for some in itertools.product(*[range(max(0, a - k), a + k + 1) for a in n[
                    :-1]]) for y in [(*some, sum(n) - sum(some))] if min(y) >= 0 and sum(
                    abs(a - b) for a, b in zip(y, n)) == 2 * k))
            self.assertEqual(x.undone(n), want, n)
        self.assertEqual(c.undone(c.foretold * 300), 0)

    def test_each_sign_alone(self):
        """The share of the deals in which one class is as far off, and single lumps are spread by the formula"""
        m = self.m
        c = self.count({"1": ([("KA", 30), ("KU", 50), ("-", 20)], 40)}, [("KA",), ("KU",)], 10, 20_000, single=True)
        x = m.ring([("KA", 1)] * 30 + [("KU", 1)] * 50 + [("-", 1)] * 20, 40, {"KA": 0, "KU": 1}, 2, 20_000,
                   np.random.default_rng(2))
        for i, share in ((0, 0.3), (1, 0.5)):
            self.assertAlmostEqual(x[:, i].mean(), 40 * share, delta=0.1)
            self.assertAlmostEqual(x[:, i].std(), math.sqrt(40 * share * (1 - share) * 60 / 99), delta=0.05)
        self.assertAlmostEqual(c.spread[0], (x[:, 0] / x.sum(1)).std(), delta=0.002)
        each = c.each([20, 12])
        self.assertEqual([*each], ["KA", "KU"])
        self.assertAlmostEqual(each["KA"], np.mean(np.abs(x[:, 0] / x.sum(1) - 0.375) >= 0.25), delta=0.002)

    # ---------------------------------------------------------------------------------------------- Halbherr's table
    def test_the_reading_of_the_article(self):
        """Joined headings, numbers given as "about", signs without a name, a sign without a number, a sign missing"""
        m = self.m
        plain = {"KA": 90, "KU": 80, "RO": 50, "SI": 60, "*301": 40, "ZE": 10, "TE": 9, "I": 15, "TA": 7, "SI-KA": 5,
                 "I-RA2": 9, "-": 100}
        read = lambda some, classes, how=None: (lambda c, n: ([m.name(x) for x in c], n.tolist()))(*m.numbers(
            m.readers(article(some, how=how))["1"], classes))
        self.assertEqual(read(plain, m.APART), ([*m.FOUR], [[90, 80, 50, 60]]))
        self.assertEqual(read(plain, m.THREE), (["KA", "RO", "KU or SI"], [[90, 50, 140]]))
        self.assertEqual(m.faults(m.readers(article(plain))["1"]), [])
        n = read(plain, m.APART, {"KA": "about", "ZE": "about", "RO": "words"})[1]
        self.assertEqual([[round(x, 6) for x in y] for y in n], [[90, 80, 50, 60], [81, 80, 50, 60], [99, 80, 50, 60]])
        n = read(plain | {"?": 20}, m.THREE)[1]
        self.assertEqual(n, [[90, 50, 140], [110, 50, 140], [90, 70, 140], [90, 50, 160]])
        both = {k: v for k, v in plain.items() if k not in ("KU", "SI")} | {"KU/SI": 140}
        for classes in (m.APART, m.THREE):
            self.assertEqual(read(both, classes), (["KA", "RO", "KU or SI"], [[90, 50, 140]]))
        self.assertEqual(read(plain | {"SI/I": 30}, m.APART), (["KA", "KU", "RO", "SI or I"], [[90, 80, 50, 105]]))
        self.assertEqual(read(plain | {"RO": None}, m.THREE), (["KA", "KU or SI"], [[90, 140]]))
        for some in (plain | {"KU": None}, {k: v for k, v in plain.items() if k != "KU"}):
            self.assertEqual(read(some, m.THREE), (["KA", "RO"], [[90, 50]]))
            self.assertEqual(read(some, m.APART), (["KA", "RO", "SI"], [[90, 50, 60]]))

    def test_what_puts_the_run_off(self):
        """Another sum, two of the four signs without a number, a tenth without a name, more than the site has"""
        m = self.m
        good = {"KA": 90, "KU": 80, "RO": 50, "SI": 60, "*301": 100, "I-RA2": 9, "-": 86}
        for change, want in (({}, []), ({"RO": None, "-": 136}, []), ({"-": 35}, ["the pieces by sign are 424"]),
                             ({"-": 137}, ["the pieces by sign are 526"]), ({"I-RA2": 0, "*301": 109}, []),
                             ({"RO": None, "SI": None, "-": 196}, ["no number for RO, SI"]),
                             ({"KA/SI": 0, "RO/KU": 0, "RO/SI": 0}, ["fewer than two classes of signs are left"]),
                             ({"?": 48, "-": 38}, ["48 pieces, more than a tenth"]), ({"RO": 105, "-": 31}, []),
                             ({"RO": 106, "-": 30}, ["more pieces than the whole site has today: RO 106"]),
                             ({"SI": 120, "-": 26}, []), ({"KU": 168, "-": 0}, ["more pieces than the whole site has "
                                                                                "today: KU 168"])):
            got = m.faults(m.readers(article(good | change))["1"])
            self.assertEqual([x[:len(y)] for x, y in zip(got, want)], want, change)
            self.assertEqual(len(got), len(want), change)
        both = article(good) + article(good | {"-": 20}, "2")
        d = m.all_counts(both, draws=100)
        self.assertEqual((d["label"], [*d["why"]]), ("NOT_RUN", ["2"]))
        for wrong in (article(good), both + article(good, "3")):
            with self.assertRaisesRegex(SystemExit, "two readers were promised"):
                m.all_counts(wrong, draws=100)
        for bad in ({"sign": "KE"}, {"how": "perhaps"}, {"pieces": ""}, {"sign": "SI KA"}, {"reader": ""}):
            with self.assertRaisesRegex(SystemExit, "cannot be read; nothing was counted"):
                m.all_counts([both[0] | bad] + both[1:], draws=100)

    def rooms(self):
        """Made-up articles from our own lumps: the seals' own shares, and KA and RO sorted strongly against KU, SI"""
        m, table = self.m, self.m.today()
        c = self.count(table, [(s,) for s in m.NINE], 400, 10)
        fair = collections.Counter({s: round(float(x)) for s, x in zip(m.NINE, c.first * 1.25)})
        return {"SEAL_ALONE": rounded(fair, m), "BY_SIGN_TOO": rounded(m.made_room(
            table, {"KA": 1.5, "RO": 1.5, "KU": -1.5, "SI": -1.5}, random.Random(788)), m)}

    def test_both_ends_and_two_readers(self):
        """The seals' own shares give SEAL_ALONE, a strong sorting BY_SIGN_TOO; two readers who differ give OPEN"""
        m, rooms = self.m, self.rooms()
        for want, n in rooms.items():
            d = m.all_counts(article(n) + article(n, "2"), draws=2_000)
            self.assertEqual(d["label"], want)
            self.assertEqual([*d["readers"]], ["reader 1", "reader 2"])
            self.assertEqual([*d["readers"]["reader 1"]], [x[0] for x in m.WAYS])
            one = d["readers"]["reader 1"][m.WAYS[0][0]]
            self.assertEqual((len(one["classes"]), one["pieces"]), (3, sum(n[s] for s in m.FOUR)))
            first = self.count(m.today(), m.THREE, 1, 10).first.sum()
            self.assertEqual(one["without a seal"], round(one["pieces"] - first))
            self.assertAlmostEqual(sum(x["of 100"] for x in one["classes"]), 100)
            self.assertAlmostEqual(sum(x["foretold"] for x in one["classes"]), 100)
            more = one["beside it"]["pieces counted and foretold"]
            self.assertEqual({s: x[0] for s, x in more.items()}, {s: n.get(s, 0) for s in (*m.NINE, m.SEEN)})
            self.assertAlmostEqual(sum(more[s][1] for s in m.FOUR), one["pieces"], delta=0.3)
            self.assertGreaterEqual(one["beside it"]["the pieces without a seal as suits best"], one["p"])
            p = [x[k] for y in d["readers"].values() for w, x in y.items() for k in ("smallest p", "largest p")
                 if w == m.WAYS[0][0]]
            self.assertEqual(d["p"], [min(p), max(p)])
            text = "\n".join(m.results_lines(d | {"begin": "-", "end": "-", **m.texts(d, self.known)}, self.known))
            self.assertNotRegex(text, r"\bnan\b|\binf\b|None|[{}]")
            self.assertIn(f"THE LABEL: {want}", text)
            json.dumps(d, allow_nan=False)
        with mock.patch.object(m, "beside", return_value={}):
            d = m.all_counts(article(rooms["SEAL_ALONE"]) + article(rooms["BY_SIGN_TOO"], "2"), draws=2_000)
        self.assertEqual(d["label"], "OPEN")
        n = rooms["SEAL_ALONE"]                             # a sign without a number of its own is not told as "0"
        rows = m.readers(article({s: k for s, k in n.items() if s not in ("KU", "SI")} | {
            "KU/SI": n["KU"] + n["SI"], "TA": None}))["1"]
        classes, some = m.numbers(rows, m.THREE)
        more = m.beside(rows, m.today(), self.count(m.today(), classes, some[0].sum(), 100), some[:1], 100)
        self.assertEqual({*m.NINE, m.SEEN} - {*more["pieces counted and foretold"]}, {"KU", "SI", "TA"})

    def test_ku_taken_for_si(self):
        """If Halbherr had taken KU for SI, there is neither a yes nor a no, and the sentence says why"""
        m, n = self.m, self.rooms()["SEAL_ALONE"]
        n = n | {"KU": n["KU"] - 45, "SI": n["SI"] + 45}
        with mock.patch.object(m, "beside", return_value={}):
            d = m.all_counts(article(n) + article(n, "2"), draws=3_000)
        self.assertEqual(d["label"], "OPEN")
        self.assertTrue(d["p"][0] > 0.1 and d["p, KU and SI apart"][1] < 0.01)
        x = m.texts(d, self.known)
        self.assertIn(m.KU_OR_SI.split("(")[0], x["for_the_record"])
        self.assertLessEqual(m.length(x["for_the_record"]), 90)

    # ------------------------------------------------------------------------------------------------ the known cases
    def test_made_up_rooms(self):
        """A room has as many pieces with a sign as asked; a pull moves its sign, under one seal or all; the pieces
        without a seal come from where they should; batches keep every lump, misreading the sum"""
        m, table, lot = self.m, self.m.today(), random.Random(6)
        signed = lambda room: sum(k for s, k in room.items() if s != "-")
        for where in (m.LIKE, m.ANY, ("13", "9")):
            room = m.made_room(table, {}, lot, 475, where)
            self.assertEqual(signed(room), 475)
        self.assertGreater(room["*301"], 120)                                      # AT 13 and AT 9 have 144 of them
        self.assertEqual(sum(m.made_room(table, {}, lot, 0).values()), 378)
        mean = lambda pull: np.mean([m.made_room(table, pull, lot, 0)["KA"] for _ in range(20)])
        self.assertTrue(mean({"KA": 2.0}) > mean({("125", "KA"): 2.0}) > mean({}) > mean({"KA": -2.0}))
        self.assertEqual(sum(m.misread(room, lot, 0.5).values()), sum(room.values()))
        swapped = m.taken_for(room, "SI", "RO", 20)
        self.assertEqual((swapped["RO"] - room["RO"], sum(swapped.values())), (min(20, room["SI"]), sum(
            room.values())))
        for k in (2, 3, 999):
            some = m.in_batches(table, k)
            for seal in table:
                self.assertEqual(some[seal][1], table[seal][1])
                lumps = lambda x: collections.Counter(s for s, n in x[seal][0] for _ in range(n))
                self.assertEqual(lumps(some), lumps(table))

    def test_the_file_of_the_known_cases(self):
        """Every kind and every pair is there; rates add up; no false yes where the seal or the hand alone decides"""
        m, made, pairs = self.m, self.known["made up"], self.known["Linear B"]
        self.assertEqual([*made], [*m.made_kinds()])
        self.assertEqual([*pairs], [f"{a} {b} / {c}" for a, b, c in m.PLACES])
        for k, x in made.items():
            self.assertAlmostEqual(sum(x["labels"]), 100, delta=0.21, msg=k)
            close = [*x["every p as large as"].values()]
            self.assertEqual(close, sorted(close, reverse=True))
            self.assertLessEqual(x["yes as suits best"], x["labels"][0])
        safe = [k for k in made if "the seal alone" in k and "taken for RO" not in k and "one batch" not in k]
        self.assertEqual(len(safe), 9)
        self.assertLess(max(made[k]["labels"][0] for k in safe), 2)
        self.assertGreater(made["two against two, pull 1.0"]["labels"][0], 55)
        self.assertEqual(made["two against two, pull 1.0"]["labels"][2], 0)
        self.assertEqual(m.as_json(self.known), m.KNOWN_JSON.read_text(encoding="utf-8"))
        told = re.findall(r"^\| `([^`]+)` \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|$", (
            ROOT / "reports" / "r788" / "README.md").read_text(encoding="utf-8"), re.M)
        self.assertEqual({k: [*map(float, x)] for k, *x in told}, {k: made[k]["labels"] for k, *_ in told})
        self.assertEqual(len(told), 12)

    def test_a_known_case_made_again(self):
        """The file comes from this program: rooms filled by the seal alone, and one pair of rooms at Knossos"""
        got, kept = self.m.one_kind("the seal alone"), self.known["made up"]["the seal alone"]
        for a, b in zip(got["labels"], kept["labels"]):
            self.assertAlmostEqual(a, b, delta=2)
        if not os.environ.get("LINA_R772_DAMOS"):
            self.skipTest("DAMOS's tablets are not here (LINA_R772_DAMOS)")
        got, kept = self.m.one_pair("KN", "F14", "F18"), self.known["Linear B"]["KN F14 / F18"]
        self.assertEqual(got["tablets of the four series"], {"F14": 26, "F18": 7})
        for what in ("F14", "F14, the hand alone"):
            self.assertAlmostEqual(got[what][0], kept[what][0], delta=8, msg=what)

    def test_the_known_cases_are_made_part_by_part(self):
        """What is made is kept; the next call goes on"""
        m, made = self.m, []
        with (tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out,
              mock.patch.multiple(m, KNOWN_JSON=Path(folder) / "known.json", one_kind=lambda k: made.append(k) or [1],
                                  one_pair=lambda *x: made.append(x) or [2])):
            m.known_case(-1.0)
            self.assertEqual(made, [])
            m.known_case()
            m.known_case()
            found = json.loads(m.KNOWN_JSON.read_text("utf-8"))
        self.assertEqual((len(made), len(found["made up"]), len(found["Linear B"])), (30, 22, 8))
        self.assertIn("30 are left", out.getvalue())

    # ------------------------------------------------------------------------------------------------------ the texts
    def test_every_sentence_for_every_outcome(self):
        """At most 90 and 35 words, no gap; the p that speaks against the label is the one that is told"""
        m = self.m
        one = {"pieces": 350.0, "without a seal": 74, "classes": [
            {"signs": s, "of 100": a, "foretold": b} for s, a, b in (
                ("KA", 40.4, 31), ("KU", 24, 30), ("RO", 21, 19), ("SI", 14.6, 20))]}
        for three, apart, want, said in (
                ([0.00001, 0.0001], [0.2, 0.3], "BY_SIGN_TOO", ["p = 0.0001 or less, KU", "12 pieces read otherwise"]),
                ([0.001, 0.0094], [0.2, 0.3], "BY_SIGN_TOO", ["p = 0.0094, KU", "12 pieces read otherwise"]),
                ([0.55, 0.99], [0.12, 0.8], "SEAL_ALONE", ["p = 0.12 or more", "so close in at most 1 of 100"]),
                ([0.3, 0.3], [0.02, 0.8], "OPEN", ["p = 0.020 to 0.80", "comes so close in 14 of 100 trials."]),
                ([0.02, 0.3], [0.0001, 0.009], "OPEN", ["nothing (p = 0.020 to 0.30); apart they would say yes"]),
                ([0.3, 0.3], [0.004, 0.8], "OPEN", ["it hangs on doubtful readings (p = 0.0040 to 0.80)."])):
            d = {"label": m.label(three, apart), "p": three, "p, KU and SI apart": apart, "readers": {
                f"reader {k}": {way: one | {"undone by": n} for way, *_ in m.WAYS} for k, n in ((1, 13), (2, 12))}}
            self.assertEqual(d["label"], want)
            x = m.texts(d, self.known)
            long, short = x["for_the_record"], x["in_the_paper"]
            self.assertTrue(m.length(long) <= 90 and m.length(short) <= 35, (m.length(long), m.length(short), want))
            self.assertNotRegex(long + short, r"[{}]|\bnan\b|\u2014|\bNone\b")
            self.assertIn("some 31 KA, 30 KU, 19 RO, 20 SI are expected if only the seal mattered; F. Halbherr (1903) "
                          "counted 40, 24, 21, 15 (350 pieces, some 74 without a usable seal).", long)
            self.assertIn("R788", short)
            for part in said:
                self.assertIn(part, long)
            if want != "OPEN":
                self.assertIn(said[0].split(", KU")[0], short)
            self.assertEqual("or that changed with time" in long, want == "BY_SIGN_TOO")
            self.assertEqual("weaker sorting, or of one sign alone, is not excluded" in long, want == "SEAL_ALONE")
        x = m.texts({"label": m.NOT_RUN, "why": {"1": ["a"], "2": ["a", "b"]}}, self.known)
        self.assertTrue(x["for_the_record"].endswith("could not be counted: a; b."))

    # --------------------------------------------------------------------------------------------- the registered run
    def made_up_repository(self, folder: Path):
        """The program with what it needs in another folder, and a registration with the hashes of all of it"""
        for f in self.m.PINNED:
            (folder / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy({"analysis/r788_by_sign_or_by_seal.py": PROGRAM, "tests/test_r788_by_sign_or_by_seal.py": Path(
                __file__)}.get(f, ROOT / f), folder / f)
        (folder / "docs").mkdir()
        with mock.patch.dict(os.environ, {"LINA_ROOT": str(folder)}):
            os.environ.pop("LINA_R788_FOLDER", None)
            m = load(folder / "analysis" / "r788_by_sign_or_by_seal.py", "t788_made_up")
        rows = [f"| `{f}` | `{m.sha(folder / f)}` |" for f in m.PINNED]
        m.REGISTRATION.write_bytes(("| file | sha256 |\n|---|---|\n" + "\n".join(rows) + "\n").encode("utf-8"))
        return m

    def test_the_registered_run_from_end_to_end(self):
        """In a made-up repository with a made-up article: report and sentences; refused are a run with a changed file,
        without the registration, without the readers' table, after a self-test that fails, and a second run"""
        refused = lambda why: self.assertRaisesRegex(SystemExit, why + ".*nothing was counted")
        with tempfile.TemporaryDirectory() as name, contextlib.redirect_stdout(io.StringIO()) as out, mock.patch.dict(
                os.environ):
            folder = Path(name)
            m = self.made_up_repository(folder)
            for variable in ("LINA_ROOT", "LINA_R788_FOLDER"):
                os.environ[variable] = str(folder)
                with refused("for trials elsewhere"):
                    m.main(["--registered"])
                del os.environ[variable]
            with refused("the table of the two readers, is not there"):
                m.main(["--registered"])
            n = self.rooms()["BY_SIGN_TOO"]
            rows = article(n) + article(n, "2")
            m.ARTICLE.write_bytes(("# made up\n" + "\n".join("\t".join(x) for x in [[*rows[0]]] + [
                [*x.values()] for x in rows]) + "\n").encode("utf-8"))
            with mock.patch.object(m, "all_counts", side_effect=AssertionError):
                with mock.patch.object(m, "selftest", return_value=False), refused("the self-test failed"):
                    m.main(["--registered"])
                for f in m.PINNED:
                    before = (folder / f).read_bytes()
                    (folder / f).write_bytes(before + b" ")
                    with refused(f"not the registered files: {re.escape(f)};"):
                        m.main(["--registered"])
                    (folder / f).write_bytes(before.replace(b"\n", b"\r\n") if b"\r\n" not in before else before)
                with mock.patch.object(m, "REGISTRATION", Path("none")), refused("not the registered files"):
                    m.main(["--registered"])
            self.assertFalse(m.OUT_JSON.exists())
            few = functools.partial(m.all_counts, draws=2_000)
            with mock.patch.multiple(m, selftest=lambda say: True, all_counts=few):           # with CRLF line ends, too
                m.main(["--registered"])
                with refused("the one run has been made"):
                    m.main(["--registered"])
            d, text = json.loads(m.OUT_JSON.read_bytes()), m.OUT_RESULTS.read_text(encoding="utf-8")
            self.assertEqual((d["round"], d["registered"], d["label"], d["halbherr_sha256"]), (
                "r788", True, "BY_SIGN_TOO", m.sha(m.ARTICLE)))
        self.assertIn(text, out.getvalue())
        for part in (d["for_the_record"], d["in_the_paper"], "single lumps dealt", "as suits best", "each sign alone",
                     "undo a yes", "pieces counted and foretold"):
            self.assertIn(part, text)

    def test_nothing_is_counted_without_registered(self):
        """Any other word is refused, and only the registered run opens Halbherr's table"""
        jobs = dict.fromkeys(("registered", "known_case", "selftest", "make_table"), mock.DEFAULT)
        with mock.patch.multiple(self.m, **jobs) as run:
            for argv in ([], ["--register"], ["registered"], ["--registered", "--selftest"], ["--known-case", "all"],
                         ["halbherr_1903.tsv"]):
                with self.assertRaisesRegex(SystemExit, "nothing was counted.*the one registered run alone"):
                    self.m.main(argv)
            self.assertFalse(any(x.called for x in run.values()))
        source = PROGRAM.read_text(encoding="utf-8")
        only = source[source.index("def registered("):source.index("def main(")]
        self.assertEqual((source.count("tsv(ARTICLE)"), only.count("tsv(ARTICLE)")), (1, 1))

    def test_the_self_test(self):
        """It passes, and says what is wrong if something is"""
        said = []
        self.assertTrue(self.m.selftest(said.append))
        self.assertFalse([x for x in said if x.startswith("WRONG")])
        with mock.patch.object(self.m, "label", return_value="OPEN"):
            self.assertFalse(self.m.selftest(said.append))
        self.assertTrue([x for x in said if x.startswith("WRONG")])

    # ------------------------------------------------------------------------------------ the tables and the two texts
    def test_the_two_tables(self):
        """821 lumps under 47 seals, sign by seal as R749 has them; 26 seals and 378 lumps of room 13"""
        lumps, room = self.m.tsv(self.m.LUMPS), self.m.tsv(self.m.ROOM)
        got = collections.defaultdict(collections.Counter)
        for x in lumps:
            self.assertEqual(int(x["lumps"]), sum(map(int, x["entries"].split())))
            got["KU" if x["sign"] == "KU/SI" else x["sign"]][x["seal"]] += int(x["lumps"])
        r749 = json.loads((ROOT / "reports" / "r749" / "seals_of_the_nodules.json").read_text(encoding="utf-8"))
        self.assertEqual({s: dict(c) for s, c in got.items()}, {
            s.replace("\u2082", "2"): c for s, c in r749["table"].items()})
        self.assertEqual((sum(int(x["lumps"]) for x in lumps), len({x["seal"] for x in lumps})), (821, 47))
        self.assertEqual(sum(int(x["lumps"]) for x in lumps if x["sign"] == "KU/SI"), 15)
        self.assertEqual((len(room), sum(int(x["room 13"]) for x in room)), (26, 378))
        for x in room:
            self.assertLessEqual(int(x["room 13"]), int(x["all"]))
            self.assertIn(x["page"], ("348", "349", "350", "351"))
            self.assertLessEqual(sum(int(y["lumps"]) for y in lumps if y["seal"] == x["seal"]), int(x["all"]))

    def test_the_sheet_for_the_readers(self):
        """It names every sign that the program knows, and none of the numbers that we expect"""
        m, text = self.m, SHEET.read_text(encoding="utf-8")
        named = re.findall(r"^\| `([^`]+)` \|", text, re.M)
        self.assertEqual(set(named), {*m.NAMES, "KU/SI", "?", "-"})
        for how in ("figures", "words", "about", "none"):
            self.assertIn(f"`{how}`", text)
        for doubt in m.DOUBT:
            first = self.count(m.today(doubt), [(s,) for s in m.NINE], 1, 10).first
            for x in (*first, first[:4].sum(), *(1.25 * first)):
                self.assertNotRegex(text, rf"\b{round(float(x))}\b(?!\.)" if x > 15 else r"(?!)")
        self.assertNotRegex(text, r"\b(475|416|417|378|nine)\b")

    def test_the_registration(self):
        """Every sentence of the program stands there; every rate and every foretold number is that of the files"""
        m, text = self.m, REGISTRATION.read_text(encoding="utf-8")
        flat = re.sub(r"\s+", " ", text)
        whole = (m.QUESTION, m.STRONG, m.KU_OR_SI, m.DOUBTFUL, m.RECORD[m.BY_SIGN_TOO], m.RECORD[m.NOT_RUN],
                 *(x for x in m.PAPER.values() if x[0] != "("))
        for sentence in whole:
            self.assertIn(f'"{sentence}"', flat)
        for label in (m.SEAL_ALONE, m.OPEN):              # the sentence on strong sorting stands there once, as S
            before, after = m.RECORD[label].split(m.STRONG)
            self.assertIn(f'{label}: "{before.strip()}" *S*' + (f'; "{after[2:]}"' if after != "." else after), flat)
        rows = dict(x.strip("| ").split(" | ", 1) for x in text.split("\n") if x.startswith("| "))
        say = lambda x: "<1" if 0 < x < 1 else f"{x:.0f}"
        for row, kinds in ROWS.items():
            for kind in kinds:
                share = self.known["made up"][kind]["of 100 lumps in room 13"]
                line = row.format(*[f"{share[k]:.0f}" for k in ("favoured", "held back", "the rest") if k in share])
                self.assertEqual(rows[line], " | ".join(map(say, self.known["made up"][kind]["labels"])), line)
        made = self.known["made up"]
        strong = made["two against two, pull 1.0"]["of 100 lumps in room 13"]
        up, down = f"{strong['favoured']:.0f}", f"{strong['held back']:.0f}"
        self.assertEqual(rows[f"{up} and {down}, each seal its own two signs"], " | ".join(map(
            say, made["two against two, pull 1.0, each seal its own"]["labels"])))
        self.assertEqual(made["the seal alone, the rest any lumps"]["labels"][0], 0)
        self.assertIn("were any lumps that are left, there is no false yes in 400 rooms", flat)
        worst = max(x["labels"][0] for k, x in made.items() if "the rest first from" in k)
        self.assertIn(f"from three seals that suit a yes, {worst:.0f} or 3 in 100", flat)
        said = re.search(r"With 350 pieces the average deal has, of 100, (\d+) KA, (\d+) KU, (\d+) RO and (\d+) SI "
                         r"\(spread ([\d.]+), ([\d.]+), ([\d.]+) and ([\d.]+)\); if the 15 doubtful lumps have SI: "
                         r"(\d+), (\d+), (\d+) and (\d+)\.", flat).groups()
        for doubt, some in zip(m.DOUBT, (said[:4], said[8:])):
            c = self.count(m.today(doubt), m.APART, 350, 20_000)
            self.assertEqual([*some], [f"{100 * x:.0f}" for x in c.foretold])
            if doubt == "KU":
                for x, y in zip(said[4:8], c.spread):
                    self.assertAlmostEqual(float(x), 100 * y, delta=0.12)
        sure = [x for x in self.known["Linear B"].values() if x["p if all is known"] < m.YES]
        found = sorted(v for x in sure for k, v in x.items() if isinstance(v, list) and "alone" not in k)
        alone = [v[0] for x in self.known["Linear B"].values() for k, v in x.items() if k.endswith("the hand alone")]
        none = [v[0] for x in self.known["Linear B"].values() if x not in sure for k, v in x.items() if isinstance(
            v, list) and "alone" not in k]
        self.assertEqual((len(none), min(none), max(none)), (6, 0, 5))
        self.assertIn("At six more places, where no such difference is seen if all is known: yes in 0 to 5 of 100.",
                      flat)
        self.assertEqual((len(sure), len(found), found[0]), (4, 6, [0, 100]))
        for part in (f"in {found[1][0] + 1e-9:.0f} to {found[-1][0]:.0f} of 100 trials at five of six places",
                     f"{np.mean([x[0] for x in found[1:]]):.0f} on average", "it says SEAL_ALONE every time",
                     f"yes in {sum(alone):.0f} of {100 * len(alone):,}",
                     f"{m.LEAST} to {m.MOST}", "Nine I-RA\u2082", "14,545,562 bytes", "cols 46 to 55", "99,999",
                     f"over {m.MORE} pieces more than the whole site has today"):
            self.assertIn(part, flat)
        lines = text.split("\n")
        self.assertLessEqual(max(len(x) for x in lines if not x.startswith("|")), 120)
        self.assertNotIn("\u2014", text)
        expected = re.findall(r"BY_SIGN_TOO in (\d+) of 100 cases, SEAL_ALONE in (\d+), OPEN in (\d+), NOT_RUN in "
                              r"(\d+)", flat)
        self.assertEqual(sum(map(int, expected[0])), 100)

    def test_the_registered_files(self):
        """The hashes in the registration are those of the files: else the run would be refused on its day"""
        text = REGISTRATION.read_text(encoding="utf-8")
        want = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", text, re.M))
        self.assertEqual(want, {f: self.m.sha(ROOT / f) for f in self.m.PINNED})


if __name__ == "__main__":
    unittest.main()
