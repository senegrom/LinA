"""R745 after the run (analysis/r745_after_the_run.py; post hoc, no weight). The checks hold, on made-up inputs that
need no run cache: the counting of the notation words, of R572's row of types and of its floor (a word told by its
token, the tiers taken from the traced run and not from the capture, the floor's edge at three occurrences); the
row of tokens with the words set aside, by subtraction, and not given where a notation word is of a moved type; the
traced run beside the capture and its stops; part A on made-up rows (a discordant pair, openers that differ between
the two runs, the line of C13 where 5% is a whole number); part B's stops against the registered report and against
R572's own counts; the script's main() from a made-up report to its two outputs, with every stop before anything is
written (a run cache inside the repository stops it before the capture is asked for; a capture whose run failed
stops it); the parent of the traced run on a stand-in for the child process (a run cache inside the repository, an
error in the dump, no dump, the results text beside R712's cached run); the child on a stand-in for R712's sandbox
that runs a made-up main() under R572's file name, writes a manifest as the sandbox does and leaves open() replaced
(a main() that fails early, late, or lacks a name); and the two ways to start the script, with the file itself run
as a script for each. These tests run in a made-up repository of their own: the script's root, its paths and the
working folder are pointed there, and the stand-ins refuse a path that leads elsewhere. On the committed outputs:
part A as the registered report gives it, part B's counts against the registered report, its arithmetic from its
own counts, and the results text with the lines that the documents cite. With the run caches of R712, R742 and R745
at hand the whole report is built again from R742's capture and a fresh traced run of R572.

Since R746 (step G13) the current corpus is no longer the layer of the registered run, and the script stops on it
(its committed report stands; it is not run again): one check holds that stop. The check that builds the whole
report again gives the script R743's layer: rebuilt in memory by R710's build(with_r746=False), held to the hash
that the registered script pins, written to a temporary file, with R712's path of the current corpus pointed at it
for the length of the check and put back after it. R712's and R742's run caches hold their runs by the hash of the
corpus file's content, so that the runs of that layer are found under the other path."""
import builtins
import contextlib
import hashlib
import shutil
import importlib.util
import io
import json
import os
import runpy
import sys
import tempfile
import traceback
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r745_after_the_run.py"
REGISTERED_REPORT = ROOT / "reports" / "r745" / "synopsis_on_computed_quantities.json"
REPORT = ROOT / "reports" / "r745" / "after_the_run.json"
RESULTS = ROOT / "analysis" / "r745_after_the_run_results.txt"
DIFFER = "types_whose_tier_after_the_moves_is_not_the_captures_with_the_moved_types_in_function"
SUMMED = "token_row_summed_by_the_types_tiers"
BY_TYPE = "tokens_by_the_tier_of_their_type"


def load():
    name = "r745_after_the_run"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


A = load()


@contextlib.contextmanager
def r743_layer_as_the_current_corpus():
    """For the length of a check the registered script's current corpus (R712's path of it) is a temporary file
    with R743's layer, the layer of the registered run: rebuilt in memory by R710's build(with_r746=False) and held
    to the hash that the registered script pins. The path is put back when the check is left."""
    m = A.registered()
    r712 = m.r712()
    name = "r710_current_corpus"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / "analysis" / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    layer = sys.modules[name].build(with_r746=False)[1]
    data = (json.dumps(layer, ensure_ascii=False, indent=0) + "\n").encode("utf-8")
    if hashlib.sha256(data).hexdigest() != m.CURRENT_SHA256:
        raise AssertionError("R710's build(with_r746=False) is not the layer that R745's registered script pins")
    saved = r712.CURRENT
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "linear_a_current.json"
        path.write_bytes(data)
        r712.CURRENT = path
        try:
            yield path
        finally:
            r712.CURRENT = saved


def notation(raw: str) -> bool:
    return "[?]" in raw


def within(folder, path) -> bool:
    """Whether `path` leads into `folder` (links and `..` followed)."""
    folder, path = os.path.realpath(folder), os.path.realpath(path)
    return path == folder or path.startswith(folder + os.sep)


@contextlib.contextmanager
def own_root():
    """For the length of a call the script's root, its paths, its own file name and the working folder are a
    made-up repository in a folder of the test's own, so that whatever a wrong script builds from its root or from
    its own place, or leaves relative, lands there and not in the repository. Gives the made-up repository, a
    folder beside it for what must lie outside a repository, and the folder that holds both."""
    keep = (A.ROOT, A.REGISTERED, A.REPORT, A.OUT_JSON, A.OUT_RESULTS, os.getcwd(), A.__file__)
    with tempfile.TemporaryDirectory() as d:
        whole = Path(os.path.realpath(d))
        root, outside = whole / "repository", whole / "outside"
        for folder in (root / "analysis", root / "reports" / "r745", root / "tests", outside):
            folder.mkdir(parents=True)
        A.ROOT = root
        A.REGISTERED = root / "analysis" / "r745_synopsis_on_computed_quantities.py"
        A.REPORT = root / "reports" / "r745" / "synopsis_on_computed_quantities.json"
        A.OUT_JSON = root / "reports" / "r745" / "after_the_run.json"
        A.OUT_RESULTS = root / "analysis" / "r745_after_the_run_results.txt"
        A.__file__ = str(root / "analysis" / SCRIPT.name)   # the functions read the module's name at the call
        os.chdir(root)
        try:
            yield types.SimpleNamespace(root=root, outside=outside, whole=whole)
        finally:
            os.chdir(keep[5])
            A.ROOT, A.REGISTERED, A.REPORT, A.OUT_JSON, A.OUT_RESULTS = keep[:5]
            A.__file__ = keep[6]


def link(target: Path, at: Path) -> bool:
    """A link at `at` that leads to the folder `target` (a symbolic link, or a junction where Windows refuses one);
    False where neither can be made."""
    try:
        os.symlink(target, at, target_is_directory=True)
        return True
    except (OSError, NotImplementedError):
        try:
            import _winapi
            _winapi.CreateJunction(str(target), str(at))
            return True
        except (ImportError, OSError, AttributeError):
            return False


def unlink(at: Path) -> None:
    for remove in (os.unlink, os.rmdir):
        try:
            remove(at)
            return
        except OSError:
            pass


def slots_of(*rows) -> list:
    """Slots of a made-up capture from rows (letter, raw, type, tier before the moves, occurrences, in the core)."""
    return [{"rid": f"{letter}{i}", "raw": raw, "type": typ, "tier": tier, "oo": oo}
            for letter, raw, typ, tier, n, oo in rows for i in range(n)]


def capture_one() -> dict:
    """Nine types, twenty tokens: one READ, two FUNCTION (one a notation word), six OPAQUE (three notation words,
    one type that R572 moves)."""
    return {"stem": "made up", "moved_type_set": ["KA"], "identical_to_r712_run": True, "slots": slots_of(
        ("a", "KU-RO", "KU-RO", "READ", 3, 0), ("b", "A-DU", "A-DU", "FUNCTION", 1, 0),
        ("c", "X-[?]", "X-[?]", "OPAQUE", 1, 1), ("d", "[?]", "[?]", "OPAQUE", 4, 0),
        ("e", "Y-[?]", "Y-[?]", "OPAQUE", 2, 1), ("f", "KA", "KA", "OPAQUE", 5, 0), ("g", "QE", "QE", "OPAQUE", 1, 1),
        ("h", "F-[?]", "F-[?]", "FUNCTION", 1, 0), ("i", "RE-ZA", "RE-ZA", "OPAQUE", 2, 1))}


def trace_one() -> dict:
    """What a traced run of R572 would hold for capture_one(): the moved type in FUNCTION, nothing else changed. Its
    row of tokens is made up so that none of its three counts is the sum over the types' tiers (3 / 7 / 10), and
    so that it gives three different counts with the notation words set aside."""
    return {"tiers_after_the_moves": {"KU-RO": "READ", "A-DU": "FUNCTION", "X-[?]": "OPAQUE", "[?]": "OPAQUE",
                                      "Y-[?]": "OPAQUE", "KA": "FUNCTION", "QE": "OPAQUE", "F-[?]": "FUNCTION",
                                      "RE-ZA": "OPAQUE"},
            "occurrences": {"KU-RO": 3, "A-DU": 1, "X-[?]": 1, "[?]": 4, "Y-[?]": 2, "KA": 5, "QE": 1, "F-[?]": 1,
                            "RE-ZA": 2},
            "type_row": {"READ": 1, "FUNCTION": 3, "OPAQUE": 5}, "token_row": {"READ": 1, "FUNCTION": 6, "OPAQUE": 13},
            "floor": {"hapax": 2, "of_two": 2, "tokens": 6}, "moved_types": ["KA"], "error": None,
            "identical_to_r712_run": True}


def capture_two() -> dict:
    """Seven types, thirteen tokens, made to tell things apart: a notation type of exactly three occurrences; a
    notation word that R572 moves; one token with '[?]' whose type has none, and two tokens without it whose type
    has one; an opaque type of exactly three occurrences; a type that is not moved and has another tier after the
    moves than the capture holds."""
    return {"stem": "made up", "moved_type_set": ["M-[?]"], "slots": slots_of(
        ("a", "KU-RO", "KU-RO", "READ", 2, 0), ("b", "Z-[?]", "Z-[?]", "OPAQUE", 3, 1),
        ("c", "M-[?]", "M-[?]", "OPAQUE", 1, 1), ("d", "W-[?]", "W-?", "OPAQUE", 1, 0),
        ("e", "V", "V-[?]", "OPAQUE", 2, 0), ("f", "TU", "TU", "OPAQUE", 3, 0), ("g", "NE", "NE", "FUNCTION", 1, 0))}


def trace_two() -> dict:
    """For capture_two(): its row of tokens is the sum over the types' tiers, and R712's cache held no run of it."""
    return {"tiers_after_the_moves": {"KU-RO": "READ", "Z-[?]": "OPAQUE", "M-[?]": "FUNCTION", "W-?": "OPAQUE",
                                      "V-[?]": "OPAQUE", "TU": "OPAQUE", "NE": "OPAQUE"},
            "occurrences": {"KU-RO": 2, "Z-[?]": 3, "M-[?]": 1, "W-?": 1, "V-[?]": 2, "TU": 3, "NE": 1},
            "type_row": {"READ": 1, "FUNCTION": 1, "OPAQUE": 5}, "token_row": {"READ": 2, "FUNCTION": 1, "OPAQUE": 10},
            "floor": {"hapax": 2, "of_two": 1, "tokens": 4}, "moved_types": ["M-[?]"], "error": None,
            "identical_to_r712_run": None}


def t3(*rows) -> list:
    return [{"token": tok, "n": n, "slot0": first, "p": p, "verdict": verdict} for tok, n, first, p, verdict in rows]


def report_one() -> dict:
    """A made-up registered report that agrees with capture_one() and trace_one(), with rows for part A in which
    the committed run and the current corpus differ in everything that part A reads."""
    words = {"H1": "FAIL", "H4": "UNDERPOWERED"}
    rows = [
        {"id": "C06", "info": {"concordant": 9, "discordant": 1},
         "info_committed": {"concordant": 20, "discordant": 0}},
        {"id": "C10", "info": {"counts": {"read": 1, "function": 3, "opaque": 5}},
         "notation": {"current": {"tokens": 8, "types": 4,
                                  "corners": {"worst": {"read": 9.5}, "best": {"read": 1.0}}}}},
        {"id": "C11", "info": {"counts": {"read": 1, "function": 6, "opaque": 13}}},
        {"id": "C13", "notation": {"current": {"notation_words": 3, "legacy_by_the_capture": {
            "residue": 205, "everything_written": 4000}}}},
        {"id": "C14", "info": {"types": 9, "tokens": 20, "floor_types": 4, "floor_tokens": 6}},
        {"id": "C20",
         "info": {"flagged": ["B-TOK", "A-TOK"], "t3_rows": t3(
             ("A-TOK", 5, 4, 0.001, "CONCENTRATED"), ("B-TOK", 3, 3, 0.002, "CONCENTRATED"),
             ("KU", 9, 9, 1.0, "[SEALING-TAG ARTIFACT]"), ("NI", 7, 1, 0.5, "at/near null"))},
         "info_committed": {"flagged": ["A-TOK"], "t3_rows": t3(
             ("A-TOK", 8, 6, 0.0, "CONCENTRATED"), ("B-TOK", 4, 2, 0.3, "at/near null"),
             ("KU", 9, 9, 1.0, "[SEALING-TAG ARTIFACT]"))}},
        {"id": "C21", "info": {"exact_observed": 2, "bridges_observed": 3},
         "info_committed": {"exact_observed": 4, "bridges_observed": 6}},
        {"id": "C22", "under_L": {
            "baseline": {"units": {"H3": 99}, "tests": {"H3": {"n_units": 4, "branch": "n 4 < 8"}}},
            "current": {"units": {"H3": 98}, "tests": {"H3": {"n_units": 5, "branch": "n 5 < 8"}}}}},
        {"id": "C29",
         "info": {"per_test": dict(words, H4="PASS"),
                  "bh": {"H4": {"raw_p": 0.04, "adjusted_p": 0.07, "survives": False}}},
         "info_committed": {"per_test": words, "bh": {"H4": {"raw_p": 0.08, "adjusted_p": 0.11, "survives": False}}}},
    ]
    return {"rehearsal": None, "verdict": "SYNOPSIS_MADE_UP", "registration": {"text_sha256": "r" * 64},
            "script_text_sha256": "s" * 64, "inputs": {"current_sha256": "c" * 64}, "rows": rows}


def rows_of(report: dict) -> dict:
    return {r["id"]: r for r in report["rows"]}


def report_two() -> dict:
    """report_one() with the counts of capture_two() and trace_two() in the rows that part B reads."""
    report = report_one()
    rows = rows_of(report)
    rows["C10"]["info"]["counts"] = {"read": 1, "function": 1, "opaque": 5}
    rows["C10"]["notation"]["current"].update(tokens=5, types=3)
    rows["C11"]["info"]["counts"] = {"read": 2, "function": 1, "opaque": 10}
    rows["C13"]["notation"]["current"]["notation_words"] = 4
    rows["C14"]["info"] = {"types": 7, "tokens": 13, "floor_types": 3, "floor_tokens": 4}
    return report


class Counting(unittest.TestCase):
    def test_a_made_up_capture(self):
        trace = trace_one()
        n = A.notation_counts(capture_one()["slots"], trace["tiers_after_the_moves"], notation, ["KA"])
        self.assertEqual((n["types"], n["tokens"]), (9, 20))
        self.assertEqual(n["type_row"], {"READ": 1, "FUNCTION": 3, "OPAQUE": 5})      # the moved type in FUNCTION
        # the floor: OPAQUE by R572's own tiers, fewer than three occurrences ('[?]' has four, 'KA' is moved)
        self.assertEqual(n["floor"], {"types": 4, "hapax": 2, "of_two": 2, "tokens": 6})
        w = n["notation"]
        self.assertEqual((w["tokens"], w["types"], w["tokens_in_the_core"], w["types_in_the_core"]), (8, 4, 3, 2))
        self.assertEqual(w["types_by_tier"], {"READ": 0, "FUNCTION": 1, "OPAQUE": 3})
        self.assertEqual(w[BY_TYPE], {"READ": 0, "FUNCTION": 1, "OPAQUE": 7})          # tokens, not types
        self.assertEqual(w["types_among_the_moved"], [])
        self.assertEqual(w["types_of_three_or_more"], {"[?]": 4})
        self.assertEqual(w["in_the_floor"], {"types": 2, "hapax": 1, "of_two": 1, "tokens": 3})
        self.assertEqual(w["not_opaque"], [["h0", "F-[?]"]])
        s = A.set_aside(n, trace["token_row"])
        self.assertEqual((s["universe"], s["floor"]), ({"types": 5, "tokens": 12}, {"types": 2, "tokens": 3}))
        self.assertAlmostEqual(s["as_registered"]["ceiling_types_pct"], 100 * 5 / 9)
        self.assertAlmostEqual(s["as_registered"]["ceiling_tokens_pct"], 70.0)
        self.assertAlmostEqual(s["ceiling_types_pct"], 60.0)
        self.assertAlmostEqual(s["ceiling_tokens_pct"], 75.0)
        self.assertEqual(s["share_of_the_floor_pct"], {"types": 50.0, "tokens": 50.0})
        self.assertAlmostEqual(s["share_of_the_opaque_types_pct"], 60.0)
        self.assertEqual(s["type_row"], {"READ": 1, "FUNCTION": 2, "OPAQUE": 2})
        self.assertEqual(s["type_row_pct"], {"READ": 20.0, "FUNCTION": 40.0, "OPAQUE": 40.0})
        # the row of tokens: R572's own (1 / 6 / 13) less the eight notation tokens by their types' tiers (0 / 1 /
        # 7), over the twelve tokens that are left
        self.assertEqual(s["token_row"], {"READ": 1, "FUNCTION": 5, "OPAQUE": 6})
        self.assertAlmostEqual(s["token_row_pct"]["READ"], 100 * 1 / 12)
        self.assertAlmostEqual(s["token_row_pct"]["FUNCTION"], 100 * 5 / 12)
        self.assertEqual(s["token_row_pct"]["OPAQUE"], 50.0)

    def test_r572s_own_tiers_a_word_by_its_token_and_the_edge_at_three(self):
        cap, trace = capture_two(), trace_two()
        n = A.notation_counts(cap["slots"], trace["tiers_after_the_moves"], notation, ["M-[?]"])
        self.assertEqual((n["types"], n["tokens"]), (7, 13))
        # by R572's own tiers: the moved notation word is FUNCTION, and NE, which the capture has as FUNCTION, OPAQUE
        self.assertEqual(n["type_row"], {"READ": 1, "FUNCTION": 1, "OPAQUE": 5})
        # three occurrences are no longer the floor (TU, Z-[?]); NE is in it by its tier after the moves
        self.assertEqual(n["floor"], {"types": 3, "hapax": 2, "of_two": 1, "tokens": 4})
        w = n["notation"]
        # the one 'W-[?]' is a notation word though its type 'W-?' has no '[?]'; the two 'V' are none though their
        # type has one
        self.assertEqual((w["tokens"], w["types"], w["tokens_in_the_core"], w["types_in_the_core"]), (5, 3, 4, 2))
        self.assertEqual(w["types_by_tier"], {"READ": 0, "FUNCTION": 1, "OPAQUE": 2})
        self.assertEqual(w[BY_TYPE], {"READ": 0, "FUNCTION": 1, "OPAQUE": 4})
        self.assertEqual(w["types_among_the_moved"], ["M-[?]"])
        self.assertEqual(w["types_of_three_or_more"], {"Z-[?]": 3})                # from three on, not from four
        self.assertEqual(w["in_the_floor"], {"types": 1, "hapax": 1, "of_two": 0, "tokens": 1})
        self.assertEqual(w["not_opaque"], [["c0", "M-[?]"]])
        s = A.set_aside(n, trace["token_row"])
        self.assertEqual((s["universe"], s["floor"]), ({"types": 4, "tokens": 8}, {"types": 2, "tokens": 3}))
        self.assertEqual(s["type_row"], {"READ": 1, "FUNCTION": 0, "OPAQUE": 3})
        # a notation word is of a moved type: its tokens need not have their type's tier, and no row of tokens is
        # given
        self.assertEqual((s["token_row"], s["token_row_pct"]), (None, None))
        # the moved types are R572's, not those among the notation words alone: a moved type that is no notation
        # word changes nothing
        other = A.notation_counts(cap["slots"], trace["tiers_after_the_moves"], notation, ["TU", "NE"])
        self.assertEqual(other["notation"]["types_among_the_moved"], [])
        self.assertEqual(A.set_aside(other, trace["token_row"])["token_row"], {"READ": 2, "FUNCTION": 0, "OPAQUE": 6})

    def test_the_traced_run_beside_the_capture(self):
        own = A.r572s_own(capture_one(), trace_one())
        self.assertEqual((own["types"], own["moved_types"], own[DIFFER]), (9, ["KA"], []))
        self.assertEqual(own["tiers_in_the_capture_before_the_moves"], {"READ": 1, "FUNCTION": 2, "OPAQUE": 6})
        self.assertEqual(own["moved_types_by_their_tier_in_the_capture"], {"READ": 0, "FUNCTION": 0, "OPAQUE": 1})
        self.assertEqual((own["type_row"], own["token_row"], own["floor"]),
                         ({"READ": 1, "FUNCTION": 3, "OPAQUE": 5}, {"READ": 1, "FUNCTION": 6, "OPAQUE": 13},
                          {"hapax": 2, "of_two": 2, "tokens": 6}))
        # by their types the three KU-RO are READ and all five KA FUNCTION; the made-up row of tokens has other
        # counts in every tier
        self.assertEqual(own[SUMMED], {"READ": 3, "FUNCTION": 7, "OPAQUE": 10})
        two = A.r572s_own(capture_two(), trace_two())
        self.assertEqual(two[DIFFER], ["NE"])               # reported; nothing stops, and nothing is counted from it
        self.assertEqual(two["tiers_in_the_capture_before_the_moves"], {"READ": 1, "FUNCTION": 1, "OPAQUE": 5})
        self.assertEqual(two[SUMMED], two["token_row"])     # by the tiers after the moves, not by the capture's
        cap = capture_one()
        cap["slots"][0]["tier"] = "OPAQUE"
        with self.assertRaises(SystemExit) as e:
            A.r572s_own(cap, trace_one())
        self.assertIn("two tiers for the type KU-RO", str(e.exception))
        for change in (lambda t: t["occurrences"].update(KA=4),            # another count of a type
                       lambda t: t["tiers_after_the_moves"].pop("QE"),     # a type that the trace does not hold
                       lambda t: t["tiers_after_the_moves"].update(NEW="OPAQUE"),
                       lambda t: t["moved_types"].append("QE")):           # other moved types
            trace = trace_one()
            change(trace)
            with self.assertRaises(SystemExit) as e:
                A.r572s_own(capture_one(), trace)
            self.assertIn("do not hold the same types, occurrences and moved types", str(e.exception))
        for tokens in (14, 12):                             # twenty-one tokens for twenty slots, and nineteen
            trace = trace_one()
            trace["token_row"]["OPAQUE"] = tokens
            with self.assertRaises(SystemExit) as e:
                A.r572s_own(capture_one(), trace)
            self.assertIn("is not of the capture's lexical slots", str(e.exception))

    def test_part_b_and_its_stops(self):
        cap, trace, rows = capture_one(), trace_one(), rows_of(report_one())
        b = A.part_b(rows, cap, notation, trace)
        self.assertEqual((b["as_the_registered_report"], b["as_r572s_own"]), (True, True))
        self.assertEqual(b["counts"], A.notation_counts(cap["slots"], trace["tiers_after_the_moves"], notation, ["KA"]))
        self.assertEqual(b["set_aside"], A.set_aside(b["counts"], trace["token_row"]))
        self.assertEqual(b["set_aside"]["token_row"], {"READ": 1, "FUNCTION": 5, "OPAQUE": 6})
        self.assertEqual(b["r572s_own"], A.r572s_own(cap, trace))
        for path, value in ((("C10", "info", "counts", "read"), 2), (("C10", "info", "counts", "function"), 4),
                            (("C10", "info", "counts", "opaque"), 6), (("C11", "info", "counts", "function"), 7),
                            (("C14", "info", "floor_types"), 5), (("C14", "info", "floor_tokens"), 7),
                            (("C14", "info", "types"), 10), (("C14", "info", "tokens"), 21),
                            (("C10", "notation", "current", "tokens"), 9), (("C10", "notation", "current", "types"), 5),
                            (("C13", "notation", "current", "notation_words"), 4)):
            other = rows_of(report_one())
            node = other
            for k in path[:-1]:
                node = node[k]
            node[path[-1]] = value
            with self.assertRaises(SystemExit) as e:
                A.part_b(other, cap, notation, trace)
            self.assertIn("the counts are not the registered report's", str(e.exception), path)
        for change in (lambda t: t["floor"].update(hapax=3, of_two=1),     # the same types and tokens, another split
                       lambda t: t["type_row"].update(FUNCTION=4, OPAQUE=4)):
            other = trace_one()
            change(other)
            with self.assertRaises(SystemExit) as e:
                A.part_b(rows, cap, notation, other)
            self.assertIn("the counts are not R572's own", str(e.exception))
        # a notation word among the moved types is reported, and counted by R572's own tier; a type whose tier
        # after the moves is not the capture's is reported, and the results text says how many there are
        b2 = A.part_b(rows_of(report_two()), capture_two(), notation, trace_two())
        self.assertEqual(b2["counts"]["notation"]["types_among_the_moved"], ["M-[?]"])
        self.assertEqual(b2["r572s_own"][DIFFER], ["NE"])
        self.assertIsNone(b2["set_aside"]["token_row"])
        lines = A.results_lines(A.build(report_two(), capture_two(), notation, trace_two()))
        for line in ("  R742's capture of R572's run on the current corpus: 13 lexical slots; its run ended without an "
                     "error; it wrote the results text of R712's cached run of R572, byte for byte: R712's cache holds "
                     "no such run",
                     "    the traced run ended without an error; it wrote the results text of R712's cached run of "
                     "R572, byte for byte: R712's cache holds no such run",
                     "    summed by their types' tiers the tokens would read 2 / 1 / 10: R572's row of tokens",
                     "    R742's capture holds the tiers from before those moves (READ 1, FUNCTION 1, OPAQUE 5); types "
                     "whose tier after the moves is not the capture's, the moved types taken as FUNCTION: 1",
                     "  notation words: 5 tokens of 3 types (4 tokens of 2 types in the core); moved types among "
                     "them: 1",
                     "    not OPAQUE: c0 M-[?]", "    of three or more occurrences: Z-[?] (3)",
                     "    in the floor: 1 types (1 hapax, 0 of two occurrences), 1 tokens: 33.3% of the floor's types, "
                     "25.0% of its tokens",
                     "  the TOKEN row with them set aside: not given (a notation word is of a type that R572 moves, so "
                     "that its tokens need not have their type's tier)"):
            self.assertIn(line, lines, line)
        # no row of tokens is given: the text ends with the note on the count, and says nothing of a subtraction
        self.assertEqual(lines[-1], "  (a count after the fact: the registered design bounds C10 and C11 by two "
                                    "corners and makes no second reading for C14)")
        self.assertFalse([line for line in lines if "by subtraction" in line])
        # each of the two runs beside R712's cached run: the capture's and the traced run's, each by its own word
        differs = A.results_lines(A.build(report_two(), dict(capture_two(), identical_to_r712_run=True), notation,
                                          dict(trace_two(), identical_to_r712_run=False)))
        self.assertIn("  R742's capture of R572's run on the current corpus: 13 lexical slots; its run ended without "
                      "an error; it wrote the results text of R712's cached run of R572, byte for byte: yes", differs)
        self.assertIn("    the traced run ended without an error; it wrote the results text of R712's cached run of "
                      "R572, byte for byte: NO", differs)
        differs = A.results_lines(A.build(report_two(), dict(capture_two(), identical_to_r712_run=False), notation,
                                          dict(trace_two(), identical_to_r712_run=True)))
        self.assertIn("  R742's capture of R572's run on the current corpus: 13 lexical slots; its run ended without "
                      "an error; it wrote the results text of R712's cached run of R572, byte for byte: NO", differs)
        self.assertIn("    the traced run ended without an error; it wrote the results text of R712's cached run of "
                      "R572, byte for byte: yes", differs)
        # where the row of tokens is given, the text ends with what it is
        given = A.results_lines(A.build(report_one(), capture_one(), notation, trace_one()))
        self.assertEqual(given[-2:], [
            "  (a count after the fact: the registered design bounds C10 and C11 by two corners and makes no second "
            "reading for C14;",
            "   the TOKEN row with the words set aside is by subtraction, not by a count of tokens: the trace holds no "
            "tier for each token)"])


class PartA(unittest.TestCase):
    def test_made_up_rows(self):
        a = A.part_a(rows_of(report_one()))
        self.assertEqual(a["C06"]["pairs"], {"current": 10, "committed": 20})       # concordant and discordant
        self.assertEqual(a["C06"]["discordant"], {"current": 1, "committed": 0})
        self.assertAlmostEqual(a["C06"]["C_with_one_more_discordant_pair"], 0.8)    # 8 of the 10
        self.assertEqual(a["C06"]["line_of_r489s_rule"], 0.999)
        self.assertEqual(a["C20"]["rows_of_t3_that_are_no_artifact"], {"current": 3, "committed": 2})
        # the openers are those that T3 flags on the current corpus, each looked up in both tables
        self.assertEqual(a["C20"]["openers"], {
            "B-TOK": {"current": {"occurrences": 3, "as_openers": 3, "p": 0.002},
                      "committed": {"occurrences": 4, "as_openers": 2, "p": 0.3}},
            "A-TOK": {"current": {"occurrences": 5, "as_openers": 4, "p": 0.001},
                      "committed": {"occurrences": 8, "as_openers": 6, "p": 0.0}}})
        self.assertEqual(a["C21"], {"current": {"exact_matches": 2, "bridging_names": 3},
                                    "committed": {"exact_matches": 4, "bridging_names": 6}})
        self.assertEqual(a["C22"]["H3"], {"baseline": {"pairs": 4, "branch": "n 4 < 8"},
                                          "current": {"pairs": 5, "branch": "n 5 < 8"}})
        self.assertEqual((a["C29"]["per_test"]["current"]["H4"], a["C29"]["per_test"]["committed"]["H4"]),
                         ("PASS", "UNDERPOWERED"))
        self.assertEqual(a["C29"]["H4"], {"current": {"raw_p": 0.04, "adjusted_p": 0.07, "survives_bh": False},
                                          "committed": {"raw_p": 0.08, "adjusted_p": 0.11, "survives_bh": False}})
        self.assertAlmostEqual(a["distances"]["C10_worst_corner_read_below_its_line"], 0.5)
        # 5% of 4,000 is 200 tokens, which is AT the line: 199 are below it, and 205 are six over
        self.assertEqual((a["distances"]["C13_legacy_residue"], a["distances"]["C13_everything_written"],
                          a["distances"]["C13_legacy_residue_tokens_over_its_line"]), (205, 4000, 6))

    def test_a_token_that_t3s_table_does_not_hold_once_stops(self):
        for change in (lambda r: r["info_committed"]["t3_rows"].pop(1),                   # no row for B-TOK
                       lambda r: r["info"]["t3_rows"].append(dict(r["info"]["t3_rows"][0]))):     # two for A-TOK
            report = report_one()
            change(rows_of(report)["C20"])
            with self.assertRaises(SystemExit) as e:
                A.part_a(rows_of(report))
            self.assertIn("T3's table has", str(e.exception))


class MadeUpRun(unittest.TestCase):
    """main() from a made-up registered report, a made-up capture and a made-up traced run to its two outputs: the
    registered script, R742 and the traced run are stand-ins that record what is asked of them. No corpus is opened
    and no source is run. Every test here runs in a made-up repository of its own (own_root()), and a stand-in
    refuses a path that leads out of the test's folder: a wrong script fails the test, and writes nothing into the
    repository."""

    @contextlib.contextmanager
    def stand_ins(self, report=None, cap=None, corpus_sha="c" * 64, inside=(), run_error=None, manifest=True,
                  results=True, raises=None):
        """`inside` names the run caches that lie inside the made-up repository ("r742_runs", "r745_runs"); the others
        lie beside it. `run_error` is what the sandbox's manifest holds for the capture's run; with `manifest` False
        the capture's folder holds none, and with `results` False no results text of that run. The stand-in for
        R742's capture() makes the capture's folder, as R742 does, fails the test if that folder lies inside the
        repository, and raises `raises` where one is given (R742's own code raises where a capture cannot be made
        or its results text cannot be read)."""
        asked, trace = [], trace_one()
        with own_root() as own:
            runs = {name: (own.root / "data" / "intake" / "local" if name in inside else own.outside) / name
                    for name in ("r742_runs", "r745_runs")}
            folder = runs["r742_runs"] / "the capture of r572"
            text = folder / "files" / "analysis" / "r572_coverage_v3_results.txt"
            cap = dict(capture_one() if cap is None else cap, dir=str(folder), results=text)

            def capture(stem, corpus, tag):
                asked.append(("capture", stem, corpus, tag))
                self.assertTrue(within(own.outside, folder), "a capture is asked for in a cache inside the repository")
                folder.mkdir(parents=True)
                if manifest:
                    (folder / "manifest.json").write_text(json.dumps({"written": {}, "reads": [], "error": run_error}),
                                                          encoding="utf-8")
                if results:
                    text.parent.mkdir(parents=True)
                    text.write_text("the results text of the capture's run\n", encoding="utf-8")
                if raises is not None:
                    raise raises
                return cap
            m742 = types.SimpleNamespace(S572="r572_coverage_v3", is_notation_word=notation,
                                         RUNS_DIR=runs["r742_runs"], capture=capture)
            stand = types.SimpleNamespace(
                CURRENT_SHA256="c" * 64, PINS={"registration": "r" * 64}, R742_SCRIPT=Path("r742's script"),
                RUNS_DIR=runs["r745_runs"],
                text_sha=lambda path: (asked.append(("text_sha", path)), "s" * 64)[1],
                sha256=lambda path: (asked.append(("sha256", path)), corpus_sha)[1],
                current_corpus=lambda: Path("the current corpus"),
                _load=lambda name, path: (asked.append(("load", name, path)), m742)[1])
            A.REPORT.write_text(json.dumps(report_one() if report is None else report), encoding="utf-8")
            keep = (A.registered, A.traced)
            A.registered = lambda: stand
            A.traced = lambda m, corpus: (asked.append(("traced", m is stand, corpus)), trace)[1]
            try:
                yield types.SimpleNamespace(asked=asked, own=own, m742=m742, cap=cap, trace=trace)
            finally:
                A.registered, A.traced = keep

    def run_main(self, argv=(), **kw):
        """main() on the stand-ins: what it returned, the text and the kind of what ended it (a stop of the script
        is a SystemExit), what was asked, what it printed, and everything that the made-up repository holds
        afterwards and did not hold before (folders and files by their paths there, the files with their bytes)."""
        with self.stand_ins(**kw) as s:
            before = set(s.own.root.rglob("*"))
            out, error, kind, d_ = io.StringIO(), None, None, None
            try:
                with contextlib.redirect_stdout(out):
                    d_ = A.main(list(argv))
            except (SystemExit, Exception) as exc:  # noqa: BLE001 -- the kind of what ended main() is looked at
                error, kind = str(exc), type(exc).__name__
            made = {p.relative_to(s.own.root).as_posix(): p.read_bytes() if p.is_file() else None
                    for p in sorted(set(s.own.root.rglob("*")) - before)}
            registered = A.REGISTERED
        return {"d": d_, "error": error, "kind": kind, "asked": s.asked, "made": made, "printed": out.getvalue(),
                "registered": registered}

    def test_the_four_inputs(self):
        """inputs() hands on the report as it stands, the capture, R742's own rule for a notation word and the traced
        run: the very objects, none rebuilt or replaced."""
        with self.stand_ins() as s:
            report, cap, rule, trace = A.inputs()
        self.assertEqual(report, report_one())
        self.assertIs(cap, s.cap)
        self.assertIs(rule, s.m742.is_notation_word)
        self.assertIs(trace, s.trace)

    OUTPUTS = ["analysis/r745_after_the_run_results.txt", "reports/r745/after_the_run.json"]

    def test_from_a_made_up_report_to_the_two_outputs(self):
        got = self.run_main()
        self.assertIsNone(got["error"])
        want = A.build(report_one(), capture_one(), notation, trace_one())
        self.assertEqual(got["d"], want)
        self.assertEqual((want["round"], want["post_hoc"], want["weight"]), ("R745", True, "none"))
        self.assertEqual(want["registered_report"], {"registration_text_sha256": "r" * 64,
                                                     "script_text_sha256": "s" * 64, "current_sha256": "c" * 64,
                                                     "verdict": "SYNOPSIS_MADE_UP"})
        self.assertEqual(want["capture"], {"stem": "made up", "slots": 20, "identical_to_r712_run": True})
        self.assertEqual(want["traced_run"], {"identical_to_r712_run": True})
        self.assertEqual(want["part_a"], A.part_a(rows_of(report_one())))
        self.assertEqual(want["part_b"], A.part_b(rows_of(report_one()), capture_one(), notation, trace_one()))
        # the two outputs, each at its own place in the repository, and nothing else
        self.assertEqual(sorted(got["made"]), self.OUTPUTS)
        text, report = (got["made"][name] for name in self.OUTPUTS)
        self.assertEqual(report, (json.dumps(want, ensure_ascii=False, indent=1) + "\n").encode())
        lines = A.results_lines(want)
        self.assertEqual(text, ("\n".join(lines) + "\n").encode("utf-8"))
        self.assertEqual(got["printed"], "\n".join(lines) + "\n")
        self.assertNotIn(b"\r", report + text)
        # what was asked: the script's own text hash, the corpus's bytes, R742 by the registered script's loader,
        # the capture of R572 on the current corpus, the traced run on the same corpus
        self.assertEqual(got["asked"], [
            ("text_sha", got["registered"]), ("sha256", Path("the current corpus")),
            ("load", "r742_for_r745", Path("r742's script")),
            ("capture", "r572_coverage_v3", Path("the current corpus"), "current"),
            ("traced", True, Path("the current corpus"))])
        # lines of the made-up results text
        for line in ("  C06: 20 pairs -> 10 pairs; discordant 0 -> 1; with one more discordant pair C would be "
                     "0.8000, below the 0.999 of r489's rule",
                     "       B-TOK: 4 occurrences, 2 as openers -> 3 occurrences, 3 as openers (p 0.0020)",
                     "  C22, H3 under parser L: 4 pairs on the baseline, 5 on the current corpus; the branch of "
                     "R525's rule there: n 5 < 8",
                     "  C13: the legacy residue, 205 of 4000, is 6 tokens over its line (5%)",
                     "  R742's capture of R572's run on the current corpus: 20 lexical slots; its run ended without an "
                     "error; it wrote the results text of R712's cached run of R572, byte for byte: yes",
                     "    the traced run ended without an error; it wrote the results text of R712's cached run of "
                     "R572, byte for byte: yes",
                     "    summed by their types' tiers the tokens would read 3 / 7 / 10, which is not R572's row of "
                     "tokens: a token's tier is not always its type's",
                     "    its floor: 2 hapax + 2 of two occurrences, 6 tokens",
                     "    it moves 1 types: KA",
                     "  notation words: 8 tokens of 4 types (3 tokens of 2 types in the core); moved types among "
                     "them: 0",
                     "  with the notation words set aside (universe 5 types, 12 tokens; floor 2 types, 3 tokens): "
                     "60.00% of types, 75.00% of tokens",
                     "  the TYPE row with them set aside: READ 20.00%, FUNCTION 40.00%, OPAQUE 40.00% of 5",
                     "  the TOKEN row with them set aside: READ 8.33%, FUNCTION 41.67%, OPAQUE 50.00% of 12 (1 / 5 / "
                     "6; by subtraction, each notation token at its type's tier)"):
            self.assertIn(line, lines, line)

    def test_every_stop_comes_before_anything_is_written(self):
        def changed(**kw):
            report = report_one()
            for k, v in kw.items():
                node = report
                *path, last = k.split("__")
                for p in path:
                    node = node[p]
                node[last] = v
            return report

        def without(cid, key, **left):
            report = report_one()
            rows_of(report)[cid][key] = dict(left, current=None)
            return report
        failed = dict(capture_one(), error="Traceback ... AssertionError")
        baseline = rows_of(report_one())["C22"]["under_L"]["baseline"]
        inside = "a run cache lies inside the repository, where R712's sandbox cannot take a source's writes: set "
        late = "Traceback ..." + "." * 2000 + "FileNotFoundError: the folder for the run's writes"
        # each stop with its words, and how far the script had come: the capture and the traced run asked for or not
        for what, kw, message, reached in (
                ("a rehearsal's report", {"report": changed(rehearsal="the baseline stands in")}, "a rehearsal's", ""),
                ("a report of another corpus", {"report": changed(inputs__current_sha256="d" * 64)},
                 "of another corpus than the layer", ""),
                ("another registration", {"report": changed(registration__text_sha256="x" * 64)},
                 "not made by the registered script under the pinned registration", ""),
                ("another script", {"report": changed(script_text_sha256="x" * 64)},
                 "not made by the registered script under the pinned registration", ""),
                ("C10 without its notation words", {"report": without("C10", "notation")},
                 "no reading of the notation words for C10", ""),
                ("C13 without its notation words", {"report": without("C13", "notation")},
                 "no reading of the notation words for C13", ""),
                ("C22 without parser L", {"report": without("C22", "under_L")}, "no run of C22 under parser L", ""),
                # what the registered script writes where parser L runs on the baseline and not on the current corpus
                ("C22 with the baseline's run alone", {"report": without("C22", "under_L", baseline=baseline)},
                 "no run of C22 under parser L on the current corpus", ""),
                ("another corpus file", {"corpus_sha": "d" * 64}, "the current corpus is not the layer", ""),
                # a run cache inside the repository: the script stops BEFORE it asks for the capture, which R742
                # would make there
                ("R742's cache inside the repository", {"inside": ("r742_runs",)},
                 inside + "LINA_R742_RUNS to a folder outside it", ""),
                ("the round's cache inside the repository", {"inside": ("r745_runs",)},
                 inside + "LINA_R745_RUNS to a folder outside it", ""),
                ("both caches inside the repository", {"inside": ("r742_runs", "r745_runs")},
                 inside + "LINA_R742_RUNS and LINA_R745_RUNS to folders outside it", ""),
                ("a failed capture", {"cap": failed}, "R742's capture of R572's run failed: Traceback", "capture"),
                # R742's own code raises where it cannot make a capture, and where it reads the results text of a
                # run that wrote none: each is the script's stop, with what R742 said
                ("a capture that R742 cannot make", {"raises": RuntimeError("capture of r572 on current failed: x")},
                 "R742's capture of R572's run failed: RuntimeError: capture of r572 on current failed: x", "capture"),
                ("a capture whose results text R742 cannot read", {"raises": FileNotFoundError("no results text")},
                 "R742's capture of R572's run failed: FileNotFoundError: no results text", "capture"),
                # R742 keeps a capture whose run of R572 failed after the last name that it harvests; the manifest
                # of the sandbox tells it, and the end of the error is given
                ("a capture whose run failed", {"run_error": late},
                 "R742's capture of R572 was made from a run that failed: " + late[-600:], "capture"),
                # the sandbox's other word for a run that failed: a source that exits with a code
                ("a capture whose run exited with a code", {"run_error": "SystemExit 3"},
                 "R742's capture of R572 was made from a run that failed: SystemExit 3", "capture"),
                ("a capture without a manifest", {"manifest": False},
                 "the folder of the run holds no manifest of R712's sandbox: the capture of r572", "capture"),
                # a capture beside a manifest without an error, and no results text of its run: that run did not end
                ("a capture without the results text of its run", {"results": False},
                 "R742's capture of R572 holds no results text of its run, which R572 writes at its end", "capture"),
                # a run that failed and left no results text is stopped by its own error, which says more
                ("a capture whose run failed and left no results text", {"run_error": late, "results": False},
                 "R742's capture of R572 was made from a run that failed: " + late[-600:], "capture"),
                ("an argument", {"argv": ("--write",)}, "unknown arguments ['--write']", ""),
                ("counts that are not the report's", {"report": changed(verdict="X"), "cap": capture_two()},
                 "do not hold the same types, occurrences and moved types", "capture traced")):
            got = self.run_main(**kw)
            self.assertIn(message, got["error"] or "", what)
            self.assertEqual(got["kind"], "SystemExit", what)       # the script's own stop, not an error of its code
            self.assertEqual((got["made"], got["printed"], got["d"]), ({}, "", None), what)
            self.assertEqual(" ".join(a[0] for a in got["asked"] if a[0] in ("capture", "traced")), reached, what)
        self.assertTrue(late[-600:].endswith("the folder for the run's writes") and len(late) > 600)
        # an error of another kind from R742's capture() is an error of the code and stays one: it is no stop
        for error in (KeyError("a name"), ValueError("a value")):
            got = self.run_main(raises=error)
            self.assertEqual((got["kind"], got["made"], got["printed"], got["d"]),
                             (type(error).__name__, {}, "", None))
        self.assertIsNone(self.run_main()["error"])
        # both outputs are made before the first is written: a results text that cannot be made leaves no report
        keep = A.results_lines
        try:
            def stops(d):
                raise RuntimeError("the text cannot be made")
            A.results_lines = stops
            got = self.run_main()
        finally:
            A.results_lines = keep
        self.assertEqual((got["error"], got["kind"], got["made"], got["printed"]),
                         ("the text cannot be made", "RuntimeError", {}, ""))

    def test_inside_the_repository(self):
        self.assertTrue(A.inside_the_repository(ROOT))
        self.assertTrue(A.inside_the_repository(ROOT / "data" / "intake" / "local" / "r745_runs"))  # the default place
        self.assertTrue(A.inside_the_repository(str(ROOT / "analysis" / ".." / "no such folder")))
        # a path is taken where it leads, not as it is written: `..` out of the repository, and `..` into it
        self.assertFalse(A.inside_the_repository(ROOT / ".." / "no such folder"))
        self.assertTrue(A.inside_the_repository(ROOT.parent / "no such folder" / ".." / ROOT.name / "analysis"))
        self.assertFalse(A.inside_the_repository(ROOT.parent))
        self.assertFalse(A.inside_the_repository(ROOT.parent / (ROOT.name + " runs")))   # a name that begins like it
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(A.inside_the_repository(d))

    def test_a_link_is_taken_where_it_leads(self):
        """A folder that a link leads into the repository lies inside it, and one that a link leads out of it lies
        outside: as the folder in fact lies, and as R712's sandbox tells it. (In a made-up repository.)"""
        with own_root() as own:
            (own.root / "inner").mkdir()
            into, out = own.outside / "a link into the repository", own.root / "a link out of it"
            try:
                if not (link(own.root / "inner", into) and link(own.outside, out)):
                    self.skipTest("no link can be made here")
                self.assertTrue(A.inside_the_repository(into / "a run cache"))
                self.assertFalse(A.inside_the_repository(out / "a run cache"))
                self.assertTrue(A.inside_the_repository(own.root / "inner"))
                self.assertFalse(A.inside_the_repository(own.outside))
            finally:
                unlink(into)
                unlink(out)

    def traced(self, dump_text, mine=None, theirs=None, stderr=b"the child's last words", earlier_dump=True):
        """traced() on a stand-in for the child process, in a made-up repository with the run caches beside it. The
        child writes `dump_text` as its dump and `mine` as R572's results text (None: it writes none); R712's cache
        holds `theirs` as the results text of its run of R572 (None: it holds no such run). The stand-in child
        refuses a dump or a folder that does not lie in the round's run cache. Returns (what traced() returned or
        the text of its stop, what R712's run key was asked for)."""
        calls, keys = [], []
        with own_root() as own:
            r712 = types.SimpleNamespace(
                HASH_SEED="7", RUNS_DIR=own.outside / "r712",
                run_key=lambda stem, corpus, upstream: (keys.append((stem, corpus, upstream)), "KEY")[1])
            m = types.SimpleNamespace(RUNS_DIR=own.outside / "runs", r712=lambda: r712)
            folder = own.outside / "runs" / "after_the_run_trace"
            results = Path("files") / "analysis" / "r572_coverage_v3_results.txt"
            if earlier_dump:                                # a dump of an earlier call, which is never read
                folder.mkdir(parents=True)
                (folder / "trace.json").write_text(json.dumps({"type_row": {"READ": 99}, "error": None}),
                                                   encoding="utf-8")
            if theirs is not None:
                cached = own.outside / "r712" / "r572_coverage_v3__current__KEY" / results
                cached.parent.mkdir(parents=True)
                cached.write_bytes(theirs)

            def run(cmd, cwd=None, env=None, capture_output=None):
                calls.append({"cmd": cmd, "cwd": cwd, "seed": env["PYTHONHASHSEED"],
                              "no_bytecode": env["PYTHONDONTWRITEBYTECODE"], "capture_output": capture_output,
                              "dump_there": Path(cmd[-1]).exists(), "folder_there": Path(cmd[-2]).is_dir()})
                for path in cmd[-2:]:
                    self.assertTrue(within(own.outside / "runs", path), f"the child is sent outside the cache: {path}")
                if dump_text is not None:
                    Path(cmd[-1]).write_text(dump_text, encoding="utf-8")
                if mine is not None:
                    (Path(cmd[-2]) / results).parent.mkdir(parents=True)
                    (Path(cmd[-2]) / results).write_bytes(mine)
                return types.SimpleNamespace(stderr=stderr)
            keep = A.subprocess.run
            try:
                A.subprocess.run = run
                got = A.traced(m, Path("a corpus"))
            except SystemExit as exc:
                got = str(exc)
            finally:
                A.subprocess.run = keep
            self.assertEqual(len(calls), 1)
            self.assertEqual(calls[0]["cmd"], [sys.executable, "-X", "utf8", str(own.root / "analysis" / SCRIPT.name),
                                               "--trace", "a corpus", str(folder), str(folder / "trace.json")])
            self.assertEqual({k: v for k, v in calls[0].items() if k != "cmd"},
                             {"cwd": str(own.root), "seed": "7", "no_bytecode": "1", "capture_output": True,
                              "dump_there": False, "folder_there": True})
            # nothing is made in the repository
            self.assertEqual(sorted(p.name for p in own.root.iterdir()), ["analysis", "reports", "tests"])
        return got, keys

    def test_the_parent_of_the_traced_run(self):
        """The command, the hash seed of R712's sandbox, the folder in the round's run cache, a dump of an earlier
        call never read; the two ways to fail, each with the END of what the child says; the results text beside
        R712's cached run, byte for byte; and a run cache inside the repository, which stops before anything is
        made."""
        good = json.dumps({"type_row": {"READ": 1}, "error": None})
        got, keys = self.traced(good, mine=b"the results text", theirs=b"the results text")
        self.assertEqual(got, {"type_row": {"READ": 1}, "error": None, "identical_to_r712_run": True})
        self.assertEqual(keys, [("r572_coverage_v3", Path("a corpus"), {})])
        for mine, theirs, same in ((b"the results text", b"another results text", False),
                                   (b"the results text", b"the results TEXT", False),   # of the same length
                                   (b"the results text\r\n", b"the results text\n", False),     # another line end
                                   (None, b"the results text", False),         # the traced run wrote none
                                   (b"the results text", None, None),          # R712's cache holds no such run
                                   (None, None, None)):
            got, _keys = self.traced(good, mine=mine, theirs=theirs, earlier_dump=False)
            self.assertEqual(got, {"type_row": {"READ": 1}, "error": None, "identical_to_r712_run": same})
        # an error in the dump: a run with an error is no run, whatever else the dump holds
        got, keys = self.traced(json.dumps({"type_row": {"READ": 1}, "error": "Traceback ... OSError: made up, late"}),
                                mine=b"the results text", theirs=b"the results text")
        self.assertEqual((got, keys), ("the traced run of R572 failed: Traceback ... OSError: made up, late", []))
        long = "Traceback" + "." * 2000 + "KeyError: 'tmap_v3'"
        got, _keys = self.traced(json.dumps({"error": long}))
        self.assertEqual(got, "the traced run of R572 failed: " + long[-600:])
        self.assertTrue(got.endswith("KeyError: 'tmap_v3'"))
        # the child leaves no dump: the earlier one is not read, and the end of what the child wrote is given
        got, _keys = self.traced(None)
        self.assertEqual(got, "the traced run of R572 failed: the child's last words")
        words = "the child's first words" + "." * 2000 + "the child's last words"
        got, _keys = self.traced(None, stderr=words.encode())
        self.assertEqual(got, "the traced run of R572 failed: " + words[-600:])
        self.assertTrue(got.endswith("the child's last words"))
        # a run cache inside the repository (a made-up one: a script without the stop would make its folder there,
        # and the test would see it): no folder is made, no child is started, R712 is not asked
        with own_root() as own:
            m = types.SimpleNamespace(RUNS_DIR=own.root / "data" / "intake" / "local" / "r745_runs",
                                      r712=lambda: self.fail("R712 is not asked"))
            started = []
            with mock.patch.object(A.subprocess, "run", lambda *a, **k: started.append(a)):
                with self.assertRaises(SystemExit) as e:
                    A.traced(m, Path("a corpus"))
            self.assertEqual(str(e.exception), "the round's run cache lies inside the repository, where R712's "
                                               "sandbox cannot take a source's writes: set LINA_R745_RUNS to a folder "
                                               "outside it")
            self.assertEqual(started, [])
            self.assertEqual(sorted(p.name for p in own.root.iterdir()), ["analysis", "reports", "tests"])

    MADE_UP_MAIN = (
        "def helper():\n"
        "    tmap_v3 = {'NOT': 'THIS'}\n"                   # a frame of another function: the trace does not take it
        "    return tmap_v3\n"
        "def main():\n"
        "    V2 = {'type_occ': {'A': 2, 'B': 1}}\n"
        "    tmap_v3 = {'A': 'READ', 'B': 'OPAQUE'}\n"
        "    tier_v29 = {'A': 'OPAQUE', 'B': 'OPAQUE'}\n"
        "    tcv3 = {'READ': 1, 'FUNCTION': 0, 'OPAQUE': 1, 'n': 2}\n"
        "    kcv3 = {'READ': 2, 'FUNCTION': 0, 'OPAQUE': 1}\n"
        "    f1_3, f2_3, floor_tok3 = 1, 3, 7\n"
        "    moved_type_set = ['Z', 'C']\n"                 # a set in R572; a list here, so that its order is known
        "    helper()\n"
        "main()\n")
    TAKEN = {"tiers_after_the_moves": {"A": "READ", "B": "OPAQUE"}, "occurrences": {"A": 2, "B": 1},
             "type_row": {"READ": 1, "FUNCTION": 0, "OPAQUE": 1}, "token_row": {"READ": 2, "FUNCTION": 0, "OPAQUE": 1},
             "floor": {"hapax": 1, "of_two": 3, "tokens": 7}, "moved_types": ["C", "Z"]}

    def trace_cli(self, source: str, name: str = "r572_coverage_v3.py", manifest: bool = True, raises=None):
        """_trace_cli() in a made-up repository, with R712's sandbox replaced by a stand-in that does what the
        sandbox does: it runs `source` as if it were the file `name` of the repository's analysis folder, writes
        the run's error into its manifest (none where `manifest` is False) and returns with open() replaced. The
        stand-in refuses a folder that is not the one of the run. Gives what the sandbox was asked, R572's path in
        the made-up repository, the folder and the dump (None where none was written)."""
        asked = []

        def not_this_open(*a, **k):
            raise AssertionError("the child's own files are read and written with the open() of before the sandbox")

        with own_root() as own:
            folder = own.outside / "the folder of the run"
            folder.mkdir()
            dump = folder / "trace.json"

            def sandbox(script, corpus, outdir, upstream):
                asked.append((script, corpus, outdir, upstream))
                self.assertTrue(within(folder, outdir), f"the sandbox is sent outside the run's folder: {outdir}")
                err = None
                try:
                    exec(compile(source, str(own.root / "analysis" / name), "exec"), {"__name__": "__main__"})
                except Exception:  # noqa: BLE001 -- as R712's sandbox: the run's error goes into the manifest
                    err = traceback.format_exc()[-3000:]
                if manifest:
                    (Path(outdir) / "manifest.json").write_text(
                        json.dumps({"written": {}, "reads": [], "error": err}), encoding="utf-8")
                builtins.open = io.open = not_this_open
            stand = types.SimpleNamespace(r712=lambda: types.SimpleNamespace(_sandbox_cli=sandbox))
            keep, keep_trace, keep_open = A.registered, sys.gettrace(), (builtins.open, io.open)
            try:
                A.registered = lambda: stand
                if raises is None:
                    A._trace_cli("a corpus", str(folder), str(dump))
                else:
                    with self.assertRaises(raises):
                        A._trace_cli("a corpus", str(folder), str(dump))
            finally:
                A.registered = keep
                sys.settrace(keep_trace)
                builtins.open, io.open = keep_open
            # nothing is made in the repository, and nothing in the run's folder but the manifest and the dump
            self.assertEqual(sorted(p.name for p in own.root.iterdir()), ["analysis", "reports", "tests"])
            self.assertLessEqual({p.name for p in folder.iterdir()}, {"manifest.json", "trace.json"})
            return types.SimpleNamespace(
                asked=asked, r572=str(own.root / "analysis" / "r572_coverage_v3.py"), folder=str(folder),
                dump=json.loads(dump.read_text(encoding="utf-8")) if dump.exists() else None)

    def test_the_child_of_the_traced_run(self):
        """What the trace takes from the frame of R572's main() when it is left, on a made-up main() that runs under
        R572's file name; and what the dump holds when main() fails before its names, after them, returns without
        one of them, never runs, or is a main() of another file."""
        got = self.trace_cli(self.MADE_UP_MAIN)
        self.assertEqual(got.asked, [(got.r572, "a corpus", got.folder, None)])
        self.assertEqual(got.dump, dict(self.TAKEN, error=None))

        def changed(old, new):
            source = self.MADE_UP_MAIN.replace(old, new)
            self.assertNotEqual(source, self.MADE_UP_MAIN)
            return source
        # main() fails before its map of tiers: the error is the run's own, as the sandbox records it, and not the
        # trace's (which finds no map)
        dump = self.trace_cli(changed("    tmap_v3 = {'A': 'READ', 'B': 'OPAQUE'}\n",
                                      "    raise ValueError('made up')\n")).dump
        self.assertEqual(sorted(dump), ["error"])
        self.assertRegex(dump["error"], r"(?s)^Traceback.*ValueError: made up\s*$")
        self.assertNotIn("KeyError", dump["error"])
        # main() fails AFTER its last name (as R572 would while it writes its results text): the trace has taken
        # everything, and the dump says that the run failed
        late = changed("    helper()\n", "    helper()\n    raise OSError('made up, late')\n")
        dump = self.trace_cli(late).dump
        self.assertEqual({k: v for k, v in dump.items() if k != "error"}, self.TAKEN)
        self.assertRegex(dump["error"], r"(?s)^Traceback.*OSError: made up, late\s*$")
        # main() returns without its map of tiers: the run has no error, the trace has one
        dump = self.trace_cli(changed("    tmap_v3 = {'A': 'READ', 'B': 'OPAQUE'}\n", "    pass\n")).dump
        self.assertEqual(sorted(dump), ["error"])
        self.assertRegex(dump["error"], r"(?s)^Traceback.*KeyError.*tmap_v3")
        self.assertEqual(self.trace_cli("x = 1\n").dump, {"error": "R572's main() did not return"})
        self.assertEqual(self.trace_cli(self.MADE_UP_MAIN, name="r559_formulaicity_index.py").dump,
                         {"error": "R572's main() did not return"})
        # a sandbox that leaves no manifest: the child fails, and leaves no dump
        self.assertIsNone(self.trace_cli(self.MADE_UP_MAIN, manifest=False, raises=FileNotFoundError).dump)

    def test_the_two_ways_to_start(self):
        """cli(): the child of the traced run takes exactly `--trace` and three arguments, in their order; everything
        else is the script itself, which is handed what follows its name."""
        seen = []
        keep = (A._trace_cli, A.main)
        try:
            A._trace_cli = lambda corpus, outdir, dump: seen.append(("the child", corpus, outdir, dump))
            A.main = lambda argv: seen.append(("the script", argv))
            for argv in (["its name", "--trace", "a corpus", "a folder", "a dump"], ["its name"],
                         ["its name", "--trace", "a corpus", "a folder"],
                         ["its name", "--trace", "a corpus", "a folder", "a dump", "more"],
                         ["its name", "--other", "a corpus", "a folder", "a dump"]):
                A.cli(argv)
        finally:
            A._trace_cli, A.main = keep
        self.assertEqual(seen, [("the child", "a corpus", "a folder", "a dump"), ("the script", []),
                                ("the script", ["--trace", "a corpus", "a folder"]),
                                ("the script", ["--trace", "a corpus", "a folder", "a dump", "more"]),
                                ("the script", ["--other", "a corpus", "a folder", "a dump"])])

    def as_a_script(self, argv, stand=None):
        """The file itself, run as a script with `argv` after its name: a copy of the file is run in a made-up
        repository, so that the root that the script takes from its own place is the made-up repository too. For
        the length of the run nothing can be made, written or started, and `stand` stands in for the registered
        script. Gives the standard output as the script left it, what ended the run, and the made-up repository."""
        out = io.TextIOWrapper(io.BytesIO(), encoding="ascii")

        def not_this(*a, **k):
            raise AssertionError("the script makes, writes or starts something")
        keep_trace, error = sys.gettrace(), None
        with own_root() as own:
            copy = own.root / "analysis" / SCRIPT.name
            shutil.copyfile(SCRIPT, copy)
            modules = {} if stand is None else {"r745_registered_for_after_the_run": stand}
            try:
                with mock.patch.object(sys, "argv", [str(copy), *argv]), mock.patch.object(sys, "stdout", out), \
                        mock.patch.dict(sys.modules, modules), mock.patch.object(Path, "mkdir", not_this), \
                        mock.patch.object(Path, "write_text", not_this), mock.patch("os.makedirs", not_this), \
                        mock.patch.object(Path, "write_bytes", not_this), mock.patch("subprocess.run", not_this), \
                        mock.patch("subprocess.Popen", not_this):
                    runpy.run_path(str(copy), run_name="__main__")
            except (SystemExit, Exception) as exc:  # noqa: BLE001 -- what ended the run is the test's to look at
                error = exc
            finally:
                sys.settrace(keep_trace)
            left = sorted(p.relative_to(own.root).as_posix() for p in own.root.rglob("*") if p.is_file())
        self.assertEqual(left, ["analysis/" + SCRIPT.name])     # nothing is left in the repository but the copy
        return types.SimpleNamespace(out=out, error=error, root=own.root)

    def test_run_as_a_script_with_an_argument(self):
        """The standard output is set to take every character, and an argument stops the script before anything is
        read."""
        got = self.as_a_script(["--write"])
        self.assertIsInstance(got.error, SystemExit)
        self.assertEqual(str(got.error), "unknown arguments ['--write']: the script takes none")
        self.assertEqual((got.out.encoding, got.out.errors), ("utf-8", "backslashreplace"))

    def test_run_as_a_script_for_the_child(self):
        """With the child's arguments the file reaches R712's sandbox, under the trace, with R572, the corpus and
        the folder: the line that starts the script takes the child's way too."""
        asked = []

        class Reached(Exception):
            pass

        def sandbox(script, corpus, outdir, upstream):
            asked.append((script, corpus, outdir, upstream, sys.gettrace() is not None))
            raise Reached()
        stand = types.SimpleNamespace(r712=lambda: types.SimpleNamespace(_sandbox_cli=sandbox))
        got = self.as_a_script(["--trace", "a corpus", "a folder", "a dump"], stand)
        self.assertIsInstance(got.error, Reached)
        self.assertEqual(asked, [(str(got.root / "analysis" / "r572_coverage_v3.py"), "a corpus", "a folder", None,
                                  True)])
        self.assertEqual((got.out.encoding, got.out.errors), ("utf-8", "backslashreplace"))


@unittest.skipUnless(REPORT.exists() and REGISTERED_REPORT.exists(), "the post hoc report has not been made")
class Report(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.reg = json.loads(REGISTERED_REPORT.read_text(encoding="utf-8"))
        cls.rows = rows_of(cls.reg)

    def test_it_is_post_hoc_and_of_the_registered_run(self):
        d, reg = self.d, self.reg
        self.assertEqual((d["round"], d["post_hoc"], d["weight"]), ("R745", True, "none"))
        self.assertEqual(d["registered_report"],
                         {"registration_text_sha256": reg["registration"]["text_sha256"],
                          "script_text_sha256": reg["script_text_sha256"],
                          "current_sha256": reg["inputs"]["current_sha256"], "verdict": reg["verdict"]})
        A.check_report(reg, A.registered())                 # the report is the registered run's, by the script's stops
        # the capture and the traced run each wrote the results text of R712's cached run of R572, byte for byte
        self.assertEqual(d["capture"], {"stem": "r572_coverage_v3", "slots": 2991, "identical_to_r712_run": True})
        self.assertEqual(d["traced_run"], {"identical_to_r712_run": True})

    def test_part_a_is_what_the_registered_report_holds(self):
        a = self.d["part_a"]
        self.assertEqual(a, json.loads(json.dumps(A.part_a(self.rows))))
        self.assertEqual(a["C06"]["pairs"], {"current": 23, "committed": 77})
        self.assertEqual(a["C06"]["discordant"], {"current": 0, "committed": 0})
        self.assertAlmostEqual(a["C06"]["C_with_one_more_discordant_pair"], 22 / 23)
        self.assertLess(a["C06"]["C_with_one_more_discordant_pair"], a["C06"]["line_of_r489s_rule"])
        self.assertEqual(a["C20"]["rows_of_t3_that_are_no_artifact"], {"current": 9, "committed": 8})
        self.assertEqual({t: (v["committed"]["occurrences"], v["committed"]["as_openers"], v["current"]["occurrences"],
                              v["current"]["as_openers"]) for t, v in a["C20"]["openers"].items()},
                         {"A-DU": (10, 7, 7, 5), "A-TA-I-*301-WA-JA": (11, 11, 8, 8)})
        self.assertEqual(a["C21"], {"current": {"exact_matches": 4, "bridging_names": 19},
                                    "committed": {"exact_matches": 5, "bridging_names": 31}})
        self.assertEqual(a["C22"]["H3"], {"baseline": {"pairs": 6, "branch": "n 6 < 8"},
                                          "current": {"pairs": 7, "branch": "n 7 < 8"}})
        self.assertEqual((a["C29"]["per_test"]["committed"]["H4"], a["C29"]["per_test"]["current"]["H4"]),
                         ("UNDERPOWERED", "PASS"))
        self.assertEqual(a["C29"]["H4"]["current"], {"raw_p": 0.04503, "adjusted_p": 0.07505, "survives_bh": False})
        self.assertAlmostEqual(a["distances"]["C10_worst_corner_read_below_its_line"], 10 - 100 * 85 / 883)
        self.assertEqual((a["distances"]["C13_legacy_residue"], a["distances"]["C13_everything_written"],
                          a["distances"]["C13_legacy_residue_tokens_over_its_line"]), (242, 4656, 10))
        self.assertLess(100 * 232 / 4656, 5)                # 232 tokens are below the line, 233 are not
        self.assertGreater(100 * 233 / 4656, 5)

    def test_part_b_against_the_registered_report(self):
        b, rows = self.d["part_b"], self.rows
        own, n, s = b["r572s_own"], b["counts"], b["set_aside"]
        self.assertEqual((b["as_the_registered_report"], b["as_r572s_own"]), (True, True))
        # R572's own tiers after its moves are the capture's, the twelve moved types taken as FUNCTION: for every type
        self.assertEqual((own["types"], own[DIFFER], len(own["moved_types"])), (954, [], 12))
        self.assertEqual(own["moved_types_by_their_tier_in_the_capture"], {"READ": 0, "FUNCTION": 0, "OPAQUE": 12})
        self.assertEqual(own["tiers_in_the_capture_before_the_moves"], {"READ": 85, "FUNCTION": 614, "OPAQUE": 255})
        self.assertEqual(own["type_row"], {k.upper(): v for k, v in rows["C10"]["info"]["counts"].items()})
        self.assertEqual(own["token_row"], {k.upper(): v for k, v in rows["C11"]["info"]["counts"].items()})
        self.assertEqual((own["type_row"], own["token_row"], own["floor"]),
                         ({"READ": 85, "FUNCTION": 626, "OPAQUE": 243}, {"READ": 564, "FUNCTION": 2025, "OPAQUE": 402},
                          {"hapax": 193, "of_two": 28, "tokens": 249}))
        # 22 tokens are OPAQUE in R572's row of tokens though their type is FUNCTION
        self.assertEqual(own[SUMMED], {"READ": 564, "FUNCTION": 2047, "OPAQUE": 380})
        self.assertEqual(n["type_row"], own["type_row"])
        self.assertEqual((n["floor"]["types"], n["floor"]["tokens"]),
                         (rows["C14"]["info"]["floor_types"], rows["C14"]["info"]["floor_tokens"]))
        self.assertEqual(n["floor"], {"types": 221, "hapax": 193, "of_two": 28, "tokens": 249})
        self.assertEqual((n["types"], n["tokens"]), (rows["C14"]["info"]["types"], rows["C14"]["info"]["tokens"]))
        w = n["notation"]
        self.assertEqual((w["tokens"], w["types"], w["tokens_in_the_core"], w["types_in_the_core"]), (83, 71, 71, 69))
        self.assertEqual((w["tokens"], w["types"]), (rows["C10"]["notation"]["current"]["tokens"],
                                                     rows["C10"]["notation"]["current"]["types"]))
        self.assertEqual(w["tokens_in_the_core"], rows["C13"]["notation"]["current"]["notation_words"])
        # the tiers of the notation types after the moves are the ones that the registered results text prints
        # from the capture
        self.assertEqual({k: v for k, v in w["types_by_tier"].items() if v},
                         rows["C10"]["notation"]["current"]["tiers_of_the_types_in_the_capture"])
        self.assertEqual(w["types_by_tier"], {"READ": 0, "FUNCTION": 1, "OPAQUE": 70})
        self.assertEqual(w[BY_TYPE], {"READ": 0, "FUNCTION": 1, "OPAQUE": 82})
        self.assertEqual(w["types_among_the_moved"], [])
        self.assertEqual(w["in_the_floor"], {"types": 69, "hapax": 67, "of_two": 2, "tokens": 71})
        self.assertEqual((w["types_of_three_or_more"], w["not_opaque"]),
                         ({"[?]": 11}, [["SYZb7", "[?]-RA-KI-[?]-NI-SE"]]))
        # the arithmetic, from the report's own counts
        self.assertEqual(s, json.loads(json.dumps(A.set_aside(n, own["token_row"]))))
        self.assertEqual((s["universe"], s["floor"]), ({"types": 883, "tokens": 2908}, {"types": 152, "tokens": 178}))
        self.assertAlmostEqual(s["ceiling_types_pct"], 100 * 731 / 883)
        self.assertAlmostEqual(s["ceiling_tokens_pct"], 100 * 2730 / 2908)
        self.assertAlmostEqual(s["as_registered"]["ceiling_types_pct"], rows["C14"]["current"]["ceiling_types_pct"])
        self.assertAlmostEqual(s["as_registered"]["ceiling_tokens_pct"], rows["C14"]["current"]["ceiling_tokens_pct"])
        self.assertEqual(s["type_row"], {"READ": 85, "FUNCTION": 625, "OPAQUE": 173})
        # the registered corners bound the row: its READ is the worst corner's, and its FUNCTION lies one type of
        # the 883 below the best corner's (the one notation type that is not OPAQUE)
        corners = rows["C10"]["notation"]["current"]["corners"]
        self.assertAlmostEqual(s["type_row_pct"]["READ"], corners["worst"]["read"])
        self.assertAlmostEqual(corners["best"]["func"] - s["type_row_pct"]["FUNCTION"], 100 / 883)
        self.assertGreater(s["type_row_pct"]["FUNCTION"], corners["worst"]["func"])
        # the row of tokens, by subtraction: the same against C11's corners, one token of the 2,908 below the best
        self.assertEqual(s["token_row"], {"READ": 564, "FUNCTION": 2024, "OPAQUE": 320})
        self.assertEqual(sum(s["token_row"].values()), s["universe"]["tokens"])
        corners = rows["C11"]["notation"]["current"]["corners"]
        self.assertAlmostEqual(s["token_row_pct"]["READ"], corners["worst"]["read"])
        self.assertAlmostEqual(corners["best"]["func"] - s["token_row_pct"]["FUNCTION"], 100 / 2908)
        self.assertGreater(s["token_row_pct"]["FUNCTION"], corners["worst"]["func"])

    CITED = (
        "  C06: 77 pairs -> 23 pairs; discordant 0 -> 0; with one more discordant pair C would be 0.9565, below the "
        "0.999 of r489's rule",
        "  C20: rows of T3 that are no artifact: 8 -> 9",
        "       A-DU: 10 occurrences, 7 as openers -> 7 occurrences, 5 as openers (p 0.0003)",
        "       A-TA-I-*301-WA-JA: 11 occurrences, 11 as openers -> 8 occurrences, 8 as openers (p 0.0001)",
        "  C21: exact matches 5 -> 4; bridging names 31 -> 19",
        "  C22, H3 under parser L: 6 pairs on the baseline, 7 on the current corpus; the branch of R525's rule "
        "there: n 7 < 8",
        "       H4: raw p 0.08502 -> 0.04503; BH-adjusted 0.07505; survives BH: False",
        "  C10: at the worst corner READ stands 0.37 points below its line (10%)",
        "  C13: the legacy residue, 242 of 4656, is 10 tokens over its line (5%)",
        "  R742's capture of R572's run on the current corpus: 2991 lexical slots; its run ended without an error; it "
        "wrote the results text of R712's cached run of R572, byte for byte: yes",
        "  R572's own tiers after its last moves, from a traced run on the current corpus: 954 types; TYPE row 85 / "
        "626 / 243; TOKEN row 564 / 2025 / 402",
        "    the traced run ended without an error; it wrote the results text of R712's cached run of R572, byte for "
        "byte: yes",
        "    summed by their types' tiers the tokens would read 564 / 2047 / 380, which is not R572's row of tokens: "
        "a token's tier is not always its type's",
        "    its floor: 193 hapax + 28 of two occurrences, 249 tokens",
        "    R742's capture holds the tiers from before those moves (READ 85, FUNCTION 614, OPAQUE 255); types whose "
        "tier after the moves is not the capture's, the moved types taken as FUNCTION: 0",
        "  notation words: 83 tokens of 71 types (71 tokens of 69 types in the core); moved types among them: 0",
        "    types by tier: READ 0, FUNCTION 1, OPAQUE 70 (28.8% of the OPAQUE types)",
        "    not OPAQUE: SYZb7 [?]-RA-KI-[?]-NI-SE",
        "    of three or more occurrences: [?] (11)",
        "    in the floor: 69 types (67 hapax, 2 of two occurrences), 71 tokens: 31.2% of the floor's types, 28.5% of "
        "its tokens",
        "  C14's ceiling as registered: 76.83% of types, 91.68% of tokens",
        "  with the notation words set aside (universe 883 types, 2908 tokens; floor 152 types, 178 tokens): 82.79% "
        "of types, 93.88% of tokens",
        "  the TYPE row with them set aside: READ 9.63%, FUNCTION 70.78%, OPAQUE 19.59% of 883",
        "  the TOKEN row with them set aside: READ 19.39%, FUNCTION 69.60%, OPAQUE 11.00% of 2908 (564 / 2024 / 320; "
        "by subtraction, each notation token at its type's tier)",
        "   the TOKEN row with the words set aside is by subtraction, not by a count of tokens: the trace holds no "
        "tier for each token)",
    )

    def test_the_results_text_is_the_reports(self):
        lines = RESULTS.read_text(encoding="utf-8").split("\n")
        self.assertEqual(lines, A.results_lines(self.d) + [""])
        self.assertEqual(lines[0], "R745 -- AFTER THE RUN (post hoc; nothing here has a weight or changes a status)")
        for line in self.CITED:
            self.assertIn(line, lines, line)
        self.assertEqual(json.dumps(self.d, ensure_ascii=False, indent=1) + "\n", REPORT.read_text(encoding="utf-8"))

    def test_the_script_stops_on_the_layer_on_disk(self):
        """Since R746 the layer on disk is not the layer of the registered run: inputs() stops on it once the report
        is held to the registered run, before a run cache is asked for and before a run is made, and the committed
        report and results stand. The layer on disk is held against the registered script's pin BEFORE inputs() is
        called: on the pinned layer it would go on to R742's capture and to a traced run."""
        m = A.registered()
        corpus = m.current_corpus()
        self.assertEqual(Path(corpus), ROOT / "data" / "corpus_current" / "linear_a_current.json")
        self.assertNotEqual(m.sha256(corpus), m.CURRENT_SHA256)     # the layer on disk has moved on ...
        before = (REPORT.read_bytes(), RESULTS.read_bytes())
        with self.assertRaises(SystemExit) as e:                    # ... so nothing is captured, traced or written
            A.inputs()
        self.assertEqual(str(e.exception), "the current corpus is not the layer of the registered run")
        self.assertEqual((REPORT.read_bytes(), RESULTS.read_bytes()), before)
        src = SCRIPT.read_text(encoding="utf-8")
        at = src.index("def inputs(")
        stop = src.index("if m.sha256(corpus) != m.CURRENT_SHA256:", at)
        self.assertLess(stop, src.index("m742.RUNS_DIR", at))
        self.assertLess(stop, src.index("m742.capture(", at))
        self.assertLess(stop, src.index("traced(m, corpus)", at))
        with r743_layer_as_the_current_corpus() as given:           # the stand-in: R743's layer, and put back after
            self.assertEqual((m.current_corpus(), m.sha256(given)), (given, m.CURRENT_SHA256))
        self.assertEqual(Path(m.current_corpus()), Path(corpus))

    @unittest.skipUnless(all(os.environ.get(v) and Path(os.environ[v]).is_dir()
                             for v in ("LINA_R712_RUNS", "LINA_R742_RUNS", "LINA_R745_RUNS")),
                         "needs the run caches of R712, R742 and R745 (LINA_R712_RUNS, LINA_R742_RUNS, LINA_R745_RUNS)")
    def test_built_again_from_the_capture_and_a_traced_run(self):
        """The script's own inputs (the stops, R742's capture, a fresh traced run of R572 in R712's sandbox) give
        the committed report again, on R743's layer, the layer of the registered run (a temporary file: see
        r743_layer_as_the_current_corpus())."""
        with r743_layer_as_the_current_corpus() as corpus:
            self.assertNotEqual(Path(corpus), ROOT / "data" / "corpus_current" / "linear_a_current.json")
            report, cap, is_notation_word, trace = A.inputs()
        self.assertEqual(report, self.reg)
        self.assertIsNone(trace["error"])
        self.assertIs(trace["identical_to_r712_run"], True)
        self.assertEqual(len(trace["tiers_after_the_moves"]), 954)
        self.assertEqual(json.loads(json.dumps(A.build(report, cap, is_notation_word, trace))), self.d)


if __name__ == "__main__":
    unittest.main()
