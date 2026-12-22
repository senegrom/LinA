"""R744: the commodity mix by date (analysis/r744_commodity_mix_by_date.py; registered in
docs/R744_COMMODITY_MIX_BY_DATE_REGISTRATION.md). The checks hold: the pins (the registration's text, the dating
table's, its script's and R458's in the script; the script's own text here), and that the registered run stops on an
empty or a changed pin; the registration's constants and readings against the script's; the statistic against R458's
own function; the reader (R458's classes with the one addition, QI as OVIS; its count of logograms and of tokens with
a lost element); the rule of the bins; the rule of the call and of the verdict on made-up values; the permutation test
on tables small enough to count by hand (a stratum that cannot be rearranged gives p = 1; six singletons give 6/15;
bins against no bins; one bin for each size); the distance that weighs each document once; the leave-one-outs by
document and by find spot, with their seeds; the planted sets (bins kept, no donor twice by tokens that name their
document, the reference alone at f = 0 and the alternative alone at f = 1, the largest alone, donors of the exact
sizes, a donor cut down or taken short, the other place when one is used up); the places of the find spots in the
profile; the whole rule on a planted set, with and without a find spot, and its seeds; a small power curve with
everything that is reported beside it (the planted nulls of the exact sizes where a size shares its bin); every
seed that a power curve hands to the test and to its generators of planted sets, none twice, with the late
stratum of each kind of planted test and the planted set's own p in the whole rule; the other null; the arms on
made-up documents; documents() and the stops (records of one document that differ, a changed layer, other bins
than the rule's at 15 or at 20, a pin); the self-test's rates; the script's main() to its end on the real
documents with every commodity token replaced by one class (no mix exists; few permutations; the outputs in a
temporary folder), with what it hands to each of its tests (seed, permutations, numbers of documents, bins);
and the margins as the registration states them (features only: no token is tabulated by class). After the
registered run they hold the report to the rules:
every p of the test, of a leave-out, of an arm, of the full-size check and of the two other nulls from its own
counts, every call from its p, their seeds and numbers of permutations, every planted rate from its count, the
robustness from the rows, the checks and the verdict recomputed from the report's numbers.

Since R746 (step G13) the current corpus is no longer the layer that the design was registered on. The script is
pinned by its registration and is not changed: it pins that layer by its hash and stops on any other, and its
committed report stands. The checks here give the script R743's layer (setUpModule(): rebuilt in memory by R710's
build(with_r746=False), held to the hash that the script pins, written to a temporary file, the script's path of
the layer pointed at it and put back when the checks are done), so that each check holds what it held before; one
check holds that, with its own path, the script stops on the layer on disk before it reads, runs or writes."""
import collections
import contextlib
import hashlib
import importlib.util
import io
import json
import math
import random
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRATION = ROOT / "docs" / "R744_COMMODITY_MIX_BY_DATE_REGISTRATION.md"
SCRIPT = ROOT / "analysis" / "r744_commodity_mix_by_date.py"
REPORT = ROOT / "reports" / "r744" / "commodity_mix_by_date.json"
RESULTS = ROOT / "analysis" / "r744_commodity_mix_by_date_results.txt"
# the texts (line ends LF) of the registration and of the script, as they are committed together
REGISTRATION_SHA256 = "bfd6355b3535eaff9f007b33e50f0925de72ef241965d12af2dc20a170f8fa2c"
SCRIPT_SHA256 = "dd301032088672971e8c4f7adf711aaf6cbf8b25039488b2266aa34ee5be3ece"


def load(name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_R743 = {}       # setUpModule(): the temporary folder, the script's own path of the layer, the path of R743's layer


def setUpModule():
    """R743's layer for the pinned script: rebuilt in memory, held to the hash that the script pins, written to a
    temporary file, and the script's path of the layer pointed at it (tearDownModule() puts it back)."""
    m = load("r744_commodity_mix_by_date")
    layer = load("r710_current_corpus").build(with_r746=False)[1]
    data = (json.dumps(layer, ensure_ascii=False, indent=0) + "\n").encode("utf-8")
    if hashlib.sha256(data).hexdigest() != m.LAYER_SHA256:
        raise AssertionError("R710's build(with_r746=False) is not the layer that R744's script pins")
    tmp = tempfile.TemporaryDirectory()
    try:
        path = Path(tmp.name) / "linear_a_current.json"
        path.write_bytes(data)
    except BaseException:
        tmp.cleanup()
        raise
    _R743.update(tmp=tmp, saved=m.LAYER, path=path)
    m.LAYER = path


def tearDownModule():
    if _R743:
        load("r744_commodity_mix_by_date").LAYER = _R743["saved"]
        _R743["tmp"].cleanup()
        _R743.clear()


def squash(s: str) -> str:
    return " ".join(s.split())


def doc(i, site="X", period="MMII", doubted=False, spot="", tokens=("GRA",), stratum=None):
    m = load("r744_commodity_mix_by_date")
    return {"id": i, "site": site, "period": period, "doubted": doubted, "find_spot": spot,
            "spot": f"{site}, {spot}" if spot else f"{i} (no find spot named)", "tokens": list(tokens),
            "stratum": stratum or m.stratum_of(period), "logograms": len(tokens), "lost_element": 0, "records": [i]}


class Registered(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load("r744_commodity_mix_by_date")
        cls.doc = REGISTRATION.read_text(encoding="utf-8")

    def test_pins(self):
        m = self.mod
        if not REGISTRATION_SHA256:
            self.skipTest("the pins are filled when the registration is fixed")
        self.assertEqual(m.text_sha(REGISTRATION), REGISTRATION_SHA256)
        self.assertEqual(m.PINS["registration"], REGISTRATION_SHA256)
        self.assertEqual(m.text_sha(SCRIPT), SCRIPT_SHA256)
        self.assertEqual(m.text_sha(m.DATING), m.PINS["dating"])
        self.assertEqual(m.text_sha(m.DATING_SCRIPT), m.PINS["dating_script"])
        self.assertEqual(m.text_sha(m.R458_SCRIPT), m.PINS["r458_script"])
        for value in (m.LAYER_SHA256, m.PINS["dating"], m.PINS["dating_script"], m.PINS["r458_script"]):
            self.assertIn(value, self.doc)
        self.assertNotIn("[PIN:", self.doc)
        self.assertNotIn("[REVIEW]", self.doc)
        m.check_pins(registered=True)

    def test_the_script_stops_on_the_layer_on_disk(self):
        """Since R746 the layer on disk is not the layer that the design was registered on. With its own path of
        the layer the pinned script stops in check_pins(), which load_inputs() calls first and main() before
        anything but its self-test, with --margins and without: nothing is read, run or written, and the committed
        report stands. The layer on disk is held against the pin BEFORE the script is given its own path again: on
        the pinned layer main() would start the registered run."""
        m = self.mod
        own, given = _R743["saved"], _R743["path"]
        self.assertEqual((m.LAYER, m.sha256(given)), (given, m.LAYER_SHA256))    # what the checks here give the script
        self.assertEqual(own, ROOT / "data" / "corpus_current" / "linear_a_current.json")
        self.assertNotEqual(m.sha256(own), m.LAYER_SHA256)                       # the layer on disk has moved on ...
        before = (REPORT.read_bytes(), RESULTS.read_bytes())
        m.LAYER = own
        try:
            for run in (lambda: m.check_pins(registered=False), lambda: m.check_pins(registered=True),
                        lambda: m.load_inputs(), lambda: m.main(["--margins"]), lambda: m.main([])):
                with self.assertRaises(SystemExit) as cm:                        # ... so the script stops
                    run()
                self.assertEqual(str(cm.exception),
                                 "the current corpus is not the layer that the design was registered on")
        finally:
            m.LAYER = given
        self.assertEqual((REPORT.read_bytes(), RESULTS.read_bytes()), before)
        src = SCRIPT.read_text(encoding="utf-8")                 # the layer's check is the first of check_pins() ...
        at = src.index("def check_pins(registered: bool) -> None:")
        self.assertLess(src.index("if sha256(LAYER) != LAYER_SHA256:", at), src.index("for name, path in", at))
        at = src.index("def load_inputs(")                       # ... which load_inputs() calls before it reads
        self.assertLess(src.index("check_pins(registered)", at), src.index("LAYER.read_text(", at))

    def test_the_run_stops_on_a_pin(self):
        m = self.mod
        saved = dict(m.PINS)
        try:
            m.PINS.update(dating="0" * 64)
            with self.assertRaises(SystemExit):
                m.check_pins(registered=False)
            m.PINS.update(saved)
            m.PINS.update(r458_script="0" * 64)
            with self.assertRaises(SystemExit):
                m.check_pins(registered=False)
            m.PINS.update(saved)
            m.PINS.update(registration="")
            with self.assertRaises(SystemExit):
                m.check_pins(registered=True)
            m.PINS.update(dating=m.text_sha(m.DATING), dating_script=m.text_sha(m.DATING_SCRIPT),
                          r458_script=m.text_sha(m.R458_SCRIPT), registration="0" * 64)
            with self.assertRaises(SystemExit):
                m.check_pins(registered=True)
            with self.assertRaises(SystemExit):
                m.main([])
        finally:
            m.PINS.clear()
            m.PINS.update(saved)

    def test_constants_as_registered(self):
        m, doc = self.mod, squash(self.doc)
        self.assertEqual((m.ALPHA, m.NEAR_LINE_SE, m.POWER_MIN, m.FULL_GATE), (0.05, 3.0, 0.80, 0.001))
        self.assertEqual((m.BINS, m.BIN_MIN), (((1, 1), (2, 2), (3, 4), (5, 7), (8, 10 ** 9)), 15))
        self.assertIn("| size bins (commodity tokens per document) | 1; 2; 3-4; 5-7; 8 or more (the narrowest ranges "
                      "with at least 15 LATE documents) |", doc)
        self.assertEqual(m._bins_text(m.BINS), "1; 2; 3-4; 5-7; 8 or more")
        self.assertEqual(m._bins_text(m.FIRST_BINS), "1; 2; 3; 4-5; 6-8; 9 or more")
        self.assertIn("The lead's first bins (1; 2; 3; 4-5; 6-8; 9 or more) were drawn by eye", doc)
        self.assertEqual((m.N_MAIN, m.N_LOO, m.N_ARM, m.N_FULL), (1_000_000, 1_000_000, 200_000, 100_000))
        self.assertIn("| 1,000,000; 1,000,000; 200,000; 100,000 |", doc)
        self.assertEqual((m.N_THIN, m.N_LABEL), (200_000, 200_000))
        self.assertEqual(m.F_GRID, (0.0, 0.25, 0.5, 0.75, 1.0))
        self.assertIn("| f | 0, 0.25, 0.5, 0.75, 1 |", doc)
        self.assertEqual((m.B_PC, m.N_PC, m.RULE_SETS, m.LARGEST), (2_000, 2_000, 300, 2))
        self.assertIn("| planted sets per f; permutations per planted set | 2,000; 2,000 |", doc)
        self.assertIn("| planted sets for the whole rule, of f = 0 and of f = 1 | 300 |", doc)
        self.assertIn("| the second planted difference | the 2 largest documents alone |", doc)
        self.assertAlmostEqual(m.SIZE_GATE, 0.05 + 3 * math.sqrt(0.05 * 0.95 / 2000))
        self.assertEqual(f"{m.SIZE_GATE:.4f}", "0.0646")
        self.assertIn("= 0.0646 |", doc)
        self.assertEqual((m.REFERENCE_SITE, m.ALTERNATIVE_SITE), ("Haghia Triada", "Khania"))
        self.assertIn("| reference, alternative | Haghia Triada, Khania |", doc)
        self.assertEqual(m.EARLY_PERIODS, ("MMIA", "MMIB", "MMII", "MMIIA", "MMIIB", "MMIII", "MMIIIA", "MMIIIB"))
        self.assertEqual(m.LATE_PERIODS, ("LMI", "LMIA", "LMIB"))
        for name in m.EARLY_PERIODS + m.LATE_PERIODS:
            self.assertIn(f"`{name}`", self.doc)
        r458 = load("r458_diachronic_axis")
        self.assertLessEqual(r458.EARLY_CTX, set(m.EARLY_PERIODS))           # R458's own sets for its cross-check
        self.assertLessEqual(r458.LATE_CTX, set(m.LATE_PERIODS))
        s = m.SEEDS
        self.assertEqual((s["main"], s["loo"], s["loo_spot"], s["arm"], s["full"], s["thin"], s["label"],
                          s["planted"], s["planted_largest"], s["planted_test"], s["unstratified_on_planted"],
                          s["largest_test"], s["whole_late_test"], s["rule"]),
                         (744001, 744100, 744150, 744200, 744300, 744400, 744500, 744600, 744650, 10_000_000,
                          20_000_000, 30_000_000, 40_000_000, 50_000_000))
        self.assertEqual((s["planted_exact"], s["exact_test"], s["rule_exact"]), (744660, 60_000_000, 70_000_000))
        self.assertEqual(len(set(s.values())), len(s))
        for piece in ("the test 744001", "a document left out 744100 + i", "a find spot left out 744150 + j",
                      "arms 744200 + i", "full size 744300", "donors cut down 744400", "unstratified 744500",
                      "planted sets 744600 + the index of f", "the second planted difference 744650",
                      "10,000,000 + 100,000 * the index of f + the set", "20,000,000 + the set",
                      "30,000,000 + the set", "40,000,000 + the set",
                      "the whole rule on a planted set 50,000,000 + 1,000,000 * the index of f + 100 * the set, "
                      "and then + the place in the profile of the document left out, or + 50 + k for the k-th "
                      "find spot of more than one document, places and k from 0",
                      "planted nulls at the real sizes 744660", "the test on one of them 60,000,000 + the set",
                      "the whole rule on one of them 70,000,000 + 100 * the set, and then as before. Every count "
                      "is from 0: the arms in the order of the bullet \"Eight arms\", the values of f in the order "
                      "of the row f, the sets in the order in which they are drawn |"):
            self.assertIn(piece, doc)
        self.assertEqual(m.ARMS, ("no doubted dates", "MM II alone", "MM III alone",
                                  "MM II early; MM III and LM I late", "late = Haghia Triada alone",
                                  "the first bins (1; 2; 3; 4-5; 6-8; 9 or more)", "one size per bin",
                                  "the rule of the bins at 20 (1; 2; 3-4; 5 or more)"))
        bullet = doc[doc.index("**Eight arms**"):]
        in_the_bullet = ["without the doubted dates", "MM II alone as the early stratum", "MM III alone",
                         "the other cut (MM II early; MM III and LM I late)",
                         "Haghia Triada alone as the late stratum", "the lead's first bins",
                         "one bin for each size", "the rule of the bins at 20"]
        self.assertEqual(sorted(in_the_bullet, key=bullet.index), in_the_bullet)
        self.assertEqual(len(m.ARMS), 8)
        self.assertIn("**Eight arms**", doc)
        self.assertEqual((m.WIDE_BINS, m.WIDE_MIN), (((1, 1), (2, 2), (3, 4), (5, 10 ** 9)), 20))
        self.assertIn("| the bins of the arm with the rule at 20 | 1; 2; 3-4; 5 or more |", doc)
        self.assertEqual(m._bins_text(m.WIDE_BINS), "1; 2; 3-4; 5 or more")
        self.assertIn("| planted nulls at the real sizes | 2,000 sets, 2,000 permutations each; the whole rule on "
                      "the first 300 |", doc)
        band = m.NEAR_LINE_SE * m.mc_se(m.ALPHA, m.N_MAIN)
        self.assertEqual((f"{m.ALPHA - band:.5f}", f"{m.ALPHA + band:.5f}"), ("0.04935", "0.05065"))
        self.assertIn("the band is 0.04935 to 0.05065", doc)

    def test_readings_word_for_word(self):
        doc = squash(self.doc)
        for verdict, text in self.mod.READINGS.items():
            self.assertIn(f"**{verdict}.** {squash(text)}", doc)
        self.assertEqual(set(self.mod.READINGS),
                         {"FLAT_WITHIN_POWER", "DIFFERENCE_CONFOUNDED", "NOT_DECIDABLE", "INSTRUMENT_FAIL"})

    def test_margins_as_registered(self):
        """Features only: documents, documents with a token, tokens, sizes, the reader's reach. No token is
        tabulated by class here."""
        m = self.mod
        layer, rows = m.load_inputs()
        docs = m.documents(layer, rows)
        mg = m.margins(docs)
        self.assertEqual(mg["total"], {"EARLY": [33, 10, 19], "LATE": [289, 154, 471], "OTHER": [5, 1, 1],
                                       "UNDATED": [24, 9, 37]})
        self.assertEqual(mg["by_site"]["EARLY"], {"Kea": [1, 0, 0], "Knossos": [4, 1, 1], "Malia": [6, 2, 11],
                                                  "Phaistos": [22, 7, 7]})
        late = mg["by_site"]["LATE"]
        self.assertEqual((late["Haghia Triada"], late["Khania"], late["Zakros"], late["Arkhalkhori"]),
                         ([151, 92, 317], [94, 50, 116], [31, 10, 29], [7, 2, 9]))
        self.assertEqual(mg["by_period"]["EARLY"], {"MMII": [21, 7, 7], "MMIIA": [1, 0, 0], "MMIII": [8, 2, 11],
                                                    "MMIIIB": [1, 0, 0], "MMIIIB?": [2, 1, 1]})
        self.assertEqual(mg["by_period"]["LATE"], {"LMI": [1, 0, 0], "LMIA": [3, 0, 0], "LMIB": [275, 149, 465],
                                                   "LMIB?": [10, 5, 6]})
        self.assertEqual(mg["sizes"]["EARLY"], {"1": 8, "4": 1, "7": 1})
        self.assertEqual(mg["sizes"]["LATE"], {"1": 69, "2": 28, "3": 12, "4": 10, "5": 8, "6": 6, "7": 5, "8": 9,
                                               "9": 1, "10": 2, "11": 1, "12": 1, "14": 1, "21": 1})
        self.assertEqual(mg["sizes_of_the_late_documents_by_site"]["Khania"],
                         {"1": 24, "2": 13, "3": 6, "5": 2, "6": 2, "7": 1, "8": 1, "11": 1})
        ht = mg["sizes_of_the_late_documents_by_site"]["Haghia Triada"]
        self.assertEqual((sum(ht.values()), ht["7"], ht["4"], ht["1"]), (92, 3, 9, 39))
        self.assertEqual(tuple(tuple(b) for b in mg["bins_by_the_rule"]), m.BINS)
        self.assertEqual(mg["reach"]["EARLY"], {"logogram_tokens": 62, "named_tokens": 19,
                                                "documents_with_a_logogram": 20, "of_them_with_none_named": 10,
                                                "named_with_a_lost_element": 10})
        self.assertEqual(mg["reach"]["LATE"], {"logogram_tokens": 871, "named_tokens": 471,
                                               "documents_with_a_logogram": 221, "of_them_with_none_named": 67,
                                               "named_with_a_lost_element": 27})
        self.assertEqual(dict(mg["early_find_spots"]),
                         {"Knossos, Corridor by SE Insula": [1, 1], "Malia, Palace room III 8": [2, 11],
                          "Phaistos, Vano 25": [6, 6], "Phaistos, between Vani LIII & LV": [1, 1]})
        self.assertEqual(mg["undated_with_tokens"],
                         {"KH103": 6, "KH104": 2, "PE 1": 4, "PH(?) 31": 2, "PH 1": 2,
                          "THE small page? tablet fragment 2": 1, "THE small page? tablet fragment 3": 1, "TY 2": 1,
                          "TY 3": 18})
        self.assertEqual(mg["sites_with_tokens_in_both_strata"], [])
        self.assertEqual(m.field_alone(layer, rows), {"records": 11, "commodity_tokens": 2})
        early = m.bearing(docs, m.EARLY)
        self.assertEqual([d["id"] for d in early],
                         ["KN 28", "MA 4", "MA 6", "PH 10", "PH 12", "PH 13", "PH 14", "PH 15", "PH 25", "PH 8"])
        order, places = m.spot_slots_of(early)               # sizes and find spots only
        self.assertEqual([early[i]["id"] for i in order],
                         ["MA 6", "MA 4", "KN 28", "PH 10", "PH 12", "PH 13", "PH 14", "PH 15", "PH 25", "PH 8"])
        self.assertEqual(places, [[0, 1], [3, 4, 5, 6, 7, 9]])
        doc = squash(self.doc)
        self.assertIn("the room's two documents are the places 0 and 1, the vano's six the places 3 to 7 and 9 of "
                      "the ten, counted from 0", doc)
        self.assertIn("three documents of seven tokens, nine of four and 39 of one", doc)
        for line in ("| EARLY | 33 | 10 | 19 |", "| LATE | 289 | 154 | 471 |", "| OTHER | 5 | 1 | 1 |",
                     "| UNDATED | 24 | 9 | 37 |", "19 of the 62 logogram tokens", "471 of the 871",
                     "67 of 221 LATE ones", "27 of the 471 LATE ones", "among 490"):
            self.assertIn(line, doc)


class Instrument(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load("r744_commodity_mix_by_date")
        cls.r458 = load("r458_diachronic_axis")

    def test_statistic_is_r458s(self):
        rng = random.Random(1)
        for _ in range(200):
            k = rng.randint(2, 8)
            a = [rng.randint(0, 5) for _ in range(k)]
            b = [rng.randint(0, 30) for _ in range(k)]
            ta = [f"c{i}" for i, n in enumerate(a) for _ in range(n)]
            tb = [f"c{i}" for i, n in enumerate(b) for _ in range(n)]
            if not ta or not tb:
                continue
            cols = [(x, x + y) for x, y in zip(a, b) if x + y]
            fast = self.mod.chi2_fast([x for x, _ in cols], [t for _, t in cols], sum(t for _, t in cols))
            want = self.r458.chi_square_2xk(collections.Counter(ta), collections.Counter(tb))[0]
            self.assertAlmostEqual(fast, want, places=9)
            self.assertAlmostEqual(self.mod.chi2_tokens([ta], [tb]), want, places=9)
        self.assertEqual(self.mod.chi2_fast([0, 0], [3, 4], 7), 0.0)              # an empty stratum
        self.assertAlmostEqual(self.mod.tvd_fast([2, 0], [2, 2], 4), 1.0)
        self.assertAlmostEqual(self.mod.tvd_fast([1, 1], [2, 2], 4), 0.0)

    def test_reader(self):
        f = self.mod.read_record
        got = f({"transliteratedWords": ["KU-RO", "GRA", "10", "\n", "QI", "5", "NI", "3", "GRA+PA", "QI-RA", "*304",
                                         "VIR+[?]", "OLE+U", "*304+CYP", "QI+SI"]})
        self.assertEqual(got["tokens"], ["GRA", "OVIS", "FIC", "GRA", "VIR", "OLE"])
        self.assertEqual((got["logograms"], got["lost_element"]), (9, 1))     # *304, *304+CYP and QI+SI: no name
        self.assertEqual(f({"transliteratedWords": None}), {"tokens": [], "logograms": 0, "lost_element": 0})
        self.assertEqual(self.mod.commodity_tokens({"transliteratedWords": ["QI", "QI-RA"]}), ["OVIS"])
        self.assertEqual(self.mod.QI_IS, "OVIS")

    def test_bins(self):
        m = self.mod
        self.assertEqual([m.size_bin(n) for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 21)], [0, 1, 2, 2, 3, 3, 3, 4, 4, 4])
        self.assertEqual([m.size_bin(n, m.FIRST_BINS) for n in (3, 4, 5, 6, 8, 9)], [2, 3, 3, 4, 4, 5])
        late = [1] * 69 + [2] * 28 + [3] * 12 + [4] * 10 + [5] * 8 + [6] * 6 + [7] * 5 + [8] * 9 + [9, 10, 10, 11, 12,
                                                                                                    14, 21]
        self.assertEqual(m.bins_by_rule(late), m.BINS)
        self.assertEqual(m.bins_by_rule(late, m.WIDE_MIN), m.WIDE_BINS)
        # the neighbours of 15 that the registration names: the document of seven with 21, 19 and 35 late ones
        self.assertEqual([m.bins_by_rule(late, n) for n in (13, 14, 16, 17, 22)],
                         [((1, 1), (2, 2), (3, 4), (5, 6), (7, 10 ** 9))] * 2 + [m.BINS] + [m.WIDE_BINS] * 2)

        def beside(size: int, bins: tuple) -> int:            # the late documents in the bin of a size
            lo, hi = bins[m.size_bin(size, bins)]
            return sum(1 for n in late if lo <= n <= hi)

        self.assertEqual([beside(7, m.bins_by_rule(late, n)) for n in (13, 14, 15, 16, 17, 22)],
                         [21, 21, 19, 19, 35, 35])
        self.assertEqual((beside(1, m.BINS), beside(4, m.BINS), beside(7, m.BINS)), (69, 22, 19))
        self.assertEqual((beside(7, m.FIRST_BINS), beside(7, tuple((n, n) for n in range(1, 22)))), (20, 5))
        m.check_bins(late)
        with self.assertRaises(SystemExit):                 # one late document more of three tokens: other bins
            m.check_bins(late + [3, 3, 3])
        more = late + [21] * 13                             # the same bins at 15, other bins at 20
        self.assertEqual((m.bins_by_rule(more, 15), m.bins_by_rule(more, 20)),
                         (m.BINS, ((1, 1), (2, 2), (3, 4), (5, 8), (9, 10 ** 9))))
        with self.assertRaises(SystemExit):
            m.check_bins(more)
        self.assertEqual(m.bins_by_rule([1] * 15 + [2] * 14 + [3]), ((1, 1), (2, 10 ** 9)))
        self.assertEqual(m.bins_by_rule([1] * 14 + [2] * 20 + [5] * 3), ((1, 10 ** 9),))     # 1-2 holds 34; 5 joins
        self.assertEqual(m.bins_by_rule([2] * 3), ((1, 10 ** 9),))
        self.assertEqual(m.bins_by_rule([1] * 15 + [2] * 15 + [3] * 15, 15), ((1, 1), (2, 2), (3, 10 ** 9)))

    def test_strata_and_call(self):
        m = self.mod
        self.assertEqual([m.stratum_of(p) for p in ("MMII", "MMIIIB", "MMIIA", "MMIA", "LMIB", "LMI", "LMIA", "LMIIIA",
                                                    "LBI", "LMII", "")],
                         ["EARLY", "EARLY", "EARLY", "EARLY", "LATE", "LATE", "LATE", "OTHER", "OTHER", "OTHER",
                          "UNDATED"])
        n = 1_000_000
        self.assertEqual([m.call_of(p, n) for p in (0.0100, 0.0493, 0.0494, 0.0500, 0.0506, 0.0507, 0.9)],
                         ["DIFFERENT", "DIFFERENT", "NEAR_LINE", "NEAR_LINE", "NEAR_LINE", "SAME", "SAME"])
        self.assertEqual(m.call_of(0.048, 2000), "NEAR_LINE")                     # few permutations: a wide band
        self.assertEqual(m.call_of(0.030, 2000), "DIFFERENT")
        self.assertEqual([m._plain_call(p) for p in (0.05, 0.0501)], ["DIFFERENT", "SAME"])

    def test_verdict_rule(self):
        v = self.mod.verdict_of
        self.assertEqual(v("DIFFERENT", True, 0.1, True, [])["verdict"], "DIFFERENCE_CONFOUNDED")
        self.assertEqual(v("SAME", True, 0.80, True, [])["verdict"], "FLAT_WITHIN_POWER")
        low = v("SAME", True, 0.79, True, [])
        self.assertEqual((low["verdict"], len(low["reasons"])), ("NOT_DECIDABLE", 1))
        self.assertIn("power", low["reasons"][0])
        turned = v("DIFFERENT", False, 0.99, True, ["MA 6", "Malia, Palace room III 8"])
        self.assertEqual(turned["verdict"], "NOT_DECIDABLE")
        self.assertIn("MA 6; Malia, Palace room III 8", turned["reasons"][0])
        both = v("SAME", False, 0.5, True, ["PH 8"])
        self.assertEqual((both["verdict"], len(both["reasons"])), ("NOT_DECIDABLE", 2))
        line = v("NEAR_LINE", False, 0.99, True, [])
        self.assertEqual(line["verdict"], "NOT_DECIDABLE")
        self.assertIn("line", line["reasons"][0])
        for call in ("DIFFERENT", "SAME", "NEAR_LINE"):
            self.assertEqual(v(call, True, 0.99, False, [])["verdict"], "INSTRUMENT_FAIL")

    def test_permutation_by_hand(self):
        m = self.mod
        # one early singleton among two singletons that are alike: nothing can be rearranged to another table
        t = m.stratified_test([["A"]], [["A"], ["B", "B", "B"], ["B", "B", "B"]], 500, 1)
        self.assertEqual((t["p"], t["bins_that_vary"]), (1.0, 1))
        # six singletons, three A and three B, two of them early (A, A): both alike in 6 of 15 arrangements
        t = m.stratified_test([["A"], ["A"]], [["A"], ["B"], ["B"], ["B"]], 40_000, 2)
        self.assertAlmostEqual(t["p"], 6 / 15, delta=0.01)
        self.assertAlmostEqual(t["log10_arrangements"], math.log10(15), places=6)
        # without bins the early label can go to the large documents; with bins it cannot
        early, late = [["B"], ["B"], ["B"]], [["A"], ["A"], ["A"], ["A"] * 9, ["A"] * 9]
        s = m.stratified_test(early, late, 20_000, 3)
        u = m.stratified_test(early, late, 20_000, 3, bins=None)
        self.assertAlmostEqual(s["p"], 1 / 20, delta=0.006)              # C(6,3) = 20, one arrangement as extreme
        self.assertAlmostEqual(u["p"], 1 / 56, delta=0.004)              # C(8,3) = 56 without bins
        self.assertEqual((s["early_documents"], s["late_documents"], s["early_tokens"], s["late_tokens"]),
                         (3, 5, 3, 21))
        # one bin for each size: a document of 3 tokens is not exchanged with one of 4, which the bin 3-4 allows
        e2, l2 = [["B"] * 3], [["A"] * 4, ["A"] * 4, ["A"] * 3]
        self.assertAlmostEqual(m.stratified_test(e2, l2, 20_000, 4)["p"], 1 / 4, delta=0.012)
        self.assertAlmostEqual(m.stratified_test(e2, l2, 20_000, 4, bins="each size")["p"], 1 / 2, delta=0.012)
        self.assertAlmostEqual(m.stratified_test(e2, l2, 20_000, 4, bins=((1, 3), (4, 9)))["p"], 1 / 2, delta=0.012)
        kept = m.stratified_test(early, late, 2_000, 4, keep=True)
        self.assertLessEqual(kept["null_mean_chi2"], kept["null_q95_chi2"])
        self.assertGreater(kept["tvd"], kept["null_mean_tvd"])

    def test_each_document_weighed_once(self):
        m = self.mod
        # early: one document all B and one all A; late: three all A. Mean shares: early (A .5, B .5), late (A 1, B 0)
        t = m.stratified_test([["B"] * 6, ["A"]], [["A"], ["A"] * 6, ["A"] * 6], 6_000, 5, keep=True)
        self.assertAlmostEqual(t["by_document"]["distance"], 0.5)
        self.assertAlmostEqual(t["tvd"], 6 / 7)                           # by tokens the large document weighs 6 of 7
        # of the three large documents one is early: with the B document early the distance is 0.5, else 1/3
        self.assertAlmostEqual(t["by_document"]["p"], 1 / 3, delta=0.03)
        self.assertAlmostEqual(t["by_document"]["null_mean"], (0.5 + 1 / 3 + 1 / 3) / 3, delta=0.01)
        self.assertNotIn("by_document", m.stratified_test([["B"]], [["A"], ["A"]], 100, 6))

    def test_leave_one_out(self):
        m = self.mod
        docs = [doc(f"E{i}", spot="room 1" if i < 4 else "", tokens=["H"]) for i in range(6)]
        late = [["G"] for _ in range(60)] + [["H"] for _ in range(2)]
        full = m.stratified_test([d["tokens"] for d in docs], late, 4_000, 5)
        loo = m.leave_one_out(docs, late, full["call"], n_perm=2_000)
        self.assertEqual((full["call"], loo["robust"], loo["turned_by"]), ("DIFFERENT", True, []))
        self.assertEqual([(r["kind"], r["left_out"], r["documents"]) for r in loo["rows"]],
                         [("document", f"E{i}", 1) for i in range(6)] + [("find spot", "X, room 1", 4)])
        self.assertEqual([r["seed"] for r in loo["rows"]], [744100 + i for i in range(6)] + [744150])
        self.assertTrue(all(r["n_perm"] == 2_000 and r["call"] == m.call_of(r["p"], 2_000) for r in loo["rows"]))
        self.assertEqual(loo["find_spots"]["X, room 1"], ["E0", "E1", "E2", "E3"])
        # a find spot of one document before the room keeps its place in the count: the room is the second
        first = [doc("A0", spot="alone", tokens=["H"])] + docs
        loo0 = m.leave_one_out(first, late, full["call"], n_perm=300)
        self.assertEqual([(r["kind"], r["left_out"], r["seed"]) for r in loo0["rows"]],
                         [("document", d["id"], 744100 + i) for i, d in enumerate(first)]
                         + [("find spot", "X, room 1", 744151)])
        # one large document carries the call
        one = [doc("BIG", tokens=["H"] * 7)] + [doc(f"S{i}", tokens=["G"]) for i in range(3)]
        late2 = [["G"] for _ in range(40)] + [["G"] * 7 for _ in range(60)]
        full2 = m.stratified_test([d["tokens"] for d in one], late2, 4_000, 6)
        loo2 = m.leave_one_out(one, late2, full2["call"], n_perm=2_000)
        self.assertEqual((full2["call"], loo2["robust"], loo2["turned_by"]), ("DIFFERENT", False, ["BIG"]))
        # one find spot carries it: no single document turns the call, the room does
        room = [doc(f"R{i}", spot="room 9", tokens=["H"]) for i in range(5)] + \
               [doc(f"O{i}", tokens=["G"]) for i in range(3)]
        late3 = [["G"] for _ in range(80)] + [["H"]]
        full3 = m.stratified_test([d["tokens"] for d in room], late3, 4_000, 7)
        loo3 = m.leave_one_out(room, late3, full3["call"], n_perm=2_000)
        self.assertEqual((full3["call"], loo3["turned_by"], loo3["robust"]), ("DIFFERENT", ["X, room 9"], False))
        self.assertFalse(m.leave_one_out(docs, late, "NEAR_LINE", n_perm=500)["robust"])

    def test_planted_sets(self):
        m = self.mod
        rng = random.Random(7)
        ref = [[f"r{j}"] * n for j, n in enumerate((1, 1, 1, 1, 1, 2, 3, 4, 5, 7, 8, 12))]
        alt = [[f"a{j}"] * n for j, n in enumerate((1, 1, 1, 2, 3, 11))]
        profile = [7, 4, 1, 1]
        for _ in range(40):
            p0 = m.planted(profile, ref, alt, 0.0, rng)
            names = [d[0] for d in p0["early"]]
            self.assertTrue(all(n.startswith("r") for n in names))
            self.assertEqual(len(set(names)), len(names))                          # no donor twice
            self.assertFalse(set(names) & {d[0] for d in p0["late"]})              # and none left as late
            self.assertEqual(sorted(names + [d[0] for d in p0["late"]]), sorted(d[0] for d in ref))
            self.assertEqual((p0["from_alt"], len(p0["late"]), len(p0["alt_left"])), (0, len(ref) - 4, len(alt)))
            self.assertEqual([m.size_bin(len(d)) for d in p0["early"]], [m.size_bin(c) for c in profile])
            self.assertTrue(all(len(d) <= c for d, c in zip(p0["early"], profile)))
            p1 = m.planted(profile, ref, alt, 1.0, rng)
            self.assertTrue(all(d[0].startswith("a") for d in p1["early"]))
            self.assertEqual((p1["from_alt"], len(p1["late"]), len(p1["alt_left"])), (4, len(ref), len(alt) - 4))
            # the alternative has no document of 5 to 7 tokens: the one of 11 is cut down to 7; its 3 serves the 4
            self.assertEqual([len(d) for d in p1["early"]], [7, 3, 1, 1])
            self.assertEqual((p1["cut"], p1["short"], p1["other_place"]), (1, 1, 0))
            self.assertEqual([place for place, _ in p1["donors"]], ["alt"] * 4)
            two = m.planted(profile, ref, alt, 1.0, rng, largest=2)                # f is not looked at
            self.assertEqual([d[0][0] for d in two["early"]], ["a", "a", "r", "r"])
            same = m.planted(profile, ref, alt, 0.0, rng, exact=True)   # the reference has one of 7 and one of 4
            self.assertEqual(([d[0] for d in same["early"][:2]], [len(d) for d in same["early"]], same["cut"],
                              same["short"]), (["r9", "r7"], profile, 0, 0))
            none = m.planted(profile, ref, alt, 1.0, rng, exact=True)   # the alternative has neither: as without
            self.assertEqual(([len(d) for d in none["early"]], none["cut"], none["short"]), ([7, 3, 1, 1], 1, 1))
        two_of_a_bin = [["r0"] * 3, ["r1"] * 4]
        self.assertEqual({m.planted([4], two_of_a_bin, [], 0.0, rng, exact=True)["early"][0][0] for _ in range(40)},
                         {"r1"})
        self.assertEqual({m.planted([4], two_of_a_bin, [], 0.0, rng)["early"][0][0] for _ in range(80)},
                         {"r0", "r1"})
        short = m.planted([7], [["r"] * 2, ["r"] * 3], [["a"]], 0.0, rng)
        self.assertEqual(([len(d) for d in short["early"]], short["short"], len(short["late"])), ([3], 1, 1))
        other = m.planted([1, 1, 1], [["r"], ["r"], ["r"]], [["a"]], 1.0, rng)
        self.assertEqual((other["from_alt"], other["other_place"], len(other["late"])), (1, 2, 1))

    def test_power_curve_small(self):
        m = self.mod
        rng = random.Random(11)
        ref = [rng.choices(["GRA", "VIN", "OLE"], weights=[6, 3, 1], k=rng.choice([1, 1, 1, 2, 4, 7]))
               for _ in range(70)]
        alt = [rng.choices(["CYP", "GRA"], weights=[6, 1], k=rng.choice([1, 1, 1, 2, 4, 7])) for _ in range(40)]
        other = [["GRA"], ["VIN", "GRA"]]
        pc = m.power_curve([7, 4, 1, 1, 1, 1, 1, 1], ref, alt, other, [f"R{j}" for j in range(70)],
                           [f"A{j}" for j in range(40)], b_pc=60, n_pc=200, grid=(0.0, 1.0), rule_sets=6,
                           spot_slots=[[0, 1], [2, 3, 4]])
        r0, r1 = pc["rows"]
        self.assertEqual((r0["f"], r1["f"]), (0.0, 1.0))
        self.assertLessEqual(r0["rate"], 0.05 + 3 * m.mc_se(0.05, 60) + 0.02)
        self.assertGreaterEqual(r1["rate"], 0.9)
        self.assertEqual((r0["documents_from_the_alternative"], r1["documents_from_the_alternative"]), (0, 60 * 8))
        self.assertIn("unstratified_rate", r0)
        self.assertNotIn("unstratified_rate", r1)
        self.assertIn("against_the_whole_late_rate", r1)
        self.assertNotIn("against_the_whole_late_rate", r0)
        pairs = r1["by_pair_of_large_donors"]
        self.assertEqual(sum(x["sets"] for x in pairs), 60)
        self.assertEqual(sum(x["rejected"] for x in pairs), r1["rejected"])
        self.assertTrue(all(x["largest"].startswith("A") and x["second"].startswith("A") for x in pairs))
        self.assertLessEqual(r1["planted_tokens"]["most"], 17)
        self.assertEqual(sorted(pc["chi2"]), ["0.0", "1.0"])
        self.assertEqual(len(pc["chi2"]["0.0"]), 60)
        for f in ("0.0", "1.0"):
            row = pc["rule"][f]
            self.assertEqual(row["sets"], 6)
            self.assertEqual(row["DIFFERENT and robust"] + row["SAME and robust"] + row["turned"], 6)
        la = pc["largest_alone"]
        self.assertEqual((la["largest"], la["planted_sets"]), (2, 60))
        self.assertLessEqual(la["rate"], r1["rate"])
        ex = pc["nulls_at_the_real_sizes"]
        self.assertEqual((ex["planted_sets"], ex["permutations_each"], ex["the_whole_rule"]["sets"]), (60, 200, 6))
        self.assertEqual(ex["sets_with_the_whole_profile"], 60)      # the reference has documents of 7, 4 and 1
        self.assertAlmostEqual(ex["rate"], ex["rejected"] / 60)
        self.assertEqual(sum(x["sets"] for x in ex["by_donor_of_the_largest"]), 60)
        self.assertEqual(sum(x["rejected"] for x in ex["by_donor_of_the_largest"]), ex["rejected"])
        sevens = {f"R{j}" for j, d in enumerate(ref) if len(d) == 7}
        self.assertLessEqual({x["donor"] for x in ex["by_donor_of_the_largest"]}, sevens)
        row = ex["the_whole_rule"]
        self.assertEqual(row["DIFFERENT and robust"] + row["SAME and robust"] + row["turned"], 6)
        # the curve asks for donors of the EXACT sizes: a reference in which each large size shares its bin
        shared = [["G"] * n for n in (7, 6, 6, 5, 5, 5, 4, 3, 3, 3) + (1,) * 12]
        ex2 = m.power_curve([7, 4, 1, 1], shared, [["H"]], b_pc=40, n_pc=20, grid=(0.0,), rule_sets=0)[
            "nulls_at_the_real_sizes"]
        self.assertEqual((ex2["sets_with_the_whole_profile"], [x["donor"] for x in ex2["by_donor_of_the_largest"]]),
                         (40, ["ref 0"]))

    def test_seeds_of_the_planted_tests(self):
        """Every seed that the whole rule and a power curve hand to the test, by a recorder in the test's place:
        the registered bases, the place in the profile, + 50 + k for a find spot, and none twice."""
        m = self.mod
        calls = []
        real = m.stratified_test

        def recorder(early, late, n_perm, seed, **kw):
            calls.append((len(early), len(late), seed))
            return {"p": 1.0, "chi2": 0.0}

        m.stratified_test = recorder
        try:
            places = [[0, 1], [3, 4, 5, 6, 7, 9]]
            pl = {"early": [["G"] * 7, ["G"] * 4] + [["G"]] * 8, "late": [["G"]] * 5}
            self.assertEqual(m.rule_on_a_planted_set(pl, 1.0, 10, 5000, places), "SAME and robust")
            self.assertEqual(calls, [(9, 5, 5000 + i) for i in range(10)] + [(8, 5, 5050), (4, 5, 5051)])
            del calls[:]
            ref = [["G"] * n for n in (7, 4) + (1,) * 20 + (5, 3, 2)]
            alt = [["H"] * n for n in (7, 4) + (1,) * 12]
            m.power_curve([7, 4] + [1] * 8, ref, alt, b_pc=3, n_pc=10, grid=(0.0, 1.0), rule_sets=2,
                          spot_slots=places)
        finally:
            m.stratified_test = real
        s = m.SEEDS
        inner = list(range(10)) + [50, 51]
        want = []
        for fi in (0, 1):
            want += [s["planted_test"] + 100_000 * fi + k for k in range(3)]
            want += [(s["unstratified_on_planted"] if fi == 0 else s["whole_late_test"]) + k for k in range(3)]
            want += [s["rule"] + 1_000_000 * fi + 100 * k + i for k in range(2) for i in inner]
        want += [s["largest_test"] + k for k in range(3)] + [s["exact_test"] + k for k in range(3)]
        want += [s["rule_exact"] + 100 * k + i for k in range(2) for i in inner]
        got = [seed for _, _, seed in calls]
        self.assertEqual(sorted(got), sorted(want))
        self.assertEqual(len(set(got)), len(got))
        # the late stratum of each kind of planted test: the reference's rest; all of the reference at f = 1;
        # with the alternative's rest against the whole late stratum; the reference's rest for a planted null at
        # the real sizes and for every test of the whole rule on one
        late_of = {seed: n_late for _, n_late, seed in calls}
        self.assertEqual({late_of[s["planted_test"] + k] for k in range(3)}, {len(ref) - 10})
        self.assertEqual({late_of[s["planted_test"] + 100_000 + k] for k in range(3)}, {len(ref)})
        self.assertEqual({late_of[s["whole_late_test"] + k] for k in range(3)}, {len(ref) + len(alt) - 10})
        self.assertEqual({late_of[s["exact_test"] + k] for k in range(3)}, {len(ref) - 10})
        self.assertEqual({n for _, n, seed in calls if seed >= s["rule_exact"]}, {len(ref) - 10})
        # the whole rule takes the planted set's OWN p: where the set's test rejects and no leave-out does, the
        # first leave-out turns the call and no other is made
        del calls[:]

        def rejecting(early, late, n_perm, seed, **kw):
            calls.append((len(early), len(late), seed))
            own = (s["planted_test"] <= seed < s["unstratified_on_planted"]
                   or s["exact_test"] <= seed < s["rule_exact"])
            return {"p": 0.01 if own else 1.0, "chi2": 0.0}

        m.stratified_test = rejecting
        try:
            pc = m.power_curve([7, 4] + [1] * 8, ref, alt, b_pc=3, n_pc=10, grid=(0.0, 1.0), rule_sets=2,
                               spot_slots=places)
        finally:
            m.stratified_test = real
        in_a_rule = [seed for _, _, seed in calls
                     if s["rule"] <= seed < s["exact_test"] or seed >= s["rule_exact"]]
        self.assertEqual(sorted(in_a_rule), sorted([s["rule"] + 1_000_000 * fi + 100 * k for fi in (0, 1)
                                                    for k in range(2)]
                                                   + [s["rule_exact"] + 100 * k for k in range(2)]))
        ex = pc["nulls_at_the_real_sizes"]
        self.assertEqual([pc["rule"]["0.0"]["turned"], pc["rule"]["1.0"]["turned"], ex["the_whole_rule"]["turned"]],
                         [2, 2, 2])
        self.assertEqual((pc["rows"][0]["rejected"], pc["rows"][1]["rejected"], ex["rejected"]), (3, 3, 3))

    def test_seeds_of_the_generators_of_planted_sets(self):
        """Every seed that a power curve gives to a generator, by a stand-in for the script's `random`: those
        under 1,000,000 are the generators that draw the planted sets, one for each f, one for the second planted
        difference and one for the planted nulls at the real sizes; and no seed is given twice."""
        m = self.mod
        made = []

        class Recording:
            @staticmethod
            def Random(seed):
                made.append(seed)
                return random.Random(seed)

        ref = [["G"] * n for n in (7, 4) + (1,) * 12]
        m.random = Recording
        try:
            m.power_curve([7, 4, 1, 1], ref, [["H"]] * 6, b_pc=2, n_pc=5, grid=m.F_GRID, rule_sets=0)
        finally:
            m.random = random
        self.assertEqual([x for x in made if x < 1_000_000],
                         [744600, 744601, 744602, 744603, 744604, 744650, 744660])
        self.assertEqual(len(set(made)), len(made))

    def test_main_to_its_end_on_blanked_documents(self):
        """The script's own main() to its end, before the registered run and after it alike: on the real
        documents with every commodity token replaced by the one class 'G' (no mix exists: every statistic is 0
        and every p is 1), with few permutations and planted sets, the pins passed over and the outputs in a
        temporary folder. It holds that main() and write_results() do not stop, that the planted nulls are of
        the exact sizes on the real numbers of tokens, that the places of the find spots reach the whole rule
        (the seeds + 50 and + 51), and what main() and the power curve hand to each of their tests: the seed,
        the number of permutations (six different small numbers here, to tell the constants apart), the numbers
        of early and of late documents (features: `--margins` and the arms' strata) and the bins."""
        m = self.mod
        names = ("read_record", "check_pins", "power_curve", "stratified_test", "OUT_DIR", "OUT_JSON",
                 "OUT_RESULTS", "N_MAIN", "N_ARM", "N_FULL", "N_THIN", "N_LABEL", "B_PC", "_out")
        saved = {k: getattr(m, k) for k in names}
        loo_defaults = m.leave_one_out.__defaults__
        real_read, real_curve, real_test = m.read_record, m.power_curve, m.stratified_test
        seeds, shape = [], {}

        def blank(rec):
            got = real_read(rec)
            return {**got, "tokens": ["G"] * len(got["tokens"])}

        def test(early, late, n_perm, seed, **kw):
            seeds.append(seed)
            shape[seed] = (n_perm, len(early), len(late), kw.get("bins", "registered"))
            return real_test(early, late, n_perm, seed, **kw)

        with tempfile.TemporaryDirectory() as tmp:
            try:
                m.read_record = blank
                m.check_pins = lambda registered: None
                m.stratified_test = test
                m.power_curve = lambda *a, **kw: real_curve(*a, b_pc=30, n_pc=10, rule_sets=2, **kw)
                m.N_MAIN, m.N_ARM, m.N_FULL, m.N_THIN, m.N_LABEL = 11, 12, 13, 14, 15
                m.B_PC = 30
                m.leave_one_out.__defaults__ = (16,)
                m._out = []
                m.OUT_DIR, m.OUT_JSON, m.OUT_RESULTS = Path(tmp), Path(tmp) / "r.json", Path(tmp) / "r.txt"
                with contextlib.redirect_stdout(io.StringIO()):
                    r = m.main([])
                text = m.OUT_RESULTS.read_text(encoding="utf-8")
                written = json.loads(m.OUT_JSON.read_text(encoding="utf-8"))
            finally:
                for k, v in saved.items():
                    setattr(m, k, v)
                m.leave_one_out.__defaults__ = loo_defaults
        self.assertEqual((m.OUT_JSON, m.OUT_RESULTS, m.N_MAIN, m.B_PC), (REPORT, RESULTS, 1_000_000, 2_000))
        self.assertEqual({t for d in r["early"]["documents"] for t in d["tokens"]}, {"G"})     # no real token
        self.assertEqual((set(r["early"]["mix"]), set(r["late"]["mix"])), ({"G"}, {"G"}))
        self.assertEqual((r["test"]["chi2"], r["test"]["p"]), (0.0, 1.0))
        self.assertEqual(r["verdict"], "INSTRUMENT_FAIL")          # blanked: Khania cannot differ
        self.assertEqual(written["verdict"], r["verdict"])
        self.assertEqual((r["test"]["early_documents"], r["test"]["early_tokens"], r["test"]["late_documents"],
                          r["test"]["late_tokens"]), (10, 19, 154, 471))
        pc = r["positive_control"]
        ex = pc["nulls_at_the_real_sizes"]
        self.assertEqual((ex["planted_sets"], ex["sets_with_the_whole_profile"]), (30, 30))
        self.assertLessEqual(len(ex["by_donor_of_the_largest"]), 3)    # Haghia Triada's documents of seven tokens
        self.assertEqual(pc["places_of_the_find_spots"], [[0, 1], [3, 4, 5, 6, 7, 9]])
        self.assertEqual(len(r["leave_one_out"]["rows"]), 12)
        self.assertEqual(len(r["reported"]["arms"]), 8)
        for seed in (50_000_050, 50_000_051, 54_000_050, 70_000_050, 70_000_151):   # a find spot in a whole rule
            self.assertIn(seed, seeds)
        self.assertEqual(len(set(seeds)), len(seeds))
        # what each test was handed: (permutations, early documents, late documents, bins), by its seed
        reg = "registered"
        self.assertEqual(shape[744001], (11, 10, 154, reg))                         # the test that decides
        self.assertEqual([shape[744100 + i] for i in range(10)], [(16, 9, 154, reg)] * 10)
        self.assertEqual((shape[744151], shape[744152]), ((16, 8, 154, reg), (16, 4, 154, reg)))
        self.assertEqual(shape[744300], (13, 50, 92, reg))                          # Khania against Haghia Triada
        self.assertEqual(shape[744500], (15, 10, 154, None))                        # R458's kind: no bins
        thin = r["reported"]["thinned_donor_null"]
        self.assertEqual((thin["seed"], thin["n_draws"]), (744400, 14))
        self.assertEqual([shape[744200 + i] for i in range(8)],                     # the arms, in their order
                         [(12, 9, 149, reg), (12, 7, 154, reg), (12, 3, 154, reg), (12, 7, 157, reg),
                          (12, 10, 92, reg), (12, 10, 154, m.FIRST_BINS), (12, 10, 154, "each size"),
                          (12, 10, 154, m.WIDE_BINS)])
        # each kind of planted test, by its first set: f = 0 against the reference's rest, f = 1 against all of
        # the reference, the unstratified test on a planted null (no bins), the second planted difference (eight
        # donors of the reference), the whole late stratum (with the alternative's rest and the other sites), a
        # planted null at the real sizes; and the room and the vano left out in each kind of whole rule
        self.assertEqual([shape[x] for x in (10_000_000, 10_400_000, 20_000_000, 30_000_000, 40_000_000,
                                             60_000_000)],
                         [(10, 10, 82, reg), (10, 10, 92, reg), (10, 10, 82, None), (10, 10, 84, reg),
                          (10, 10, 144, reg), (10, 10, 82, reg)])
        self.assertEqual([shape[x] for x in (50_000_050, 50_000_051, 54_000_050, 54_000_051, 70_000_050,
                                             70_000_051)],
                         [(10, 8, 82, reg), (10, 4, 82, reg), (10, 8, 92, reg), (10, 4, 92, reg), (10, 8, 82, reg),
                          (10, 4, 82, reg)])
        for piece in ("planted nulls at the real sizes",
                      "the places of the find spots in it, from 0: 0, 1; 3, 4, 5, 6, 7, 9",
                      "VERDICT: INSTRUMENT_FAIL", "arm, the rule of the bins at 20"):
            self.assertIn(piece, text)

    def test_the_whole_rule_on_a_planted_set(self):
        m = self.mod
        late = [["G"] for _ in range(60)] + [["G"] * 6 for _ in range(30)]
        same = {"early": [["G"], ["G"], ["G"] * 6], "late": late}
        self.assertEqual(m.rule_on_a_planted_set(same, 1.0, 300, 1), "SAME and robust")
        odd = {"early": [["H"] * 6, ["G"], ["G"]], "late": late}
        p = m.stratified_test(odd["early"], late, 300, 2)["p"]
        self.assertLessEqual(p, 0.05)
        self.assertEqual(m.rule_on_a_planted_set(odd, p, 300, 3), "turned")
        every = {"early": [["H"]] * 5 + [["H"] * 6], "late": late}
        p = m.stratified_test(every["early"], late, 300, 4)["p"]
        self.assertEqual(m.rule_on_a_planted_set(every, p, 300, 5), "DIFFERENT and robust")
        # a room carries it: no single document turns the call, the two of the room together do
        room = {"early": [["H"] * 6, ["H"] * 6, ["G"], ["G"], ["G"]], "late": late}
        p = m.stratified_test(room["early"], late, 300, 6)["p"]
        self.assertEqual(m.rule_on_a_planted_set(room, p, 300, 7), "DIFFERENT and robust")
        self.assertEqual(m.rule_on_a_planted_set(room, p, 300, 7, [[0, 1]]), "turned")
        self.assertEqual(m.rule_on_a_planted_set(room, p, 300, 7, [[2, 3]]), "DIFFERENT and robust")
        self.assertEqual(m.rule_on_a_planted_set(room, p, 300, 7, [[0, 1, 2, 3, 4]]), "DIFFERENT and robust")

    def test_places_of_the_find_spots(self):
        m = self.mod
        docs = [doc("KN 28", "Knossos", spot="Corridor", tokens=["A"]),
                doc("MA 4", "Malia", spot="room III 8", tokens=["A"] * 4),
                doc("MA 6", "Malia", spot="room III 8", tokens=["A"] * 7),
                doc("PH 10", "Phaistos", spot="Vano 25"), doc("PH 12", "Phaistos", spot="Vano 25"),
                doc("PH 25", "Phaistos", spot="between"), doc("PH 8", "Phaistos", spot="Vano 25"),
                doc("X", "Phaistos")]
        order, slots = m.spot_slots_of(docs)
        self.assertEqual([docs[i]["id"] for i in order],
                         ["MA 6", "MA 4", "KN 28", "PH 10", "PH 12", "PH 25", "PH 8", "X"])
        self.assertEqual(slots, [[0, 1], [3, 4, 6]])          # the room, then the vano; single spots: none

    def test_the_other_null(self):
        m = self.mod
        late = [["G"] * 5 for _ in range(30)] + [["G"] for _ in range(30)]
        like = m.thinned_null([["G"], ["G"] * 3], late, 500, 1)
        self.assertEqual((like["p"], like["call"]), (1.0, "SAME"))                # every draw gives the observed table
        odd = m.thinned_null([["H"], ["H"] * 3], late, 500, 1)
        self.assertEqual(odd["p"], 1 / 501)
        self.assertAlmostEqual(odd["chi2"], m.chi2_tokens([["H"], ["H"] * 3], late))
        self.assertEqual(m.thinned_null([["H"], ["G"] * 3], late, 300, 2), m.thinned_null([["H"], ["G"] * 3], late,
                                                                                         300, 2))
        # an early document larger than every late one: the largest unused late document, whole
        big = m.thinned_null([["H"] * 9], late, 50, 3)
        self.assertEqual((big["n_draws"], big["p"]), (50, 1 / 51))       # five G for nine H: never as extreme
        whole = m.thinned_null([["G"] * 9], [["G"] * 5, ["G"] * 5, ["H"]], 50, 4)
        self.assertEqual(whole["p"], 1.0)                                # a donor of five, whole: all G again

    def test_arms(self):
        m = self.mod
        docs = [doc("e2", "P", "MMII"), doc("e2b", "P", "MMIIB"), doc("e3", "M", "MMIII"),
                doc("e3d", "K", "MMIIIB", doubted=True), doc("l1", "Haghia Triada", "LMIB"),
                doc("l2", "Khania", "LMIB", doubted=True), doc("l3", "Zakros", "LMIA"), doc("o", "Khania", "LMIIIA"),
                doc("u", "Phaistos", ""), doc("empty", "P", "MMII", tokens=())]
        ids = lambda xs: [d["id"] for d in xs]
        got = {arm: m.arm_docs(docs, arm) for arm in m.ARMS}
        self.assertEqual((ids(got["no doubted dates"][0]), ids(got["no doubted dates"][1])),
                         (["e2", "e2b", "e3"], ["l1", "l3"]))
        self.assertEqual((ids(got["MM II alone"][0]), ids(got["MM II alone"][1])), (["e2", "e2b"], ["l1", "l2", "l3"]))
        self.assertEqual(ids(got["MM III alone"][0]), ["e3", "e3d"])
        other_cut = got["MM II early; MM III and LM I late"]
        self.assertEqual((ids(other_cut[0]), ids(other_cut[1])), (["e2", "e2b"], ["e3", "e3d", "l1", "l2", "l3"]))
        ht = got["late = Haghia Triada alone"]
        self.assertEqual((ids(ht[0]), ids(ht[1])), (["e2", "e2b", "e3", "e3d"], ["l1"]))
        first = got["the first bins (1; 2; 3; 4-5; 6-8; 9 or more)"]
        self.assertEqual((ids(first[0]), ids(first[1]), first[2]),
                         (["e2", "e2b", "e3", "e3d"], ["l1", "l2", "l3"], m.FIRST_BINS))
        self.assertEqual(got["one size per bin"][2], "each size")
        wide = got["the rule of the bins at 20 (1; 2; 3-4; 5 or more)"]
        self.assertEqual((ids(wide[0]), ids(wide[1]), wide[2]),
                         (["e2", "e2b", "e3", "e3d"], ["l1", "l2", "l3"], m.WIDE_BINS))
        self.assertTrue(all(got[a][2] == "registered" for a in m.ARMS[:5]))
        self.assertTrue(all("o" not in ids(e) + ids(l) and "u" not in ids(e) + ids(l) and "empty" not in ids(e)
                            for e, l, _ in got.values()))                           # OTHER, UNDATED, no token: never
        with self.assertRaises(ValueError):
            m.arm_docs(docs, "another arm")

    def test_documents_of_the_table(self):
        m = self.mod
        layer = {"A1a": {"transliteratedWords": ["GRA", "1"]}, "A1b": {"transliteratedWords": ["VIN"]},
                 "B2": {"transliteratedWords": ["KU-RO"]}}
        row = {"site": "S", "period": "MMII", "doubted": False, "find_spot": "room 1"}
        rows = [{**row, "record": "A1a", "document": "A 1"}, {**row, "record": "A1b", "document": "A 1"},
                {**row, "record": "B2", "document": "B2", "period": "", "find_spot": ""}]
        docs = m.documents(layer, rows)
        self.assertEqual([(d["id"], d["records"], d["tokens"], d["stratum"], d["spot"]) for d in docs],
                         [("A 1", ["A1a", "A1b"], ["GRA", "VIN"], "EARLY", "S, room 1"),
                          ("B2", ["B2"], [], "UNDATED", "B2 (no find spot named)")])
        for field, value in (("period", "MMIII"), ("doubted", True), ("find_spot", "room 2"), ("site", "T")):
            bad = [rows[0], {**rows[1], field: value}]
            with self.assertRaises(SystemExit):
                m.documents(layer, bad)

    def test_a_changed_layer_stops(self):
        m = self.mod
        saved = m.LAYER_SHA256
        try:
            m.LAYER_SHA256 = "0" * 64
            with self.assertRaises(SystemExit):
                m.check_pins(registered=False)
        finally:
            m.LAYER_SHA256 = saved

    def test_selftest(self):
        st = self.mod.selftest()
        self.assertLess(st["chi2_worst_difference"], 1e-9)
        self.assertLessEqual(st["stratified_rate_at_null"], st["bound_at_null"])
        self.assertGreaterEqual(st["unstratified_rate_at_null"], 0.5)
        self.assertGreaterEqual(st["stratified_rate_at_alternative"], 0.9)
        self.assertTrue(st["planted_ok"])
        self.assertEqual((st["stratified_rate_at_null"], st["unstratified_rate_at_null"]), (0.03, 0.925))


class TheRun(unittest.TestCase):
    """The report of the registered run, held to the rules."""

    @classmethod
    def setUpClass(cls):
        cls.mod = load("r744_commodity_mix_by_date")
        cls.report = json.loads(REPORT.read_text(encoding="utf-8")) if REPORT.is_file() else None

    def need(self):
        if self.report is None:
            self.skipTest("the registered run has not been made")
        return self.report

    def test_report_by_the_rules(self):
        r, m = self.need(), self.mod
        self.assertEqual(r["registration"]["text_sha256"], REGISTRATION_SHA256)
        self.assertEqual((r["inputs"]["layer_sha256"], r["inputs"]["dating_text_sha256"]),
                         (m.LAYER_SHA256, m.PINS["dating"]))
        t = r["test"]
        self.assertEqual((t["n_perm"], t["seed"]), (m.N_MAIN, m.SEEDS["main"]))
        self.assertAlmostEqual(t["p"], (t["exceed"] + 1) / (t["n_perm"] + 1))
        self.assertEqual(t["call"], m.call_of(t["p"], t["n_perm"]))
        early = r["early"]["documents"]
        self.assertEqual((t["early_documents"], t["early_tokens"]), (len(early), sum(len(d["tokens"]) for d in early)))
        self.assertEqual(sum(r["early"]["mix"].values()), t["early_tokens"])
        self.assertEqual(sum(r["late"]["mix"].values()), t["late_tokens"])
        self.assertAlmostEqual(t["chi2"], m.chi2_tokens([[x for d in early for x in d["tokens"]]],
                                                        [[k for k, n in r["late"]["mix"].items() for _ in range(n)]]),
                               places=6)
        loo = r["leave_one_out"]
        docs = [x for x in loo["rows"] if x["kind"] == "document"]
        spots = [x for x in loo["rows"] if x["kind"] == "find spot"]
        self.assertEqual([x["left_out"] for x in docs], [d["id"] for d in early])
        self.assertEqual([x["left_out"] for x in spots],
                         [s for s, ds in loo["find_spots"].items() if len(ds) > 1])
        self.assertEqual([x["seed"] for x in docs], [m.SEEDS["loo"] + i for i in range(len(docs))])
        self.assertEqual([x["seed"] for x in spots],
                         [m.SEEDS["loo_spot"] + j for j, ds in enumerate(loo["find_spots"].values())
                          if len(ds) > 1])
        self.assertEqual([x["seed"] for x in spots], [744151, 744152])
        bd = t["by_document"]
        self.assertAlmostEqual(bd["p"], (bd["exceed"] + 1) / (t["n_perm"] + 1))
        for x in loo["rows"]:
            self.assertEqual(x["n_perm"], m.N_LOO)
            self.assertAlmostEqual(x["p"], (x["exceed"] + 1) / (x["n_perm"] + 1))
            self.assertEqual(x["call"], m.call_of(x["p"], x["n_perm"]))
        turned = [x["left_out"] for x in loo["rows"] if x["call"] != t["call"]]
        self.assertEqual(loo["turned_by"], turned)
        self.assertEqual(loo["robust"], t["call"] != "NEAR_LINE" and not turned)
        pc, g = r["positive_control"], r["checks"]
        self.assertEqual([x["f"] for x in pc["rows"]], list(m.F_GRID))
        for x in pc["rows"]:
            self.assertEqual((x["planted_sets"], x["permutations_each"]), (m.B_PC, m.N_PC))
            self.assertAlmostEqual(x["rate"], x["rejected"] / m.B_PC)
        self.assertEqual(pc["rows"][0]["documents_from_the_alternative"], 0)
        self.assertEqual(pc["rows"][-1]["documents_from_the_alternative"]
                         + pc["rows"][-1]["donors_from_the_other_place"], m.B_PC * len(pc["profile"]))
        self.assertEqual(sum(x["sets"] for x in pc["rows"][-1]["by_pair_of_large_donors"]), m.B_PC)
        self.assertEqual(pc["profile"], sorted((len(d["tokens"]) for d in early), reverse=True))
        self.assertEqual(pc["power_at_f1"], pc["rows"][-1]["rate"])
        self.assertAlmostEqual(pc["rows"][-1]["against_the_whole_late_rate"],
                               pc["rows"][-1]["against_the_whole_late_rejected"] / m.B_PC)
        self.assertAlmostEqual(pc["rows"][0]["unstratified_rate"], pc["rows"][0]["unstratified_rejected"] / m.B_PC)
        la = pc["largest_alone"]
        self.assertEqual((la["largest"], la["planted_sets"]), (m.LARGEST, m.B_PC))
        self.assertAlmostEqual(la["rate"], la["rejected"] / m.B_PC)
        self.assertEqual(pc["profile_documents"][:2], ["MA 6", "MA 4"])
        self.assertEqual(pc["places_of_the_find_spots"], [[0, 1], [3, 4, 5, 6, 7, 9]])
        for f in ("0.0", "1.0"):
            row = pc["the_whole_rule"][f]
            self.assertEqual(row["DIFFERENT and robust"] + row["SAME and robust"] + row["turned"], m.RULE_SETS)
        self.assertEqual(g["size"]["passes"], pc["rows"][0]["rate"] <= m.SIZE_GATE)
        self.assertAlmostEqual(g["full"]["p"], (g["full"]["exceed"] + 1) / (g["full"]["n_perm"] + 1))
        self.assertEqual(g["full"]["passes"], g["full"]["p"] <= m.FULL_GATE)
        v = m.verdict_of(t["call"], loo["robust"], pc["power_at_f1"], g["size"]["passes"] and g["full"]["passes"],
                         loo["turned_by"])
        self.assertEqual((r["verdict"], r["reasons"]), (v["verdict"], v["reasons"]))
        self.assertEqual(r["reading"], m.READINGS[r["verdict"]])
        self.assertEqual([a["arm"] for a in r["reported"]["arms"]], list(m.ARMS))
        for a in r["reported"]["arms"]:
            if "p" in a:
                self.assertAlmostEqual(a["p"], (a["exceed"] + 1) / (a["n_perm"] + 1))
                self.assertEqual(a["call"], m.call_of(a["p"], a["n_perm"]))
        rep = r["reported"]
        thin, lab = rep["thinned_donor_null"], rep["unstratified_label_permutation"]
        self.assertEqual((thin["n_draws"], thin["seed"]), (m.N_THIN, m.SEEDS["thin"]))
        self.assertAlmostEqual(thin["p"], (thin["exceed"] + 1) / (thin["n_draws"] + 1))
        self.assertEqual(thin["call"], m.call_of(thin["p"], thin["n_draws"]))
        self.assertEqual((lab["n_perm"], lab["seed"]), (m.N_LABEL, m.SEEDS["label"]))
        self.assertAlmostEqual(lab["p"], (lab["exceed"] + 1) / (lab["n_perm"] + 1))
        self.assertEqual(lab["call"], m.call_of(lab["p"], lab["n_perm"]))
        self.assertEqual([(a["seed"], a["n_perm"]) for a in rep["arms"] if "p" in a],
                         [(m.SEEDS["arm"] + i, m.N_ARM) for i, a in enumerate(rep["arms"]) if "p" in a])
        self.assertEqual((g["full"]["seed"], g["full"]["n_perm"]), (m.SEEDS["full"], m.N_FULL))
        self.assertEqual(r["constants"]["seeds"], m.SEEDS)
        ex = pc["nulls_at_the_real_sizes"]
        self.assertEqual((ex["planted_sets"], ex["permutations_each"]), (m.B_PC, m.N_PC))
        self.assertAlmostEqual(ex["rate"], ex["rejected"] / m.B_PC)
        self.assertEqual(ex["sets_with_the_whole_profile"], m.B_PC)
        self.assertEqual(len(ex["by_donor_of_the_largest"]), 3)         # Haghia Triada's three documents of seven
        self.assertEqual(sum(x["sets"] for x in ex["by_donor_of_the_largest"]), m.B_PC)
        self.assertEqual(sum(x["rejected"] for x in ex["by_donor_of_the_largest"]), ex["rejected"])
        row = ex["the_whole_rule"]
        self.assertEqual(row["DIFFERENT and robust"] + row["SAME and robust"] + row["turned"], m.RULE_SETS)
        self.assertEqual(r["margins"]["total"]["EARLY"], [33, 10, 19])

    def test_results_text(self):
        r = self.need()
        text = RESULTS.read_text(encoding="utf-8")
        self.assertIn(f"VERDICT: {r['verdict']}", text)
        self.assertIn(f"p = {r['test']['p']:.6f} ({r['test']['exceed']} of {r['test']['n_perm']}", text)
        self.assertIn(f"power at f = 1: {r['positive_control']['power_at_f1']:.4f}", text)
        for row in r["leave_one_out"]["rows"]:
            self.assertIn(f"without {row['kind']} {row['left_out']} (", text)
        self.assertIn("the places of the find spots in it, from 0: 0, 1; 3, 4, 5, 6, 7, 9", text)
        ex = r["positive_control"]["nulls_at_the_real_sizes"]
        self.assertIn(f"wanted): rejected {ex['rejected']} of {ex['planted_sets']} = {ex['rate']:.4f}", text)


if __name__ == "__main__":
    unittest.main()
