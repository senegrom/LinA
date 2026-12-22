"""R745: the synopsis on computed quantities (analysis/r745_synopsis_on_computed_quantities.py; registered in
docs/R745_SYNOPSIS_ON_COMPUTED_QUANTITIES_REGISTRATION.md). The checks hold: the pins (the registration's text and
the script's here; the registration's, R712's, R733's and R742's scripts, the sources, their committed results, the
three files that the sources import or read beside the corpus and the three committed files of R712 and R744 in the
script), and that the registered run stops on an empty or a changed pin; the cited source lines, and that a changed
line is reported; the registration's table, readings and notes against the script's constants; every registered
quantity as the committed results files give it, with the rule applied again;
what each reader gives on a text of another outcome (made from the committed text by replacing lines): the other
branches of every label by rule, a block that is not testable, a literal that changes while the computed line
stands, counts over their own sum, the gates of R572 failing, a line that stands twice; the rules on made-up values
(the labels of C05 to C09, C19, C21, C28, C29 and C30 in every branch and at their lines, the BH adjustment counted
by hand, the Wilson interval against its definition, half a printed unit and what it allows); the p values that are
tried together; the status of a claim on made-up readings, each status and the order in which they are decided;
C13's two readings, the corners of C10 and C11, C22 under parser L (on a stand-in for R733's functions, and R733's
own calls at two and at three standard errors), C16's mapping and the controls of the null claims; the stops; the
verdict; and the whole run from made-up runs of the sources to the three outputs, which the checks of the report
then hold. A rehearsal on the baseline (with the run caches) holds the four tests under parser L to R733's
committed streams. After the registered run the same checks hold the committed report to the rules: the verdict
from the statuses, each row's status from what the row itself records, R712's statuses beside, the baseline's
tests under parser L against R733's report, and the results text and the table against the report.

Since R746 (step G13) the current corpus is no longer the layer that the design was registered on, and R746's chain
made R712's report again on the new layer. The script is pinned by its registration and is not changed: it pins the
layer and R712's report and table by their hashes, and on the files as they now are it stops in every mode; its
committed report stands. The checks here give the script what it pins (setUpModule()): R743's layer, rebuilt in
memory by R710's build(with_r746=False), held to the script's hash and written to a temporary file, with R712's
path of the current corpus pointed at it; and R712's report and its table of null controls as R745's last commit has
them (read from git where the files on disk are no longer the pinned texts, and held to the script's pins), with the
script's two paths pointed at the copies. The paths are put back when the checks are done. One check holds the stops
of the script on the files as they are. In a clone without the history that holds R712's report the checks of this
file cannot be made, and all are skipped."""
import contextlib
import copy
import csv
import hashlib
import importlib.util
import io
import itertools
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRATION = ROOT / "docs" / "R745_SYNOPSIS_ON_COMPUTED_QUANTITIES_REGISTRATION.md"
SCRIPT = ROOT / "analysis" / "r745_synopsis_on_computed_quantities.py"
REPORT = ROOT / "reports" / "r745" / "synopsis_on_computed_quantities.json"
TSV = ROOT / "reports" / "r745" / "claims.tsv"
RESULTS = ROOT / "analysis" / "r745_synopsis_on_computed_quantities_results.txt"
R733_REPORT = ROOT / "reports" / "r733" / "notation_retest.json"
# the texts (line ends LF) of the registration and of the script, as they are committed together
REGISTRATION_SHA256 = "e3e7f0696ef40e89020aceeac5dcaa8eb633ca4c67fb9bcd43deb9079075becc"
SCRIPT_SHA256 = "82aa26ea53e5b1edbad355b41a1bc872f17de11952c7033ec4838224a19a9343"


def load(name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


M = load("r745_synopsis_on_computed_quantities")
NI = "  'NI'                        76     8    0.105    0.152    0.9478  at/near null"
ADU = "   'A-DU'                   obs_frac=0.700 null=0.132 p=0.0000\n"
CONC = "CONCENTRATED (inspect interpretation)"
C06_C, C06_V = ">>> C = 1.0000", "    VERDICT: ROBUST-IN-VALUE but SMALL-N: C is exactly 1.0"
C06_OTHER = "    VERDICT: MODERATE/see CI\n    was: C is exactly 1.0"
TYPE_ROW = "  TYPE           1237         81 ( 6.5%)         925 (74.8%)       231 (18.7%)"
TOKEN_ROW = "  TOKEN(lex)     3591        570 (15.9%)        2446 (68.1%)       575 (16.0%)"
STREAM = "[PASS] r559 stream: lex 3591 / num 1675; repeated n-grams 11"
CORE = "[PASS] r559 OO = 228 tokens / 204 types; by register 160/32/8/28"
MOVED = "-> 18 of the 228 OO tokens are no longer opaque"
SHARE = "6c. PRONOUNCEABILITY: v3 READ signs carry 85.8% of sign occurrences"
KU = "VERDICT H3 (KU): PASS(non-person volume) (p=0.0005 at m=1)"
RO = "VERDICT H5 (RO): PASS(non-person volume) (p=0.0005 at m=1)"
CERT_P = "p(localism, within>cross) = 0.9064"
C21_HEAD = "VERDICT: LARGELY NULL at the strict transaction level -- the only robust"
C21_PARTIAL = "VERDICT: PARTIAL -- some genuine commodity-coherent / cross-pole linkage"


def swap(text: str, old: str, new: str, count: int = 1) -> str:
    """The text with `old` replaced by `new`; `old` must stand in it exactly `count` times."""
    assert text.count(old) == count, f"{old!r} stands {text.count(old)} time(s), not {count}"
    return text.replace(old, new)


def text_of(cid: str) -> str:
    return M.committed_text(M.claim_of(cid)["source"])


def status(cid: str, cur, committed=None, base=None, **kw) -> dict:
    """evaluate() with the committed reading as the baseline rerun unless one is given."""
    committed = committed or M.read_claim(cid, text_of(cid))
    return M.evaluate(cid, committed, base if base is not None else committed, cur, **kw)


def alone(row: dict) -> list:
    """The Monte Carlo p values of a row that, alone, put the claim on the line."""
    return [x["name"] for x in row["lines"] if len(set(x["met_at_low_printed_high"])) > 1]


def failed(r: dict) -> list:
    return [what for what, ok in r["checks"] if not ok]


# R745's last commit, which holds R712's report and table as R745 read them
R745_COMMIT = "90fa2d2686bf54133c9135c778703af38b966698"
_OWN = {}        # setUpModule(): the temporary folder, and the script's own three paths


def as_pinned(path: Path, pin: str):
    """The bytes of a file whose text the script pins: the file itself where its text is still the pinned one, else
    the file as R745's last commit has it, read from git and held to the pin. None where git does not give the file
    of that commit (a clone without it). A file that git gives and that is not the pinned text raises: the commit
    named here or the pin is wrong, and that is a failure, not a reason to skip."""
    if path.is_file() and M.text_sha(path) == pin:
        return path.read_bytes()
    try:
        got = subprocess.run(["git", "show", f"{R745_COMMIT}:{path.relative_to(ROOT).as_posix()}"], cwd=ROOT,
                             capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    if hashlib.sha256(got.replace(b"\r\n", b"\n")).hexdigest() != pin:
        raise AssertionError(f"{path.name} as the commit {R745_COMMIT[:7]} has it is not the text that R745's "
                             "registered script pins")
    return got


def setUpModule():
    """What the pinned script pins and R746 left otherwise on disk, given to it for the checks of this file: R743's
    layer in a temporary file under R712's path of the current corpus, and R712's report and table of null controls
    as R745's last commit has them under the script's two paths (tearDownModule() puts the three back)."""
    r712 = M.r712()
    layer = load("r710_current_corpus").build(with_r746=False)[1]
    data = (json.dumps(layer, ensure_ascii=False, indent=0) + "\n").encode("utf-8")
    if hashlib.sha256(data).hexdigest() != M.CURRENT_SHA256:
        raise AssertionError("R710's build(with_r746=False) is not the layer that R745's registered script pins")
    texts = {"R712_REPORT": as_pinned(M.R712_REPORT, M.PINS["r712_report"]),
             "R712_CONTROLS": as_pinned(M.R712_CONTROLS, M.PINS["r712_null_controls"])}
    if None in texts.values():
        raise unittest.SkipTest("R712's report and table as R745's registered script pins them are not at hand: "
                                "the files were made again since (R746) and the history that holds them is not here")
    tmp = tempfile.TemporaryDirectory()
    try:
        folder = Path(tmp.name)
        (folder / "linear_a_current.json").write_bytes(data)
        for name, text in texts.items():
            (folder / getattr(M, name).name).write_bytes(text)
    except BaseException:
        tmp.cleanup()
        raise
    _OWN.update(tmp=tmp, CURRENT=r712.CURRENT, R712_REPORT=M.R712_REPORT, R712_CONTROLS=M.R712_CONTROLS)
    r712.CURRENT = folder / "linear_a_current.json"
    M.R712_REPORT, M.R712_CONTROLS = folder / M.R712_REPORT.name, folder / M.R712_CONTROLS.name


def tearDownModule():
    if _OWN:
        M.r712().CURRENT = _OWN["CURRENT"]
        M.R712_REPORT, M.R712_CONTROLS = _OWN["R712_REPORT"], _OWN["R712_CONTROLS"]
        _OWN["tmp"].cleanup()
        _OWN.clear()


class Pins(unittest.TestCase):
    def test_the_registration_and_the_script_are_the_committed_texts(self):
        self.assertEqual(M.text_sha(REGISTRATION), REGISTRATION_SHA256)
        self.assertEqual(M.PINS["registration"], REGISTRATION_SHA256)
        self.assertEqual(M.text_sha(SCRIPT), SCRIPT_SHA256)

    def test_every_pin_is_its_file(self):
        self.assertEqual(M.PINS["r712_script"], M.text_sha(M.R712_SCRIPT))
        self.assertEqual(M.PINS["r733_script"], M.text_sha(M.R733_SCRIPT))
        self.assertEqual(M.PINS["r742_script"], M.text_sha(M.R742_SCRIPT))
        self.assertEqual(M.PINS["sources"], M.fingerprint(M.source_scripts()))
        self.assertEqual(M.PINS["committed_results"], M.fingerprint(M.committed_results()))
        self.assertEqual(M.PINS["support"], M.fingerprint(M.support_files()))
        # since R746 the two files of R712 and the layer are the copies that setUpModule() made and held to these
        # pins (the files on disk are R746's): the three lines on them say that the copies are in place
        self.assertEqual(M.PINS["r712_report"], M.text_sha(M.R712_REPORT))
        self.assertEqual(M.PINS["r712_null_controls"], M.text_sha(M.R712_CONTROLS))
        self.assertEqual(M.PINS["r744_report"], M.text_sha(M.R744_REPORT))
        self.assertEqual(len(M.PINS), 10)
        self.assertEqual(len(M.sources()), 21)
        self.assertEqual(M.sha256(M.r712().BASELINE), M.BASELINE_SHA256)
        self.assertEqual(M.sha256(M.current_corpus()), M.CURRENT_SHA256)

    def test_the_registered_run_stops_on_an_empty_or_a_changed_pin(self):
        keep = dict(M.PINS)
        try:
            for name in keep:
                M.PINS.update(keep)
                M.PINS[name] = ""
                with self.assertRaises(SystemExit) as e:
                    M.check_pins(True)
                self.assertIn("a pin is empty", str(e.exception), name)
                M.PINS[name] = "0" * 64
                with self.assertRaises(SystemExit) as e:
                    M.check_pins(True)
                self.assertIn("not the pinned", str(e.exception), name)
                if name != "registration":                  # these stop the modes without a run as well
                    with self.assertRaises(SystemExit):
                        M.check_pins(False)
            M.PINS.update(keep)
            M.check_pins(True)
        finally:
            M.PINS.update(keep)

    def test_the_registered_run_asks_for_the_current_corpus_and_the_other_modes_do_not(self):
        keep_sha, keep_corpus = M.CURRENT_SHA256, M.current_corpus
        try:
            M.CURRENT_SHA256 = "0" * 64                     # another layer than the registered one
            with self.assertRaises(SystemExit) as e:
                M.check_pins(True)
            self.assertEqual(str(e.exception), "the current corpus is not the layer that the design was registered on")
            M.check_pins(False)
            M.CURRENT_SHA256 = keep_sha

            def opened():
                raise AssertionError("the current corpus was asked for")
            M.current_corpus = opened
            M.check_pins(False)                             # --check, --table, --baseline: the corpus is not opened
            with self.assertRaises(AssertionError):
                M.check_pins(True)
        finally:
            M.CURRENT_SHA256, M.current_corpus = keep_sha, keep_corpus

    def test_the_script_stops_on_the_files_as_they_are_since_r746(self):
        """With its own paths the pinned script stops. On the layer on disk (R712's report as pinned) the registered
        run stops, and the modes without a run, which do not open the corpus, pass. On R712's report as R746's chain
        left it (the layer as pinned) every mode stops, the gates and main() with them, before anything is read or
        run. The two files on disk are held against the pins BEFORE the script is given its own paths again: on the
        pinned files the gates would pass."""
        r712 = M.r712()
        own_layer, own_report = _OWN["CURRENT"], _OWN["R712_REPORT"]
        given_layer, given_report = r712.CURRENT, M.R712_REPORT
        self.assertEqual((own_layer, own_report), (ROOT / "data" / "corpus_current" / "linear_a_current.json",
                                                   ROOT / "reports" / "r712" / "synopsis_recheck.json"))
        self.assertEqual((M.sha256(given_layer), M.text_sha(given_report)),            # what the checks here give it
                         (M.CURRENT_SHA256, M.PINS["r712_report"]))
        self.assertNotEqual(M.sha256(own_layer), M.CURRENT_SHA256)                     # the layer has moved on ...
        self.assertNotEqual(M.text_sha(own_report), M.PINS["r712_report"])             # ... and R712's report with it
        self.assertEqual(json.loads(own_report.read_text(encoding="utf-8"))["input_hashes"]["current"],
                         M.sha256(own_layer))                                          # it is of the layer on disk
        before = (REPORT.read_bytes(), TSV.read_bytes(), RESULTS.read_bytes())
        try:
            r712.CURRENT = own_layer
            with self.assertRaises(SystemExit) as e:
                M.check_pins(True)
            self.assertEqual(str(e.exception), "the current corpus is not the layer that the design was registered on")
            M.check_pins(False)
            r712.CURRENT, M.R712_REPORT = given_layer, own_report
            for run in (lambda: M.check_pins(False), lambda: M.check_pins(True), lambda: M.gates(False),
                        lambda: M.gates(True), lambda: M.main(["--check"]), lambda: M.main(["--table"]),
                        lambda: M.main(["--baseline"])):
                with self.assertRaises(SystemExit) as e:
                    run()
                self.assertEqual(str(e.exception), "r712_report is not the pinned text")
        finally:
            r712.CURRENT, M.R712_REPORT = given_layer, given_report
        self.assertEqual((REPORT.read_bytes(), TSV.read_bytes(), RESULTS.read_bytes()), before)
        M.check_pins(True)                                          # with what the checks give it, the pins hold


class Stops(unittest.TestCase):
    """What stops a run before or beside the pins (none of these needs the pins)."""

    def test_what_the_sources_import_or_read_beside_the_corpus_is_pinned(self):
        """The 21 sources, and what they import, name no module of the repository and no file of the site beside
        the corpus other than the three of SUPPORT."""
        found, todo, seen = set(), list(M.source_scripts()), set()
        while todo:
            path = todo.pop()
            seen.add(path)
            text = path.read_text(encoding="utf-8")
            for mod in re.findall(r"(?m)^\s*(?:import|from) (r\d+_\w+)", text):
                found.add(f"analysis/{mod}.py")
                if ROOT / "analysis" / f"{mod}.py" not in seen:
                    todo.append(ROOT / "analysis" / f"{mod}.py")
            names = re.findall(r"data/lineara\.xyz/([\w.]+)", text)
            names += re.findall(r'"lineara\.xyz"\s*/\s*"([\w.]+)"', text)      # a path built part by part
            found |= {"data/lineara.xyz/" + name for name in names if name != "inscriptions.json"}
        self.assertEqual(found, set(M.SUPPORT))
        self.assertEqual([p.exists() for p in M.support_files()], [True] * 3)

    def test_the_fingerprint_follows_the_text_and_not_the_line_ends(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.txt", Path(d) / "b.txt"
            a.write_bytes(b"one\ntwo\n")
            b.write_bytes(b"one\r\ntwo\r\n")
            self.assertEqual(M.text_sha(a), M.text_sha(b))
            first = M.fingerprint([a])
            a.write_bytes(b"one\ntwo!\n")
            self.assertNotEqual(M.fingerprint([a]), first)

    def test_another_baseline_stops_every_mode(self):
        keep = M.BASELINE_SHA256
        try:
            M.BASELINE_SHA256 = "0" * 64
            for registered in (False, True):                # the first check: nothing else is opened before it
                with self.assertRaises(SystemExit) as e:
                    M.check_pins(registered)
                self.assertEqual(str(e.exception), "the baseline is not the pinned file")
        finally:
            M.BASELINE_SHA256 = keep

    def test_the_gates_ask_the_pins_first(self):
        """gates() hands its flag to the check of the pins before anything else is checked (stand-ins: the check of
        the pins records, the check of the source lines records and reports a line, which stops the gates)."""
        seen = []

        def lines():
            seen.append("source lines")
            return ["a line that is made up"]
        keep = (M.check_pins, M.check_source_lines)
        M.check_pins, M.check_source_lines = (lambda registered: seen.append(("pins", registered))), lines
        try:
            for registered in (False, True):
                with self.assertRaises(SystemExit) as e:
                    M.gates(registered)
                self.assertIn("a line that is made up", str(e.exception))
        finally:
            M.check_pins, M.check_source_lines = keep
        self.assertEqual(seen, [("pins", False), "source lines", ("pins", True), "source lines"])

    def test_the_reports_must_be_of_the_layer(self):
        r744 = json.loads(M.R744_REPORT.read_text(encoding="utf-8"))
        old = M.r712_statuses()
        M.check_reports(r744, old)
        self.assertEqual(r744["inputs"]["layer_sha256"], M.CURRENT_SHA256)
        self.assertEqual(old["current_sha256"], M.CURRENT_SHA256)
        other = copy.deepcopy(r744)
        other["inputs"]["layer_sha256"] = "0" * 64
        with self.assertRaises(SystemExit) as e:
            M.check_reports(other, old)
        self.assertIn("R744's report is of another layer", str(e.exception))
        with self.assertRaises(SystemExit) as e:
            M.check_reports(r744, dict(old, current_sha256="0" * 64))
        self.assertIn("R712's committed report is of another layer", str(e.exception))

    def test_the_committed_files_must_be_read_and_met_clear_of_their_lines(self):
        c = M.committed_readings()
        M.check_committed(c)
        bad = dict(c)
        bad["C12"] = M.read_claim("C12", swap(text_of("C12"), "6c. PRONOUNCEABILITY", "6c. SOMETHING"))
        with self.assertRaises(SystemExit) as e:
            M.check_committed(bad)
        self.assertIn("cannot be read as registered", str(e.exception))
        bad = dict(c)                                       # a committed label that its rule does not give
        bad["C30"] = M.read_claim("C30", swap(text_of("C30"), KU, "VERDICT H3 (KU): FAIL (p=0.0005 at m=1)"))
        with self.assertRaises(SystemExit) as e:
            M.check_committed(bad)
        self.assertIn("cannot be read as registered", str(e.exception))
        bad = dict(c)                                       # other tokens flagged than the two registered openers
        bad["C20"] = copy.copy(c["C20"])
        bad["C20"]["info"] = dict(c["C20"]["info"], flagged=["A-DU"])
        with self.assertRaises(SystemExit) as e:
            M.check_committed(bad)
        self.assertIn("not the two registered openers", str(e.exception))
        bad = dict(c)                                       # a committed p at its line
        bad["C17"] = M.read_claim("C17", swap(text_of("C17"), CERT_P, "p(localism, within>cross) = 0.0560"))
        with self.assertRaises(SystemExit) as e:
            M.check_committed(bad)
        self.assertIn("C17: the committed run does not meet the registered criterion clear of its lines",
                      str(e.exception))
        bad = dict(c)                                       # a committed run that does not meet its criterion
        bad["C12"] = M.read_claim("C12", swap(text_of("C12"), SHARE, SHARE.replace("85.8%", "70.0%")))
        with self.assertRaises(SystemExit) as e:
            M.check_committed(bad)
        self.assertIn("C12: the committed run does not meet", str(e.exception))

    def test_no_source_may_read_another_sources_output(self):
        runs = {"a": {"reads": ["x.txt"], "written": ["a.txt"]}, "b": {"reads": ["b.txt"], "written": ["b.txt"]}}
        M.check_independent(runs)
        runs["a"]["reads"].append("b.txt")
        with self.assertRaises(SystemExit) as e:
            M.check_independent(runs)
        self.assertIn("a reads the output of ['b']", str(e.exception))

    def test_the_controls_of_the_null_claims(self):
        c = M.controls()
        self.assertEqual({k: v["status"] for k, v in c.items()},
                         {"C17": "MACHINERY_ONLY", "C18": "POWER_PARTIAL", "C19": "POWER_PARTIAL",
                          "C20": "POWER_PARTIAL", "C21": "MACHINERY_ONLY", "C22": "POWER_PARTIAL",
                          "C23": "CONTROLLED", "C24": "MACHINERY_ONLY", "C25": "CONTROLLED"})
        self.assertTrue(c["C23"]["claim_in_r712s_table"].startswith("No receipt"))
        self.assertEqual({k: v["claim_in_r712s_table"].split(";")[0].split(" (")[0] for k, v in c.items()},
                         {"C17": "No certifiable orthographic site-localism", "C18": "No grammatical-number agreement",
                          "C19": "No vowel harmony", "C20": "No calendar",
                          "C21": "No traceable cross-document transaction flow", "C22": "No within-tablet entry-sort",
                          "C23": c["C23"]["claim_in_r712s_table"].split(";")[0],
                          "C24": "The archive tracks documents, not individuals",
                          "C25": "Outside Haghia Triada the operators"})
        keep_18, keep_21 = M.CONTROL_OF["C18"], M.CONTROL_OF["C21"]
        try:
            M.CONTROL_OF["C18"] = "No vowel harmony"        # another claim's row: it does not name C18's source
            with self.assertRaises(SystemExit) as e:
                M.controls()
            self.assertIn("does not name its source", str(e.exception))
            M.CONTROL_OF["C18"] = keep_18
            M.CONTROL_OF["C21"] = "The archive tracks documents"   # C24's row: it has 'with r520', not C21's source
            with self.assertRaises(SystemExit) as e:
                M.controls()
            self.assertIn("C21: the row of R712's table", str(e.exception))
        finally:
            M.CONTROL_OF["C18"] = keep_18
            M.CONTROL_OF["C21"] = keep_21
        keep = dict(M.CONTROL_OF)
        try:
            M.CONTROL_OF["C19"] = "No "                     # more than one row begins so
            with self.assertRaises(SystemExit) as e:
                M.controls()
            self.assertIn("C19: 7 rows of R712's table of null claims begin with 'No '", str(e.exception))
            M.CONTROL_OF["C19"] = "No such claim"
            with self.assertRaises(SystemExit) as e:
                M.controls()
            self.assertIn("C19: 0 rows of R712's table", str(e.exception))
        finally:
            M.CONTROL_OF.clear()
            M.CONTROL_OF.update(keep)


class SourceLines(unittest.TestCase):
    def test_every_cited_line_is_as_registered(self):
        self.assertEqual(M.check_source_lines(), [])
        self.assertEqual(sum(len(v) for v in M.SOURCE_LINES.values()), 163)
        self.assertLessEqual(set(M.SOURCE_LINES), set(M.sources()))

    def test_a_changed_line_is_reported_and_stops_every_mode(self):
        keep = copy.deepcopy(M.SOURCE_LINES)
        try:
            M.SOURCE_LINES["r520_cross_document_linkage"][1230] = "exact_signal = (p_ex2 < 0.01)"
            bad = M.check_source_lines()
            self.assertEqual(len(bad), 1)
            self.assertIn("r520_cross_document_linkage:1230", bad[0])
            with self.assertRaises(SystemExit) as e:
                M.gates(False)
            self.assertIn("a cited source line is not as registered", str(e.exception))
            M.SOURCE_LINES["r520_cross_document_linkage"][99999] = "x"
            self.assertEqual(len(M.check_source_lines()), 2)
        finally:
            M.SOURCE_LINES.clear()
            M.SOURCE_LINES.update(keep)


class Registration(unittest.TestCase):
    def test_the_registrations_table_readings_and_notes_are_the_scripts(self):
        text = REGISTRATION.read_text(encoding="utf-8").replace("\r\n", "\n")
        table = M.registered_table()
        self.assertEqual(len(table), 30)
        for line in table:
            self.assertIn("\n" + line + "\n", text, line[:40])
        flat = " ".join(text.split())
        self.assertIn(f"z = {M.BAND_Z:g}", flat)
        readings, notes = flat.split("How each claim is read against R712:")[1].split("Notes to the claims")
        notes = notes.split("## C13, C10, C11: the notation words")[0]
        for cid, how in M.READING.items():
            self.assertIn(f"- {cid}: {' '.join(how.split())} ", readings, cid)
        for cid, note in M.NOTES.items():
            self.assertIn(f"- {cid}: {note} ", notes, cid)
        self.assertEqual(len(re.findall(r"- C\d\d: ", notes)), len(M.NOTES))
        self.assertEqual(len(re.findall(r"- C\d\d: ", readings.split("The source lines behind")[0])), 30)
        for cid, (unmet, _why) in M.UNMET_IS.items():
            self.assertIn(f"the claim is {unmet}, not FAILS", flat, cid)
        self.assertIn("FLAT_WITHIN_POWER to HOLDS, DIFFERENCE_CONFOUNDED to FAILS, NOT_DECIDABLE and INSTRUMENT_FAIL "
                      "to NOT_DECIDED", flat)
        self.assertIn("A-DU and A-TA-I-*301-WA-JA", flat)
        self.assertEqual(M.C20_FLAGGED, ("A-DU", "A-TA-I-*301-WA-JA"))
        self.assertIn(f"{sum(len(v) for v in M.SOURCE_LINES.values())} lines of the source scripts", flat)
        self.assertIn("within 3 * sqrt(2 * p * (1 - p) / 2000) + 0.0005", flat)
        self.assertIn(f"at most {M.JOINT_ALL} Monte Carlo p values", flat)
        self.assertIn(f"more than {M.JOINT_CAP} matter", flat)
        for s in M.STATUSES:
            self.assertIn(s, flat)
        for v in ("SYNOPSIS_REVISED", "SYNOPSIS_UNVERIFIED_IN_PART", "SYNOPSIS_HOLDS"):
            self.assertIn(f"**{v}**", flat)
        control = M.controls()
        for cid in M.CONTROL_OF:
            self.assertIn(f"{cid} {control[cid]['status']}", flat, cid)

    def test_the_table_follows_the_constants(self):
        keep = copy.deepcopy(M.TOLERANCE)
        try:
            before = M.registered_table()
            M.TOLERANCE["C06"]["C"] = 0.5
            after = M.registered_table()
            self.assertEqual([i for i in range(30) if before[i] != after[i]], [5])
            self.assertIn("C (tolerance 0.5)", after[5])
        finally:
            M.TOLERANCE.clear()
            M.TOLERANCE.update(keep)
        self.assertIn("unmet: NOT_DECIDED", M.registered_table()[19])
        self.assertEqual(sum("unmet: FAILS" in x for x in M.registered_table()), 28)


class Committed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = M.committed_readings()

    def test_every_claim_is_read_and_meets_its_criterion_clear_of_its_lines(self):
        self.assertEqual(sorted(self.c), [c for c in M.CLAIM_IDS if c != "C16"])
        for cid, r in self.c.items():
            self.assertEqual(r["problems"], [], cid)
            self.assertFalse(any(v is None for v in r["q"].values()), cid)
            self.assertTrue(M.rule_consistent(r), cid)
            self.assertEqual(failed(r), [], cid)
            self.assertTrue(M.met(cid, r["q"], r["q"]), cid)
            t = M.trials(cid, r, r["q"])
            self.assertFalse(t["on_the_line"], cid)
            self.assertEqual(t["joint"]["met"], t["joint"]["combinations"], cid)
            for x in t["singles"]:
                self.assertEqual(x["met_at_low_printed_high"], [True, True, True], (cid, x["name"]))
        self.assertEqual(sorted(M.gates(False)), sorted(self.c))

    def test_the_quantities_that_this_round_defines(self):
        q = {cid: dict(r["q"]) for cid, r in self.c.items()}
        self.assertEqual(q["C05"], {"point": 61.5, "lo": 40.7, "verdict": "FRAGILE / SMALL-N (wide CI)"})
        self.assertEqual(self.c["C05"]["ps"], {"ci_lo": 40.7407, "ci_hi": 80.7692})
        self.assertEqual(q["C06"], {"C": 1.0, "verdict": "ROBUST-IN-VALUE but SMALL-N"})
        self.assertEqual(self.c["C06"]["ps"], {"C": 1.0})
        self.assertEqual(self.c["C06"]["info"], {"concordant": 77, "discordant": 0})
        self.assertEqual(q["C07"]["verdict"], "ROBUST (tight CI, far above the C=0.5 random-order null)")
        self.assertEqual(self.c["C07"]["ps"], {"ci_lo": 0.9842, "ci_hi": 0.9975})     # (b), the cluster bootstrap
        self.assertTrue(q["C08"]["verdict"].startswith("ROBUST (jackknife gap CI entirely positive"))
        self.assertEqual(self.c["C08"]["ps"], {"gap_lo": 0.5082})
        self.assertEqual(q["C09"], {"Q": 0.21, "verdict": "FRAGILE/WIDE"})
        self.assertEqual(self.c["C09"]["ps"], {"ci_lo": 0.039, "ci_hi": 0.4669})
        for cid in ("C05", "C06", "C07", "C08", "C09"):
            self.assertEqual(self.c[cid]["mc"], {}, cid)                              # no Monte Carlo p is tried
            self.assertEqual(M.r489_verdict(cid, self.c[cid]["ps"]), q[cid]["verdict"], cid)
        self.assertEqual(self.c["C10"]["info"]["counts"], {"read": 81, "function": 925, "opaque": 231})
        self.assertEqual(q["C10"]["types"], 1237.0)
        self.assertAlmostEqual(q["C10"]["read"], 100 * 81 / 1237)
        self.assertAlmostEqual(q["C10"]["func"], 100 * 925 / 1237)
        self.assertAlmostEqual(q["C10"]["opaque"], 100 * 231 / 1237)
        self.assertEqual(self.c["C11"]["info"]["counts"], {"read": 570, "function": 2446, "opaque": 575})
        self.assertEqual(q["C11"]["tokens"], 3591.0)
        self.assertAlmostEqual(q["C11"]["func"], 100 * 2446 / 3591)
        self.assertEqual(q["C12"], {"share": 85.8, "read_signs_pct": 41.2})
        self.assertEqual(self.c["C12"]["info"], {"signs": 291, "read_signs": 120})
        self.assertEqual(q["C13"]["residue"], 210.0)
        self.assertAlmostEqual(q["C13"]["residue_pct"], 100 * 210 / 5266)
        self.assertEqual(self.c["C13"]["info"]["printed_by_r572"], {"residue": 210, "residue_pct": 3.99})
        self.assertAlmostEqual(q["C14"]["ceiling_types_pct"], 100 * (1237 - 192) / 1237)
        self.assertAlmostEqual(q["C14"]["ceiling_tokens_pct"], 100 * (3591 - 215) / 3591)
        self.assertEqual(q["C17"], {"m0": 0.751, "m1": 0.807, "cert_p": 0.9064})
        self.assertEqual(q["C20"], {"t1": "ZERO", "new_flagged": "(none)", "flagged_count": 2.0})
        self.assertEqual(tuple(self.c["C20"]["info"]["flagged"]), M.C20_FLAGGED)
        self.assertEqual(len(self.c["C20"]["info"]["t3_rows"]), 30)
        self.assertEqual(len(self.c["C20"]["ps"]), 8)
        self.assertEqual(q["C21"], {"label": "LARGELY NULL"})
        self.assertEqual(self.c["C21"]["ps"], {"p_ex2": 0.0906, "p_br": 0.956})
        self.assertEqual(self.c["C21"]["units"], {"p_ex2": 5e-05, "p_br": 0.0005})
        self.assertEqual(q["C24"], {"s1_obs": 2.0, "s1_p": 0.6702, "s2_obs": 3.0, "s2_p": 0.4023})
        self.assertEqual(q["C27"], {"status": "PINNED", "best_value": "1/8"})
        self.assertTrue(self.c["C27"]["info"]["J_is_the_sources_anchor"])
        self.assertEqual(q["C28"], {"label": "MUSTER-PARADIGM CATEGORY HEAD"})
        self.assertEqual(self.c["C28"]["ps"], {"H1": 0.01375, "H1_what": 0.1002, "H2": 0.00487, "H3c": 0.007,
                                               "H4": 0.0045, "H5": 0.00025})
        self.assertEqual(q["C29"], {"label": "QUANTIFIED VESSEL-IDEOGRAM-CLASS HEAD"})
        self.assertEqual(self.c["C29"]["ps"], {"H1": 0.10922, "H1_what": 0.3284, "H2": 0.1189, "H3": 0.00025,
                                               "H3c": 0.004, "H4": 0.08502})
        self.assertEqual(self.c["C29"]["info"]["fractions"], 0)
        self.assertEqual(set(q["C30"].values()), {"PASS(non-person volume)"})
        self.assertEqual(self.c["C30"]["ps"], {"KU": 0.0005, "KA": 0.0005, "RO": 0.0005, "ZE": 0.0005})
        self.assertEqual(len(self.c["C19"]["ps"]), 18)
        self.assertEqual(self.c["C19"]["ps"]["height NULL-1 p_hi"], 0.1009)

    def test_the_quantities_kept_are_r712s(self):
        """Where R712's quantity is kept, the value read from the committed file is the one in R712's report."""
        rows = {r["id"]: r for r in json.loads(M.R712_REPORT.read_text(encoding="utf-8"))["rows"]}
        kept = {"C01": None, "C02": None, "C03": None, "C04": None, "C15": None, "C17": None, "C18": None,
                "C19": None, "C22": None, "C23": None, "C25": None, "C26": None, "C05": ("point", "lo"),
                "C07": ("C", "lo"), "C08": ("gap", "lo"), "C09": ("Q",)}
        for cid, names in kept.items():
            for k, v in rows[cid]["committed"].items():
                if names is None or k in names:
                    self.assertEqual(self.c[cid]["q"][k], v, (cid, k))

    def test_the_monte_carlo_p_values_and_their_replicates(self):
        mc = {cid: dict(r["mc"]) for cid, r in self.c.items() if r["mc"]}
        self.assertEqual(sorted(mc), ["C01", "C17", "C19", "C20", "C21", "C23", "C24", "C28", "C29", "C30"])
        self.assertEqual(mc["C01"], {"p": 20000})
        self.assertEqual(mc["C17"], {"cert_p": 3000})
        self.assertEqual(set(mc["C19"].values()), {2000})
        self.assertEqual(set(mc["C20"].values()), {20000})
        self.assertEqual(mc["C21"], {"p_ex2": 5000, "p_br": 2000})
        self.assertEqual(mc["C23"], {"p": 2000})
        self.assertEqual(mc["C24"], {"s1_p": 2000, "s2_p": 2000})
        self.assertEqual(mc["C28"], {k: 4000 for k in ("H1", "H1_what", "H3c", "H4", "H5")})   # H2 is analytic
        self.assertEqual(mc["C29"], {k: 4000 for k in ("H1", "H1_what", "H3", "H3c")})          # H2, H4 analytic
        self.assertEqual(set(mc["C30"].values()), {2000})
        # the p values that are tried together: all where a claim has at most six, else those that matter
        self.assertEqual(M.matters(self.c["C28"]), ["H1", "H1_what", "H3c", "H4", "H5"])
        self.assertEqual(M.matters(self.c["C30"]), ["KU", "KA", "RO", "ZE"])
        self.assertEqual(M.matters(self.c["C19"]), [])
        self.assertEqual(M.matters(self.c["C20"]), [])
        self.assertEqual((M.JOINT_ALL, M.JOINT_CAP), (6, 10))


class OtherOutcomes(unittest.TestCase):
    """Each reader on a text of another outcome, made from the committed text by replacing lines."""

    def test_c17_a_block_that_is_not_testable_gives_no_p(self):
        text = text_of("C17")
        old = ("     within-site cross-doc pairs:    8  identical 0.500\n"
               "     cross-site            pairs:   64  identical 0.547\n"
               "     DELTA(within - cross) = -0.047   null +0.066 +/- 0.143\n"
               "     p(localism, within>cross) = 0.9064   p(two-sided) = 0.8034\n")
        other = swap(text, old, "     NON-TESTABLE: within-site cross-doc pairs=0, cross-site pairs=64\n")
        r = M.read_claim("C17", other)
        self.assertIsNone(r["q"]["cert_p"])
        self.assertIn("NON-TESTABLE", " ".join(r["problems"]))
        self.assertEqual(status("C17", r)["status"], "NOT_COMPUTABLE")
        # R712's own pattern takes the next block's p there
        got = re.search(M.claim_of("C17")["q"]["cert_p"][0], other, re.M)
        self.assertIsNotNone(got)
        self.assertNotEqual(got.group(1), "0.9064")
        row = status("C17", M.read_claim("C17", swap(text, CERT_P, "p(localism, within>cross) = 0.0560")))
        self.assertEqual((row["status"], alone(row)), ("ON_THE_LINE", ["cert_p"]))

    def test_c21_the_other_branch_and_a_broken_line(self):
        text = text_of("C21")
        wrapped = swap(text, C21_HEAD, "VERDICT: LARGELY NULL at the strict\n  transaction level -- the only robust")
        self.assertEqual(M.read_claim("C21", wrapped)["q"], {"label": "LARGELY NULL"})
        self.assertEqual(status("C21", M.read_claim("C21", wrapped))["status"], "HOLDS")
        partial = swap(text, C21_HEAD, C21_PARTIAL)
        r = M.read_claim("C21", partial)
        self.assertEqual(r["q"], {"label": "PARTIAL"})
        self.assertFalse(M.rule_consistent(r))                       # the p values still say LARGELY NULL
        self.assertEqual(status("C21", r)["status"], "NOT_COMPUTABLE")
        r = M.read_claim("C21", swap(partial, "9.06e-02", "3.06e-02"))
        self.assertTrue(M.rule_consistent(r))
        row = status("C21", r)
        self.assertEqual((row["status"], row["labels_changed"]), ("FAILS", ["label"]))
        r = M.read_claim("C21", swap(text, "one-sided p (obs >= null) = 0.956", "one-sided p (obs >= null) = 0.052"))
        row = status("C21", r)                                        # LARGELY NULL, with p_br at its line
        self.assertEqual((row["status"], alone(row)), ("ON_THE_LINE", ["p_br"]))
        # a p printed at the line: PARTIAL with 5.00e-02 is consistent through half a printed unit, and on the line
        r = M.read_claim("C21", swap(partial, "9.06e-02", "5.00e-02"))
        self.assertTrue(M.rule_consistent(r))
        self.assertEqual(status("C21", r)["status"], "ON_THE_LINE")
        r = M.read_claim("C21", swap(partial, "9.06e-02", "5.02e-02"))      # and not through four of them
        self.assertFalse(M.rule_consistent(r))

    def test_c27_a_row_that_is_not_pinned(self):
        text = text_of("C27")
        pinned = "U+10744      3     2     1/8       1/8       2       PINNED"
        r = M.read_claim("C27", swap(text, pinned, "U+10744      3     2     --        1/8       0       UNDETERMINED"))
        self.assertEqual(r["q"], {"status": "UNDETERMINED", "best_value": "--"})
        row = status("C27", r)
        self.assertEqual((row["status"], row["labels_changed"]), ("FAILS", ["status", "best_value"]))
        r = M.read_claim("C27", swap(text, pinned, "U+10744      1     1     1/8       1/8       1       PINNED(N=1)"))
        row = status("C27", r)
        self.assertEqual((r["q"]["status"], row["status"], row["labels_changed"]), ("PINNED(N=1)", "FAILS", ["status"]))
        r = M.read_claim("C27", swap(text, pinned, "U+10744      3     2     1/4       1/8       2       PINNED"))
        self.assertEqual(status("C27", r)["labels_changed"], ["best_value"])     # the editor's column is not read
        self.assertEqual(status("C27", M.read_claim("C27", swap(text, pinned, "")))["status"], "NOT_COMPUTABLE")

    def c28_text(self, raw: dict, words: dict, verdict: str, what: str = "0.1002") -> str:
        text = text_of("C28")
        adj = M.bh_adjust(raw)
        old_rows = {"H1": "    H1    0.01375    0.01375    YES", "H2": "    H2    0.00487    0.00812    YES",
                    "H3c": "    H3c   0.00700    0.00875    YES", "H4": "    H4    0.00450    0.00812    YES",
                    "H5": "    H5    0.00025    0.00125    YES"}
        for k, old in old_rows.items():
            new = "    %-5s %-10.5f %-10.5f %s" % (k, raw[k], adj[k], "YES" if adj[k] <= 0.05 else "no")
            text = swap(text, old, new)
        text = swap(text, "  p_rejWHO  = 0.0137   p_rejWHAT = 0.1002 ",
                    f"  p_rejWHO  = {raw['H1']:.4f}   p_rejWHAT = {what} ")
        text = swap(text, "Per-test: H1=PASS(BH-ok) ; H2=PASS(BH-ok) ; H3c=PASS(BH-ok) ; H4=PASS(BH-ok) ; "
                          "H5=PASS(BH-ok)",
                    "Per-test: " + " ; ".join(f"{k}={words[k]}" for k in ("H1", "H2", "H3c", "H4", "H5")))
        return swap(text, "VERDICT: the *309-family is a MUSTER-PARADIGM CATEGORY HEAD --", verdict)

    def test_c28_the_other_branch(self):
        text = text_of("C28")
        head = "VERDICT: the *309-family is a MUSTER-PARADIGM CATEGORY HEAD --"
        not_met = "VERDICT: the registered adjudication rule was NOT met (see per-test"
        r = M.read_claim("C28", swap(text, head, not_met))
        self.assertEqual(r["q"], {"label": "RULE NOT MET"})
        self.assertFalse(M.rule_consistent(r))                       # the p values still give the head
        self.assertEqual(status("C28", r)["status"], "NOT_COMPUTABLE")
        raw = {"H1": 0.01375, "H2": 0.00487, "H3c": 0.007, "H4": 0.0045, "H5": 0.2}
        words = {"H1": "PASS(BH-ok)", "H2": "PASS(BH-ok)", "H3c": "PASS(BH-ok)", "H4": "PASS(BH-ok)", "H5": "FAIL"}
        r = M.read_claim("C28", self.c28_text(raw, words, not_met))
        self.assertEqual(r["problems"], [])
        self.assertTrue(M.rule_consistent(r), r["checks"])
        row = status("C28", r)
        self.assertEqual((row["status"], row["labels_changed"]), ("FAILS", ["label"]))
        # the per-test line against the rule: H5 said to pass where its p does not
        r = M.read_claim("C28", self.c28_text(raw, dict(words, H5="PASS(BH-ok)"), not_met))
        self.assertFalse(M.rule_consistent(r))
        # H5 at its line: the head as printed, the rule not met at the upper end of the interval
        raw = {"H1": 0.01375, "H2": 0.00487, "H3c": 0.007, "H4": 0.0045, "H5": 0.045}
        r = M.read_claim("C28", self.c28_text(raw, dict(words, H5="PASS(BH-ok)"), head))
        self.assertTrue(M.rule_consistent(r), r["checks"])
        row = status("C28", r)
        self.assertEqual((row["status"], alone(row)), ("ON_THE_LINE", ["H5"]))
        self.assertEqual(row["joint"]["combinations"], 3 ** 5)
        # p_rejWHAT at its line
        raw = {"H1": 0.01375, "H2": 0.00487, "H3c": 0.007, "H4": 0.0045, "H5": 0.00025}
        ok = dict(words, H5="PASS(BH-ok)")
        row = status("C28", M.read_claim("C28", self.c28_text(raw, ok, head, what="0.0600")))
        self.assertEqual((row["status"], alone(row)), ("ON_THE_LINE", ["H1_what"]))
        # H2 underpowered and H4 failing: neither counts, and the rule is not met though H5 and H1 count
        raw = {"H1": 0.01375, "H2": 0.00487, "H3c": 0.007, "H4": 0.2, "H5": 0.00025}
        r = M.read_claim("C28", self.c28_text(raw, dict(ok, H2="UNDERPOWERED", H4="FAIL"), not_met))
        self.assertEqual((r["q"], M.rule_consistent(r)), ({"label": "RULE NOT MET"}, True), r["checks"])
        # a table whose adjusted p values are not those of its raw p values, by one unit of the fourth decimal
        r = M.read_claim("C28", swap(text, "    H4    0.00450    0.00812    YES",
                                     "    H4    0.00450    0.00822    YES"))
        self.assertEqual(failed(r), ["the BH table's adjusted p values are those of its raw p values"])
        self.assertFalse(M.rule_consistent(r))
        # H1's line with another p_rejWHO than the table's raw p
        r = M.read_claim("C28", swap(text, "  p_rejWHO  = 0.0137 ", "  p_rejWHO  = 0.0147 "))
        self.assertEqual(failed(r), ["H1's raw p is p_rejWHO"])
        # a p that is not a number: no quantity
        r = M.read_claim("C28", swap(text, "    H3c   0.00700    0.00875    YES", "    H3c   nan        nan        no"))
        self.assertEqual(status("C28", r)["status"], "NOT_COMPUTABLE")

    def test_c29_the_three_branches(self):
        text = text_of("C29")
        head = "VERDICT: the *815-family is a QUANTIFIED VESSEL-IDEOGRAM-CLASS HEAD"
        anchor = "VERDICT: vessel-ideogram-class, pictorial anchor (r505-inherited);"
        not_met = "VERDICT: the registered adjudication rule was NOT met (see anchors and"
        r = M.read_claim("C29", swap(text, head, anchor))
        self.assertEqual(r["q"], {"label": "PICTORIAL ANCHOR ONLY"})
        self.assertFalse(M.rule_consistent(r))                       # H3 still passes: the rule gives the head
        low = swap(swap(swap(swap(text, head, anchor), "HIGH = True ;", "HIGH = False ;"),
                        "H3=PASS(BH-ok)", "H3=FAIL"),
                   "    H3    0.00025    0.00125    PASS           YES",
                   "    H3    0.00025    0.00125    FAIL           no")
        r = M.read_claim("C29", low)
        self.assertTrue(M.rule_consistent(r), r["checks"])
        row = status("C29", r)
        self.assertEqual((row["status"], row["labels_changed"]), ("FAILS", ["label"]))
        for a in ("A1", "A2"):                              # either anchor failing: the rule is not met
            r = M.read_claim("C29", swap(swap(text, head, not_met), f"{a}=CONFIRMED", f"{a}=FAILED"))
            self.assertEqual(r["q"], {"label": "RULE NOT MET"}, a)
            self.assertTrue(M.rule_consistent(r), (a, r["checks"]))
        r = M.read_claim("C29", swap(text, "A3=CONFIRMED", "A3=FAILED"))    # A3 is not in the rule
        self.assertTrue(M.rule_consistent(r), r["checks"])
        self.assertEqual(status("C29", r)["status"], "HOLDS")
        r = M.read_claim("C29", swap(swap(text, head, not_met), "family: k=0 fractions", "family: k=1 fractions"))
        self.assertTrue(M.rule_consistent(r), r["checks"])
        self.assertEqual(r["info"]["fractions"], 1)
        r = M.read_claim("C29", swap(text, "family: k=0 fractions", "family: k=1 fractions"))
        self.assertFalse(M.rule_consistent(r))                       # a fraction, and the head printed
        r = M.read_claim("C29", swap(text, "H3=PASS(BH-ok)", "H3=PASS"))
        self.assertFalse(M.rule_consistent(r))
        r = M.read_claim("C29", swap(text, "two-sided perm p = 0.0002", "two-sided perm p = 0.0012"))
        self.assertEqual(failed(r), ["H3's raw p is the permutation p of its line"])
        r = M.read_claim("C29", swap(text, "  p_rejWHO  = 0.1092 ", "  p_rejWHO  = 0.1192 "))
        self.assertEqual(failed(r), ["H1's raw p is p_rejWHO"])
        r = M.read_claim("C29", swap(text, "    H3c   0.00400    0.01000    PASS           YES",
                                     "    H3c   0.00400    0.01100    PASS           YES"))
        self.assertFalse(M.rule_consistent(r))
        # the contradiction of H1 at its line: p_rejWHAT 0.0550 with p_rejWHO above 0.05
        row = status("C29", M.read_claim("C29", swap(text, "p_rejWHAT = 0.3284", "p_rejWHAT = 0.0550")))
        self.assertEqual((row["status"], alone(row)), ("ON_THE_LINE", ["H1_what"]))

    def test_c30_a_tag_that_fails(self):
        text = text_of("C30")
        r = M.read_claim("C30", swap(text, KU, "VERDICT H3 (KU): FAIL (p=0.0600 at m=1)"))
        self.assertEqual(r["q"]["KU"], "FAIL")
        self.assertTrue(M.rule_consistent(r))
        row = status("C30", r)
        self.assertEqual((row["status"], row["labels_changed"]), ("ON_THE_LINE", ["KU"]))   # 0.06 of 2,000 replicates
        r = M.read_claim("C30", swap(text, KU, "VERDICT H3 (KU): FAIL (p=0.2000 at m=1)"))
        row = status("C30", r)
        self.assertEqual((row["status"], row["labels_changed"]), ("FAILS", ["KU"]))
        r = M.read_claim("C30", swap(text, KU, "VERDICT H3 (KU): FAIL (p=0.0005 at m=1)"))
        self.assertFalse(M.rule_consistent(r))
        self.assertEqual(status("C30", r)["status"], "NOT_COMPUTABLE")
        r = M.read_claim("C30", swap(text, KU, "VERDICT H3 (KU): PASS(non-person volume) (p=0.0500 at m=1)"))
        self.assertTrue(M.rule_consistent(r))
        self.assertEqual(status("C30", r)["status"], "ON_THE_LINE")
        # two tags just past the line: neither alone puts the claim on the line, the two together do
        two = swap(swap(text, KU, "VERDICT H3 (KU): FAIL (p=0.0520 at m=1)"), RO,
                   "VERDICT H5 (RO): FAIL (p=0.0520 at m=1)")
        row = status("C30", M.read_claim("C30", two))
        self.assertEqual((row["status"], alone(row)), ("ON_THE_LINE", []))
        self.assertEqual((row["joint"]["tried"], row["joint"]["combinations"], row["joint"]["met"]),
                         (["KU", "KA", "RO", "ZE"], 81, 9))        # KU and RO at their lower ends, 3 * 3
        # one of the two clear of the line: the claim fails whatever the other does
        clear = swap(two, "VERDICT H5 (RO): FAIL (p=0.0520 at m=1)", "VERDICT H5 (RO): FAIL (p=0.2000 at m=1)")
        row = status("C30", M.read_claim("C30", clear))
        self.assertEqual((row["status"], row["joint"]["met"]), ("FAILS", 0))

    def third(self, obs: str, p: str, verdict: str = CONC, listed: bool = True) -> str:
        """r522's text with NI as a third opener: its row of T3's table, and its line in the list of the flagged."""
        t = swap(text_of("C20"), NI, f"  'NI'                        76    60    {obs}    0.152    {p}  {verdict}")
        return swap(t, ADU, ADU + f"   'NI'                     obs_frac={obs} null=0.152 p={p}\n") if listed else t

    def test_c20_what_the_prose_has_not_read(self):
        text = text_of("C20")
        hits = swap(text, "RESULT: ZERO LinA tokens of any LinB temporal-lexeme shape.  No me-no,",
                    "RESULT: shape hit(s) above -- inspect; treat as NON-equation unless they")
        r = M.read_claim("C20", hits)
        self.assertEqual(r["q"]["t1"], "HITS")
        row = status("C20", r)
        self.assertEqual((row["status"], row["why"]), ("NOT_DECIDED", M.UNMET_IS["C20"][1]))
        r = M.read_claim("C20", self.third("0.790", "0.0000"))       # a third opener flagged
        self.assertEqual(dict(r["q"]), {"t1": "ZERO", "new_flagged": "NI", "flagged_count": 3.0})
        self.assertTrue(M.rule_consistent(r), r["checks"])
        self.assertEqual(status("C20", r)["status"], "NOT_DECIDED")
        self.assertEqual(status("C20", M.read_claim("C20", self.third("0.790", "0.0020")))["status"], "NOT_DECIDED")
        row = status("C20", M.read_claim("C20", self.third("0.790", "0.0095")))     # flagged, its p at the line
        self.assertEqual((row["status"], alone(row), row["joint"]["tried"]), ("ON_THE_LINE", ["T3 NI"], ["T3 NI"]))
        # the row alone, without the list: the list is not the table's
        self.assertFalse(M.rule_consistent(M.read_claim("C20", self.third("0.790", "0.0000", listed=False))))
        # the list has it and the rule flags it, but the table's own verdict says otherwise: not the table's list
        self.assertFalse(M.rule_consistent(M.read_claim("C20", self.third("0.790", "0.0000", "at/near null"))))
        # one of the two openers no longer flagged: fewer, none new
        one = swap(text, ADU, "")
        one = re.sub(r"(  'A-DU'\s+\d+\s+\d+\s+0\.700\s+0\.132\s+)0\.0000  CONCENTRATED \(inspect interpretation\)",
                     r"\g<1>0.4000  at/near null", one)
        r = M.read_claim("C20", one)
        self.assertEqual(dict(r["q"]), {"t1": "ZERO", "new_flagged": "(none)", "flagged_count": 1.0})
        self.assertTrue(M.rule_consistent(r), r["checks"])
        row = status("C20", r)
        self.assertEqual((row["status"], row["moved"]), ("HOLDS_MOVED", ["flagged_count"]))
        # no opener flagged at all
        none = swap(one, "   'A-TA-I-*301-WA-JA'      obs_frac=1.000 null=0.296 p=0.0000\n", "   (none)\n")
        none = swap(none, "  'A-TA-I-*301-WA-JA'         11    11    1.000    0.296    0.0000  " + CONC,
                    "  'A-TA-I-*301-WA-JA'         11    11    1.000    0.296    0.4000  at/near null")
        r = M.read_claim("C20", none)
        self.assertEqual(dict(r["q"]), {"t1": "ZERO", "new_flagged": "(none)", "flagged_count": 0.0})
        self.assertTrue(M.rule_consistent(r), r["checks"])
        # an artifact is never flagged, whatever its p; a table without rows is no table
        self.assertNotIn("T3 VIN", M.read_claim("C20", text)["ps"])
        gone = re.sub(r"(?m)^  ('.*?'|\".*?\")\s+\d+\s+\d+\s+[0-9.]+\s+[0-9.]+\s+[0-9.]+  .*\n", "", text)
        self.assertEqual(status("C20", M.read_claim("C20", gone))["status"], "NOT_COMPUTABLE")

    def test_c20_the_effect_and_its_line(self):
        """A token is flagged with p below 0.01 and an observed fraction at least 0.30 above the null's (0.152)."""
        text = text_of("C20")
        self.assertTrue(M.rule_consistent(M.read_claim("C20", self.third("0.472", "0.0000"))))     # 0.320 above
        self.assertFalse(M.rule_consistent(M.read_claim("C20", self.third("0.442", "0.0000"))))    # 0.290: no effect
        r = M.read_claim("C20", self.third("0.442", "0.0000", "at/near null", listed=False))
        self.assertTrue(M.rule_consistent(r))
        self.assertEqual(status("C20", r)["status"], "HOLDS")
        # printed as 0.300 exactly: the printed verdict tells, either way; 0.299 and 0.301 are not in doubt
        self.assertTrue(M.rule_consistent(M.read_claim("C20", self.third("0.452", "0.0000"))))
        self.assertTrue(M.rule_consistent(M.read_claim("C20", self.third("0.452", "0.0000", "at/near null", False))))
        self.assertFalse(M.rule_consistent(M.read_claim("C20", self.third("0.451", "0.0000"))))
        self.assertFalse(M.rule_consistent(M.read_claim("C20", self.third("0.453", "0.0000", "at/near null", False))))
        # a token with the effect and a p at the line: not flagged as printed, flagged at the lower end
        r = M.read_claim("C20", self.third("0.790", "0.0105", "at/near null", listed=False))
        self.assertTrue(M.rule_consistent(r))
        row = status("C20", r)
        self.assertEqual((row["status"], alone(row)), ("ON_THE_LINE", ["T3 NI"]))
        # without the effect the same p decides nothing
        row = status("C20", M.read_claim("C20", swap(text, NI, NI.replace("0.9478", "0.0105"))))
        self.assertEqual((row["status"], row["joint"]["tried"]), ("HOLDS", []))
        self.assertEqual((M.C20_EFFECT, M.C20_ALPHA, M.C20_N), (0.30, 0.01, 20000))

    def test_c19_a_test_that_leaves_the_band(self):
        text = text_of("C19")
        row_old = ("identity  NULL-1: obs=0.2760 null=0.2695+-0.0067 z=+0.97 p_hi=0.1769 p_lo=0.8336 -> "
                   "NULL (within chance band)")
        row_new = ("identity  NULL-1: obs=0.2760 null=0.2695+-0.0067 z=+0.97 p_hi=0.0005 p_lo=0.8336 -> "
                   "EXCESS (harmony-like)")
        head_old = ("V identity match (v1==v2)         : NULL-1 NULL (within chance band); NULL-2 NULL (within chance "
                    "band); NULL-3 NULL (within chance band)")
        head_new = head_old.replace("NULL-1 NULL (within chance band)", "NULL-1 EXCESS (harmony-like)")
        r = M.read_claim("C19", swap(text, row_old, row_new))
        self.assertFalse(M.rule_consistent(r))                       # the row alone: not the headline's label
        mislabelled = row_old.replace("-> NULL (within chance band)", "-> EXCESS (harmony-like)")
        r = M.read_claim("C19", swap(text, row_old, mislabelled))
        self.assertFalse(M.rule_consistent(r))                       # the row's own label is not the headline's
        r = M.read_claim("C19", swap(swap(text, row_old, row_new), head_old, head_new))
        self.assertTrue(M.rule_consistent(r), r["checks"])
        row = status("C19", r)
        self.assertEqual((row["status"], row["labels_changed"]), ("FAILS", ["identity"]))
        r = M.read_claim("C19", swap(text, row_old, row_old.replace("p_hi=0.1769", "p_hi=0.0120")))
        row = status("C19", r)                                        # NULL as printed, EXCESS at the lower end
        self.assertEqual((row["status"], alone(row)), ("ON_THE_LINE", ["identity NULL-1 p_hi"]))
        self.assertEqual((row["joint"]["tried"], row["joint"]["combinations"]), (["identity NULL-1 p_hi"], 3))
        r = M.read_claim("C19", swap(text, row_old, row_old.replace("p_lo=0.8336", "p_lo=0.0005")))
        self.assertFalse(M.rule_consistent(r))                       # a deficit by the rule, NULL printed
        # a p printed at the line: 20 of 2,001 prints 0.0100 and is below 0.01; half a printed unit allows it
        at_line = swap(swap(text, row_old, row_new.replace("p_hi=0.0005", "p_hi=0.0100")), head_old, head_new)
        r = M.read_claim("C19", at_line)
        self.assertTrue(M.rule_consistent(r))
        self.assertEqual(status("C19", r)["status"], "ON_THE_LINE")
        past = swap(swap(text, row_old, row_new.replace("p_hi=0.0005", "p_hi=0.0102")), head_old, head_new)
        self.assertFalse(M.rule_consistent(M.read_claim("C19", past)))      # two units past the line: not allowed
        r = M.read_claim("C19", swap(text, row_old, ""))
        self.assertIn("8 rows", " ".join(r["problems"]))
        r = M.read_claim("C19", swap(text, row_old, row_old.replace("obs=0.2760", "obs=nan")))
        self.assertEqual(status("C19", r)["status"], "NOT_COMPUTABLE")       # a test without data

    def test_r489_the_computed_lines_are_read_and_the_summarys_literals_are_not(self):
        text = text_of("C06")
        summary = swap(text, "1.000 [no inversions]", "0.500 [no inversions]")
        self.assertEqual(M.read_claim("C06", summary)["q"]["C"], 1.0)
        literal = swap(text, "ROBUST-VALUE / SMALL-N", "SOMETHING ELSE")
        self.assertEqual(M.read_claim("C06", literal)["q"], M.read_claim("C06", text)["q"])
        self.assertEqual(sorted(M.r489_sections(text)), [1, 2, 3, 4, 5, 6])
        self.assertEqual(M.verdict_category("A / B: c -- d"), "A / B")
        self.assertEqual(M.verdict_category("A/B -- c: d"), "A/B")
        self.assertEqual(M.verdict_category("  A   (b, c)  "), "A (b, c)")

    def test_r489_target_2_one_inversion(self):
        """The criterion (C >= 0.95) is met at 0.987 and C is within its tolerance; the verdict's line is 0.999."""
        text = text_of("C06")
        r = M.read_claim("C06", swap(text, C06_C, ">>> C = 0.9870"))
        self.assertFalse(M.rule_consistent(r))                       # the verdict of no inversion, with one
        self.assertEqual(status("C06", r)["status"], "NOT_COMPUTABLE")
        r = M.read_claim("C06", swap(swap(text, C06_C, ">>> C = 0.9870"), C06_V, C06_OTHER))
        self.assertEqual(dict(r["q"]), {"C": 0.987, "verdict": "MODERATE/see CI"})
        self.assertTrue(M.rule_consistent(r))
        row = status("C06", r)
        self.assertEqual((row["status"], row["labels_changed"], row["moved"]), ("FAILS", ["verdict"], []))
        self.assertTrue(M.holds("C06", r["q"]))
        self.assertEqual(M.read_claim("C06", swap(text, C06_C, ">>> C = 0.8000"))["q"]["C"], 0.8)
        # C printed 0.9990 with the other verdict: 0.99895 prints so; half a printed unit allows it
        at_line = swap(swap(text, C06_C, ">>> C = 0.9990"), C06_V, C06_OTHER)
        self.assertTrue(M.rule_consistent(M.read_claim("C06", at_line)))
        self.assertTrue(M.rule_consistent(M.read_claim("C06", swap(text, C06_C, ">>> C = 0.9990"))))
        self.assertFalse(M.rule_consistent(M.read_claim("C06", swap(at_line, "0.9990", "0.9992"))))
        r = M.read_claim("C06", swap(text, C06_C, ">>> C = nan"))
        self.assertEqual(status("C06", r)["status"], "NOT_COMPUTABLE")
        # one unit below the line with the verdict of the line: 0.9989 is at most 0.99895, so it cannot be
        self.assertFalse(M.rule_consistent(M.read_claim("C06", swap(text, C06_C, ">>> C = 0.9989"))))

    def test_r489_targets_1_and_3_the_bootstrap_intervals(self):
        text = text_of("C05")
        ci1, v1 = "point=61.5385%  95% CI [40.7407, 80.7692]%", "    VERDICT: FRAGILE / SMALL-N (wide CI)"
        fragile = "FRAGILE / SMALL-N (wide CI)"
        for lo, hi, verdict in ((50.0, 60.0, "ROBUST"), (46.0, 63.9, "ROBUST"), (46.0, 64.0, "MODERATE"),
                                (45.0, 60.0, "MODERATE"), (40.0, 69.9, "MODERATE"), (40.0, 70.0, fragile)):
            t = swap(swap(text, ci1, f"point=61.5385%  95% CI [{lo:.4f}, {hi:.4f}]%"), v1, f"    VERDICT: {verdict}")
            r = M.read_claim("C05", t)
            self.assertEqual((r["problems"], r["ps"], r["q"]["verdict"], M.rule_consistent(r)),
                             ([], {"ci_lo": lo, "ci_hi": hi}, verdict, True), (lo, hi))
        r = M.read_claim("C05", swap(text, v1, "    VERDICT: MODERATE"))
        self.assertFalse(M.rule_consistent(r))                       # an interval of 40 points is FRAGILE
        self.assertEqual(status("C05", r)["status"], "NOT_COMPUTABLE")
        t = swap(swap(text, ci1, "point=61.5385%  95% CI [45.0000, 65.0000]%"), v1, "    VERDICT: MODERATE")
        row = status("C05", M.read_claim("C05", t))                  # a narrower interval: the label changes
        self.assertEqual((row["status"], row["labels_changed"]), ("FAILS", ["verdict"]))
        degenerate = swap(swap(text, ci1, "point=61.5385%  [DEGENERATE: all 5000 resamples identical = 61.5385%]"),
                          v1, "    VERDICT: ROBUST")
        r = M.read_claim("C05", degenerate)
        self.assertEqual((r["ps"], r["info"]["degenerate_bootstrap"], M.rule_consistent(r)),
                         ({"ci_lo": 61.5385, "ci_hi": 61.5385}, True, True))
        # target 3: the cluster bootstrap's interval, not the first one
        ci3 = "point=0.9919  95% CI [0.9842, 0.9975]"
        robust, ish = "ROBUST (tight CI, far above the C=0.5 random-order null)", "ROBUST-ish/MODERATE (lower bound " \
                                                                                 "well above 0.5)"
        v3 = "      VERDICT: " + robust
        for lo, hi, verdict in ((0.96, 0.99, robust), (0.95, 0.99, ish), (0.951, 0.9999, robust), (0.92, 0.99, ish),
                                (0.90, 0.99, "MODERATE"), (0.951, 1.011, ish)):
            t = swap(swap(text, ci3, f"point=0.9919  95% CI [{lo:.4f}, {hi:.4f}]"), v3, f"      VERDICT: {verdict}")
            r = M.read_claim("C07", t)
            self.assertEqual((r["problems"], r["ps"], r["q"]["verdict"], M.rule_consistent(r)),
                             ([], {"ci_lo": lo, "ci_hi": hi}, verdict, True), (lo, hi))
        first = swap(text, "point=0.9919  95% CI [0.9843, 0.9974]", "point=0.9919  95% CI [0.5000, 0.9974]")
        self.assertEqual(M.read_claim("C07", first)["ps"], {"ci_lo": 0.9842, "ci_hi": 0.9975})
        # a bound printed at its line: 0.95004 prints 0.9500 and is above 0.95: half a printed unit upward allows it
        at_line = swap(text, ci3, "point=0.9919  95% CI [0.9500, 0.9900]")
        self.assertTrue(M.rule_consistent(M.read_claim("C07", at_line)))
        # one unit below the line cannot be: 0.9499 is at most 0.94995
        below = swap(text, ci3, "point=0.9919  95% CI [0.9498, 0.9900]")
        self.assertFalse(M.rule_consistent(M.read_claim("C07", below)))
        # one unit above the line with the verdict below it: 0.9501 is at least 0.95005, so it cannot be
        above = swap(swap(text, ci3, "point=0.9919  95% CI [0.9501, 0.9900]"), v3, "      VERDICT: " + ish)
        self.assertFalse(M.rule_consistent(M.read_claim("C07", above)))

    def test_r489_targets_5_and_6(self):
        text = text_of("C08")
        ci5, v5 = "gap SE=0.0447, ~95% CI [0.5082, 0.6835].", "    VERDICT: ROBUST (jackknife gap CI entirely positive"
        committed = M.read_claim("C08", text)["q"]["verdict"]
        moderate, fragile = "MODERATE (gap positive throughout but smaller)", "FRAGILE (gap CI approaches 0)"
        for lo, verdict in ((0.4001, None), (0.4, moderate), (0.1001, moderate), (0.1, fragile), (-0.05, fragile)):
            t = swap(text, ci5, f"gap SE=0.0447, ~95% CI [{lo:.4f}, 0.6835].")
            if verdict:
                t = swap(t, v5, f"    VERDICT: {verdict}\n    was (jackknife gap CI entirely positive")
            r = M.read_claim("C08", t)
            self.assertEqual((r["problems"], r["ps"], M.rule_consistent(r)), ([], {"gap_lo": lo}, True), lo)
            self.assertEqual(r["q"]["verdict"], verdict or committed, lo)
        r = M.read_claim("C08", swap(text, ci5, "gap SE=0.0447, ~95% CI [0.3000, 0.6835]."))
        self.assertFalse(M.rule_consistent(r))                       # ROBUST printed, the bound at 0.3
        at_line = swap(text, ci5, "gap SE=0.0447, ~95% CI [0.4000, 0.6835].")       # 0.40004 prints so: ROBUST
        self.assertTrue(M.rule_consistent(M.read_claim("C08", at_line)))
        below = swap(text, ci5, "gap SE=0.0447, ~95% CI [0.3998, 0.6835].")          # two units below: cannot be
        self.assertFalse(M.rule_consistent(M.read_claim("C08", below)))
        ci6, v6 = "point=0.2060  95% CI [0.0390, 0.4669]", "    VERDICT (Q): FRAGILE/WIDE -- "
        for lo, hi, verdict in ((0.15, 0.27, "MODERATE"), (0.10, 0.22, "MODERATE"), (0.15, 0.2701, "FRAGILE/WIDE"),
                                (0.0999, 0.15, "FRAGILE/WIDE"), (-0.05, 0.05, "FRAGILE/WIDE")):
            t = swap(text, ci6, f"point=0.2060  95% CI [{lo:.4f}, {hi:.4f}]")
            t = swap(t, v6, f"    VERDICT (Q): {verdict} -- ")
            r = M.read_claim("C09", t)
            self.assertEqual((r["problems"], r["ps"], r["q"]["verdict"], M.rule_consistent(r)),
                             ([], {"ci_lo": lo, "ci_hi": hi}, verdict, True), (lo, hi))
        r = M.read_claim("C09", swap(text, v6, "    VERDICT (Q): MODERATE -- "))
        self.assertEqual(r["q"]["verdict"], "MODERATE")
        self.assertFalse(M.rule_consistent(r))
        edges = swap(text, "phi(GRA,OLE): point=0.306  95% CI [0.176, 0.425]",
                     "phi(GRA,OLE): point=0.306  95% CI [0.900, 0.950]")
        self.assertEqual(M.read_claim("C09", edges)["ps"], {"ci_lo": 0.039, "ci_hi": 0.4669})

    def test_r572_counts_over_their_own_sum(self):
        text = text_of("C10")
        other = swap(text, TYPE_ROW, "  TYPE           1237         85 ( 6.9%)         626 (50.6%)       243 (19.6%)")
        r = M.read_claim("C10", other)
        self.assertEqual(r["q"]["types"], 954.0)
        self.assertAlmostEqual(r["q"]["read"], 100 * 85 / 954)
        self.assertAlmostEqual(r["q"]["func"], 100 * 626 / 954)
        row = status("C10", r)
        self.assertEqual(row["status"], "HOLDS_MOVED")               # over 1237 R712 reads 50.6 and fails
        self.assertEqual(row["moved"], ["types", "read", "func", "opaque"])
        r14 = M.read_claim("C14", other)
        self.assertAlmostEqual(r14["q"]["ceiling_types_pct"], 100 * (954 - 192) / 954)
        r = M.read_claim("C12", swap(text, SHARE, SHARE.replace("85.8%", "79.0%")))
        self.assertEqual(r["q"]["share"], 79.0)
        self.assertEqual(status("C12", r)["status"], "FAILS")
        literal = swap(text, "READ signs carry 85.8% of occ\n", "READ signs carry 11.1% of occ\n")
        self.assertEqual(M.read_claim("C12", literal)["q"], M.read_claim("C12", text)["q"])
        empty = swap(text, TYPE_ROW, "  TYPE           1237          0 ( 0.0%)           0 ( 0.0%)         0 ( 0.0%)")
        self.assertEqual(status("C10", M.read_claim("C10", empty))["status"], "NOT_COMPUTABLE")

    def test_c13_the_corpus_own_core_where_r572s_gates_fail(self):
        """On another corpus R572's two gates print FAIL with the counts that they got: those are the corpus's own
        stream and core. The baseline's 228 and 3,591 + 1,675 stand in the same lines and are not read."""
        text = text_of("C13")
        other = swap(text, STREAM, STREAM.replace("[PASS]", "[FAIL]") + "   <<< got 2991/1665/9")
        other = swap(other, CORE, CORE.replace("[PASS]", "[FAIL]") + "   <<< got 250/222")
        other = swap(other, MOVED, MOVED.replace("18 of", "8 of"))
        r = M.read_claim("C13", other)
        self.assertEqual(r["problems"], [])
        self.assertEqual(r["q"]["residue"], 242.0)                   # 250 - 8, not 228 - 8 and not the printed 210
        self.assertAlmostEqual(r["q"]["residue_pct"], 100 * 242 / 4656)
        self.assertEqual({k: r["info"][k] for k in ("core_tokens", "core_types", "oo_moved", "everything_written")},
                         {"core_tokens": 250, "core_types": 222, "oo_moved": 8, "everything_written": 4656})
        row = status("C13", r)
        self.assertEqual((row["status"], row["why"]), ("FAILS", "criterion not met"))
        one = M.read_claim("C13", swap(text, MOVED, MOVED.replace("18 of", "8 of")))
        self.assertEqual(one["q"]["residue"], 220.0)                 # the gates passing: 228 - 8
        self.assertEqual(one["info"]["printed_by_r572"]["residue"], 210)

    def test_a_line_that_stands_twice_or_not_at_all_is_a_problem(self):
        text = text_of("C12")
        line = "  " + SHARE + "\n"
        r = M.read_claim("C12", swap(text, line, line + line))
        self.assertIn("matches 2 time(s), 1 registered", " ".join(r["problems"]))
        self.assertEqual(status("C12", r)["status"], "NOT_COMPUTABLE")
        r = M.read_claim("C12", swap(text, line, ""))
        self.assertIn("matches 0 time(s)", " ".join(r["problems"]))
        t2 = text_of("C02")
        r = M.read_claim("C02", swap(t2, "[BY-TABLET split; RAW slot sequences]", "[BY-TABLET split; OTHER]"))
        self.assertIn("C02: the first block is not the RAW by-tablet block", r["problems"])
        self.assertEqual(M.read_claim("C02", t2)["problems"], [])
        t26 = text_of("C26")
        self.assertEqual(M.read_claim("C26", t26)["problems"], [])
        r = M.read_claim("C26", t26.replace("non-HT observed", "elsewhere observed"))
        self.assertEqual(r["problems"], ["C26: the first match is not the Haghia Triada side"])
        self.assertEqual(status("C26", r)["status"], "NOT_COMPUTABLE")
        # a reader that stops on a text gives a reading with a problem, not an error
        self.assertEqual(M.safe_read("C12", text)["q"], M.read_claim("C12", text)["q"])
        keep = M.READERS["C12"]
        try:
            M.READERS["C12"] = lambda text: 1 / 0
            r = M.safe_read("C12", text)
        finally:
            M.READERS["C12"] = keep
        self.assertEqual((dict(r["q"]), r["problems"]),
                         ({}, ["C12: the reader stopped (ZeroDivisionError: division by zero)"]))

        def stops(text):
            raise ValueError("a\n   b")
        try:
            M.READERS["C12"] = stops
            self.assertEqual(M.safe_read("C12", text)["problems"], ["C12: the reader stopped (ValueError: a b)"])
        finally:
            M.READERS["C12"] = keep
        self.assertEqual(status("C12", r)["status"], "NOT_COMPUTABLE")


class Rules(unittest.TestCase):
    def test_the_labels(self):
        self.assertEqual(M.c19_label(0.0099, 0.5), "EXCESS (harmony-like)")
        self.assertEqual(M.c19_label(0.01, 0.5), "NULL (within chance band)")           # strictly below 0.01
        self.assertEqual(M.c19_label(0.5, 0.0099), "DEFICIT (dissimilation-like)")
        self.assertEqual(M.c19_label(0.5, 0.01), "NULL (within chance band)")
        self.assertEqual(M.c19_label(0.005, 0.005), "EXCESS (harmony-like)")            # the excess is looked at first
        self.assertEqual(M.c21_label(0.0499, 0.9), "PARTIAL")
        self.assertEqual(M.c21_label(0.9, 0.0499), "PARTIAL")
        self.assertEqual(M.c21_label(0.05, 0.05), "LARGELY NULL")                       # strictly below 0.05
        self.assertEqual(M.c30_label(0.05), "PASS(non-person volume)")                  # at or below 0.05
        self.assertEqual(M.c30_label(0.0501), "FAIL")
        self.assertEqual((M.C19_ALPHA, M.C21_ALPHA, M.C30_ALPHA), (0.01, 0.05, 0.05))

    def test_r489s_rules_at_their_lines(self):
        v = M.r489_verdict
        self.assertEqual(v("C06", {"C": 0.999}), "ROBUST-IN-VALUE but SMALL-N")         # at or above 0.999
        self.assertEqual(v("C06", {"C": 0.9989}), "MODERATE/see CI")
        self.assertEqual(v("C08", {"gap_lo": 0.4}), "MODERATE (gap positive throughout but smaller)")    # above 0.4
        self.assertEqual(v("C08", {"gap_lo": 0.1}), "FRAGILE (gap CI approaches 0)")                     # above 0.1
        self.assertEqual(v("C05", {"ci_lo": 45.0, "ci_hi": 50.0}), "MODERATE")          # lo above 45, width below 18
        self.assertEqual(v("C05", {"ci_lo": 45.5, "ci_hi": 63.5}), "MODERATE")
        self.assertEqual(v("C05", {"ci_lo": 45.5, "ci_hi": 63.25}), "ROBUST")
        self.assertEqual(v("C05", {"ci_lo": 10.0, "ci_hi": 40.0}), "FRAGILE / SMALL-N (wide CI)")    # width below 30
        self.assertEqual(v("C07", {"ci_lo": 0.95, "ci_hi": 0.96}), "ROBUST-ish/MODERATE (lower bound well above 0.5)")
        self.assertEqual(v("C07", {"ci_lo": 0.9, "ci_hi": 0.91}), "MODERATE")
        self.assertEqual(v("C09", {"ci_lo": 0.125, "ci_hi": 0.25}), "FRAGILE/WIDE")     # width above 0.12
        self.assertEqual(v("C09", {"ci_lo": 0.125, "ci_hi": 0.24}), "MODERATE")
        self.assertEqual(0.62 - 0.5, 0.12)                                              # a width of exactly 0.12
        self.assertEqual(v("C09", {"ci_lo": 0.5, "ci_hi": 0.62}), "MODERATE")
        self.assertEqual(v("C09", {"ci_lo": 0.10, "ci_hi": 0.15}), "MODERATE")          # lo below 0.10
        self.assertEqual(v("C09", {"ci_lo": 0.0999, "ci_hi": 0.11}), "FRAGILE/WIDE")

    def test_the_bh_adjustment_counted_by_hand(self):
        # three p values: 0.01 (rank 1), 0.03 (rank 2), 0.04 (rank 3): 0.04; min(0.04, 0.045) = 0.04; min(0.04, 0.03)
        adj = M.bh_adjust({"a": 0.01, "b": 0.04, "c": 0.03})
        self.assertAlmostEqual(adj["b"], 0.04)
        self.assertAlmostEqual(adj["c"], 0.04)
        self.assertAlmostEqual(adj["a"], 0.03)
        self.assertEqual(M.bh_adjust({"a": 0.9}), {"a": 0.9})
        self.assertEqual(M.bh_adjust({"a": 0.6, "b": 0.6}), {"a": 0.6, "b": 0.6})       # capped at the largest
        # r564's committed table, to its five decimals
        adj = M.bh_adjust({"H1": 0.01375, "H2": 0.00487, "H3c": 0.007, "H4": 0.0045, "H5": 0.00025})
        self.assertEqual({k: round(v, 5) for k, v in adj.items()},
                         {"H1": 0.01375, "H2": 0.00812, "H3c": 0.00875, "H4": 0.00812, "H5": 0.00125})

    def test_r564s_rule_in_every_branch(self):
        base = {"H1": 0.001, "H1_what": 0.5, "H2": 0.001, "H3c": 0.001, "H4": 0.001, "H5": 0.001}
        head, no = M.C28_LABELS
        self.assertEqual(M.c28_rule(base, "PASS")["label"], head)
        self.assertEqual(M.c28_rule(dict(base, H1_what=0.05), "PASS")["label"], no)     # H1 needs p_rejWHAT > 0.05
        self.assertEqual(M.c28_rule(dict(base, H1=0.06), "PASS")["label"], no)
        self.assertEqual(M.c28_rule(dict(base, H5=0.06), "PASS")["label"], no)
        self.assertEqual(M.c28_rule(dict(base, H4=0.06), "PASS")["label"], head)        # H2 alone is enough
        self.assertEqual(M.c28_rule(dict(base, H4=0.06), "UNDERPOWERED")["label"], no)  # neither H2 nor H4
        self.assertEqual(M.c28_rule(base, "UNDERPOWERED")["label"], head)               # H4 alone is enough
        self.assertEqual(M.c28_rule(base, "FAIL")["label"], head)
        # at the lines: a p of exactly 0.05 passes, and survives where its adjusted p is exactly 0.05 (the largest)
        for k in ("H1", "H4", "H5"):
            got = M.c28_rule(dict(base, **{k: 0.05}), "FAIL")
            self.assertEqual((got["adjusted"][k], got["ok"][k], got["label"]), (0.05, True, head), k)
        # BH. Five p values close together: the smallest, 0.04 * 5 / 1 = 0.2 by its own rank, takes the smallest
        # adjusted value of the ranks above it, 0.048 * 5 / 5: every test survives
        five = {"H1": 0.045, "H1_what": 0.5, "H2": 0.046, "H3c": 0.047, "H4": 0.048, "H5": 0.04}
        got = M.c28_rule(five, "PASS")
        self.assertAlmostEqual(got["adjusted"]["H5"], 0.048)
        self.assertEqual(got["label"], head)
        # Two small and three large: rank 2 gives 0.045 * 5 / 2 = 0.1125, rank 1 min(0.2, 0.1125): H5 and H1 pass
        # their own line at 0.05 and not the adjusted one
        five = {"H1": 0.045, "H1_what": 0.5, "H2": 0.9, "H3c": 0.9, "H4": 0.9, "H5": 0.04}
        got = M.c28_rule(five, "FAIL")
        self.assertAlmostEqual(got["adjusted"]["H5"], 0.1125)
        self.assertAlmostEqual(got["adjusted"]["H1"], 0.1125)
        self.assertEqual(got["ok"], {"H1": False, "H2": False, "H4": False, "H5": False})
        self.assertEqual(got["label"], no)

    def test_r565s_rule_in_every_branch(self):
        base = {"H1": 0.5, "H1_what": 0.5, "H2": 0.5, "H3": 0.001, "H3c": 0.5, "H4": 0.5}
        rule, head = M.c29_rule, "QUANTIFIED VESSEL-IDEOGRAM-CLASS HEAD"
        self.assertEqual(rule(base, True, True, True, 0)["label"], head)
        self.assertEqual(rule(base, True, True, False, 0)["label"], "PICTORIAL ANCHOR ONLY")     # H3 not high
        self.assertEqual(rule(dict(base, H3=0.06), True, True, True, 0)["label"], "PICTORIAL ANCHOR ONLY")
        self.assertEqual(rule(dict(base, H3=0.02), True, True, True, 0)["label"], "PICTORIAL ANCHOR ONLY")   # BH: 0.1
        self.assertAlmostEqual(rule(dict(base, H3=0.02), True, True, True, 0)["adjusted"]["H3"], 0.1)
        # at the lines: an adjusted p of exactly 0.05 survives (0.01 * 5), a raw p of exactly 0.05 passes
        self.assertEqual(rule(dict(base, H3=0.01), True, True, True, 0)["adjusted"]["H3"], 0.05)
        self.assertEqual(rule(dict(base, H3=0.01), True, True, True, 0)["label"], head)
        small = {"H1": 0.01, "H1_what": 0.5, "H2": 0.01, "H3": 0.05, "H3c": 0.01, "H4": 0.01}
        got = rule(small, True, True, True, 0)
        self.assertEqual((got["adjusted"]["H3"], got["label"]), (0.05, head))
        self.assertEqual(rule(base, False, True, True, 0)["label"], "RULE NOT MET")
        self.assertEqual(rule(base, True, False, True, 0)["label"], "RULE NOT MET")
        self.assertEqual(rule(base, True, True, True, 1)["label"], "RULE NOT MET")               # a fraction
        contra = dict(base, H1_what=0.05, H1=0.06)                                              # the contradiction
        self.assertEqual(rule(contra, True, True, True, 0)["label"], "RULE NOT MET")
        self.assertEqual(rule(dict(contra, H1=0.05), True, True, True, 0)["label"], head)       # p_rejWHO not above
        self.assertEqual(rule(dict(contra, H1_what=0.0501), True, True, True, 0)["label"], head)
        self.assertEqual(sorted(M.C29_LABELS.values()), ["PICTORIAL ANCHOR ONLY", head, "RULE NOT MET"])

    def test_the_wilson_interval_is_its_definition(self):
        """Each end is a proportion from which the printed p lies exactly three of its own standard errors."""
        for p, n in ((0.0005, 2000), (0.012, 2000), (0.05, 4000), (0.2949, 3000), (0.956, 2000), (0.5, 20000)):
            lo, hi = M.wilson(p, n)
            self.assertLess(lo, p)
            self.assertGreater(hi, p)
            self.assertAlmostEqual((p - lo) / math.sqrt(lo * (1 - lo) / n), 3.0, places=9)
            self.assertAlmostEqual((hi - p) / math.sqrt(hi * (1 - hi) / n), 3.0, places=9)
        lo, hi = M.wilson(0.0, 20000)
        self.assertEqual(lo, 0.0)
        self.assertAlmostEqual(hi, 9 / 20009)
        lo, hi = M.wilson(1.0, 2000)
        self.assertEqual(hi, 1.0)
        self.assertAlmostEqual(lo, 2000 / 2009)
        self.assertEqual(M.BAND_Z, 3.0)
        # a line lies within the interval of a p exactly when the p lies within three standard errors of the line
        for p in (0.0030, 0.0034, 0.0166, 0.0168, 0.02):
            lo, hi = M.wilson(p, 2000)
            self.assertEqual(lo <= 0.01 <= hi, abs(p - 0.01) <= 3 * math.sqrt(0.01 * 0.99 / 2000), p)

    def test_an_errors_text_on_one_line(self):
        self.assertEqual(M.last_line("Traceback\n  File x\nIndexError: boom\n\n"), "IndexError: boom")
        self.assertEqual(M.last_line("ValueError: a\n     second line of it \n"), "second line of it")
        self.assertEqual((M.fmt(None), M.fmt("x"), M.fmt(3), M.fmt(1237.0), M.fmt(0.04584770761461927), M.fmt(5e-05)),
                         ("?", "x", "3", "1237", "0.04585", "5e-05"))
        self.assertEqual((M.last_line(""), M.last_line(None), M.last_line(" \n ")), ("(no text)",) * 3)
        self.assertEqual(len(M.last_line("x" * 500)), 200)
        self.assertEqual(M.brief("a\n  b\tc"), "a b c")
        got = M.brief("RuntimeError: " + "x" * 400 + " AssertionError: (1, 2)")
        self.assertEqual((len(got), got[:14], got[-23:], got[60:65]),
                         (300, "RuntimeError: ", " AssertionError: (1, 2)", " ... "))
        self.assertEqual(len(M.brief("y" * 300)), 300)
        self.assertNotIn(" ... ", M.brief("y" * 300))

    def test_half_a_printed_unit(self):
        self.assertAlmostEqual(M.half_unit("0.956"), 0.0005)
        self.assertAlmostEqual(M.half_unit("9.06e-02"), 0.00005)
        self.assertAlmostEqual(M.half_unit("0.0000"), 0.00005)
        self.assertAlmostEqual(M.half_unit("5"), 0.5)
        self.assertAlmostEqual(M.half_unit("1.5E+01"), 0.5)

    def test_the_corners_of_a_notation_reading(self):
        counts = {"read": 85, "function": 626, "opaque": 243}
        c = M.notation_corners("C10", counts, 71)
        self.assertEqual((c["set_aside"], c["worst"]["types"], c["best"]["types"]), (71, 883.0, 883.0))
        self.assertAlmostEqual(c["worst"]["read"], 100 * 85 / 883)           # none out of READ
        self.assertAlmostEqual(c["worst"]["func"], 100 * (626 - 71) / 883)   # all out of FUNCTION
        self.assertAlmostEqual(c["worst"]["opaque"], 100 * 243 / 883)
        self.assertAlmostEqual(c["best"]["read"], 100 * (85 - 71) / 883)     # all out of READ
        self.assertAlmostEqual(c["best"]["func"], 100 * 626 / 883)
        zero = M.notation_corners("C10", counts, 0)
        self.assertEqual(zero["worst"], zero["best"])
        self.assertAlmostEqual(zero["worst"]["read"], 100 * 85 / 954)
        big = M.notation_corners("C10", counts, 100)             # more than READ has: the rest out of OPAQUE
        self.assertAlmostEqual(big["best"]["read"], 0.0)
        self.assertAlmostEqual(big["best"]["opaque"], 100 * (243 - 15) / 854)
        self.assertAlmostEqual(big["worst"]["read"], 100 * 85 / 854)
        t = M.notation_corners("C11", {"read": 564, "function": 2025, "opaque": 402}, 71)
        self.assertEqual(list(t["worst"]), ["tokens", "read", "func", "opaque"])
        self.assertAlmostEqual(t["worst"]["func"], 100 * (2025 - 71) / 2920)
        self.assertIsNone(M.notation_corners("C10", {"read": 1, "function": 1, "opaque": 1}, 3)["worst"])
        # every assignment of the tiers lies between the corners
        rng = random.Random(7)
        for _ in range(200):
            a = rng.randint(0, 60)
            b = rng.randint(0, 71 - a)
            read, func = 100 * (85 - a) / 883, 100 * (626 - b) / 883
            self.assertTrue(c["best"]["read"] <= read <= c["worst"]["read"])
            self.assertTrue(c["worst"]["func"] <= func <= c["best"]["func"])


def fake(cid: str, q: dict, ps: dict = None, mc: dict = None, **kw) -> dict:
    """A made-up reading of a claim whose p values enter its criterion alone."""
    return M.reading(dict(q), ps=ps, mc=mc, at=(lambda changes: dict(changes)) if ps else None, **kw)


def made(ps: dict, rule) -> dict:
    """A made-up reading with one label that `rule` gives from the p values."""
    return M.reading({"label": rule(ps)}, ps=dict(ps), mc={k: 2000 for k in ps},
                     at=lambda changes: {"label": rule({**ps, **changes})}, units={k: 5e-5 for k in ps})


class Evaluate(unittest.TestCase):
    def c15(self, v):
        return fake("C15", {"formula_pct": v})

    def c23(self, p, j=0.0165):
        return fake("C23", {"J": j, "p": p}, ps={"p": p}, mc={"p": 2000})

    def test_holds_moved_fails(self):
        com = self.c15(95.5)
        self.assertEqual(M.tolerance_of("C15", "formula_pct"), 1.0)
        self.assertEqual(M.evaluate("C15", com, com, self.c15(95.5))["status"], "HOLDS")
        self.assertEqual(M.evaluate("C15", com, com, self.c15(94.5))["status"], "HOLDS")          # at the tolerance
        row = M.evaluate("C15", com, com, self.c15(94.3))
        self.assertEqual((row["status"], row["moved"]), ("HOLDS_MOVED", ["formula_pct"]))
        row = M.evaluate("C15", com, com, self.c15(89.9))
        self.assertEqual((row["status"], row["why"]), ("FAILS", "criterion not met"))
        self.assertEqual(row["responded"], {"formula_pct": True})

    def test_not_computable(self):
        com = self.c15(95.5)
        error = "Traceback ...\n  File x\nIndexError: list index out of range\n"
        row = M.evaluate("C15", com, com, None, run_error=error)
        self.assertEqual((row["status"], row["why"]),
                         ("NOT_COMPUTABLE", "the source's run failed: IndexError: list index out of range"))
        self.assertEqual(M.evaluate("C15", com, com, None)["why"], "the source's run left no results text")
        self.assertIsNone(row["current"])
        cur = self.c15(95.5)
        cur["problems"].append("C15.formula_pct: the pattern matches 0 time(s), 1 registered")
        self.assertEqual(M.evaluate("C15", com, com, cur)["status"], "NOT_COMPUTABLE")
        self.assertEqual(M.evaluate("C15", com, com, self.c15(None))["status"], "NOT_COMPUTABLE")
        with self.assertRaises(SystemExit):
            M.evaluate("C15", cur, com, com)                          # a committed file that cannot be read stops

    def test_not_reproduced(self):
        com = self.c15(95.5)
        row = M.evaluate("C15", com, self.c15(95.4), self.c15(95.5))
        self.assertEqual(row["status"], "NOT_REPRODUCED")
        self.assertIn("formula_pct", row["why"])
        self.assertEqual(M.evaluate("C15", com, None, self.c15(95.5))["status"], "NOT_REPRODUCED")
        self.assertEqual(M.evaluate("C15", com, self.c15(95.4), None)["status"], "NOT_REPRODUCED")  # decided first
        c21 = M.read_claim("C21", text_of("C21"))

        def with_ps(**ps):
            r = M.read_claim("C21", text_of("C21"))
            r["ps"].update(ps)
            return r
        # the hash-order p: within 3 * sqrt(2 * 0.956 * 0.044 / 2000) + 0.0005 = 0.01996 of the committed 0.956
        self.assertEqual(M.not_reproduced("C21", c21, with_ps(p_br=0.953)), [])
        self.assertEqual(M.not_reproduced("C21", c21, with_ps(p_br=0.975)), [])
        self.assertEqual(M.not_reproduced("C21", c21, with_ps(p_br=0.937)), [])
        self.assertEqual(M.not_reproduced("C21", c21, with_ps(p_br=0.977)), ["p_br"])
        self.assertEqual(M.not_reproduced("C21", c21, with_ps(p_br=0.935)), ["p_br"])
        self.assertEqual(M.not_reproduced("C21", c21, with_ps(p_ex2=0.0907)), ["p_ex2"])  # every other p exactly
        self.assertEqual(M.MC_REPRODUCTION, {("C21", "p_br"): 2000})
        info = M.read_claim("C21", text_of("C21"))
        info["info"]["bridges_observed"] = 30
        self.assertEqual(M.not_reproduced("C21", c21, info), ["bridges_observed"])

    def test_on_the_line(self):
        com = self.c23(0.0005)
        self.assertEqual(M.evaluate("C23", com, com, self.c23(0.0005))["status"], "HOLDS")
        row = M.evaluate("C23", com, com, self.c23(0.012))            # unmet as printed, met at the lower end
        self.assertEqual(row["status"], "ON_THE_LINE")
        self.assertEqual(row["lines"][0]["met_at_low_printed_high"], [True, False, False])
        self.assertEqual(row["joint"], {"tried": ["p"], "combinations": 3, "met": 1, "uncounted": False})
        self.assertEqual(row["why"], "met in 1 of the 3 combinations of ['p'] (each at the lower end of its interval, "
                                     "as printed, or at the upper end)")
        row = M.evaluate("C23", com, com, self.c23(0.008))            # met as printed, unmet at the upper end
        self.assertEqual(row["status"], "ON_THE_LINE")
        self.assertEqual(row["lines"][0]["met_at_low_printed_high"], [True, True, False])
        row = M.evaluate("C23", com, com, self.c23(0.03))             # clear of the line: fails
        self.assertEqual(row["status"], "FAILS")
        self.assertEqual(row["lines"][0]["met_at_low_printed_high"], [False, False, False])
        row = M.evaluate("C23", com, com, self.c23(0.003))            # clear of the line on the other side
        self.assertEqual(row["status"], "HOLDS")
        # a p at its line decides nothing where the claim fails on another quantity in every combination
        row = M.evaluate("C23", com, com, self.c23(0.012, j=0.2))
        self.assertEqual((row["status"], row["joint"]["met"]), ("FAILS", 0))
        # a rule that does not give what is printed is decided before the line
        cur = self.c23(0.012)
        cur["checks"].append(["made up", False])
        self.assertEqual(M.evaluate("C23", com, com, cur)["status"], "NOT_COMPUTABLE")
        for p in (1.5, -0.5):                               # a number read as a p that is none: no quantity
            row = M.evaluate("C23", com, com, self.c23(p))
            self.assertEqual((row["status"], row["why"]),
                             ("NOT_COMPUTABLE", "a Monte Carlo p is read that does not lie between 0 and 1: ['p']"))

    def test_the_p_values_that_are_tried_together(self):
        """A claim with more than six Monte Carlo p values: those that matter are found, also one that matters only
        once another stands at an end of its interval; with more than ten the claim is on the line uncounted."""
        names = [f"p{i}" for i in range(12)]

        def rule(p):                        # A where p0 is below 0.05, else B where p1 is, else C: p0 masks p1
            return "A" if p["p0"] < 0.05 else "B" if p["p1"] < 0.05 else "C"
        ps = dict({k: 0.5 for k in names}, p0=0.045, p1=0.045)
        r = made(ps, rule)
        self.assertEqual(M.matters(r), ["p0", "p1"])
        t = M.trials("C21", r, {"label": "C"})
        self.assertEqual((t["joint"]["tried"], t["joint"]["combinations"], t["joint"]["met"]), (["p0", "p1"], 9, 1))
        self.assertTrue(t["on_the_line"])
        self.assertEqual([x["met_at_low_printed_high"] for x in t["singles"][:2]], [[False] * 3, [False] * 3])
        self.assertFalse(M.trials("C21", r, {"label": "D"})["on_the_line"])               # met in none
        self.assertEqual(M.matters(made(dict(ps, p1=0.5), rule)), ["p0"])
        self.assertEqual(M.matters(made(dict(ps, p0=0.5), rule)), ["p1"])
        self.assertEqual(M.matters(made(dict(ps, p0=0.5, p1=0.5), rule)), [])
        # with six p values all are tried, whether they matter or not
        six = made({k: 0.5 for k in names[:6]}, lambda p: "A")
        self.assertEqual(M.matters(six), names[:6])
        self.assertEqual(M.trials("C21", six, {"label": "A"})["joint"]["combinations"], 729)

        def count(p):
            return str(sum(v < 0.05 for v in p.values()))
        # eleven at their lines: uncounted, on the line
        many = made(dict({k: 0.045 for k in names[:11]}, p11=0.5), count)
        j = M.trials("C21", many, {"label": "11"})
        self.assertEqual((len(j["joint"]["tried"]), j["joint"]["uncounted"], j["joint"]["combinations"]), (11, True, 0))
        self.assertTrue(j["on_the_line"])
        row = M.evaluate("C21", many, many, many)
        self.assertEqual((row["status"], row["why"]),
                         ("ON_THE_LINE", f"more than 10 Monte Carlo p values lie at their lines: {names[:11]}"))
        ten = made(dict({k: 0.045 for k in names[:10]}, p10=0.5, p11=0.5), count)
        j = M.trials("C21", ten, {"label": "10"})["joint"]
        self.assertEqual((len(j["tried"]), j["uncounted"], j["combinations"], j["met"]), (10, False, 3 ** 10, 2 ** 10))

    def test_the_verdict(self):
        self.assertEqual(M.verdict_of(["HOLDS", "HOLDS_MOVED"]), "SYNOPSIS_HOLDS")
        for s in M.UNVERIFIED:
            self.assertEqual(M.verdict_of(["HOLDS", s]), "SYNOPSIS_UNVERIFIED_IN_PART", s)
            self.assertEqual(M.verdict_of(["FAILS", s]), "SYNOPSIS_REVISED", s)
        self.assertEqual(M.verdict_of(["FAILS"]), "SYNOPSIS_REVISED")
        self.assertEqual(sorted(M.STATUSES), sorted(("HOLDS", "HOLDS_MOVED", "FAILS") + M.UNVERIFIED))

    def test_c13_two_readings(self):
        com = {"residue": 210.0, "residue_pct": 100 * 210 / 5266}

        def legacy(status, residue=242.0, pct=5.2):
            return {"status": status, "why": "w", "current": {"residue": residue, "residue_pct": pct},
                    "info": {"everything_written": 4656}}

        def notation(residue, pct, cap=242, allw=4656):
            return {"q": {"residue": residue, "residue_pct": pct},
                    "legacy_by_the_capture": {"residue": cap, "everything_written": allw}}
        got = M.c13_status(legacy("FAILS"), notation(171.0, 3.7), com)
        self.assertEqual((got["status"], got["legacy_status"], got["notation_status"]),
                         ("TURNS_ON_NOTATION", "FAILS", "HOLDS_MOVED"))
        got = M.c13_status(legacy("FAILS"), notation(240.0, 5.1), com)
        self.assertEqual((got["status"], got["notation_status"]), ("FAILS", "FAILS"))
        got = M.c13_status(legacy("HOLDS_MOVED", 225.0, 4.6), notation(212.0, 4.1, cap=225), com)
        self.assertEqual((got["status"], got["notation_status"]), ("HOLDS_MOVED", "HOLDS"))
        got = M.c13_status(legacy("HOLDS", 212.0, 4.1), notation(240.0, 5.05, cap=212), com)
        self.assertEqual(got["status"], "TURNS_ON_NOTATION")          # the other way round
        self.assertEqual(M.c13_status(legacy("FAILS"), notation(171.0, 3.7, cap=240), com)["status"],
                         "NOT_COMPUTABLE")                             # the capture is not the results text's
        self.assertEqual(M.c13_status(legacy("FAILS"), notation(171.0, 3.7, allw=4000), com)["status"],
                         "NOT_COMPUTABLE")
        for s in ("NOT_REPRODUCED", "NOT_COMPUTABLE"):
            self.assertEqual(M.c13_status(legacy(s), notation(171.0, 3.7), com), {"status": s, "why": "w"})

    def test_c10_and_c11_with_the_notation_bounded(self):
        def row(status, read=85):
            return {"status": status, "why": "w", "info": {"counts": {"read": read, "function": 626, "opaque": 243}}}

        def bounded(status, n, read=85):
            corners = M.notation_corners("C10", row("", read)["info"]["counts"], n)
            return M.notation_status("C10", row(status, read), corners)
        got = bounded("HOLDS_MOVED", 71)                     # 9.63% READ, 62.9% FUNCTION at the worst corner
        self.assertEqual((got["status"], got["met_at_the_worst_corner"], got["met_at_the_best_corner"]),
                         ("HOLDS_MOVED", True, True))
        got = bounded("HOLDS_MOVED", 105)                    # 85 of 849 is above 10%
        self.assertEqual((got["status"], got["met_at_the_worst_corner"], got["met_at_the_best_corner"]),
                         ("TURNS_ON_NOTATION", False, True))
        self.assertEqual(bounded("FAILS", 5, read=120)["status"], "FAILS")      # 115 of 984 at the best corner
        got = bounded("FAILS", 30, read=100)
        self.assertEqual((got["status"], got["met_at_the_best_corner"]), ("TURNS_ON_NOTATION", True))
        for s in ("NOT_REPRODUCED", "NOT_COMPUTABLE"):
            self.assertEqual(bounded(s, 71), {"status": s, "why": "w"})
        self.assertEqual(bounded("HOLDS", 954)["status"], "NOT_COMPUTABLE")      # as many as the universe holds
        self.assertEqual(bounded("FAILS", 2000)["status"], "NOT_COMPUTABLE")
        tokens = M.notation_corners("C11", {"read": 564, "function": 2025, "opaque": 402}, 71)
        got = M.notation_status("C11", {"status": "HOLDS_MOVED", "why": "w"}, tokens)
        self.assertEqual(got["status"], "HOLDS_MOVED")
        few = M.notation_corners("C11", {"read": 10, "function": 60, "opaque": 30}, 25)     # 35 of 75, or 60 of 75
        self.assertEqual(M.notation_status("C11", {"status": "HOLDS", "why": "w"}, few)["status"], "TURNS_ON_NOTATION")

    def test_c22_under_parser_l(self):
        def under(status, label="REJECTED"):
            return {"status_by_r733s_rule": status, "tests": {"H1": {"label": label}}}
        legacy = {"status": "FAILS", "why": "labels changed: ['H2', 'H4']", "id": "C22"}
        for s, want in (("HOLDS", "HOLDS"), ("FAILS", "FAILS"), ("UNDECIDED", "ON_THE_LINE")):
            row = M.c22_row(legacy, under("HOLDS"), under(s))
            self.assertEqual((row["status"], row["legacy_status"]), (want, "FAILS"), s)
            self.assertIn("R525's own parser: FAILS", row["why"])
        self.assertEqual(M.c22_row(legacy, under("FAILS"), under("HOLDS"))["status"], "NOT_REPRODUCED")
        self.assertEqual(M.c22_row(legacy, None, under("HOLDS"))["status"], "NOT_REPRODUCED")
        row = M.c22_row(legacy, under("HOLDS"), None, "GateFailure: G1")
        self.assertEqual((row["status"], row["why"]),
                         ("NOT_COMPUTABLE", "R525 under parser L could not be run: GateFailure: G1"))
        self.assertEqual(M.c22_row(dict(legacy, status="NOT_REPRODUCED"), under("HOLDS"), under("HOLDS"))["status"],
                         "NOT_REPRODUCED")
        self.assertEqual(legacy["status"], "FAILS")                   # the row given is not changed

    def test_c22_the_procedure_on_a_stand_in_for_r733(self):
        """c22_under_l with R733's functions replaced by a stand-in that records what is asked of it: parser L, the
        fresh seeds, R733's registered number of shuffles for every test, the calls over this round's band with
        those over R733's own beside, the cache."""
        log, wide = [], set()
        committed = {"H1": "REJECTED", "H2": "SUPPORTED", "H3": "UNDETERMINED", "H4": "UNDETERMINED"}

        class Stand:
            LABELLED = ("H1", "H2", "H4", "H3")
            OWN = {"nperm": {"H1": 20, "H2": 20, "H4": 20, "H3": 50}}
            FRESH = {"nperm": 1000, "seeds": {"H1": 11, "H2": 12, "H2_hoisted": 13, "H4": 14, "H3": 15}}
            COMMITTED_LABELS = committed
            CODE = {"r525": {"sha256": "c0de"}}
            SE_WIDTH = 2

            @staticmethod
            def guard_data(name, sha):
                log.append(("guard", name, sha))

            @staticmethod
            def load_r525(parser):
                log.append(("load", parser))
                return f"r525 under {parser}"

            @staticmethod
            def pools_of(mod, name, data):                  # a pool of another size for each test
                return {"H1": [1], "H2": [1, 2], "H4": [1, 2, 3], "H3": [1, 2, 3, 4]}

            @staticmethod
            def run_test(mod, t, pools, rng, nperm):
                log.append(("run", mod, t, nperm, rng.random()))
                return {"p": 0.5, "n_units": len(pools[t])}     # without its count: the row must record the count asked

            @staticmethod
            def label_of(t, res):
                return committed[t]

            @staticmethod
            def branch(t, res):
                return f"the branch of {t}"

            @staticmethod
            def calls(t, res):                              # a test of `wide`: two labels over three s.e., one over two
                log.append(("calls", t, Stand.SE_WIDTH))
                if t == "boom":
                    raise RuntimeError("made up")
                return ["REJECTED", "UNDETERMINED"] if (t in wide and Stand.SE_WIDTH >= 3) else [committed[t]]

            @staticmethod
            def c22_statuses(call_sets):
                return sorted({"HOLDS" if all(c == committed[t] for t, c in zip(call_sets, combo)) else "FAILS"
                               for combo in itertools.product(*call_sets.values())})

            @staticmethod
            def decided(statuses):
                return statuses[0] if len(statuses) == 1 else "UNDECIDED"
        keep_runs, keep_mod = M.RUNS_DIR, sys.modules.get("r733_for_r745")
        with tempfile.TemporaryDirectory() as d:
            try:
                M.RUNS_DIR = Path(d)
                sys.modules["r733_for_r745"] = Stand
                corpus = Path(d) / "corpus.json"
                corpus.write_text("{}", encoding="utf-8")
                got = M.c22_under_l("made_up", corpus)
                self.assertEqual(log[0], ("guard", "r745_made_up", M.sha256(corpus)))
                self.assertEqual(log[1], ("load", "L"))
                runs = [x for x in log if x[0] == "run"]
                self.assertEqual([(x[2], x[3]) for x in runs],      # R733's registered count, never R525's own
                                 [("H1", 1000), ("H2", 1000), ("H4", 1000), ("H3", 1000)])
                self.assertTrue(all(x[1] == "r525 under L" for x in runs))
                for x in runs:                              # each run from R733's fresh seed of its test
                    self.assertEqual(x[4], random.Random(Stand.FRESH["seeds"][x[2]]).random())
                self.assertEqual({t: (x["nperm"], x["seed"]) for t, x in got["tests"].items()},
                                 {"H1": (1000, 11), "H2": (1000, 12), "H4": (1000, 14), "H3": (1000, 15)})
                self.assertEqual((got["parser"], got["status_by_r733s_rule"], got["corpus_sha256"]),
                                 ("L", "HOLDS", M.sha256(corpus)))
                self.assertEqual((got["shuffles"], got["band_se"], got["r733s_band_se"]), (1000, 3.0, 2))
                self.assertEqual(got["units"], {"H1": 1, "H2": 2, "H4": 3, "H3": 4})       # each test's own pool
                self.assertEqual({t: (x["n_units"], x["branch"]) for t, x in got["tests"].items()},
                                 {"H1": (1, "the branch of H1"), "H2": (2, "the branch of H2"),
                                  "H4": (3, "the branch of H4"), "H3": (4, "the branch of H3")})
                # each test's calls over this round's band first, then over R733's own; R733's width is put back
                self.assertEqual([x[1:] for x in log if x[0] == "calls"],
                                 [(t, w) for t in ("H1", "H2", "H4", "H3") for w in (3.0, 2)])
                self.assertEqual(Stand.SE_WIDTH, 2)
                for t, x in got["tests"].items():
                    self.assertEqual((x["calls"], x["calls_at_r733s_width"]), ([committed[t]], [committed[t]]), t)
                self.assertEqual(sorted(p.parent.name for p in Path(d).rglob("*.json") if p.name != "corpus.json"),
                                 ["c22_parser_l"] * 4)
                n = len(log)
                again = M.c22_under_l("made_up", corpus)    # from the cache: no test is run again
                self.assertEqual([x for x in log[n:] if x[0] == "run"], [])
                self.assertEqual(again, got)
                corpus.write_text("{ }", encoding="utf-8")  # another corpus: other keys, run again
                M.c22_under_l("made_up", corpus)
                self.assertEqual(len([x for x in log if x[0] == "run"]), 8)
                wide.add("H4")                              # two labels over this round's band: not decided
                corpus.write_text("{  }", encoding="utf-8")
                got = M.c22_under_l("made_up", corpus)
                h4 = got["tests"]["H4"]
                self.assertEqual((h4["calls"], h4["calls_at_r733s_width"], got["status_by_r733s_rule"]),
                                 (["REJECTED", "UNDETERMINED"], ["UNDETERMINED"], "UNDECIDED"))
                with self.assertRaises(RuntimeError):       # an error inside the call: the width is put back too
                    M.calls_at(Stand, "boom", {}, 3.0)
                self.assertEqual(Stand.SE_WIDTH, 2)
            finally:
                M.RUNS_DIR = keep_runs
                if keep_mod is None:
                    sys.modules.pop("r733_for_r745", None)
                else:
                    sys.modules["r733_for_r745"] = keep_mod
        self.assertEqual(M.C22_PARSER, "L")

    def test_calls_at_on_r733s_own_rule(self):
        """R733's calls() over two and over three standard errors, on the numbers that R743's committed report has
        for H4 under parser L on the current layer at R525's own 20,000 shuffles, and on R733's own at 1,000,000."""
        m733 = M._load("r733_for_r745", M.R733_SCRIPT)
        self.assertEqual((m733.SE_WIDTH, m733.FRESH["nperm"], m733.OWN["nperm"]["H4"]), (2, 1000000, 20000))
        self.assertEqual({t: m733.FRESH["seeds"][t] for t in m733.LABELLED},
                         {"H1": 7330001, "H2": 7330002, "H4": 7330004, "H3": 7330005})
        own = {"n_units": 13, "p": 0.04584770761461927, "nperm": 20000, "obs_mean": 0.8128205128205128,
               "null_mean": 0.6938219871794872, "null_sd": 0.07075761859716762}
        self.assertEqual(m733.calls("H4", own), ["UNDETERMINED"])
        self.assertEqual(M.calls_at(m733, "H4", own, 2), ["UNDETERMINED"])
        self.assertEqual(M.calls_at(m733, "H4", own, M.BAND_Z), ["REJECTED", "UNDETERMINED"])     # 0.0503 at + 3 s.e.
        self.assertEqual(m733.SE_WIDTH, 2)
        million = dict(own, p=0.04396795603204397, nperm=1000000, null_mean=0.6933414282051282,
                       null_sd=0.07079527289020522)
        self.assertEqual(M.calls_at(m733, "H4", million, M.BAND_Z), ["UNDETERMINED"])           # 0.0446 at + 3 s.e.
        two = {"H1": ["REJECTED"], "H2": ["SUPPORTED"], "H3": ["UNDETERMINED"], "H4": ["REJECTED", "UNDETERMINED"]}
        self.assertEqual(m733.decided(m733.c22_statuses(two)), "UNDECIDED")
        self.assertEqual(m733.decided(m733.c22_statuses(dict(two, H4=["UNDETERMINED"]))), "HOLDS")

    def test_c16_from_r744s_verdict(self):
        def report(v):
            return {"verdict": v, "test": {"p": 0.5}, "leave_one_out": {"robust": True},
                    "positive_control": {"power_at_f1": 0.9}, "reading": "r", "inputs": {"layer_sha256": "x"}}
        self.assertEqual({v: M.c16_row(report(v))["status"] for v in M.R744_TO_C16},
                         {"FLAT_WITHIN_POWER": "HOLDS", "DIFFERENCE_CONFOUNDED": "FAILS",
                          "NOT_DECIDABLE": "NOT_DECIDED", "INSTRUMENT_FAIL": "NOT_DECIDED"})
        with self.assertRaises(KeyError):
            M.c16_row(report("SOMETHING_ELSE"))
        rep = json.loads(M.R744_REPORT.read_text(encoding="utf-8"))
        row = M.c16_row(rep)
        self.assertEqual((row["status"], row["current"]["r744_verdict"]), ("FAILS", "DIFFERENCE_CONFOUNDED"))
        self.assertEqual(row["current"], {"r744_verdict": rep["verdict"], "p": rep["test"]["p"],
                                          "robust": rep["leave_one_out"]["robust"],
                                          "power_at_f1": rep["positive_control"]["power_at_f1"]})
        made_up = {"verdict": "FLAT_WITHIN_POWER", "test": {"p": 0.25, "chi2": 9.0, "p_full_size": 0.5},
                   "leave_one_out": {"robust": False, "rows": [True]},
                   "positive_control": {"power_at_f1": 0.75, "size": 0.04}, "reading": "the reading",
                   "inputs": {"layer_sha256": "abc", "registration": "def"}}
        row = M.c16_row(made_up)                            # each value from its own field of R744's report
        self.assertEqual(row["current"], {"r744_verdict": "FLAT_WITHIN_POWER", "p": 0.25, "robust": False,
                                          "power_at_f1": 0.75})
        self.assertEqual(row["info"], {"r744_reading": "the reading", "r744_layer_sha256": "abc"})
        self.assertEqual((row["note"], row["why"]), (M.NOTES["C16"], "R744's registered verdict is FLAT_WITHIN_POWER"))

    def test_every_claim_has_its_reader_its_reading_and_its_criterion(self):
        self.assertEqual(sorted(M.READERS), [c for c in M.CLAIM_IDS if c != "C16"])
        self.assertEqual(sorted(M.READING), list(M.CLAIM_IDS))
        self.assertEqual([c["id"] for c in M.r712().CLAIMS], list(M.CLAIM_IDS))
        for cid in M.CLAIM_IDS:
            if cid in M.CRITERION or cid == "C16":
                continue
            self.assertEqual(M.criterion_of(cid), M.claim_of(cid)["criterion"])
        # where this round keeps R712's quantities, it keeps R712's criterion word for word
        for cid in ("C05", "C06", "C07", "C08", "C09", "C10", "C11", "C12", "C13", "C14", "C17", "C19", "C21", "C27",
                    "C28", "C29", "C30"):
            self.assertEqual(M.CRITERION[cid], M.claim_of(cid)["criterion"], cid)
        self.assertEqual(sorted(set(M.CRITERION) - {c for c in M.CRITERION
                                                    if M.CRITERION[c] == M.claim_of(c)["criterion"]}), ["C20", "C24"])
        self.assertEqual({k: v[0] for k, v in M.UNMET_IS.items()}, {"C20": "NOT_DECIDED"})


# ------------------------------------------------------------------- the whole run on made-up runs of the sources
NOTATION_BASE = {
    "c13": {"q": {"residue": 210.0, "residue_pct": 100 * 210 / 5266}, "notation_words": 0, "everything_written": 5266,
            "numerator_only_pct": 100 * 210 / 5266,
            "legacy_by_the_capture": {"residue": 210, "everything_written": 5266, "core_tokens": 228, "oo_moved": 18}},
    "words": {"tokens": 0, "types": 0, "universe_tokens": 3591, "universe_types": 1237,
              "tiers_of_the_types_in_the_capture": {}}}
NOTATION_OTHER = {
    "c13": {"q": {"residue": 171.0, "residue_pct": 100 * 171 / 4585}, "notation_words": 71, "everything_written": 4585,
            "numerator_only_pct": 100 * 171 / 4656,
            "legacy_by_the_capture": {"residue": 242, "everything_written": 4656, "core_tokens": 250, "oo_moved": 8}},
    "words": {"tokens": 80, "types": 78, "universe_tokens": 2991, "universe_types": 954,
              "tiers_of_the_types_in_the_capture": {"OPAQUE": 78}}}
R564_ERROR = "Traceback ...\nIndexError: list index out of range"


def under_l(status: str = "HOLDS") -> dict:
    labels = {"H1": "REJECTED", "H2": "SUPPORTED", "H3": "UNDETERMINED", "H4": "UNDETERMINED"}
    out = {"parser": "L", "corpus_sha256": "made up", "shuffles": 1000000, "band_se": 3.0, "r733s_band_se": 2,
           "status_by_r733s_rule": status, "committed_labels": labels, "units": {t: 10 for t in labels},
           "tests": {t: {"label": lab, "branch": "a branch of the rule", "p": 0.5, "nperm": 1000000, "n_units": 10,
                         "calls": [lab], "calls_at_r733s_width": [lab]} for t, lab in labels.items()}}
    if status == "UNDECIDED":                               # two labels over this round's band, one over R733's
        out["tests"]["H4"]["calls"] = ["REJECTED", "UNDETERMINED"]
    return out


def made_side(texts: dict = None, errors: dict = None, notation=NOTATION_BASE, under=None, **more) -> dict:
    """A side (side()) from the committed results texts, some replaced, and made-up parts for the notation and L."""
    runs = {s: {"text": (texts or {}).get(s, M.committed_text(s)), "error": None, "reads": [], "written": []}
            for s in M.sources()}
    for s, e in (errors or {}).items():
        runs[s] = {"text": None, "error": e, "reads": [], "written": []}
    out = {"runs": runs, "notation": copy.deepcopy(notation), "notation_error": None,
           "under_l": under if under is not None else under_l(), "under_l_error": None}
    out.update(more)
    return out


def other_texts() -> dict:
    """Results texts of another outcome for seven sources, as those sources would print them."""
    t = {}
    r572 = M.committed_text("r572_coverage_v3")
    r572 = swap(r572, TYPE_ROW, "  TYPE           1237         85 ( 6.9%)         626 (50.6%)       243 (19.6%)")
    r572 = swap(r572, TOKEN_ROW, "  TOKEN(lex)     3591        564 (15.7%)        2025 (56.4%)       402 (11.2%)")
    r572 = swap(r572, STREAM, STREAM.replace("[PASS]", "[FAIL]") + "   <<< got 2991/1665/9")
    r572 = swap(r572, CORE, CORE.replace("[PASS]", "[FAIL]") + "   <<< got 250/222")
    r572 = swap(r572, MOVED, MOVED.replace("18 of", "8 of"))
    r572 = swap(r572, SHARE, SHARE.replace("85.8%", "82.7%"))
    r572 = swap(r572, "v3 SIGNS 291 = 120 READ (41.2%)", "v3 SIGNS 307 = 127 READ (41.4%)")
    r572 = swap(r572, "-> opacity floor 192 types (15.5% of 1237) / 215 tokens (6.0%);",
                "-> opacity floor 221 types (17.9% of 1237) / 248 tokens (6.9%);")
    t["r572_coverage_v3"] = r572
    r489 = M.committed_text("r489_robustness_audit")
    t["r489_robustness_audit"] = swap(swap(r489, C06_C, ">>> C = 0.9870"), C06_V, C06_OTHER)
    r522 = M.committed_text("r522_calendar_temporal_test")
    r522 = swap(r522, NI, "  'NI'                        76    60    0.790    0.152    0.0000  " + CONC)
    t["r522_calendar_temporal_test"] = swap(r522, ADU, ADU + "   'NI'                     obs_frac=0.790 null=0.152 "
                                                             "p=0.0000\n")
    t["r567_target_whotags"] = swap(M.committed_text("r567_target_whotags"), KU,
                                    "VERDICT H3 (KU): FAIL (p=0.2000 at m=1)")
    t["r538_orthographic_standardization"] = swap(M.committed_text("r538_orthographic_standardization"), CERT_P,
                                                  "p(localism, within>cross) = 0.0560")
    t["r520_cross_document_linkage"] = swap(M.committed_text("r520_cross_document_linkage"), C21_HEAD, C21_PARTIAL)
    return t


def none_flagged() -> str:
    """r522's text with neither opener flagged: both rows of T3's table at a p that decides nothing."""
    t = swap(M.committed_text("r522_calendar_temporal_test"), ADU, "")
    t = re.sub(r"(  'A-DU'\s+\d+\s+\d+\s+0\.700\s+0\.132\s+)0\.0000  CONCENTRATED \(inspect interpretation\)",
               r"\g<1>0.4000  at/near null", t)
    t = swap(t, "   'A-TA-I-*301-WA-JA'      obs_frac=1.000 null=0.296 p=0.0000\n", "   (none)\n")
    return swap(t, "  'A-TA-I-*301-WA-JA'         11    11    1.000    0.296    0.0000  " + CONC,
                "  'A-TA-I-*301-WA-JA'         11    11    1.000    0.296    0.4000  at/near null")


OTHER_STATUSES = {
    "C06": "FAILS", "C10": "HOLDS_MOVED", "C11": "HOLDS_MOVED", "C12": "HOLDS_MOVED", "C13": "TURNS_ON_NOTATION",
    "C14": "HOLDS_MOVED", "C16": "FAILS", "C17": "ON_THE_LINE", "C20": "NOT_DECIDED", "C21": "NOT_COMPUTABLE",
    "C22": "ON_THE_LINE", "C28": "NOT_COMPUTABLE", "C30": "FAILS"}


class ReportChecks:
    """What holds of a report, of its results text and of its table: used on the report of a made-up run and, after
    the registered run, on the committed one."""

    def check_baseline_under_l(self, d: dict) -> None:
        """On the baseline the four tests under parser L are R733's registered streams of 1,000,000 shuffles, number
        for number: R733's committed report holds them (on the baseline every parser of R733 has the same pools)."""
        fresh = json.loads(R733_REPORT.read_text(encoding="utf-8"))["states"]["baseline"]["every parser"]["fresh"]
        under = {r["id"]: r for r in d["rows"]}["C22"]["under_L"]["baseline"]
        self.assertEqual((under["corpus_sha256"], under["shuffles"]), (M.BASELINE_SHA256, 1000000))
        self.assertEqual(sorted(under["tests"]), ["H1", "H2", "H3", "H4"])
        for t, x in under["tests"].items():
            self.assertEqual(sorted(fresh[t]), ["n_units", "nperm", "null_mean", "null_sd", "obs_mean", "p"], t)
            self.assertEqual({k: x[k] for k in fresh[t]}, fresh[t], t)

    def check_report(self, d: dict, text: str, tsv: str) -> None:
        rows = {r["id"]: r for r in d["rows"]}
        self.assertEqual(list(rows), list(M.CLAIM_IDS))
        statuses = [r["status"] for r in d["rows"]]
        self.assertTrue(set(statuses) <= set(M.STATUSES))
        self.assertEqual(d["verdict"], M.verdict_of(statuses))
        others = [s for c, s in zip(M.CLAIM_IDS, statuses) if c != "C16"]
        self.assertEqual((len(others), d["verdict_of_the_other_29"]), (29, M.verdict_of(others)))
        self.assertEqual(d["by_status"], {s: [r["id"] for r in d["rows"] if r["status"] == s] for s in M.STATUSES})
        self.assertEqual(sum(len(v) for v in d["by_status"].values()), 30)
        c16 = rows["C16"]
        known = f"C16 is {c16['status']} by R744's committed verdict {c16['current']['r744_verdict']}"
        self.assertEqual(d["known_before_the_run"], known + (
            ": the verdict SYNOPSIS_REVISED was known before the run" if c16["status"] == "FAILS" else ""))
        old = M.r712_statuses()
        self.assertEqual(d["r712"]["verdict"], old["verdict"])
        for cid, r in rows.items():
            self.assertEqual(r["r712_status"], old["statuses"][cid], cid)
        self.assertEqual(d["changed_against_r712"],
                         [{"id": c, "r712": old["statuses"][c], "r745": rows[c]["status"]} for c in M.CLAIM_IDS
                          if old["statuses"][c] != rows[c]["status"]])
        self.assertEqual(d["r712"]["by_status"], {s: sorted(c for c, v in old["statuses"].items() if v == s)
                                                  for s in sorted(set(old["statuses"].values()))})
        self.assertEqual(d["script_text_sha256"], M.text_sha(SCRIPT))
        self.assertRegex(d["python"], r"^\d+\.\d+")
        control = M.controls()
        for cid, r in rows.items():
            self.assertEqual(r.get("control"), control.get(cid), cid)
            self.assertEqual(r["note"], M.NOTES.get(cid, ""), cid)
            self.check_row(cid, r)
        head = text.split("\n")
        self.assertEqual(head[:2], ["R745 -- THE SYNOPSIS ON COMPUTED QUANTITIES", "=" * 100])
        self.assertEqual(head[2].startswith("REHEARSAL: "), bool(d["rehearsal"]))
        if d["rehearsal"]:
            self.assertEqual(head[2], f"REHEARSAL: {d['rehearsal']}")
        self.assertIn("\n  rule: REVISED iff a claim FAILS; UNVERIFIED_IN_PART iff otherwise a claim is ON_THE_LINE, "
                      "TURNS_ON_NOTATION,\n        NOT_COMPUTABLE, NOT_REPRODUCED or NOT_DECIDED; HOLDS otherwise.\n",
                      text)
        self.assertIn(f"VERDICT: {d['verdict']}\n  {d['known_before_the_run']}\n"
                      f"  the other 29 claims alone would give: {d['verdict_of_the_other_29']}\n", text)
        blocks = dict(zip(M.CLAIM_IDS, re.split(r"(?m)^  C\d\d ", text)[1:]))
        for cid, r in rows.items():
            mark = f"   [R712: {r['r712_status']}]" if r["r712_status"] != r["status"] else ""
            self.assertIn(f"  {cid} {r['status']:<17} {r['claim']}{mark}\n", text, cid)
            self.assertIn(f"      read: {r['reading']}\n", blocks[cid], cid)
            self.assertEqual("(R712's table; read, not rerun): " in blocks[cid], bool(r.get("control")), cid)
            if r.get("control"):
                self.assertIn(f"read, not rerun): {r['control']['status']}\n", blocks[cid], cid)
            if r["note"]:
                self.assertIn(f"      note: {r['note']}\n", blocks[cid], cid)
            self.check_block(cid, r, blocks[cid])
        for s in M.STATUSES:
            self.assertEqual(f"\n  {s}: {', '.join(d['by_status'][s])}\n" in text, bool(d["by_status"][s]), s)
        errors = list(d["run_errors"].items()) + list(d["side_errors"].items())
        self.assertEqual("\nERRORS on the current corpus\n" in text, bool(errors))
        for s, e in errors:
            self.assertIn(f"  {s}: {M.last_line(e)[:160]}\n", text.split("ERRORS on the current corpus")[1])
        self.assertIn("  'tried together': each Monte Carlo p at the lower end of its interval, as printed and at the "
                      "upper end, in\n  every combination; 'met in a of b combinations' is a count of these, no "
                      "probability\n", text)
        self.assertIn(f"registration {d['registration']['file']} (text sha256 "
                      f"{d['registration']['text_sha256'][:16]}); baseline {M.BASELINE_SHA256[:16]}; current corpus "
                      f"{M.CURRENT_SHA256[:16]}\n", text)
        self.assertEqual((d["inputs"]["baseline_sha256"], d["inputs"]["current_sha256"]),
                         (M.BASELINE_SHA256, M.CURRENT_SHA256))
        self.assertIn("a null claim that HOLDS is\n  'not detected, as before', not 'absent'", text)
        for x in d["changed_against_r712"]:
            self.assertIn(f"  {x['id']}: {x['r712']} -> {x['r745']}\n", text)
        lines = list(csv.reader(io.StringIO(tsv), delimiter="\t"))
        self.assertEqual(len(lines), 31)
        self.assertEqual(lines[0], ["id", "status", "r712_status", "source", "claim", "committed", "current", "why"])
        for line, cid in zip(lines[1:], M.CLAIM_IDS):
            self.assertEqual(line[:3], [cid, rows[cid]["status"], rows[cid]["r712_status"]])
            self.assertEqual(json.loads(line[6]), rows[cid]["current"], cid)
            self.assertEqual((json.loads(line[5]), line[7]), (rows[cid]["committed"], rows[cid]["why"]), cid)
            self.assertEqual(line[3:5], [rows[cid]["source"], rows[cid]["claim"]], cid)

    def check_block(self, cid: str, r: dict, block: str) -> None:
        """A claim's lines in the results text against its row."""
        cur = r["current"] or {}
        for k, cv in r["committed"].items():
            self.assertIn(f"      {k:<20} {M.fmt(cv):>14} -> {M.fmt(cur.get(k))}\n", block, (cid, k))
        if cid == "C16":
            for k, v in cur.items():
                self.assertIn(f"      {k:<20} {M.fmt(v)}\n", block, k)
        numbers = [f"{k} = {v:.6g}" for k, v in ((r["ps"] or {}).get("current") or {}).items()
                   if not isinstance(cur.get(k), float)]             # a number that is a quantity stands above
        self.assertEqual("      the rule reads: " in block, bool(numbers), cid)
        if numbers:
            after = block.split("      the rule reads: ", 1)[1].split("\n")
            more = [x for x in after[1:len(after)]]
            own = [after[0]]
            for x in more:                                           # its continuation lines begin with eight blanks
                if not x.startswith(" " * 8) or x.startswith(" " * 8 + "set aside") or " = " not in x:
                    break
                own.append(x.strip())
            self.assertEqual("; ".join(numbers), " ".join(own).replace(";  ", "; "), cid)
        if cid == "C20" and r["info"].get("flagged") is not None:
            self.assertIn(f"      T3 flags: {'; '.join(r['info']['flagged']) or '(none)'}\n", block)
        note = (r.get("notation") or {}).get("current")
        if cid == "C13" and note:
            self.assertIn(f"      the notation rule: {note['notation_words']} words set aside; residue "
                          f"{M.fmt(note['q']['residue'])}, {note['q']['residue_pct']:.2f}% of "
                          f"{note['everything_written']} (the legacy reader: {r['legacy_status']})\n", block)
        if cid in ("C10", "C11") and note:
            self.assertIn(f"      notation words: {note['tokens']} tokens of {note['types']} types (the legacy reader: "
                          f"{r['legacy_status']}); R572's tier of those types before its v3 moves, from R742's "
                          f"capture: {note['tiers_of_the_types_in_the_capture'] or 'none'}\n", block)
            for corner in ("worst", "best"):
                c = (note.get("corners") or {}).get(corner)
                if c:
                    is_met = "met" if r[f"met_at_the_{corner}_corner"] else "not met"
                    of = M.fmt(c.get("types", c.get("tokens")))
                    self.assertIn(f"        set aside, {corner} corner: READ {c['read']:.2f}%, FUNCTION "
                                  f"{c['func']:.2f}%, OPAQUE {c['opaque']:.2f}% of {of}: the criterion is {is_met}\n",
                                  block)
        if cid == "C22" and (r.get("under_L") or {}).get("current"):
            under = r["under_L"]["current"]
            self.assertIn(f"      under parser L, {under['shuffles']} shuffles for each test (R733's registered "
                          f"stream); a test's calls are the labels that R525's rule gives over the p, and for H1, H2 "
                          f"and H4 over the effect as well, plus and minus {under['band_se']:g} standard errors\n",
                          block)
            for t, x in under["tests"].items():
                beside = ("" if x["calls_at_r733s_width"] == x["calls"] else
                          f"; at R733's {under['r733s_band_se']:g} standard errors {x['calls_at_r733s_width']}")
                self.assertIn(f"      under L, {t}: {x['label']} (p = {x['p']:.6f}, {x['n_units']} units; calls "
                              f"{x['calls']}{beside})\n", block)
            self.assertIn(f"      R525's own parser: {r['legacy_status']}\n", block)
        if r["lines"]:
            j, n = r["joint"], len(r["lines"])
            want = (f"{len(j['tried'])} lie at their lines, too many to count" if j["uncounted"] else
                    "none changes a quantity at an end of its interval" if not j["tried"] else
                    f"tried together: {len(j['tried'])}; the claim is met in {j['met']} of the {j['combinations']} "
                    f"combinations")
            self.assertIn(f"      Monte Carlo p values: {n}; {want}\n", block, cid)
            for x in r["lines"]:
                line = (f"        {x['name']} = {M.fmt(x['p'])} ({x['replicates']} replicates), interval "
                        f"[{x['interval'][0]:.4f}, {x['interval'][1]:.4f}]: alone, met at low / printed / high "
                        f"{x['met_at_low_printed_high']}\n")
                self.assertEqual(line in block, len(set(x["met_at_low_printed_high"])) > 1, (cid, x["name"]))
        sentence = ("      " + ("a label has changed" if r["criterion"] == "True" else
                                "the criterion is met and a label has changed")
                    + ": FAILS says that the synopsis sentence no longer describes what the source computes; the "
                      "labels above say in which direction\n")
        by_label = r["status"] == "FAILS" and r["why"].startswith("labels changed")
        self.assertEqual((sentence in block, "FAILS says that" in block), (by_label, by_label), cid)
        if by_label:                                        # the criterion holds where the line says so
            self.assertTrue(M.holds(cid, cur), cid)
        if cid != "C16":
            self.assertEqual(r["criterion"], M.criterion_of(cid), cid)
        if cid == "C20" and r["info"].get("t3_rows"):
            effects = "; ".join(f"{x['token']} {x['obs_frac'] - x['null_frac']:+.3f}" for x in r["info"]["t3_rows"]
                                if not x["verdict"].startswith("["))
            self.assertIn("T3's effects (observed fraction minus the null's): " + effects, " ".join(block.split()))
        if r["why"]:
            self.assertIn(f"      why: {r['why']}\n", block, cid)

    def check_row(self, cid: str, r: dict) -> None:
        s = r["status"]
        self.assertIsInstance(r["problems"], list, cid)     # every row has the list, C16's and a stopped one's too
        if r.get("stopped"):
            self.assertEqual((s, r["why"].startswith("the evaluation stopped (")), ("NOT_COMPUTABLE", True), cid)
            self.assertEqual(r["problems"], [], cid)
            return
        if cid == "C16":
            self.assertEqual(s, M.R744_TO_C16[r["current"]["r744_verdict"]])
            self.assertEqual(r["problems"], [], cid)
            return
        if cid == "C22":
            under = r["under_L"]
            for part in (under["baseline"], under["current"]):
                if part is not None:                          # a test's row: its rule's branch, the units of its pool
                    self.assertEqual(part["units"], {t: x["n_units"] for t, x in part["tests"].items()})
                    self.assertTrue(all(isinstance(x["branch"], str) and x["branch"] for x in part["tests"].values()))
            if under["baseline"] is None or under["baseline"]["status_by_r733s_rule"] != "HOLDS":
                self.assertEqual(s, "NOT_REPRODUCED")
            elif r["legacy_status"] == "NOT_REPRODUCED":
                self.assertEqual(s, "NOT_REPRODUCED")
            elif under["current"] is None:
                self.assertEqual(s, "NOT_COMPUTABLE")
            else:
                self.assertEqual((under["current"]["parser"], under["current"]["band_se"]), ("L", M.BAND_Z))
                self.assertEqual({x["nperm"] for x in under["current"]["tests"].values()},
                                 {under["current"]["shuffles"]})
                self.assertEqual(s, {"HOLDS": "HOLDS", "FAILS": "FAILS", "UNDECIDED": "ON_THE_LINE"}[
                    under["current"]["status_by_r733s_rule"]])
            s = r["legacy_status"]                            # the rest of the row is the legacy reader's
        if cid in ("C10", "C11", "C13"):
            note, legacy = r["notation"], r["legacy_status"]
            self.assertIsNotNone(note["baseline"], cid)
            if legacy in ("NOT_REPRODUCED", "NOT_COMPUTABLE"):
                self.assertEqual(s, legacy, cid)
            elif note["current"] is None:
                self.assertEqual(s, "NOT_COMPUTABLE", cid)
            elif cid == "C13":
                want = M.c13_status({"status": legacy, "why": "", "current": r["current"], "info": r["info"]},
                                    note["current"], r["committed"])
                self.assertEqual(s, want["status"])
            else:
                unit = "types" if cid == "C10" else "tokens"
                if note["current"][f"universe_{unit}"] != r["current"][unit]:
                    self.assertEqual(s, "NOT_COMPUTABLE", cid)
                else:
                    corners = M.notation_corners(cid, r["info"]["counts"], note["current"][unit])
                    self.assertEqual(json.loads(json.dumps(corners)), note["current"]["corners"], cid)
                    self.assertEqual(s, M.notation_status(cid, {"status": legacy, "why": ""}, corners)["status"], cid)
            s = legacy
        if s == "NOT_REPRODUCED":
            return
        self.assertEqual(r["baseline_rerun"], r["committed"], cid)
        if not r["current"] or any(v is None for v in r["current"].values()):
            self.assertEqual(s, "NOT_COMPUTABLE", cid)
            return
        q, com = r["current"], r["committed"]
        if failed(r) or "rule applied again" in r["why"]:
            self.assertEqual(s, "NOT_COMPUTABLE", cid)
            return
        if r["joint"] is None:
            # the claim's quantities were read and its evaluation went no further: a number of its rule could not
            # be read or a guard failed (the reading notes a problem), or a number read as a p is none
            self.assertEqual(s, "NOT_COMPUTABLE", cid)
            self.assertTrue(r["problems"] or "does not lie between 0 and 1" in r["why"], cid)
            return
        self.assertEqual(r["problems"], [], cid)
        ok, j = M.met(cid, q, com), r["joint"]
        for x in r["lines"]:
            lo, hi = M.wilson(x["p"], x["replicates"])
            self.assertAlmostEqual(x["interval"][0], lo, msg=cid)
            self.assertAlmostEqual(x["interval"][1], hi, msg=cid)
            self.assertEqual(x["met_at_low_printed_high"][1], ok, cid)
            self.assertEqual(x["p"], r["ps"]["current"][x["name"]], cid)
            if len(set(x["met_at_low_printed_high"])) > 1:   # what one p does alone, the p values together do too
                self.assertIn(x["name"], j["tried"], cid)
        self.assertLessEqual(set(j["tried"]), {x["name"] for x in r["lines"]}, cid)
        if len(r["lines"]) <= M.JOINT_ALL:
            self.assertEqual(j["tried"], [x["name"] for x in r["lines"]], cid)
        self.assertEqual(j["uncounted"], len(j["tried"]) > M.JOINT_CAP, cid)
        if not j["uncounted"]:
            self.assertEqual(j["combinations"], 3 ** len(j["tried"]), cid)
            self.assertTrue(0 <= j["met"] <= j["combinations"], cid)
            self.assertTrue(j["met"] > 0 if ok else j["met"] < j["combinations"], cid)
        on_line = j["uncounted"] or 0 < j["met"] < j["combinations"]
        self.assertEqual(r["labels_changed"], [k for k in M.LABELS.get(cid, ()) if q[k] != com[k]], cid)
        moved = [k for k in q if k not in M.LABELS.get(cid, ()) and k not in M.STRINGS.get(cid, ())
                 and M.tolerance_of(cid, k) is not None and abs(q[k] - com[k]) > M.tolerance_of(cid, k)]
        self.assertEqual(r["moved"], moved, cid)
        unmet = M.UNMET_IS[cid][0] if (cid in M.UNMET_IS and not M.holds(cid, q)) else "FAILS"
        want = "ON_THE_LINE" if on_line else unmet if not ok else "HOLDS_MOVED" if moved else "HOLDS"
        self.assertEqual(s, want, cid)


class Pipeline(ReportChecks, unittest.TestCase):
    """The whole run, from runs of the sources to the three outputs, on made-up runs: the committed results texts in
    the place of the baseline's runs, and for the corpus under test the same or texts of another outcome."""

    def setUp(self):
        self.committed = M.committed_readings()
        self.r744 = json.loads(M.R744_REPORT.read_text(encoding="utf-8"))
        self.old = M.r712_statuses()

    def rows(self, base: dict, cur: dict) -> dict:
        return {r["id"]: r for r in M.claim_rows(self.committed, base, cur, self.r744)}

    def run_to_outputs(self, base: dict, cur: dict):
        report = M.report_of(M.claim_rows(self.committed, base, cur, self.r744), self.old, cur, rehearsal=True)
        with tempfile.TemporaryDirectory() as d:
            paths = M.write_outputs(report, Path(d))
            self.assertEqual([p.name for p in paths], [M.OUT_JSON.name, M.OUT_TSV.name, M.OUT_RESULTS.name])
            for p in paths:                                 # LF: the repository's hashes are of these bytes
                self.assertNotIn(b"\r", p.read_bytes(), p.name)
            written = json.loads(paths[0].read_text(encoding="utf-8"))
            return written, paths[2].read_text(encoding="utf-8"), paths[1].read_text(encoding="utf-8")

    def test_the_same_texts_hold_everywhere(self):
        d, text, tsv = self.run_to_outputs(made_side(), made_side())
        self.assertEqual({r["id"]: r["status"] for r in d["rows"] if r["status"] != "HOLDS"}, {"C16": "FAILS"})
        self.assertEqual((d["verdict"], d["verdict_of_the_other_29"]), ("SYNOPSIS_REVISED", "SYNOPSIS_HOLDS"))
        self.assertEqual((d["run_errors"], d["side_errors"]), ({}, {}))
        self.assertIn("REHEARSAL", text)
        self.check_report(d, text, tsv)

    def test_texts_of_another_outcome(self):
        cur = made_side(other_texts(), {"r564_target_309family": R564_ERROR}, notation=NOTATION_OTHER,
                        under=under_l("UNDECIDED"))
        d, text, tsv = self.run_to_outputs(made_side(), cur)
        self.assertEqual({r["id"]: r["status"] for r in d["rows"] if r["status"] != "HOLDS"}, OTHER_STATUSES)
        rows = {r["id"]: r for r in d["rows"]}
        self.assertEqual(rows["C13"]["legacy_status"], "FAILS")
        self.assertEqual((rows["C10"]["legacy_status"], rows["C10"]["notation"]["current"]["corners"]["set_aside"]),
                         ("HOLDS_MOVED", 78))
        self.assertEqual(rows["C11"]["notation"]["current"]["corners"]["set_aside"], 80)
        self.assertAlmostEqual(rows["C14"]["current"]["ceiling_types_pct"], 100 * (954 - 221) / 954)
        self.assertEqual(rows["C06"]["labels_changed"], ["verdict"])
        self.assertEqual(d["run_errors"], {"r564_target_309family": R564_ERROR})
        self.assertEqual((d["verdict"], d["verdict_of_the_other_29"]), ("SYNOPSIS_REVISED", "SYNOPSIS_REVISED"))
        self.assertIn("  C28 NOT_COMPUTABLE    ", text)
        self.assertIn("      why: the source's run failed: IndexError: list index out of range\n", text)
        self.assertNotIn("\nIndexError", text)                # no line of the text begins inside an error's text
        self.assertIn("ERRORS on the current corpus\n  r564_target_309family: IndexError: list index out of range\n",
                      text)
        self.assertIn("      the notation rule: 71 words set aside; residue 171, 3.73% of 4585 (the legacy reader: "
                      "FAILS)\n", text)
        self.assertIn("      notation words: 80 tokens of 78 types (the legacy reader: HOLDS_MOVED); R572's tier of "
                      "those types before its v3 moves, from R742's capture: {'OPAQUE': 78}\n", text)
        self.assertIn("        set aside, worst corner: READ 9.70%, FUNCTION 62.56%, OPAQUE 27.74% of 876: the "
                      "criterion is met\n", text)
        self.assertIn("      positive control of the source round (R712's table; read, not rerun): POWER_PARTIAL\n",
                      text)
        self.assertIn("      the rule reads: ci_lo = 40.7407; ci_hi = 80.7692\n", text)
        self.assertIn("      T3 flags: A-DU; A-TA-I-*301-WA-JA; NI\n", text)
        says = (": FAILS says that the synopsis sentence no longer describes what the source computes; the labels "
                "above say in which direction\n")
        blocks = dict(zip(M.CLAIM_IDS, re.split(r"(?m)^  C\d\d ", text)[1:]))
        self.assertIn("      the criterion is met and a label has changed" + says, blocks["C06"])   # C >= 0.95 at 0.987
        self.assertIn("      a label has changed" + says, blocks["C30"])                            # no criterion
        self.assertEqual(text.count("FAILS says that"), 2)
        self.assertIn("T3's effects (observed fraction minus the null's): A-TA-I-*301-WA-JA +0.704; NI +0.638; CYP ",
                      " ".join(blocks["C20"].split()))
        self.check_report(d, text, tsv)

    def test_the_parts_that_can_fail_on_the_corpus_under_test(self):
        base = made_side()
        cur = made_side(notation=None, notation_error="AssertionError: (2991, 2990)")
        cur["under_l"], cur["under_l_error"] = None, "GateFailure: G1"
        d, text, tsv = self.run_to_outputs(base, cur)
        got = {r["id"]: (r["status"], r["why"]) for r in d["rows"] if r["status"] not in ("HOLDS", "FAILS")}
        self.assertEqual(sorted(got), ["C10", "C11", "C13", "C22"])
        for cid in ("C10", "C11", "C13"):
            self.assertEqual(got[cid], ("NOT_COMPUTABLE", "R742's capture of R572's run failed: AssertionError: "
                                                          "(2991, 2990)"))
        self.assertEqual(got["C22"], ("NOT_COMPUTABLE", "R525 under parser L could not be run: GateFailure: G1"))
        self.assertEqual(d["side_errors"], {"notation": "AssertionError: (2991, 2990)", "under_l": "GateFailure: G1"})
        self.assertEqual(d["verdict_of_the_other_29"], "SYNOPSIS_UNVERIFIED_IN_PART")
        self.check_report(d, text, tsv)

    def test_the_baseline_must_give_the_committed_reading_of_the_notation_and_of_l(self):
        """A notation word on the baseline, or another universe there, is not reproduced; nor is L failing there."""
        for part, key, value, hit in (("c13", "notation_words", 1, "C13"), ("words", "types", 1, "C10"),
                                      ("words", "universe_types", 1236, "C10"), ("words", "tokens", 1, "C11"),
                                      ("words", "universe_tokens", 3590, "C11")):
            bad = copy.deepcopy(NOTATION_BASE)
            bad[part][key] = value
            rows = self.rows(made_side(notation=bad), made_side())
            self.assertEqual([c for c in ("C10", "C11", "C13") if rows[c]["status"] == "NOT_REPRODUCED"], [hit], key)
        bad = copy.deepcopy(NOTATION_BASE)
        bad["c13"]["q"]["residue"] = 209.0
        self.assertEqual(self.rows(made_side(notation=bad), made_side())["C13"]["status"], "NOT_REPRODUCED")
        rows = self.rows(made_side(notation=None, notation_error="x"), made_side())
        self.assertEqual({c: rows[c]["status"] for c in ("C10", "C11", "C13")},
                         {"C10": "NOT_REPRODUCED", "C11": "NOT_REPRODUCED", "C13": "NOT_REPRODUCED"})
        self.assertEqual(self.rows(made_side(under=under_l("FAILS")), made_side())["C22"]["status"], "NOT_REPRODUCED")
        # a capture whose universe is not the results text's
        other = copy.deepcopy(NOTATION_OTHER)
        other["words"]["universe_types"] = 953
        rows = self.rows(made_side(), made_side(other_texts(), notation=other))
        self.assertEqual((rows["C10"]["status"], rows["C11"]["status"]), ("NOT_COMPUTABLE", "HOLDS_MOVED"))
        self.assertIn("the same number of types", rows["C10"]["why"])
        # many notation words: the criterion of C10 is not met at the worst corner
        other = copy.deepcopy(NOTATION_OTHER)
        other["words"]["types"] = 110
        rows = self.rows(made_side(), made_side(other_texts(), notation=other))
        self.assertEqual((rows["C10"]["status"], rows["C10"]["legacy_status"]), ("TURNS_ON_NOTATION", "HOLDS_MOVED"))
        d, text, tsv = self.run_to_outputs(made_side(), made_side(other_texts(), notation=other))
        self.assertIn("        set aside, worst corner: READ 10.07%, FUNCTION 61.14%, OPAQUE 28.79% of 844: the "
                      "criterion is not met\n", text)
        self.assertIn("        set aside, best corner: READ 0.00%, FUNCTION 74.17%, OPAQUE 25.83% of 844: the "
                      "criterion is met\n", text)
        self.check_report(d, text, tsv)

    def test_another_verdict_of_r744(self):
        """C16 follows R744's verdict, and only a failing C16 was 'known before the run'."""
        for verdict, c16, whole in (("FLAT_WITHIN_POWER", "HOLDS", "SYNOPSIS_HOLDS"),
                                    ("NOT_DECIDABLE", "NOT_DECIDED", "SYNOPSIS_UNVERIFIED_IN_PART")):
            self.r744 = dict(self.r744, verdict=verdict)
            d, text, tsv = self.run_to_outputs(made_side(), made_side())
            rows = {r["id"]: r for r in d["rows"]}
            self.assertEqual((rows["C16"]["status"], d["verdict"], d["verdict_of_the_other_29"]),
                             (c16, whole, "SYNOPSIS_HOLDS"))
            self.assertEqual(d["known_before_the_run"], f"C16 is {c16} by R744's committed verdict {verdict}")
            self.check_report(d, text, tsv)

    def test_an_evaluation_that_stops_does_not_stop_the_run(self):
        keep = M.evaluate
        try:
            def stops(cid, *a, **k):
                if cid == "C12":
                    raise ValueError("math domain error")
                if cid == "C22":
                    raise RuntimeError("made\nup")
                return keep(cid, *a, **k)
            M.evaluate = stops
            d, text, tsv = self.run_to_outputs(made_side(), made_side())
        finally:
            M.evaluate = keep
        rows = {r["id"]: r for r in d["rows"]}
        for cid, why in (("C12", "ValueError: math domain error"), ("C22", "RuntimeError: made up")):
            self.assertEqual((rows[cid]["status"], rows[cid]["why"], rows[cid]["stopped"]),
                             ("NOT_COMPUTABLE", f"the evaluation stopped ({why})", True))
            self.assertEqual(rows[cid]["committed"], json.loads(json.dumps(self.committed[cid]["q"])))
            self.assertIsNone(rows[cid]["current"])
        self.assertEqual(rows["C22"]["control"], M.controls()["C22"])
        self.assertEqual({r["id"] for r in d["rows"] if r["status"] not in ("HOLDS", "FAILS")}, {"C12", "C22"})
        self.assertEqual(d["verdict_of_the_other_29"], "SYNOPSIS_UNVERIFIED_IN_PART")
        self.check_report(d, text, tsv)

    def test_a_claim_that_fails_by_criterion_and_label_and_a_table_without_a_flag(self):
        r489 = M.committed_text("r489_robustness_audit")
        texts = {"r489_robustness_audit": swap(swap(r489, C06_C, ">>> C = 0.9000"), C06_V, C06_OTHER),
                 "r522_calendar_temporal_test": none_flagged()}
        d, text, tsv = self.run_to_outputs(made_side(), made_side(texts))
        rows = {r["id"]: r for r in d["rows"]}
        self.assertEqual((rows["C06"]["status"], rows["C06"]["why"]),
                         ("FAILS", "criterion not met; labels changed: ['verdict']"))
        self.assertEqual((rows["C20"]["status"], rows["C20"]["moved"]), ("HOLDS_MOVED", ["flagged_count"]))
        self.assertIn("      T3 flags: (none)\n", text)
        self.assertNotIn("FAILS says that", text)              # the criterion is not met: the line does not stand
        self.check_report(d, text, tsv)

    def test_a_row_that_cannot_be_written_does_not_stop_the_outputs(self):
        report = M.report_of(M.claim_rows(self.committed, made_side(), made_side(), self.r744), self.old, made_side(),
                             rehearsal=True)
        rows = {r["id"]: r for r in report["rows"]}
        rows["C12"]["committed"] = None                     # no dictionary: the lines of C12 cannot be written
        rows["C03"]["info"]["made up"] = {1, 2}             # a set: nothing that JSON holds
        with tempfile.TemporaryDirectory() as d:
            paths = M.write_outputs(report, Path(d))
            text = paths[2].read_text(encoding="utf-8")
            written = json.loads(paths[0].read_text(encoding="utf-8"))
        self.assertIn("  C12 HOLDS   (the lines of this claim could not be written: AttributeError: 'NoneType' object "
                      "has no attribute 'items'; the report holds the row)\n", text)
        self.assertEqual(len(re.findall(r"(?m)^  C\d\d ", text.split("\nVERDICT:")[0])), 30)
        self.assertNotIn("Read signs carry", text)             # the lines begun for C12 are taken back
        self.assertIn("  C13 HOLDS ", text)
        self.assertEqual(written["rows"][2]["info"]["made up"], "{1, 2}")
        self.assertIsNone(written["rows"][11]["committed"])
        self.assertIn(f"VERDICT: {report['verdict']}\n", text)

    def test_rows_that_are_not_computable_in_other_ways(self):
        """A number of a rule that cannot be read, a guard that fails, a number read as a p that is none, a share
        that cannot be derived: each such row is NOT_COMPUTABLE, and the round's check of the report takes it."""
        def with_number(text, pattern, new):
            m = re.search(pattern, text, re.M)
            return text[:m.start(1)] + new + text[m.end(1):]
        r528 = swap(M.committed_text("r528_vowel_harmony_ocp"),
                    "identity  NULL-1: obs=0.2760 null=0.2695", "identity  NULL-1: obs=nan null=0.2695")
        r489 = swap(M.committed_text("r489_robustness_audit"), "point=0.2060  95% CI [0.0390, 0.4669]",
                    "point=nan  95% CI [nan, nan]")
        r552 = M.committed_text("r552_survivorship_corrected_economy").replace("non-HT observed", "elsewhere observed")
        r555 = with_number(M.committed_text("r555_khania_tablet_archive"), M.claim_of("C23")["q"]["p"][0], "1.5")
        r527 = with_number(M.committed_text("r527_arithmetic_error_typology"),
                           M.claim_of("C04")["q"]["testable"][0], "0")
        texts = {"r528_vowel_harmony_ocp": r528, "r489_robustness_audit": r489,
                 "r552_survivorship_corrected_economy": r552, "r555_khania_tablet_archive": r555,
                 "r527_arithmetic_error_typology": r527}
        d, text, tsv = self.run_to_outputs(made_side(), made_side(texts))
        rows = {r["id"]: r for r in d["rows"]}
        self.assertEqual({c: r["status"] for c, r in rows.items() if r["status"] not in ("HOLDS", "FAILS")},
                         {c: "NOT_COMPUTABLE" for c in ("C04", "C09", "C19", "C23", "C26")})
        self.assertEqual(rows["C16"]["status"], "FAILS")
        self.assertEqual({c: rows[c]["why"] for c in ("C04", "C09", "C19", "C23", "C26")}, {
            "C04": "a registered quantity is missing",
            "C09": "C09.interval: the pattern matches 0 time(s), 1 registered",
            "C19": "C19: 8 rows of the nine type-level tests, 9 registered",
            "C23": "a Monte Carlo p is read that does not lie between 0 and 1: ['p']",
            "C26": "C26: the first match is not the Haghia Triada side"})
        for cid in ("C09", "C19", "C23", "C26"):            # the quantities were read; no count was made
            self.assertTrue(all(v is not None for v in rows[cid]["current"].values()), cid)
            self.assertIsNone(rows[cid]["joint"], cid)
        self.check_report(d, text, tsv)

    def test_a_claim_with_many_p_values_on_the_line(self):
        row_old = ("identity  NULL-1: obs=0.2760 null=0.2695+-0.0067 z=+0.97 p_hi=0.1769 p_lo=0.8336 -> "
                   "NULL (within chance band)")
        r528 = swap(M.committed_text("r528_vowel_harmony_ocp"), row_old, row_old.replace("p_hi=0.1769", "p_hi=0.0120"))
        d, text, tsv = self.run_to_outputs(made_side(), made_side({"r528_vowel_harmony_ocp": r528}))
        rows = {r["id"]: r for r in d["rows"]}
        self.assertEqual((rows["C19"]["status"], rows["C19"]["joint"]["tried"]),
                         ("ON_THE_LINE", ["identity NULL-1 p_hi"]))
        self.assertIn("      Monte Carlo p values: 18; tried together: 1; the claim is met in 2 of the 3 "
                      "combinations\n", text)
        self.assertEqual(d["verdict_of_the_other_29"], "SYNOPSIS_UNVERIFIED_IN_PART")
        self.check_report(d, text, tsv)

    def test_the_registered_branch_of_main_on_stand_ins(self):
        """main() past the gates, with the gates, the two sides and the writing of the outputs replaced by stand-ins
        that record what is asked of them: which corpus, strict or not, where the outputs go. No corpus is opened."""
        asked = []

        def gates(registered):
            asked.append(("gates", registered))
            return self.committed

        def reports(r744, old):                 # the two committed reports are held to the layer before a side is made
            asked.append(("reports", r744["verdict"], old["verdict"]))

        def side(tag, corpus, strict):
            asked.append(("side", tag, Path(corpus), strict))
            return made_side()

        def write_outputs(report, folder=None):
            asked.append(("write", folder, report["rehearsal"], len(report["rows"])))
            M._out[:] = ["the results text of a stand-in"]
            return [Path("a"), Path("b"), Path("c")]
        keep = (M.gates, M.check_reports, M.side, M.write_outputs)
        M.gates, M.check_reports, M.side, M.write_outputs = gates, reports, side, write_outputs
        try:
            self.assertTrue(M.gates is gates and M.side is side and M.write_outputs is write_outputs)
            with contextlib.redirect_stdout(io.StringIO()) as out:
                registered = M.main([])
            first = list(asked)
            del asked[:]
            with contextlib.redirect_stdout(io.StringIO()) as out_rehearsal:
                rehearsal = M.main(["--baseline"])
        finally:
            M.gates, M.check_reports, M.side, M.write_outputs = keep
        base, cur = M.r712().BASELINE, M.current_corpus()
        self.assertNotEqual(Path(base), Path(cur))
        held = ("reports", self.r744["verdict"], self.old["verdict"])
        self.assertEqual(held, ("reports", "DIFFERENCE_CONFOUNDED", "SYNOPSIS_REVISED"))
        self.assertEqual(first, [("gates", True), held, ("side", "baseline", Path(base), True),
                                 ("side", "current", Path(cur), False), ("write", None, None, 30)])
        self.assertEqual(asked, [("gates", False), held, ("side", "baseline", Path(base), True),
                                 ("write", M.RUNS_DIR / "rehearsal", "the baseline stands in the place of the current "
                                                                    "corpus: no result", 30)])
        self.assertEqual((registered["rehearsal"], rehearsal["rehearsal"] is None), (None, False))
        self.assertIn("REHEARSAL (the baseline in the place of the current corpus; no result). Outputs: a, b, c",
                      out_rehearsal.getvalue())
        self.assertEqual(out.getvalue(), "the results text of a stand-in\n")     # the registered run prints its text
        self.assertEqual([M.OUT_JSON.relative_to(ROOT).as_posix(), M.OUT_TSV.relative_to(ROOT).as_posix(),
                          M.OUT_RESULTS.relative_to(ROOT).as_posix()],
                         ["reports/r745/synopsis_on_computed_quantities.json", "reports/r745/claims.tsv",
                          "analysis/r745_synopsis_on_computed_quantities_results.txt"])

    def test_an_errors_text_that_utf8_cannot_hold_does_not_stop_the_outputs(self):
        error = "Traceback ...\nValueError: no such sign \ud800 in the grid"
        cur = made_side(errors={"r564_target_309family": error})
        report = M.report_of(M.claim_rows(self.committed, made_side(), cur, self.r744), self.old, cur, rehearsal=True)
        with tempfile.TemporaryDirectory() as d:
            paths = M.write_outputs(report, Path(d))
            sizes = [p.stat().st_size for p in paths]
            raw = [p.read_bytes() for p in paths]
            written = json.loads(paths[0].read_bytes().decode("utf-8"))
            text = paths[2].read_bytes().decode("utf-8")
        self.assertTrue(all(n > 1000 for n in sizes), sizes)
        for name, data in zip(("the report", "the table", "the results text"), raw):   # LF, and a line end at the end
            self.assertTrue(data.endswith(b"\n") and not data.endswith(b"\n\n") and b"\r" not in data, name)
        # the half pair is written as its escape where the error enters, so the three outputs hold the same string
        as_written = "Traceback ...\nValueError: no such sign \\ud800 in the grid"
        self.assertEqual(M.plain(error), as_written)
        self.assertEqual((M.plain("plain text, é, 𐘀"), M.plain(None), M.plain(7)), ("plain text, é, 𐘀", "None", "7"))
        self.assertEqual(written["run_errors"]["r564_target_309family"], as_written)
        self.assertEqual(report["run_errors"]["r564_target_309family"], as_written)
        self.assertIn("      why: the source's run failed: ValueError: no such sign \\ud800 in the grid\n", text)
        self.assertEqual(len(written["rows"]), 30)
        self.assertEqual({r["id"]: r["why"] for r in written["rows"] if "ud800" in r["why"]},
                         {"C28": "the source's run failed: ValueError: no such sign \\ud800 in the grid"})
        self.check_report(written, text, raw[1].decode("utf-8"))       # the round's own check holds on such a report
        self.assertEqual((M.brief("a \ud800 b"), M.last_line("x\n  y \ud800 ")), ("a \\ud800 b", "y \\ud800"))
        side_error = made_side()
        of_250 = "AssertionError: " + "y" * 234                 # longer than a reason's last line: kept whole here
        side_error.update(under_l=None, under_l_error="ValueError: \ud800", notation=None, notation_error=of_250)
        got = M.report_of(M.claim_rows(self.committed, made_side(), side_error, self.r744), self.old, side_error, True)
        self.assertEqual(got["side_errors"], {"notation": of_250, "under_l": "ValueError: \\ud800"})
        self.assertEqual(len(of_250), 250)
        # the last net, apart from plain(): half a pair that reaches a text by another way (here it is put into a
        # row of a report) does not stop the outputs either; all three are written, with the escape
        report["rows"][0]["why"] = "made up \ud800"
        with tempfile.TemporaryDirectory() as d:
            paths = M.write_outputs(report, Path(d))
            net = [p.read_bytes() for p in paths]
        self.assertTrue(all(len(x) > 1000 for x in net), [len(x) for x in net])
        self.assertEqual(json.loads(net[0].decode("utf-8"))["rows"][0]["why"], "made up \ud800")
        self.assertIn(b"made up \\ud800", net[1])
        self.assertIn(b"      why: made up \\ud800" + b"\n", net[2])

    def test_the_reports_script_hash_is_of_the_text(self):
        """The hash of the script in the report is of its text, whatever the line ends of the file that ran: the
        test's SCRIPT_SHA256 is of the text as well."""
        with tempfile.TemporaryDirectory() as d:
            copy_ = Path(d) / "script_with_the_other_line_ends.py"
            data = SCRIPT.read_bytes()
            lf = data.replace(b"\r\n", b"\n")
            # the other line ends than the script's own file has here (git may have written it with CR LF)
            copy_.write_bytes(lf.replace(b"\n", b"\r\n") if data == lf else lf)
            self.assertNotEqual(M.sha256(copy_), M.sha256(SCRIPT))
            self.assertEqual(M.text_sha(copy_), M.text_sha(SCRIPT))
            keep = M.__file__
            try:
                M.__file__ = str(copy_)
                report = M.report_of(M.claim_rows(self.committed, made_side(), made_side(), self.r744), self.old,
                                     made_side(), rehearsal=True)
            finally:
                M.__file__ = keep
        self.assertEqual(report["script_text_sha256"], M.text_sha(SCRIPT))
        self.assertEqual(report["python"], sys.version.split()[0])

    def test_the_three_outputs_are_made_before_one_is_written(self):
        report = M.report_of(M.claim_rows(self.committed, made_side(), made_side(), self.r744), self.old, made_side(),
                             rehearsal=True)
        keep = M.write_results
        with tempfile.TemporaryDirectory() as d:
            try:
                def stops(r):
                    raise RuntimeError("made up")
                M.write_results = stops
                with self.assertRaises(RuntimeError):
                    M.write_outputs(report, Path(d) / "out")
            finally:
                M.write_results = keep
            self.assertEqual(list(Path(d).iterdir()), [])
            self.assertEqual(len(M.write_outputs(report, Path(d) / "out")), 3)
            self.assertEqual(sorted(p.name for p in (Path(d) / "out").iterdir()),
                             sorted([M.OUT_JSON.name, M.OUT_TSV.name, M.OUT_RESULTS.name]))

    def test_an_unknown_argument_stops_before_anything_is_read(self):
        keep, seen = M.gates, []
        try:
            def reached(registered):
                seen.append(registered)
                raise KeyError("the gates were reached")
            M.gates = reached
            for argv in (["--chek"], ["--check", "--table"], ["check"], ["--baseline", "x"], [""]):
                with self.assertRaises(SystemExit) as e:
                    M.main(argv)
                self.assertIn("unknown arguments", str(e.exception), argv)
            self.assertEqual(seen, [])
            for argv in ([], ["--check"], ["--table"], ["--baseline"]):
                with self.assertRaises(KeyError):
                    M.main(argv)
            self.assertEqual(seen, [True, False, False, False])     # the run without an argument is the registered one
        finally:
            M.gates = keep
        self.assertEqual(M.MODES, ("--check", "--table", "--baseline"))

    def test_run_sources_on_a_stand_in_for_r712s_runs(self):
        """The text of a run that ended in an error is not read, and a run without a results file has no text."""
        import types
        real, names = M.r712(), M.sources()
        runs = {s: {"error": None, "written": {f"analysis/{s}_results.txt": "x"}, "reads": ["data/corpus.json"]}
                for s in names}
        somewhere = "C" + ":/somewhere"                   # a checkout's folder on some machine, as a traceback has it
        runs[names[0]]["error"] = f'Traceback\n  File "{somewhere}/analysis/x.py", line 1\nIndexError: boom'
        runs[names[1]]["written"] = {}
        runs[names[4]]["error"] = "ValueError: half a pair \ud800"      # as json reads it out of a manifest
        long = ("Traceback (most recent call last):\n" + "".join(f'  File "x.py", line {i}, in f\n' for i in range(40))
                + "KeyError: the end of a long traceback")
        runs[names[5]]["error"] = long
        stand = types.SimpleNamespace(
            CLAIMS=real.CLAIMS, rel_error=real.rel_error,
            run_batch=lambda jobs: {(s, tag): runs[s] for s, tag, _corpus, _up in jobs},
            results_text=lambda run, s: f"text of {s}" if run.get("written") else None)
        keep = M.r712
        try:
            M.r712 = lambda: stand
            got = M.run_sources("made_up", Path("nowhere"))
            runs[names[2]]["reads"] = [f"analysis/{names[3]}_results.txt"]
            with self.assertRaises(SystemExit):
                M.run_sources("made_up", Path("nowhere"))
        finally:
            M.r712 = keep
        self.assertEqual(sorted(got), names)
        self.assertEqual((got[names[0]]["text"], got[names[0]]["error"]),
                         (None, 'Traceback\n  File "analysis/x.py", line 1\nIndexError: boom'))
        self.assertEqual((got[names[1]]["text"], got[names[1]]["error"]), (None, None))
        self.assertEqual((got[names[2]]["text"], got[names[2]]["written"]),
                         (f"text of {names[2]}", [f"analysis/{names[2]}_results.txt"]))
        # an error's text is made plain where it enters: the half pair is its escape from here on
        self.assertEqual((got[names[4]]["text"], got[names[4]]["error"]), (None, "ValueError: half a pair \\ud800"))
        # of a long error the END is kept (a traceback ends with the error): its last 300 characters
        self.assertGreater(len(long), 900)
        self.assertEqual(got[names[5]]["error"], long[-300:])
        self.assertEqual(M.last_line(got[names[5]]["error"]), "KeyError: the end of a long traceback")

    def test_notation_side_on_a_stand_in_for_r742s_capture(self):
        """notation_side() with R742's own recipe and notation rule on a made-up capture: two tokens of one notation
        type in the core, a notation word of the core that R572 moves, one outside the core, a word written with
        '+' (no notation word by R742's rule), two words that are none."""
        m742 = M._load("r742_for_r745", M.R742_SCRIPT)

        def slot(raw, oo, tier="OPAQUE"):
            return {"raw": raw, "type": raw, "oo": oo, "tier": tier, "register": "ADMIN"}
        slots = [slot("MA-RI-[?]-I", 1), slot("MA-RI-[?]-I", 1), slot("SU-[?]", 1), slot("[?]-KI-PU", 1),
                 slot("[?]-NA", 0, "FUNCTION"), slot("QA+[?]+PU", 1), slot("DA-RE", 1), slot("PA-I-TO", 1),
                 slot("KU-RO", 0, "READ"), slot("A-DU", 0, "FUNCTION"), slot("A-DU", 0, "FUNCTION")]
        cap = {"slots": slots, "moved_type_set": ["[?]-KI-PU", "DA-RE"], "allN": 40, "NSLOT": len(slots),
               "numN": 40 - len(slots), "oo_remaining": 99}
        self.assertEqual([m742.is_notation_word(s["raw"]) for s in slots],
                         [True, True, True, True, True, False, False, False, False, False, False])
        keep = m742.capture
        try:
            m742.capture = lambda stem, corpus, tag: cap
            got = M.notation_side("made_up", Path("nowhere"))
        finally:
            m742.capture = keep
        # the core: 7 slots; moved: [?]-KI-PU and DA-RE; the legacy residue 5 of 40
        # notation words of the core: 4, of which one is moved: the residue 5 - 3 = 2 of 40 - 4 = 36
        self.assertEqual(got["c13"], {"q": {"residue": 2.0, "residue_pct": 100 * 2 / 36}, "notation_words": 4,
                                      "everything_written": 36, "numerator_only_pct": 100 * 2 / 40,
                                      "legacy_by_the_capture": {"residue": 5, "everything_written": 40,
                                                                "core_tokens": 7, "oo_moved": 2}})
        self.assertEqual(got["words"], {"tokens": 5, "types": 4, "universe_tokens": 11, "universe_types": 9,
                                        "tiers_of_the_types_in_the_capture": {"FUNCTION": 1, "OPAQUE": 3}})

    def test_side_records_an_error_on_the_corpus_under_test_and_stops_on_the_baseline(self):
        keep = (M.run_sources, M.notation_side, M.c22_under_l)
        try:
            M.run_sources = lambda tag, corpus: {"made": "up"}

            def stop(tag, corpus):
                raise SystemExit("refused: the data scored\n   as made up")     # an error's text on one line

            def crash(tag, corpus):
                raise AssertionError((2991, 2990))
            M.notation_side, M.c22_under_l = crash, stop
            got = M.side("current", Path("nowhere"), strict=False)
            self.assertEqual(got, {"runs": {"made": "up"}, "notation": None,
                                   "notation_error": "AssertionError: (2991, 2990)", "under_l": None,
                                   "under_l_error": "SystemExit: refused: the data scored as made up"})
            with self.assertRaises(AssertionError):
                M.side("baseline", Path("nowhere"), strict=True)
            M.notation_side = lambda tag, corpus: {"n": 1}
            with self.assertRaises(SystemExit):
                M.side("baseline", Path("nowhere"), strict=True)
            M.c22_under_l = lambda tag, corpus: {"l": 1}
            self.assertEqual(M.side("baseline", Path("nowhere"), strict=True),
                             {"runs": {"made": "up"}, "notation": {"n": 1}, "notation_error": None,
                              "under_l": {"l": 1}, "under_l_error": None})
        finally:
            M.run_sources, M.notation_side, M.c22_under_l = keep


@unittest.skipUnless(all(os.environ.get(v) and Path(os.environ[v]).is_dir()
                         for v in ("LINA_R712_RUNS", "LINA_R742_RUNS", "LINA_R745_RUNS")),
                     "needs the run caches of R712, R742 and R745 (LINA_R712_RUNS, LINA_R742_RUNS, LINA_R745_RUNS)")
class Rehearsal(ReportChecks, unittest.TestCase):
    def test_the_baseline_in_the_place_of_the_current_corpus(self):
        with contextlib.redirect_stdout(io.StringIO()):
            d = M.main(["--baseline"])
        self.assertEqual({r["id"]: r["status"] for r in d["rows"] if r["status"] != "HOLDS"}, {"C16": "FAILS"})
        self.assertTrue(d["rehearsal"])
        rows = {r["id"]: r for r in d["rows"]}
        self.assertEqual({t: x["label"] for t, x in rows["C22"]["under_L"]["baseline"]["tests"].items()},
                         rows["C22"]["under_L"]["baseline"]["committed_labels"])
        self.assertEqual({(x["nperm"], tuple(x["calls"]) == tuple(x["calls_at_r733s_width"]))
                          for x in rows["C22"]["under_L"]["baseline"]["tests"].values()}, {(1000000, True)})
        self.check_baseline_under_l(d)
        self.assertEqual(rows["C13"]["notation"]["baseline"]["notation_words"], 0)
        self.assertEqual(rows["C10"]["notation"]["baseline"],
                         {"tokens": 0, "types": 0, "universe_tokens": 3591, "universe_types": 1237,
                          "tiers_of_the_types_in_the_capture": {}})
        folder = M.RUNS_DIR / "rehearsal"
        written = json.loads((folder / M.OUT_JSON.name).read_text(encoding="utf-8"))
        self.check_report(written, (folder / M.OUT_RESULTS.name).read_text(encoding="utf-8"),
                          (folder / M.OUT_TSV.name).read_text(encoding="utf-8"))


@unittest.skipUnless(REPORT.exists(), "the registered run has not been made")
class Report(ReportChecks, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.loads(REPORT.read_text(encoding="utf-8"))

    def test_the_run_is_the_registered_one(self):
        d = self.d
        self.assertIsNone(d["rehearsal"])
        self.assertEqual(d["registration"]["text_sha256"], REGISTRATION_SHA256)
        self.assertEqual(d["inputs"]["baseline_sha256"], M.BASELINE_SHA256)
        self.assertEqual(d["inputs"]["current_sha256"], M.CURRENT_SHA256)
        for k, v in M.PINS.items():
            if k != "registration":
                self.assertEqual(d["inputs"][k], v, k)
        constants = d["constants"]
        self.assertEqual((constants["band_z"], constants["joint_all"], constants["joint_cap"]), (3.0, 6, 10))
        self.assertEqual(constants["tolerance"], M.TOLERANCE)
        self.assertEqual(constants["criterion"], M.CRITERION)
        self.assertEqual(constants["c22_parser"], "L")
        self.assertEqual(d["script_text_sha256"], SCRIPT_SHA256)
        rows = {r["id"]: r for r in d["rows"]}
        rep = json.loads(M.R744_REPORT.read_text(encoding="utf-8"))
        self.assertEqual(rows["C16"]["current"], {"r744_verdict": rep["verdict"], "p": rep["test"]["p"],
                                                  "robust": rep["leave_one_out"]["robust"],
                                                  "power_at_f1": rep["positive_control"]["power_at_f1"]})
        self.check_baseline_under_l(d)
        under = rows["C22"]["under_L"]["current"]
        if under is not None:
            self.assertEqual((under["corpus_sha256"], under["shuffles"], under["band_se"], under["r733s_band_se"]),
                             (M.CURRENT_SHA256, 1000000, 3.0, 2))
            self.assertEqual({t: (x["nperm"], x["seed"]) for t, x in under["tests"].items()},
                             {"H1": (1000000, 7330001), "H2": (1000000, 7330002), "H4": (1000000, 7330004),
                              "H3": (1000000, 7330005)})

    def test_the_report_the_results_text_and_the_table(self):
        self.check_report(self.d, RESULTS.read_text(encoding="utf-8"), TSV.read_text(encoding="utf-8"))

    # the three outputs as the registered run wrote them (2026-12-18; one start), by the hash of their text
    OUTPUTS = {REPORT: "69b0aa630cea4e76cac55696547b42e880c0d35addc07cd5ecfd1f67ddcc6b88",
               TSV: "a126196cb379fbcaf780e9e5c0a285389c6b8012820ba4db1c29c6385b119204",
               RESULTS: "793094f5a13aae7ce6fa599a42c4e52dd86b4ab12b7da46aefde26fc2aa7de89"}
    STATUSES = {"HOLDS": ["C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C18", "C19", "C20", "C21", "C22",
                          "C23", "C24", "C26", "C27", "C29", "C30"],
                "HOLDS_MOVED": ["C09", "C10", "C11", "C12", "C14", "C15", "C17", "C25"],
                "ON_THE_LINE": [], "TURNS_ON_NOTATION": ["C13"], "FAILS": ["C16"], "NOT_COMPUTABLE": ["C28"],
                "NOT_REPRODUCED": [], "NOT_DECIDED": []}
    # lines of the results text whose numbers the documents cite (docs/REEVALUATION_2026_09.md, section 41; STATE.md;
    # FINDINGS.md; PAPER_admin_system.md; analysis/README.md), word for word
    CITED = (
        "      the rule reads: ci_lo = 40; ci_hi = 79.1667",
        "      C                                 1 -> 1",
        "      Q                              0.21 -> 0.11",
        "      the rule reads: ci_lo = 0.0417; ci_hi = 0.3993",
        "      types                          1237 -> 954",
        "      read                          6.548 -> 8.91",
        "      func                          74.78 -> 65.62",
        "      opaque                        18.67 -> 25.47",
        "      notation words: 83 tokens of 71 types (the legacy reader: HOLDS_MOVED); R572's tier of those types "
        "before its v3 moves, from R742's capture: {'FUNCTION': 1, 'OPAQUE': 70}",
        "        set aside, worst corner: READ 9.63%, FUNCTION 62.85%, OPAQUE 27.52% of 883: the criterion is met",
        "        set aside, best corner: READ 1.59%, FUNCTION 70.89%, OPAQUE 27.52% of 883: the criterion is met",
        "      tokens                         3591 -> 2991",
        "      read                          15.87 -> 18.86",
        "      func                          68.11 -> 67.7",
        "      opaque                        16.01 -> 13.44",
        "        set aside, worst corner: READ 19.39%, FUNCTION 66.78%, OPAQUE 13.82% of 2908: the criterion is met",
        "        set aside, best corner: READ 16.54%, FUNCTION 69.64%, OPAQUE 13.82% of 2908: the criterion is met",
        "      share                          85.8 -> 82.7",
        "      read_signs_pct                 41.2 -> 41.4",
        "      residue                         210 -> 242",
        "      residue_pct                   3.988 -> 5.198",
        "      the notation rule: 71 words set aside; residue 171, 3.73% of 4585 (the legacy reader: FAILS)",
        "      ceiling_types_pct             84.48 -> 76.83",
        "      ceiling_tokens_pct            94.01 -> 91.68",
        "      formula_pct                    95.5 -> 94.3",
        "      m0                            0.751 -> 0.772",
        "      cert_p                       0.9064 -> 0.2949",
        "      Monte Carlo p values: 18; none changes a quantity at an end of its interval",
        "      t1                             ZERO -> ZERO",
        "      T3 flags: A-DU; A-TA-I-*301-WA-JA",
        "      the rule reads: p_ex2 = 0.104; p_br = 0.959",
        "      under L, H1: REJECTED (p = 0.000027, 193 units; calls ['REJECTED'])",
        "      under L, H2: SUPPORTED (p = 0.006647, 48 units; calls ['SUPPORTED'])",
        "      under L, H4: UNDETERMINED (p = 0.043968, 13 units; calls ['UNDETERMINED'])",
        "      under L, H3: UNDETERMINED (p = 0.517183, 7 units; calls ['UNDETERMINED'])",
        "      R525's own parser: FAILS",
        "      s1_p                         0.6702 -> 0.6362",
        "      s2_p                         0.4023 -> 0.3663",
        "      expected                       32.4 -> 20",
        "      why: the source's run failed: IndexError: list index out of range",
        "  the other 29 claims alone would give: SYNOPSIS_UNVERIFIED_IN_PART",
        "  r564_target_309family: IndexError: list index out of range",
    )

    def test_the_three_outputs_are_the_registered_runs(self):
        for path, sha in self.OUTPUTS.items():
            self.assertEqual(M.text_sha(path), sha, path.name)

    def test_the_run_as_the_documents_cite_it(self):
        d = self.d
        self.assertEqual((d["verdict"], d["verdict_of_the_other_29"]),
                         ("SYNOPSIS_REVISED", "SYNOPSIS_UNVERIFIED_IN_PART"))
        self.assertEqual(d["by_status"], self.STATUSES)
        self.assertEqual([(x["id"], x["r712"], x["r745"]) for x in d["changed_against_r712"]],
                         [("C10", "FAILS", "HOLDS_MOVED"), ("C12", "HOLDS", "HOLDS_MOVED"),
                          ("C13", "HOLDS_MOVED", "TURNS_ON_NOTATION"), ("C21", "NOT_REPRODUCED", "HOLDS"),
                          ("C22", "FAILS", "HOLDS"), ("C28", "RUN_FAIL", "NOT_COMPUTABLE")])
        self.assertEqual((sorted(d["run_errors"]), d["side_errors"]), (["r564_target_309family"], {}))
        lines = RESULTS.read_text(encoding="utf-8").split("\n")
        for line in self.CITED:
            self.assertIn(line, lines, line)
        rows = {r["id"]: r for r in d["rows"]}
        # the seven claims whose Monte Carlo p values are tried together are met in every combination
        met = {c: (r["joint"]["met"], r["joint"]["combinations"]) for c, r in rows.items()
               if r.get("joint") and r["joint"]["tried"]}
        self.assertEqual(met, {"C01": (3, 3), "C17": (3, 3), "C21": (9, 9), "C23": (3, 3), "C24": (9, 9),
                               "C29": (81, 81), "C30": (81, 81)})
        # bases that no line of the results text holds: C06's pairs (the committed run has 77), C21's names
        self.assertEqual((rows["C06"]["info"], rows["C06"]["info_committed"]),
                         ({"concordant": 23, "discordant": 0}, {"concordant": 77, "discordant": 0}))
        self.assertEqual((rows["C21"]["info"], rows["C21"]["info_committed"]),
                         ({"exact_observed": 4, "bridges_observed": 19}, {"exact_observed": 5, "bridges_observed": 31}))
        self.assertEqual((rows["C12"]["info"], rows["C14"]["info"]),
                         ({"signs": 307, "read_signs": 127},
                          {"types": 954, "tokens": 2991, "floor_types": 221, "floor_tokens": 249}))
        ps = rows["C19"]["ps"]["current"]                    # eighteen p values, between 0.24 and 0.77
        self.assertEqual((len(ps), min(ps.values()), max(ps.values())), (18, 0.2434, 0.7716))
        # the notation words: 83 tokens of 71 types among all lexical slots, 71 of the tokens in the core
        self.assertEqual((rows["C10"]["notation"]["current"]["tokens"], rows["C10"]["notation"]["current"]["types"],
                          rows["C13"]["notation"]["current"]["notation_words"]), (83, 71, 71))
        self.assertEqual(rows["C13"]["notation"]["current"]["legacy_by_the_capture"],
                         {"residue": 242, "everything_written": 4656, "core_tokens": 250, "oo_moved": 8})
        # under parser L: H4 and H3 are R733's registered streams of R732's layer, number for number; every test
        # has one call, the same at this round's width and at R733's
        l732 = json.loads(R733_REPORT.read_text(encoding="utf-8"))["states"]["r732"]["L"]["fresh"]
        under = rows["C22"]["under_L"]["current"]["tests"]
        for t in ("H4", "H3"):
            self.assertEqual({k: under[t][k] for k in l732[t]}, l732[t], t)
        for side in ("baseline", "current"):
            for t, x in rows["C22"]["under_L"][side]["tests"].items():
                self.assertEqual((len(x["calls"]), x["calls"]), (1, x["calls_at_r733s_width"]), (side, t))
        self.assertEqual({t: x["branch"] for t, x in under.items()},
                         {"H1": "|effect| < 0.05", "H2": "p < 0.01 and effect >= 0.10", "H4": "0.01 <= p < 0.05",
                          "H3": "n 7 < 8"})
        self.assertEqual((rows["C22"]["legacy_status"], rows["C22"]["current"]["H2"], rows["C22"]["current"]["H4"]),
                         ("FAILS", "UNDETERMINED", "REJECTED"))


if __name__ == "__main__":
    unittest.main()
