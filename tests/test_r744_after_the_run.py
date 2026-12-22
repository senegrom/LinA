"""R744 after the registered run (analysis/r744_after_the_run.py; post hoc, no weight). The checks hold: that the
script opens no file of the layer itself (it reads through the registered script, whose pins stop it on another
layer); that it rebuilds its committed report and its whole results text; that part A holds no p and part B is marked
as post hoc tests; the exact count on tables small enough to count by hand; and the counts that the documents cite:
the sign in the whole layer by name and by glyph (the five code points against the site's list; glyph against name
place by place, with the count itself run on made-up records that the layer does not have: a glyph named otherwise,
the name without a glyph, lists that do not align, and the stop of the script on such a record), the roundel's own
fields, the early named tokens as written with their features (a '[', a lost element, a group of signs, a complex
sign), the erratum of the registered margin, the cells of the statistic in the two find-spot leave-outs, the late
singletons by site, the documents that count the sign, the other cut, the early stratum of each registered arm with
the tokens that a find-spot leave-out would leave of it, the donors of the planted nulls at the real sizes (the
registered report's), the dating table's coverage, the thirteen registered tests counted exactly with the run's
counts beside them, and every exact p of the fifteen tests that nobody registered by its count of arrangements. Of
the results text they hold, beside its rebuilding: word for word the two headings of part B, the labels of its
blocks, the eight lines "against" a part of the late stratum, the lines of the whole stratum and of the weakest
leave-out, the line without the three singletons of the sign and three lines of the arms' table; and, each built
here from its own row of the report, the thirteen lines of the registered tests, the eight lines with one more
singleton left out and the eight lines of the arms' table.

Since R746 (step G13) the current corpus is no longer the layer of R744's registered run. The post hoc script reads
the layer through the registered one, which is pinned and stops on any other layer, so that its committed report
stands and it is not run again. The checks here give the registered script R743's layer (setUpModule(): rebuilt in
memory by R710's build(with_r746=False), held to the hash that the script pins, written to a temporary file, the
script's path of the layer pointed at it and put back when the checks are done); one check holds that, with the
registered script's own path, the post hoc script stops on the layer on disk before it builds anything."""
import hashlib
import importlib.util
import json
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r744_after_the_run.py"
REPORT = ROOT / "reports" / "r744" / "after_the_run.json"
RESULTS = ROOT / "analysis" / "r744_after_the_run_results.txt"
REGISTERED = ROOT / "reports" / "r744" / "commodity_mix_by_date.json"


def load(name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_R743 = {}       # setUpModule(): the temporary folder, the registered script's own path of the layer, R743's layer


def setUpModule():
    """R743's layer for the registered script, through which the post hoc script reads: rebuilt in memory, held to
    the hash that the registered script pins, written to a temporary file, and that script's path of the layer
    pointed at it (tearDownModule() puts it back)."""
    mix = load("r744_commodity_mix_by_date")
    layer = load("r710_current_corpus").build(with_r746=False)[1]
    data = (json.dumps(layer, ensure_ascii=False, indent=0) + "\n").encode("utf-8")
    if hashlib.sha256(data).hexdigest() != mix.LAYER_SHA256:
        raise AssertionError("R710's build(with_r746=False) is not the layer that R744's script pins")
    tmp = tempfile.TemporaryDirectory()
    try:
        path = Path(tmp.name) / "linear_a_current.json"
        path.write_bytes(data)
    except BaseException:
        tmp.cleanup()
        raise
    _R743.update(tmp=tmp, saved=mix.LAYER, path=path)
    mix.LAYER = path


def tearDownModule():
    if _R743:
        load("r744_commodity_mix_by_date").LAYER = _R743["saved"]
        _R743["tmp"].cleanup()
        _R743.clear()


def keys_of(x):
    if isinstance(x, dict):
        for k, v in x.items():
            yield k
            yield from keys_of(v)
    elif isinstance(x, list):
        for v in x:
            yield from keys_of(v)


class AfterTheRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load("r744_after_the_run")
        cls.mix = load("r744_commodity_mix_by_date")
        cls.r = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.a = cls.r["part_a"]
        cls.b = cls.r["part_b_post_hoc_tests"]
        cls.registered = json.loads(REGISTERED.read_text(encoding="utf-8"))

    def test_the_script_reads_through_the_registered_one(self):
        src = SCRIPT.read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"corpus_current|linear_a_current|r712\.CURRENT", src))
        self.assertIn("mix.load_inputs(registered=True)", src)
        self.assertIn("post hoc", src.splitlines()[1])
        self.assertNotIn("random", src.replace("no random draw", ""))

    def test_the_script_stops_on_the_layer_on_disk(self):
        """Since R746 the layer on disk is not the layer of the registered run: with the registered script's own
        path of the layer, build() stops in that script's check of its pins, the first thing that it runs, and the
        committed report and results stand. The layer on disk is held against the pin BEFORE the registered script
        is given its own path again: on the pinned layer build() would count every test again."""
        m, mix = self.mod, self.mix
        own, given = _R743["saved"], _R743["path"]
        self.assertEqual((mix.LAYER, mix.sha256(given)), (given, mix.LAYER_SHA256))   # what the checks here give it
        self.assertEqual(own, ROOT / "data" / "corpus_current" / "linear_a_current.json")
        self.assertNotEqual(mix.sha256(own), mix.LAYER_SHA256)                        # the layer on disk has moved on
        before = (REPORT.read_bytes(), RESULTS.read_bytes())
        mix.LAYER = own
        try:
            with self.assertRaises(SystemExit) as cm:
                m.build()
        finally:
            mix.LAYER = given
        self.assertEqual(str(cm.exception), "the current corpus is not the layer that the design was registered on")
        self.assertEqual((REPORT.read_bytes(), RESULTS.read_bytes()), before)
        src = SCRIPT.read_text(encoding="utf-8")                  # build() reads its inputs before it counts or reads
        at = src.index("def build(")
        self.assertLess(src.index("mix.load_inputs(registered=True)", at), src.index("mix.documents(", at))
        self.assertLess(src.index("mix.load_inputs(registered=True)", at), src.index("REPORT.read_text(", at))
        at = src.index("def main(")                               # ... and main() builds before it writes
        self.assertLess(src.index("r = build()", at), src.index("OUT_JSON.write_text(", at))

    def test_rebuilt_report_and_text(self):
        m = self.mod
        built = m.build()
        self.assertEqual(json.loads(json.dumps(built, ensure_ascii=False)), self.r)
        saved = list(m._out)
        try:
            del m._out[:]
            m.write_results(built)
            text = "\n".join(m._out) + "\n"
        finally:
            m._out[:] = saved
        self.assertEqual(text, RESULTS.read_text(encoding="utf-8"))
        self.assertIn("post hoc", text.splitlines()[0])
        self.assertIn(f"registered verdict: {self.registered['verdict']}", text)
        self.assertIn("PART B -- TESTS COUNTED EXACTLY (post hoc:", text)

    def test_part_a_holds_no_p_and_part_b_is_marked(self):
        keys = set(keys_of(self.a))
        self.assertFalse({k for k in keys if k == "p" or k.startswith("p_") or "exceed" in k or k == "at_or_above"})
        self.assertIn("post hoc", self.r["status"])
        self.assertIn("nothing here has a weight", self.r["status"])
        self.assertIn("chosen after the result was seen", self.b["what"])
        self.assertIn("The thirteen registered tests again, and fifteen that nobody registered", self.b["what"])
        self.assertEqual(self.r["registered"]["verdict"], self.registered["verdict"])
        self.assertEqual(self.r["registered"]["registration_text_sha256"],
                         self.registered["registration"]["text_sha256"])

    def test_the_exact_count_by_hand(self):
        m, mix = self.mod, self.mix
        d = lambda *t: {"tokens": list(t)}
        # six singletons, three A and three B, two of them early (A, A): alike in 6 of 15 arrangements
        t = m.exact_test(mix, [d("A"), d("A")], [d("A"), d("B"), d("B"), d("B")])
        self.assertEqual((t["at_or_above"], t["arrangements"]), (6, 15))
        # the registered bins keep a document of three tokens with those of four: 1 arrangement of 4 as extreme
        t = m.exact_test(mix, [d("B", "B", "B")], [d("A", "A", "A", "A"), d("A", "A", "A", "A"), d("A", "A", "A")])
        self.assertEqual((t["at_or_above"], t["arrangements"], t["p"]), (1, 4, 0.25))
        # two bins: the arrangements multiply
        t = m.exact_test(mix, [d("B"), d("B", "B", "B")], [d("A"), d("A"), d("A", "A", "A"), d("A", "A", "A", "A")])
        self.assertEqual((t["at_or_above"], t["arrangements"]), (1, 9))
        # a stratum that cannot be rearranged to another table
        t = m.exact_test(mix, [d("A")], [d("A"), d("A")])
        self.assertEqual(t["p"], 1.0)

    def test_the_sign_by_name(self):
        s = self.a["the_sign"]
        self.assertEqual((s["name"], s["tokens_in_the_layer"], s["tokens_counted_for_it_by_the_reader"]),
                         ("HIDE", 16, 14))
        self.assertEqual({k: (v["tokens"], v["stratum"]) for k, v in s["documents"].items()},
                         {"MA 4": (4, "EARLY"), "MA 6": (7, "EARLY"), "MAWc7": (1, "not on a support of account"),
                          "PH 10": (1, "EARLY"), "PH 12": (1, "EARLY"), "PH 13": (1, "EARLY"),
                          "PH 15": (1, "EARLY")})
        self.assertEqual(s["documents_by_stratum"], {"EARLY": 6, "not on a support of account": 1})
        roundel = s["documents"]["MAWc7"]
        self.assertEqual((roundel["support"], roundel["site"], roundel["layer_findspot"], roundel["layer_context"]),
                         ("Roundel", "Malia", "Malia Palace Room III 8", "MMIIIB"))
        self.assertEqual({v["site"] for v in s["documents"].values()}, {"Malia", "Phaistos"})
        # the two tokens '180' of the layer are numerals in late records, not the sign
        self.assertEqual([(t["record"], t["reader_class"], t["stratum"]) for t in s["tokens_180"]],
                         [("HT11b", "NUM", "LATE"), ("ZA6a", "NUM", "LATE")])

    def test_the_sign_by_glyph(self):
        m, s = self.mod, self.a["the_sign"]
        self.assertEqual(m.names_in_the_sign_list(), m.GLYPHS)             # the site's list names these five so
        self.assertEqual(s["glyphs"], {"U+10652": ["*180", "HIDE+[?]"], "U+10703": ["HIDE+SA+B"],
                                       "U+10704": ["HIDE+SA+L"], "U+10705": ["HIDE+B"], "U+10706": ["HIDE+L"]})
        self.assertEqual([(x["record"], x["words"], x["transcription"], x["tokens_with_the_name"])
                          for x in s["records_with_a_glyph"]],
                         [("MA4a", 4, 4, 4), ("MA4b", 0, 1, 0), ("MA6a", 2, 2, 2), ("MA6b", 1, 1, 1),
                          ("MA6c", 3, 3, 3), ("MA6d", 1, 1, 1), ("MAWc7", 1, 1, 1), ("PH10", 1, 1, 1),
                          ("PH12a", 1, 1, 1), ("PH13a", 1, 1, 1), ("PH15b", 1, 1, 1)])
        # place by place, the i-th word against the i-th token: every glyph has the name and every name a glyph
        self.assertEqual((s["words_with_a_glyph"], s["glyph_and_name_at_one_place"], s["glyph_without_the_name"],
                          s["name_without_a_glyph"], s["records_with_a_glyph_in_the_transcription_alone"]),
                         (16, 16, 0, 0, ["MA4b"]))
        self.assertTrue(all(x["glyph_without_the_name"] == 0 and x["name_without_a_glyph"] == 0
                            and x["glyph_and_name_at_one_place"] == x["words_with_a_glyph"]
                            for x in s["records_with_a_glyph"]))
        self.assertTrue(all(x["stratum"] in ("EARLY", "not on a support of account")
                            for x in s["records_with_a_glyph"]))

    def test_place_by_place_on_made_up_records(self):
        """The count of glyph against name on records that the layer does not have: a glyph named otherwise, the
        name on a word without a glyph, both in one record (which a difference of two totals would not see), and
        lists that do not align; and the script's stop on a record of the layer whose lists are made unequal."""
        f = self.mod.place_by_place
        plain, hide_b = "\U00010652", "\U00010705"
        keys = ("words_with_a_glyph", "tokens_with_the_name", "glyph_and_name_at_one_place", "glyph_without_the_name",
                "name_without_a_glyph")

        def counts(words, tokens):
            got = f(words, tokens)
            self.assertEqual(tuple(got), keys)
            return tuple(got[k] for k in keys)

        self.assertEqual(counts([plain, "x", hide_b], ["HIDE+[?]", "KU-RO", "HIDE+B"]), (2, 2, 2, 0, 0))
        self.assertEqual(counts([plain, "x"], ["*180", "KU-RO"]), (1, 0, 0, 1, 0))       # a glyph named otherwise
        self.assertEqual(counts(["x", "y"], ["KU-RO", "HIDE+[?]"]), (0, 1, 0, 0, 1))     # the name without a glyph
        self.assertEqual(counts([plain, "y"], ["GRA", "HIDE+[?]"]), (1, 1, 0, 1, 1))     # both: the totals agree
        self.assertEqual(counts(["a" + hide_b + "b"], ["VIR+[?]-*339-HIDE+B"]), (1, 1, 1, 0, 0))   # inside a group
        self.assertEqual(counts([], []), (0, 0, 0, 0, 0))
        with self.assertRaises(ValueError):
            f([plain, "x"], ["HIDE+[?]"])
        # the script stops on a record whose two lists do not align, and names it
        mix = self.mix
        real = mix.load_inputs

        def unaligned(registered=False):
            layer, rows = real(registered=registered)
            layer = dict(layer)
            layer["MA6a"] = {**layer["MA6a"], "words": list(layer["MA6a"]["words"])[:-1]}
            return layer, rows

        mix.load_inputs = unaligned
        try:
            with self.assertRaises(SystemExit) as stop:
                self.mod.build()
        finally:
            mix.load_inputs = real
        self.assertEqual(str(stop.exception), "MA6a: the words and their transliteration do not align")

    def test_the_early_tokens_as_written(self):
        docs = {d["id"]: d for d in self.a["early_tokens_as_written"]}
        self.assertEqual(list(docs), [d["id"] for d in self.registered["early"]["documents"]])
        for d in self.registered["early"]["documents"]:
            self.assertEqual([t["counts_for"] for t in docs[d["id"]]["tokens"]], d["tokens"])
        e = self.a["early_tokens"]
        self.assertEqual((e["named"], e["holding_a_bracket"], e["with_a_lost_element"]), (19, 10, 3))
        self.assertEqual((e["holding_the_sign"], e["of_them_complex_signs_with_a_glyph"],
                          e["of_them_with_a_lost_element"], e["of_them_the_plain_sign"],
                          e["of_them_in_a_group_of_signs"], e["of_them_holding_a_bracket"]), (15, 6, 3, 4, 2, 9))
        self.assertEqual((e["late_named"], e["late_holding_a_bracket"], e["late_with_a_lost_element"]), (471, 27, 1))
        # the erratum: what the registered margin calls 'written with a lost element' is 'holds a ['
        reach = self.registered["margins"]["reach"]
        self.assertEqual(e["registered_margin"], {"EARLY": 10, "LATE": 27})
        self.assertEqual((reach["EARLY"]["named_with_a_lost_element"], reach["LATE"]["named_with_a_lost_element"]),
                         (e["holding_a_bracket"], e["late_holding_a_bracket"]))
        ph12, ph13 = docs["PH 12"]["tokens"], docs["PH 13"]["tokens"]
        self.assertEqual([(t["as_written"], t["counts_for"], t["holds_the_sign"], t["group_of_signs"]) for t in ph12],
                         [("VIR+[?]-*339-HIDE+[?]", "VIR", True, True)])
        self.assertEqual([(t["as_written"], t["counts_for"], t["group_of_signs"]) for t in ph13],
                         [("HIDE+[?]-*328", "HIDE", True)])
        self.assertEqual([(t["as_written"], t["complex_sign_with_a_glyph"]) for t in docs["MA 4"]["tokens"]],
                         [("HIDE+B", True), ("HIDE+L", True), ("HIDE+SA+L", True), ("HIDE+SA+B", True)])
        self.assertEqual([t["as_written"] for t in docs["MA 6"]["tokens"]],
                         ["HIDE+[?]+[ ]", "HIDE+B", "HIDE+[?]", "HIDE+B", "HIDE+[?]+[ ]", "HIDE+[?]+[ ]", "HIDE+[?]"])
        self.assertEqual([t["lost_element"] for t in docs["MA 6"]["tokens"]],
                         [True, False, False, False, True, True, False])

    def test_the_cells_of_the_two_leave_outs(self):
        lo = self.a["leave_outs"]
        rows = {x["left_out"]: x for x in self.registered["leave_one_out"]["rows"]}
        room, vano = lo["without_room_iii_8"], lo["without_vano_25"]
        c = room["cells"]
        self.assertEqual((room["documents"], c["early_tokens"], c["late_tokens"]), (8, 8, 471))
        self.assertAlmostEqual(c["a_class_stands_alone_from"], 479 / 8)
        self.assertEqual([(x["class"], x["early"], x["late"]) for x in c["alone"]],
                         [("CYP", 0, 80), ("FIC", 1, 68), ("GRA", 1, 104), ("OLE", 0, 106)])
        self.assertEqual([(x["class"], x["early"], x["late"]) for x in c["pooled"]],
                         [("HIDE", 3, 0), ("OLIV", 0, 23), ("OVIS", 0, 1), ("TELA", 0, 2), ("VIN", 1, 47),
                          ("VIR", 2, 40)])
        self.assertEqual((c["pooled_early"], c["pooled_late"]), (6, 113))
        self.assertAlmostEqual(c["pooled_expected_early"], 8 * 119 / 479)
        self.assertAlmostEqual(c["chi2"], rows["Malia, Palace room III 8"]["chi2"], places=9)
        self.assertEqual(room["by_find_spot"]["Phaistos, Vano 25"], {"HIDE": 3, "VIR": 2, "FIC": 1})
        self.assertEqual(room["early_singletons_in_the_pooled_cell"], 6)
        self.assertEqual({k: (v["singletons"], v["in_the_pooled_cell"]) for k, v in
                          room["late_singletons_by_site"].items()},
                         {"Arkhalkhori": (1, 0), "Haghia Triada": (39, 17), "Khania": (24, 1), "Zakros": (5, 2)})
        self.assertEqual(room["late_singletons_by_site"]["Khania"]["classes"],
                         {"CYP": 13, "OLE": 5, "FIC": 4, "GRA": 1, "VIN": 1})
        c = vano["cells"]
        self.assertEqual((vano["documents"], c["early_tokens"], c["late_tokens"]), (4, 13, 471))
        self.assertAlmostEqual(c["a_class_stands_alone_from"], 484 / 13)
        self.assertEqual([x["class"] for x in c["alone"]], ["CYP", "FIC", "GRA", "OLE", "VIN", "VIR"])
        self.assertEqual([(x["class"], x["early"], x["late"]) for x in c["pooled"]],
                         [("HIDE", 11, 0), ("OLIV", 0, 23), ("OVIS", 0, 1), ("TELA", 0, 2)])
        self.assertEqual((c["pooled_early"], c["pooled_late"]), (11, 26))
        self.assertAlmostEqual(c["chi2"], rows["Phaistos, Vano 25"]["chi2"], places=9)
        self.assertEqual(vano["by_find_spot"]["Malia, Palace room III 8"], {"HIDE": 11})
        self.assertEqual(lo["early_without_the_sign"], {"VIR": 2, "FIC": 1, "GRA": 1, "VIN": 1})
        self.assertEqual((rows["Malia, Palace room III 8"]["tokens"], rows["Phaistos, Vano 25"]["tokens"]), (11, 6))

    def test_documents_the_other_cut_and_the_donors(self):
        d = self.a["documents"]
        self.assertEqual((d["early_with_a_token"], d["early_counting_the_sign"],
                          d["early_holding_the_sign_in_a_token_counted_otherwise"], d["late_with_a_token"],
                          d["late_counting_the_sign"]),
                         (10, ["MA 4", "MA 6", "PH 10", "PH 13", "PH 15"], ["PH 12"], 154, []))
        oc = d["by_the_other_cut"]
        self.assertEqual((oc["early_documents"], oc["early_tokens_counted_for_the_sign"],
                          oc["late_tokens_counted_for_the_sign"], oc["early_tokens_left_without_vano_25"]),
                         (["PH 10", "PH 12", "PH 13", "PH 14", "PH 15", "PH 25", "PH 8"], 3, 11, 1))
        arm = {x["arm"]: x for x in self.registered["reported"]["arms"]}["MM II early; MM III and LM I late"]
        self.assertEqual((arm["early_documents"], arm["early_tokens"]), (7, 7))
        # the early stratum of each registered arm, and what a find-spot leave-out would leave of it
        arms = d["the_arms_early_strata"]
        self.assertEqual(list(arms), list(self.mix.ARMS))
        for x in self.registered["reported"]["arms"]:
            self.assertEqual((arms[x["arm"]]["early_documents"], arms[x["arm"]]["early_tokens"]),
                             (x["early_documents"], x["early_tokens"]))
        room, vano = "Malia, Palace room III 8", "Phaistos, Vano 25"
        self.assertEqual({a: x["tokens_left_without"] for a, x in arms.items()},
                         {"no doubted dates": {room: 7, vano: 12}, "MM II alone": {vano: 1},
                          "MM III alone": {room: 1}, "MM II early; MM III and LM I late": {vano: 1},
                          "late = Haghia Triada alone": {room: 8, vano: 13},
                          "the first bins (1; 2; 3; 4-5; 6-8; 9 or more)": {room: 8, vano: 13},
                          "one size per bin": {room: 8, vano: 13},
                          "the rule of the bins at 20 (1; 2; 3-4; 5 or more)": {room: 8, vano: 13}})
        p = self.a["planted_nulls_at_the_real_sizes"]
        ex = self.registered["positive_control"]["nulls_at_the_real_sizes"]
        self.assertEqual((p["rejected"], p["planted_sets"], p["rate"]),
                         (ex["rejected"], ex["planted_sets"], ex["rate"]))
        self.assertEqual([(x["donor"], x["rejected"], x["sets"], x["tokens"]) for x in p["by_donor_of_the_largest"]],
                         [("HT 23+150", 16, 622, ["CYP", "OLE", "OLE", "OLE", "VIN", "CYP", "OLE"]),
                          ("HT 50", 0, 703, ["GRA", "OLE", "OLE", "OLE", "OLIV", "OLE", "OLE"]),
                          ("HT 94", 234, 675, ["VIR", "VIR", "CYP", "FIC", "CYP", "FIC", "FIC"])])
        self.assertEqual([(x["donor"], x["sets"], x["rejected"]) for x in p["by_donor_of_the_largest"]],
                         [(x["donor"], x["sets"], x["rejected"]) for x in ex["by_donor_of_the_largest"]])
        self.assertEqual(p["without_the_donor_with_the_most"],
                         {"donor": "HT 94", "rejected": 16, "planted_sets": 1325})
        self.assertEqual(p["reference_mix"], self.registered["late"]["mix_by_site"]["Haghia Triada"])

    def test_the_dating_table(self):
        t = self.a["dating_table"]
        self.assertEqual((t["records"], t["with_a_period"], t["with_a_find_spot"]), (460, 429, 96))
        self.assertEqual(t["records_by_source"], {"head": 192, "section statement": 237, "none": 31})
        self.assertEqual(t["late_documents_with_a_token_by_source"], {"head": 54, "section statement": 100})
        self.assertEqual((t["early_documents_with_a_find_spot"], t["late_documents_with_a_token_and_a_find_spot"]),
                         ([31, 33], [9, 154]))

    def test_the_exact_tests_of_part_b(self):
        lo = self.b["the_find_spot_leave_outs"]
        room, vano = lo["without_room_iii_8"], lo["without_vano_25"]
        self.assertEqual({k: (v["at_or_above"], v["arrangements"], v["late_documents"])
                          for k, v in room["against"].items()},
                         {"the whole late stratum": (452165896, 21042072975, 154),
                          "Haghia Triada alone": (52802290, 314457495, 92),
                          "the late stratum without Khania": (152173532, 886322710, 104),
                          "Khania alone": (20163, 10518300, 50)})
        self.assertEqual({k: (v["at_or_above"], v["arrangements"], v["late_documents"])
                          for k, v in vano["against"].items()},
                         {"the whole late stratum": (1496, 1143100, 154),
                          "Haghia Triada alone": (796, 172200, 92),
                          "the late stratum without Khania": (1024, 275655, 104),
                          "Khania alone": (42, 13650, 50)})
        # the arrangements are what the bins give: eight of 77 singletons; one of 20, one of 23, two of 71
        self.assertEqual(room["against"]["the whole late stratum"]["arrangements"], math.comb(77, 8))
        self.assertEqual(vano["against"]["the whole late stratum"]["arrangements"], 20 * 23 * math.comb(71, 2))
        rows = {x["left_out"]: x for x in self.registered["leave_one_out"]["rows"]}
        for x, spot in ((room, "Malia, Palace room III 8"), (vano, "Phaistos, Vano 25")):
            whole = x["against"]["the whole late stratum"]
            self.assertEqual((x["registered_p"], x["registered_n_perm"]), (rows[spot]["p"], rows[spot]["n_perm"]))
            self.assertAlmostEqual(whole["p"], whole["at_or_above"] / whole["arrangements"])
            self.assertAlmostEqual(whole["chi2"], rows[spot]["chi2"], places=9)
            se = math.sqrt(whole["p"] * (1 - whole["p"]) / x["registered_n_perm"])
            self.assertLess(abs(x["registered_p"] - whole["p"]), 4 * se)    # the run's estimate beside the count
        self.assertEqual([f"{v['p']:.4f}" for v in room["against"].values()], ["0.0215", "0.1679", "0.1717", "0.0019"])
        self.assertEqual([f"{v['p']:.4f}" for v in vano["against"].values()], ["0.0013", "0.0046", "0.0037", "0.0031"])
        more = self.b["without_room_iii_8_and_one_more_singleton"]
        self.assertEqual([(x["also_left_out"], x["its_token"], f"{x['p']:.4f}") for x in more],
                         [("KN 28", "GRA", "0.0055"), ("PH 10", "HIDE", "0.0596"), ("PH 12", "VIR", "0.0596"),
                          ("PH 13", "HIDE", "0.0596"), ("PH 14", "FIC", "0.0774"), ("PH 15", "HIDE", "0.0596"),
                          ("PH 25", "VIN", "0.0596"), ("PH 8", "VIR", "0.0596")])
        self.assertTrue(all(x["arrangements"] == math.comb(76, 7) for x in more))
        none = self.b["without_room_iii_8_and_the_three_singletons_of_the_sign"]
        self.assertEqual((none["arrangements"], f"{none['p']:.4f}", none["early_documents"]),
                         (math.comb(74, 5), "0.6228", 5))

    def test_the_thirteen_registered_tests_counted(self):
        thirteen = self.b["the_registered_tests_counted_exactly"]
        rows = self.registered["leave_one_out"]["rows"]
        self.assertEqual([x["test"] for x in thirteen],
                         ["the whole stratum"] + [f"without {r['kind']} {r['left_out']}" for r in rows])
        whole = thirteen[0]
        self.assertEqual((whole["at_or_above"], whole["arrangements"]), (18010534, 9679353568500))
        self.assertEqual(whole["arrangements"], math.comb(77, 8) * 20 * 23)      # eight of 77; one of 20; one of 23
        self.assertEqual(f"{whole['p']:.3e}", "1.861e-06")
        registered = [self.registered["test"]] + rows
        for x, r in zip(thirteen, registered):
            self.assertEqual((x["registered_p"], x["registered_exceed"], x["registered_n_perm"]),
                             (r["p"], r["exceed"], r["n_perm"]))
            self.assertAlmostEqual(x["chi2"], r["chi2"], places=9)
            self.assertAlmostEqual(x["p"], x["at_or_above"] / x["arrangements"])
            # the run's count of permutations at or above the statistic, beside what the exact share makes likely
            n, p = x["registered_n_perm"], x["p"]
            self.assertLessEqual(abs(x["registered_exceed"] - n * p), 4 * math.sqrt(n * p * (1 - p)) + 1)
        by_test = {x["test"]: x for x in thirteen}
        lo = self.b["the_find_spot_leave_outs"]
        for key, spot in (("without_room_iii_8", "Malia, Palace room III 8"),
                          ("without_vano_25", "Phaistos, Vano 25")):
            again = lo[key]["against"]["the whole late stratum"]
            self.assertEqual((by_test[f"without find spot {spot}"]["at_or_above"],
                              by_test[f"without find spot {spot}"]["arrangements"]),
                             (again["at_or_above"], again["arrangements"]))
        self.assertTrue(all(x["p"] < 0.05 for x in thirteen))                    # every registered call: DIFFERENT
        self.assertEqual(max(thirteen, key=lambda x: x["p"])["test"], "without find spot Malia, Palace room III 8")

    def test_the_lines_of_part_b_word_for_word(self):
        """The labels of the results text: each row of part B under its own name, and the heading that says what
        the tests are."""
        lines = RESULTS.read_text(encoding="utf-8").splitlines()
        at = {line: i for i, line in enumerate(lines)}
        heading = ("PART B -- TESTS COUNTED EXACTLY (post hoc: the thirteen registered tests again, and fifteen that "
                   "nobody registered, chosen after the result was seen; no weight)")
        room = "WITHOUT ROOM III 8 OF MALIA (the registered run: p = 0.021876 from 1000000 permutations)"
        vano = "WITHOUT VANO 25 OF PHAISTOS (the registered run: p = 0.001307 from 1000000 permutations)"
        more = "WITHOUT ROOM III 8 AND ONE MORE SINGLETON, against the whole late stratum"
        want = {
            room: ["  against the whole late stratum           chi2   11.75  p = 0.021489  (452165896 of 21042072975 "
                   "arrangements; late documents 154)",
                   "  against Haghia Triada alone              chi2    7.42  p = 0.167916  (52802290 of 314457495 "
                   "arrangements; late documents 92)",
                   "  against the late stratum without Khania  chi2    7.00  p = 0.171691  (152173532 of 886322710 "
                   "arrangements; late documents 104)",
                   "  against Khania alone                     chi2   14.08  p = 0.001917  (20163 of 10518300 "
                   "arrangements; late documents 50)"],
            vano: ["  against the whole late stratum           chi2  112.92  p = 0.001309  (1496 of 1143100 "
                   "arrangements; late documents 154)",
                   "  against Haghia Triada alone              chi2   54.22  p = 0.004623  (796 of 172200 "
                   "arrangements; late documents 92)",
                   "  against the late stratum without Khania  chi2   53.27  p = 0.003715  (1024 of 275655 "
                   "arrangements; late documents 104)",
                   "  against Khania alone                     chi2  108.53  p = 0.003077  (42 of 13650 "
                   "arrangements; late documents 50)"]}
        for label in (heading, room, vano, more):
            self.assertIn(label, at)
        self.assertLess(at[heading], at[room])
        self.assertEqual(lines[at[room] + 1:at[room] + 5], want[room])
        self.assertEqual(lines[at[vano] + 1:at[vano] + 5], want[vano])
        self.assertEqual(at[vano], at[room] + 5)
        self.assertEqual(at[more], at[vano] + 5)
        self.assertEqual(lines[at[more] + 9],
                         "  also without the three singletons of the sign: chi2   1.67  p = 0.622814")
        self.assertEqual(len(lines), at[more] + 10)                  # that line is the text's last
        self.assertIn("  the whole stratum                              chi2  115.46  p = 1.861e-06  (18010534 of "
                      "9679353568500); the run: 0.000002 (1 of 1000000)", at)
        self.assertIn("  without find spot Malia, Palace room III 8     chi2   11.75  p = 2.149e-02  (452165896 of "
                      "21042072975); the run: 0.021876 (21875 of 1000000)", at)
        # the heading over the fifteen says what the fifteen are, and stands between the thirteen and the blocks
        fifteen = ("THE FIFTEEN THAT NOBODY REGISTERED: each find-spot leave-out against three parts of the late "
                   "stratum (six; its registered test, against the whole of it, stands first); the leave-out without "
                   "room III 8 with one more singleton left out (eight), and with the three singletons of the sign "
                   "left out (one)")
        self.assertEqual(at[fifteen], at[room] - 1)
        # the thirteen lines, each built here from its own row of the report: its label, its count, its run
        first = at["THE THIRTEEN REGISTERED TESTS, every arrangement counted (the run's estimate from its "
                   "permutations beside)"] + 1
        self.assertEqual(first, at[heading] + 3)
        self.assertEqual(lines[first:first + 13],
                         [f"  {y['test']:<46} chi2 {y['chi2']:7.2f}  p = {y['p']:.3e}  ({y['at_or_above']} of "
                          f"{y['arrangements']}); the run: {y['registered_p']:.6f} ({y['registered_exceed']} of "
                          f"{y['registered_n_perm']})" for y in self.b["the_registered_tests_counted_exactly"]])
        self.assertEqual(at[fifteen], first + 13)
        # the eight lines with one more singleton left out, each with its own document, token, find spot and p
        self.assertEqual(lines[at[more] + 1:at[more] + 9],
                         [f"  also without {y['also_left_out']:<6} ({y['its_token']}; {y['spot']}): chi2 "
                          f"{y['chi2']:6.2f}  p = {y['p']:.6f}"
                          for y in self.b["without_room_iii_8_and_one_more_singleton"]])

    def test_the_lines_of_the_arms_table(self):
        """Part A (d): the early stratum of each registered arm, each line built here from its own row; the three
        lines that the documents cite, word for word."""
        lines = RESULTS.read_text(encoding="utf-8").splitlines()
        first = lines.index("  the early stratum of each registered arm, and the tokens left when a find spot of "
                            "more than one of its documents is left out:") + 1
        arms = self.a["documents"]["the_arms_early_strata"]
        self.assertEqual(lines[first:first + 8],
                         [f"    {arm}: {x['early_documents']} documents, {x['early_tokens']} tokens; left without "
                          + "; ".join(f"{spot}: {n}" for spot, n in x["tokens_left_without"].items())
                          for arm, x in arms.items()])
        self.assertEqual(lines[first + 1:first + 4],
                         ["    MM II alone: 7 documents, 7 tokens; left without Phaistos, Vano 25: 1",
                          "    MM III alone: 3 documents, 12 tokens; left without Malia, Palace room III 8: 1",
                          "    MM II early; MM III and LM I late: 7 documents, 7 tokens; left without Phaistos, Vano "
                          "25: 1"])
        self.assertEqual(lines[first + 8], "")


if __name__ == "__main__":
    unittest.main()
