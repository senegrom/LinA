"""R747: what the headline numbers rest on. The parts that need no local input are made again on the current layer and
are the committed report's; its counts meet R712's and R745's committed ones where both count the same thing; the
numbers that the documents quote are typed here; each part is tried on small made-up inputs whose answer is counted by
hand; the two parts with a local input are made again where the input is at hand and are otherwise kept from the report
on disk; and the sentences that the round withdraws stand in no document that states current results."""
import collections
import importlib.util
import json
import os
import re
import sys
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

from later_rounds import OLDER_READERS, scripts_after

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r747" / "headline_claims_reread.json"
RESULTS = ROOT / "analysis" / "r747_headline_claims_reread_results.txt"
LAC = "\U0001076b"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def record(site, support, *tokens):
    return {"site": site, "support": support, "transliteratedWords": list(tokens), "words": list(tokens)}


class HeadlineClaims(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = _load("r747_for_test", "analysis/r747_headline_claims_reread.py")
        cls.layer = json.loads(cls.m.CURRENT.read_text(encoding="utf-8"))
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.r490 = cls.m._load("r490_for_r747_test", "analysis/r490_decipherment_scorecard.py")
        cls.r478 = cls.m._load("r478_for_r747_test", "analysis/r478_admin_entry_template.py")
        cls.r475 = cls.m._load("r475_for_r747_test", "analysis/r475_numeral_scale_economy.py")

    # ------------------------------------------------------------------------------------- the report on the layer
    def test_the_report_is_made_again(self):
        """build() on the layer as it is gives the committed report: without the local inputs the two parts that need
        one are the report's own, and the report says that they were kept; with them they are made again."""
        m = self.m
        keep = m.LB_JS, m.READER
        try:
            m.LB_JS = m.READER = None
            got = m.build(self.layer, self.report)
            self.assertEqual(got["kept_from_the_report_on_disk"], {"order_on_the_drawings": True, "typology": True})
            stranger = {**self.report, "layer_sha256": "0" * 64}              # a report of another layer lends nothing
            other = m.build(self.layer, stranger)
            self.assertEqual((other["typology"], other["order_on_the_drawings"]), (None, None))
        finally:
            m.LB_JS, m.READER = keep
        self.assertEqual(self.report["kept_from_the_report_on_disk"], {})     # the committed run had both inputs
        for key in got:
            if key != "kept_from_the_report_on_disk":
                self.assertEqual(got[key], self.report[key], key)
        self.assertEqual(json.loads(json.dumps(m.shares(self.report["function_tier"]))), self.report["shares"])
        self.assertEqual(RESULTS.read_text(encoding="utf-8"), "\n".join(m.results_lines(self.report)) + "\n")

    def test_the_local_inputs_give_the_reports_parts(self):
        m, done = self.m, 0
        maps = Path(os.environ.get("LINA_SIGNREADER_DEFAULT", "")) / "items_image_map.json"
        if os.environ.get("LINA_SIGNREADER_DEFAULT") and maps.is_file():
            got = m.order_on_the_drawings(self.layer, self.r478, json.loads(maps.read_text(encoding="utf-8")))
            self.assertEqual(got, self.report["order_on_the_drawings"])
            done += 1
        lb = os.environ.get("LINA_LINEARB_JS")
        if lb and Path(lb).is_file():
            r411 = m._load("r411_for_r747_test", "analysis/r411_information_theoretic_typology.py")
            self.assertEqual(m.typology(r411, m.linear_b_documents(lb, r411)), self.report["typology"])
            done += 1
        if not done:
            self.skipTest("neither local input is at hand (LINA_SIGNREADER_DEFAULT, LINA_LINEARB_JS)")

    def test_the_counts_meet_those_of_earlier_rounds(self):
        """R490's tiers here, with the types that R572 moves, are R572's committed counts on this layer, and what R572
        moves is what the report calls a later round's test; the entries and the two values of C are those that R712
        reads from R478; and the wall as R745 has it leaves R745's ceiling."""
        r712 = json.loads(self.m.R712_REPORT.read_text(encoding="utf-8"))
        d1 = r712["post_hoc"]["D1_coverage_actual_denominators"]
        ft = self.report["function_tier"]
        self.assertEqual((ft["types"], ft["tokens"]), (d1["types"]["total"], d1["tokens"]["total"]))
        moved = ft["rest_of_the_tier"]["by_what_puts_it_there"]["a later round's test"]
        for i, k in enumerate(("types", "tokens")):
            by = collections.Counter()
            for why, n in ft["by_reason"][k].items():
                by[why.split(" | ")[0]] += n
            self.assertEqual(by["READ"], d1[k]["read"], k)                    # R572 moves nothing into or out of READ
            self.assertEqual(d1[k]["function"] - by["FUNCTION"], moved[i], k)
            self.assertEqual(by["OPAQUE"] - d1[k]["opaque"], moved[i], k)
        c01 = next(r for r in r712["rows"] if r["id"] == "C01")["current"]
        t = self.report["template"]
        self.assertEqual((round(t["hoisted"]["C"], 4), round(t["raw"]["C"], 4), t["raw"]["entries"]),
                         (c01["C_hoisted"], c01["C_raw"], c01["entries"]))
        r745 = json.loads(self.m.R745_REPORT.read_text(encoding="utf-8"))
        c14 = next(r for r in r745["rows"] if r["id"] == "C14")["current"]
        self.assertEqual(self.report["ceiling"]["left_by_r572s_wall_pct"],
                         [round(c14["ceiling_types_pct"], 1), round(c14["ceiling_tokens_pct"], 1)])

    # ----------------------------------------------------------------------------- the numbers that the documents quote
    def test_what_the_documents_say_of_the_tiers(self):
        r = self.report
        n, s = r["function_tier"]["plain_words"], r["shares"]
        self.assertEqual({k: v for k, v in n.items() if k != "commonest_never_in_an_entry"}, {
            "types": 455, "tokens": 595, "by_the_name_rule": [422, 552], "for_the_syllable_ni": [33, 43],
            "types_ever_in_an_entry": 273, "types_never": 182, "tokens_in_an_entry": 360, "tokens_elsewhere": 235,
            "tokens_elsewhere_and_on_no_document_of_account": 140, "once_or_twice": [427, 477],
            "on_the_baseline_corpus": [731, 930]})
        self.assertEqual(r["function_tier"]["rest_of_the_tier"], {
            "types": 171, "tokens": 1429, "by_what_puts_it_there": {
                "a '+' in the token": [79, 167], "'-VS' in the token": [12, 34],
                "a commodity sign beside other signs": [10, 13], "a hand-made list": [39, 449],
                "a later round's test": [31, 766]}, "commodity_sign_is_the_syllable_ni": [3, 3]})
        self.assertEqual(s, {
            "types": {"read": [83, 8.7], "assigned_to_a_class": [171, 18.0], "plain_words_in_an_entry": [273, 28.7],
                      "plain_words_elsewhere": [182, 19.1], "opaque": [242, 25.4]},
            "tokens": {"read": [566, 18.9], "assigned_to_a_class": [1429, 47.7],
                       "plain_words_in_an_entry": [360, 12.0], "plain_words_elsewhere": [235, 7.8],
                       "opaque": [405, 13.5]},
            "everything_written": {"numerals": [1666, 35.7], "read": [566, 12.1], "assigned_to_a_class": [1429, 30.7],
                                   "plain_words_in_an_entry": [360, 7.7], "plain_words_elsewhere": [235, 5.0],
                                   "opaque": [405, 8.7]}})
        # the plain words as one share: of the 951 types, of the 2,995 tokens, of the 4,661 of everything written
        self.assertEqual([round(100 * a / b, 1) for a, b in ((455, 951), (595, 2995), (595, 4661))],
                         [47.8, 19.9, 12.8])
        r572 = r["function_tier"]["r572"]
        self.assertEqual((r572["everything_written"], r572["open_and_opaque"]), (4661, 239))
        self.assertEqual(r["function_tier"]["damaged_and_left_out"], {"words": 625, "numerals": 30})       # 655 in all
        self.assertEqual({why: (v["types"], v["tokens"]) for why, v in r["read_tier"].items()}, {
            "chancery control-word value (total/deficit)": (3, 45), "cult divine-title value": (5, 12),
            "commodity/object logogram (depicted referent)": (69, 500), "secure toponym": (6, 9)})
        b = r["name_rule_on_linear_b"]
        self.assertEqual((b["words_of_the_lexicon"], b["types"], b["in_a_name_slot_at_least_once"],
                          b["typed_common_words"], b["typed_common_words_in_a_name_slot"]["types"]),
                         (3839, 3661, {"types": 1621, "tokens": 3513, "types_pct": 44.3, "tokens_pct": 35.5},
                          {"types": 72, "tokens": 2785, "types_pct": 2.0, "tokens_pct": 28.1}, 17))
        c = r["ceiling"]
        self.assertEqual((c["wall_of_r572"], c["left_by_r572s_wall_pct"], c["left_with_both_pct"]),
                         ([221, 249], [76.8, 91.7], [31.9, 75.8]))

    def test_what_the_documents_say_of_the_template(self):
        r = self.report
        t = r["template"]
        self.assertEqual([(v["pairs"], v["pairs_with_the_number"], round(v["C_without_it"], 3), v["exact_order_pct"])
                          for v in (t["raw"], t["hoisted"])],
                         [(1109, 985, 0.935, {"template": 99.0, "number_last": 93.6, "random": 46.9}),
                          (1190, 1025, 0.952, {"template": 99.0, "number_last": 91.5, "random": 45.5})])
        self.assertEqual([t["raw"]["by_pair"][k] for k in (
            "PN COM", "COM PN", "PN CLF", "CLF PN", "CLF COM", "COM CLF")], [82, 4, 20, 1, 14, 3])
        self.assertEqual(r["without_the_rows"], {"word_before_logogram": 39, "word_after_logogram": 4,
                                                 "numbered_sign_before_logogram": 3, "numbered_sign_after_logogram": 2})
        o = r["order_on_the_drawings"]
        self.assertEqual((o["to_the_right"], o["lower_line"], o["neither"]), (734, 98, 6))

    def test_what_the_documents_say_of_the_typing(self):
        ty = self.report["typology"]
        tie = ["agglutinative", "isolating"]
        la, bare = ty["Linear A, as R411 takes it"], ty["Linear A, without the single signs"]
        self.assertEqual((la["leads"], bare["leads"], la["words"], la["single_signs"]), (["isolating"], tie, 1588, 869))
        lb = {k: v for k, v in ty.items() if k.startswith("Linear B")}
        self.assertEqual([len(lb), *(sum(v["leads"] == x for v in lb.values()) for x in (["agglutinative"], tie))],
                         [10, 3, 7])
        # the verdict that R411 prints is one fixed string, for Linear A and for Greek
        self.assertEqual({v["printed_verdict"] for v in ty.values()},
                         {"ISOLATING-LEANING with WEAK / LIGHT affixation (minimal inflection)"})
        # at the same number of words of two signs or more: 0.70 to 0.93 bits in Linear B, 0.65 in Linear A
        same = [v for k, v in lb.items() if k.endswith("without the single signs")]
        self.assertEqual({v["words"] for v in same}, {bare["words"]})
        gaps = sorted(v["information_gap"] for v in same)
        self.assertEqual((gaps[0], gaps[-1], la["information_gap"]), (0.70, 0.93, 0.65))

    def test_what_the_documents_say_of_the_sums_and_the_fractions(self):
        r = self.report
        w = r["written_sums"]
        self.assertEqual([w["Haghia Triada"][k] for k in ("as_r475_counts", "with_its_gaps_closed")], [
            [["grain", 5215], ["oil", 925], ["figs", 881], ["wine", 588], ["olives", 172], ["aromatics", 83],
             ["animals", 0]],
            [["grain", 5264], ["figs", 867], ["oil", 701], ["wine", 587], ["olives", 175], ["aromatics", 86],
             ["animals", 77]]])
        self.assertEqual([dict(w[p]["as_r475_counts"]) for p in ("elsewhere", "together")], [
            {"grain": 443, "oil": 194, "wine": 189, "aromatics": 127, "figs": 72, "olives": 59, "animals": 1},
            {"grain": 5658, "oil": 1119, "figs": 953, "wine": 777, "olives": 231, "aromatics": 210, "animals": 1}])
        self.assertEqual(w["elsewhere"]["with_its_gaps_closed"], [
            ["grain", 449], ["oil", 411], ["wine", 230], ["animals", 166], ["aromatics", 108], ["figs", 72],
            ["olives", 60]])
        self.assertEqual(w["together"]["with_its_gaps_closed"], [
            ["grain", 5713], ["oil", 1112], ["figs", 939], ["wine", 817], ["animals", 243], ["olives", 235],
            ["aromatics", 194]])
        hides, oil = w["elsewhere"]["largest"][0], w["Haghia Triada"]["largest"][3]
        self.assertEqual((hides["sign"], hides["sum"], hides["sites"]), ("HIDE", 2348, {"Malia": 2348}))
        self.assertEqual((oil["sign"], oil["largest_document"]), ("OLE", ["HT32", 333]))
        second = w["Haghia Triada"]["largest"][1]
        self.assertEqual((second["sign"], second["sum"], second["largest_document"]), ("*815", 3710, ["HT31", 3710]))
        self.assertEqual(r["ht_8"], {"headings": ["10", "5"], "sums_of_the_rest": ["19/2", "6"], "running_sums_of_the_"
                                     "second_list": ["2", "3", "27/8", "31/8", "39/8", "5", "11/2", "6"]})
        o = r["fraction_order"]
        self.assertEqual((o["pairs"], o["kinds"], o["in_both_orders"]), (67, 32, []))
        self.assertEqual([[o[k][x] for x in ("falling", "equal", "rising")] for k in (
            "the_sites_values", "the_published_values", "with_the_doubtful_ones")],
            [[16, 1, 3], [32, 0, 1], [34, 0, 3]])
        self.assertEqual([(x["signs"], x["label"], x["is_that_sum"]) for x in r["fraction_relations"]],
                         [("E F", "3/8", True), ("J F", "5/8", True), ("J L2", "13/20", None)])

    def test_what_the_documents_say_of_the_hands(self):
        h = self.report["hands"]
        self.assertEqual((h["nodules_with_a_hand"], h["hands"], h["nodules_with_a_hand_cut_to_10"]), (364, 51, 103))
        self.assertEqual(set(h["hands_with_several_texts"]), {"51", "55", "57", "58", "59", "60", "61", "62"})
        self.assertEqual(h["hands_with_several_texts_without_them"], {"51": {"DA-KA": 1, "SI-KA": 1}})
        self.assertEqual(h["entries_that_the_printed_table_has_not"],
                         [1022, 1025, 1030, 1034, 1041, 1045, 1047, 1048, 1181])
        self.assertEqual(h["of_these_the_hand_stands_100_higher_too"], [1022, 1025, 1030, 1041, 1045, 1047, 1048])

    # ------------------------------------------------------------------------------------- small inputs counted by hand
    def test_the_parts_must_make_the_whole(self):
        """shares() stops when a part is missing: here one token less in the opaque ones."""
        ft = json.loads(json.dumps(self.report["function_tier"]))
        ft["r572"]["tokens"]["OPAQUE"] -= 1
        with self.assertRaises(SystemExit) as stop:
            self.m.shares(ft)
        self.assertIn("the parts of the tokens are not the whole", str(stop.exception))

    def test_the_two_rules_look_at_no_position(self):
        """The same word gets the same reason at the head of an entry, alone, and in a document without a numeral: the
        name rule for RA-TA, the sign of figs for RA-NI. A word with a numbered sign, a sign of figs that stands alone,
        a compound, a total word and a place are no plain words."""
        m = self.m
        for tokens in (["RA-TA", "RA-NI", "5"], ["RA-TA", "RA-NI"], ["5", "\n", "RA-TA", "\n", "RA-NI"]):
            x = m.tiers({"X": {"transliteratedWords": tokens}}, self.r490)
            self.assertEqual(x["tier"]["RA-TA"], ("FUNCTION", m.NAME_RULE), tokens)
            self.assertEqual((x["tier"]["RA-NI"][0], x["tier"]["RA-NI"][1].startswith("commodity slot")),
                             ("FUNCTION", True), tokens)
            self.assertEqual(m.plain_words(x, self.r490), {"RA-TA", "RA-NI"}, tokens)
        x = m.tiers({"X": {"transliteratedWords": ["RA-*301", "NI", "GRA+PA", "KU-RO", "PA-I-TO", "5"]}}, self.r490)
        self.assertEqual((x["tier"]["RA-*301"][0], m.plain_words(x, self.r490)), ("OPAQUE", set()))

    def test_the_tier_by_hand(self):
        """RA-TA once in an entry and once off it; RA-NI on a nodule alone; a sign of grain and KU-RO, which are read;
        one word for each other ground of the tier, KU among them, a tag that R572 moves into it; four numerals."""
        layer = {"HT1": record("Haghia Triada", "Tablet", "RA-TA", "GRA", "5", "\n", "MI+JA", "2", "\n", "A-DU", "\n",
                               "KU-RO", "7", "\n", "RA-TA"),
                 "HTWa1": record("Haghia Triada", "Nodule", "RA-NI"), "HTWa2": record("Haghia Triada", "Nodule", "KU"),
                 "KHWc1": record("Khania", "Roundel", "*402-VS", "PU-NI-*363", "3")}
        final = {"types": {"READ": 2, "FUNCTION": 7, "OPAQUE": 0, "all": 9}, "everything_written": 14,
                 "tokens": {"READ": 2, "FUNCTION": 8, "OPAQUE": 0, "all": 10}, "open_and_opaque": 0}
        got = self.m.function_tier(layer, self.r490, final, layer)
        self.assertEqual(got["plain_words"], {
            "types": 2, "tokens": 3, "by_the_name_rule": [1, 2], "for_the_syllable_ni": [1, 1],
            "types_ever_in_an_entry": 1, "types_never": 1, "tokens_in_an_entry": 1, "tokens_elsewhere": 2,
            "tokens_elsewhere_and_on_no_document_of_account": 1, "once_or_twice": [2, 3],
            "commonest_never_in_an_entry": ["RA-NI"], "on_the_baseline_corpus": [2, 3]})
        self.assertEqual(got["rest_of_the_tier"], {"types": 5, "tokens": 5, "by_what_puts_it_there": {
            "a '+' in the token": [1, 1], "'-VS' in the token": [1, 1], "a commodity sign beside other signs": [1, 1],
            "a hand-made list": [1, 1], "a later round's test": [1, 1]}, "commodity_sign_is_the_syllable_ni": [1, 1]})
        self.assertEqual(self.m.shares(got)["everything_written"], {
            "numerals": [4, 28.6], "read": [2, 14.3], "assigned_to_a_class": [5, 35.7],
            "plain_words_in_an_entry": [1, 7.1], "plain_words_elsewhere": [2, 14.3], "opaque": [0, 0.0]})

    def test_an_entry_by_hand(self):
        m, r = self.m, self.r490
        row = ["RA-TA", "GRA", "5", "KA-NU", "\n", "7", "\n", "SI-MA", "*304", "VIN", "3", "\n", "TU-MA", "PA-NI", "2"]
        got = {t: m.in_an_entry(row, i, r) for i, t in enumerate(row) if "-" in t}
        self.assertEqual(got, {"RA-TA": True, "KA-NU": False, "SI-MA": True, "TU-MA": False, "PA-NI": True})

    def test_linear_b_by_hand(self):
        """Six words: a common word in a name slot (ko-wo) and one in none (pa-ro), two names, a word in no name slot,
        and a word of one sign, which has not the shape."""
        words = {"ko-wo": 10, "pa-ro": 20, "a-ta-no": 3, "e-u-me-de": 2, "zo-ta": 5, "te": 9}
        got = self.m.name_rule_on_linear_b(words, {"ko-wo", "a-ta-no", "e-u-me-de"}, self.r490)
        self.assertEqual((got["words_of_the_lexicon"], got["types"], got["tokens"]), (6, 5, 40))
        self.assertEqual({k: (v["types"], v["tokens"]) for k, v in got.items() if isinstance(v, dict)}, {
            "in_a_name_slot_at_least_once": (3, 15), "in_no_name_slot": (2, 25), "typed_common_words": (2, 30),
            "typed_common_words_in_a_name_slot": (1, 10)})
        self.assertEqual((got["in_a_name_slot_at_least_once"]["types_pct"], got["typed_common_words"]["tokens_pct"]),
                         (60.0, 75.0))

    def test_the_orders_by_hand(self):
        """Five entries: W N; W L N; L W N (inverted); W L; L alone (one slot: aside)."""
        rank = {"PN": 0, "CLF": 1, "COM": 2, "NUM": 3}
        got = self.m.orders([["PN", "NUM"], ["PN", "COM", "NUM"], ["COM", "PN", "NUM"], ["PN", "COM"], ["COM"]], rank)
        self.assertEqual([got[k] for k in ("entries", "pairs", "pairs_with_the_number", "pairs_without_it")],
                         [4, 8, 5, 3])
        self.assertAlmostEqual(got["C"], 7 / 8)
        self.assertAlmostEqual(got["C_without_it"], 2 / 3)
        # exact order: the template 3 of 4; the number last 1 + 1/2 + 1/2 + 1/2; at random 1/2 + 1/6 + 1/6 + 1/2
        self.assertEqual(got["exact_order_pct"], {"template": 75.0, "number_last": 62.5, "random": 33.3})
        again = self.m.orders([["NUM", "PN", "NUM"]], rank)                    # a slot twice: no rule gives the order
        self.assertEqual(again["exact_order_pct"], {"template": 0.0, "number_last": 0.0, "random": 0.0})

    def test_the_runs_by_hand(self):
        """The first run (the heading) and a run with a damaged token are left aside; a row's end does not cut a run."""
        rec = {"support": "Tablet", "transliteratedWords": [
            "VIN", "RA-TA", "5", "KA-NU", "\n", "GRA", "2", "VIN", "SI-MA", "3", "TU-MA[", "GRA", "1", "*304", "GRA",
            "4"]}
        self.assertEqual(self.m.without_the_rows({"HT1": rec}, self.r478), {
            "word_before_logogram": 1, "word_after_logogram": 1, "numbered_sign_before_logogram": 1,
            "numbered_sign_after_logogram": 0})

    def test_the_drawings_by_hand(self):
        def box(word, x, y):
            return {"word": str(word), "ideogram": "", "coords": {"x": x, "y": y, "width": 10, "height": 10}}
        rec = {"support": "Tablet", "transliteratedWords": ["RA-TA", "GRA", "5", "\n", "KA-NU", "2"]}
        boxes = [box(0, 0, 0), box(0, 12, 0), box(1, 30, 2), box(2, 0, 20), box(3, 40, 20), box(4, 20, 21)]
        got = self.m.order_on_the_drawings({"HT1": rec}, self.r478, {"HT1-Facsimile": boxes, "HT1-Inscription": boxes})
        self.assertEqual((got["drawings"], got["to_the_right"], got["lower_line"], got["neither"]), (1, 1, 1, 1))
        self.assertEqual(got["which_neither"], ["HT1 KA-NU 2"])
        got = self.m.order_on_the_drawings({"HT1": rec}, self.r478, {"HT1-Facsimile": boxes[:-1]})
        self.assertEqual(got["drawings"], 0)                       # the map's words are not the record's tokens

    def test_a_lower_line_by_hand(self):
        """The next sign counts as standing on a lower line from 0.45 of the smaller height on."""
        rec = {"support": "Tablet", "transliteratedWords": ["RA-TA", "5"]}
        for y, where in ((44, "to_the_right"), (46, "lower_line")):
            boxes = [{"word": str(k), "ideogram": "", "coords": {"x": 50 * k, "y": k * y, "width": 10, "height": h}}
                     for k, h in ((0, 100), (1, 100))]
            got = self.m.order_on_the_drawings({"HT1": rec}, self.r478, {"HT1-Facsimile": boxes})
            self.assertEqual((got[where], got["to_the_right"] + got["lower_line"] + got["neither"]), (1, 1), y)

    def test_the_draws_by_hand(self):
        """typology() with a stand-in for R411: five draws of whole documents until they hold as many words as Linear A,
        and the lists without single signs cut to Linear A's number of words of two signs or more."""
        m, seen = self.m, []
        self.assertEqual((m.DRAWS, m.SHUFFLES, m.SEED), (5, 20, 747))
        la = [["KA", "RU"]] * 7 + [["TA"]] * 4
        docs = [[["A", str(k)], ["B", str(k)], ["C"]] for k in range(9)]
        stand_in = type("R411", (), {"load_lina_tokens": staticmethod(lambda: (la, 0)), "INSCR_PATH": ""})
        keep, m.r411_types = m.r411_types, lambda words, r411: seen.append(words) or len(words)
        try:
            got = m.typology(stand_in, docs)
        finally:
            m.r411_types = keep
        self.assertEqual(list(got.values()), [11, 7] + [12, 7] * 5)             # four documents of three words make 12
        self.assertTrue(all(len(w) == 2 for words in seen[3::2] for w in words))
        self.assertGreater(len({str(words) for words in seen[2::2]}), 1)                  # the draws are not one draw

    def test_the_information_gap_by_hand(self):
        """Words that repeat two fixed pairs carry one bit from sign to sign; words of a single sign carry nothing."""
        words = [["A", "B"], ["C", "D"]] * 200
        gap = self.m.information_gap(words)
        self.assertTrue(0.9 < gap <= 1.0, gap)
        self.assertEqual(gap, self.m.information_gap(words + [["A"]] * 50))
        mixed = [[a, b] for a in "ABCD" for b in "ABCD"] * 40                   # every pair as often: no dependence
        self.assertLess(self.m.information_gap(mixed), 0.02)

    def test_the_typing_leaves_the_module_as_it_was(self):
        r411 = self.m._load("r411_for_r747_state_test", "analysis/r411_information_theoretic_typology.py")
        before = (r411.load_lina_tokens, r411.OUT_PATH, sys.stdout)
        got = self.m.r411_types([["KA", "RU"], ["TA"], ["SI", "RU", "TE"]] * 60, r411)
        self.assertEqual((r411.load_lina_tokens, r411.OUT_PATH, sys.stdout), before)
        self.assertEqual((got["words"], got["single_signs"], got["mean_length"]), (180, 60, 2.0))
        self.assertEqual(sorted(got["tally"]), ["agglutinative", "fusional", "isolating"])

    def test_the_written_sums_by_hand(self):
        """R475's rule: a row's number goes to its first sign or, without one, to the sign of the heading over it; a
        total row counts for nothing and ends the heading; the syllable NI in a word is no sign of figs; a stone vessel
        is no document of account."""
        layer = {"HT1": record("Haghia Triada", "Tablet", "GRA", "\n", "RA-TA", "10", "\n", "KA-NI", "3", "\n", "SI-MA",
                               "OLE", "5", "¹⁄₂", "\n", "KU-RO", "18", "\n", "TA-RA", "4"),
                 "KH1": record("Khania", "Tablet", "CYP", "7", "\n", "GRA", "2"),
                 "HTZa1": record("Haghia Triada", "Stone vessel", "GRA", "40")}
        got = self.m.written_sums(layer, self.r475, self.r490)
        for way in ("as_r475_counts", "with_its_gaps_closed"):
            self.assertEqual([{g: n for g, n in got[p][way] if n} for p in ("Haghia Triada", "elsewhere", "together")],
                             [{"grain": 13, "oil": 5}, {"aromatics": 7, "grain": 2},
                              {"grain": 15, "aromatics": 7, "oil": 5}], way)
        self.assertEqual(got["together"]["largest"][0], {
            "sign": "GRA", "sum": 15, "sites": {"Haghia Triada": 13, "Khania": 2}, "largest_document": ["HT1", 13]})

    def test_the_gaps_of_the_sums_by_hand(self):
        """One gap in each document. HT 1: a row that holds a fraction alone hands its sign down as R475 counts, and is
        an entry of its own here. HT 2: a commodity inside a '+' compound. HT 3: animals by their numbered signs, a word
        that begins with one, and a broken one."""
        layer = {"HT1": record("Haghia Triada", "Tablet", "OLE+NE", "¹⁄₂", "\n", "SU-RE", "108"),
                 "HT2": record("Haghia Triada", "Tablet", "I+GRA+PA", "26", "\n", "*OLIV+TU", "2"),
                 "HT3": record("Haghia Triada", "Tablet", "*21F", "30", "\n", "*22M", "6", "\n", "*21F-TU-NE", "1",
                               "\n", "*21F[", "\n", "RA-TA", "100")}
        got = self.m.written_sums(layer, self.r475, self.r490)["Haghia Triada"]
        self.assertEqual({g: n for g, n in got["as_r475_counts"] if n}, {"oil": 108})
        self.assertEqual({g: n for g, n in got["with_its_gaps_closed"] if n},
                         {"grain": 26, "olives": 2, "animals": 36})
        self.assertEqual([(x["sign"], x["sum"]) for x in got["largest"]], [
            ("OLE", 108), ("*21F[", 100), ("*21F", 31), ("*22M", 6), ("*OLIV", 2)])

    def test_the_hands_by_hand(self):
        """Four nodules with a hand, one without and a tablet: hand 60 stands at 1041, where the print has none, and at
        1141."""
        def nodule(sign, hand):
            return {"support": "Nodule", "scribe": hand and f"HT Wa Scribe {hand}", "transliteratedWords": [sign]}
        layer = {"HTWa1041": nodule("RO", 60), "HTWa1141": nodule("TE", 60), "HTWa1175": nodule("SI", 68),
                 "HTWa1623": nodule("*301", 10), "HTWa1700": nodule("*301", ""),
                 "HT1": {"support": "Tablet", "scribe": "HT Scribe 9", "transliteratedWords": ["KU-RO"]}}
        self.assertEqual(self.m.hands(layer), {
            "nodules_with_a_hand": 4, "hands": 3, "hands_with_several_texts": {"60": {"RO": 1, "TE": 1}},
            "entries_that_the_printed_table_has_not": [1041], "of_these_the_hand_stands_100_higher_too": [1041],
            "hands_with_several_texts_without_them": {}, "nodules_with_a_hand_cut_to_10": 1})

    def test_ht_8_by_hand(self):
        layer = {"HT8a": {"transliteratedWords": ["OLE", "10", "\n", "PA", "3", "¹⁄₂"]},
                 "HT8b": {"transliteratedWords": ["KU", "1", "\n", "\u2014", "\n", "5", "\n", "KA", "1", "³⁄₈"]}}
        self.assertEqual(self.m.ht_8(layer), {"headings": ["10", "5"], "sums_of_the_rest": ["9/2", "11/8"],
                                              "running_sums_of_the_second_list": ["1", "11/8"]})

    def test_the_ceiling_by_hand(self):
        """A wall of two of eight types and three of 15 tokens; then three plain words of four tokens beside it, in a
        corpus of ten types and 20 tokens."""
        r745 = {"rows": [{"id": "C01"}, {"id": "C14", "info": {"floor_types": 2, "floor_tokens": 3, "types": 8,
                                                              "tokens": 15}}]}
        got = self.m.ceiling({"types": 10, "tokens": 20, "plain_words": {"once_or_twice": [3, 4]}}, r745)
        self.assertEqual((got["left_by_r572s_wall_pct"], got["left_with_both_pct"]), ([75.0, 80.0], [50.0, 65.0]))

    def test_the_fractions_by_hand(self):
        sign = {v: chr(0x10740 + k) for k, v in self.m.SIGN.items()}
        J, E, B, Fs = sign["J"], sign["E"], sign["B"], sign["F"]
        rec = lambda ws, ts: {"words": ws, "transliteratedWords": ts}
        layer = {"X1": rec([J, E, "\n", B, Fs, "\n", J + Fs],
                           ["¹⁄₂", "¹⁄₄", "\n", "¹⁄₃", "¹⁄₈", "\n", "⅝"]),
                 "X2": rec([E + B, "K", J + LAC, E], [E + B, "KA", "¹⁄₂", "¹⁄₄"])}
        labels = self.m.fraction_labels(layer)
        self.assertEqual(self.m.site_values(labels), {"J": F(1, 2), "E": F(1, 4), "B": F(1, 3), "F": F(1, 8)})
        self.assertEqual(self.m.fraction_relations(labels), [
            {"signs": "J F", "label": "5/8", "tokens": 1, "sum_of_the_sites_labels": "5/8", "is_that_sum": True}])
        got = self.m.fraction_order(layer, {"x": self.m.site_values(labels), "y": {"E": F(1, 4), "B": F(1, 5)}})
        # J E, B F, J F and E B; the broken J before E gives no pair
        self.assertEqual((got["pairs"], got["of_two_signs"]), (4, {"B F": 1, "E B": 1, "J E": 1, "J F": 1}))
        self.assertEqual([got["x"][k] for k in ("falling", "equal", "rising")], [3, 0, 1])
        self.assertEqual(got["x"]["which_rising"], ["E 1/4 then B 1/3: X2"])
        self.assertEqual([got["y"][k] for k in ("falling", "equal", "rising")], [1, 0, 0])

    def test_main_writes_what_build_gives(self):
        m = self.m
        keep = m.OUT_JSON, m.OUT_RESULTS, m.LB_JS, m.READER, sys.stdout
        with tempfile.TemporaryDirectory() as tmp:
            m.OUT_JSON, m.OUT_RESULTS, m.LB_JS, m.READER = Path(tmp) / "r" / "o.json", Path(tmp) / "o.txt", None, None
            (Path(tmp) / "r").mkdir()
            m.OUT_JSON.write_text(REPORT.read_text(encoding="utf-8"), encoding="utf-8")
            sys.stdout = open(os.devnull, "w", encoding="utf-8")
            try:
                d = m.main()
                self.assertEqual(json.loads(m.OUT_JSON.read_text(encoding="utf-8")), d)
                self.assertEqual(m.OUT_RESULTS.read_text(encoding="utf-8"), RESULTS.read_text(encoding="utf-8"))
            finally:
                sys.stdout.close()
                m.OUT_JSON, m.OUT_RESULTS, m.LB_JS, m.READER, sys.stdout = keep

    # ------------------------------------------------------------------------------------------ the round's bookkeeping
    def test_a_later_reader_of_the_layer_is_named_in_a_test_of_its_own_round(self):
        """R746's adoption classifies the scripts up to R746 that name the current corpus. A script of a later round
        that names it (this one is the first) is named in a test of its round until an adoption classifies it."""
        names = re.compile(r"corpus_current|linear_a_current|r712\.CURRENT")
        older = set().union(*OLDER_READERS.values())                # named in tests/later_rounds.py, with the reason
        for p in older:
            self.assertRegex((ROOT / p).read_text(encoding="utf-8"), names)
        later = {p for p in scripts_after(746) - older if names.search((ROOT / p).read_text(encoding="utf-8"))}
        self.assertIn("analysis/r747_headline_claims_reread.py", later)
        for p in sorted(later):
            tests = (ROOT / "tests").glob(f"test_{Path(p).name[:4]}_*.py")
            self.assertTrue(any(p in t.read_text(encoding="utf-8") for t in tests), p)
        self.assertEqual(scripts_after(9999), set())
        self.assertNotIn("analysis/r746_current_corpus_adoption.py", scripts_after(746))
        self.assertIn("analysis/r746_current_corpus_adoption.py", scripts_after(745))

    def test_the_withdrawn_sentences_are_gone(self):
        """The withdrawn sentences, in the documents that state current results, stand only where a word beside them
        says that they are withdrawn or older. The end of FINDINGS, which lists them, is left out; so are the paper and
        the reevaluation document, which quote them where they say so."""
        gone = ("linguistic content could hide", "tokens is now understood", "tokens is understood",
                "measure of untouched linguistic opportunity", "remaining frontier", "-TE (allative)",
                "-TE` (allative)", "⅛ following under additivity", "⅛ follows under additivity",
                "Linear A is isolating-leaning", "Isolating-leaning typology.", "commodity ladder runs",
                "commodity ladder** runs", "full commodity ladder", "tags that are not persons",
                "a stratum that is not persons", "a non-person stratum", "non-person categories",
                "65.8% function", "65.8% are function", "assigned a function or class",
                "94.4% of everything written is formula", "94.4%** of everything written", "94.4% formula",
                "reachable ceiling is", "remaining linguistic frontier", "hard linguistic frontier",
                "smallest subsystem", "commodity ladder holds", "dedicated to single tags", "hands work single tags",
                "pivot where", "inherited its content from Cretan Hieroglyphic", "no sealing bench",
                "planned, not cramped", "it is a cereal", "(a cereal)", "a planned, pan-Cretan")
        beside = re.compile(r"withdrawn|\bformer|\bolder|take[sn]? the place of|in place of", re.I)
        for name in ("README.md", "ABSTRACT.md", "STATE.md", "FINDINGS.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            if name == "FINDINGS.md":
                head, mark, rest = text.partition("## Withdrawn by R747")
                self.assertTrue(mark, name)
                text = head + rest[rest.index("\n## "):]
            for sentence in gone:
                for m in re.finditer(re.escape(sentence), text, re.I):
                    self.assertRegex(text[max(0, m.start() - 160):m.end() + 160], beside, (name, sentence))
        edition = (ROOT / "CORPUS_TRANSLATION_2026_09.md").read_text(encoding="utf-8")
        self.assertNotIn("of totals close exactly", edition)
        self.assertNotIn("because the document grammar puts them in the name slot", edition)
        # CLEAN_CORE.md is R655's own text under a banner of corrections, and the banner names the sentence
        self.assertIn("could still be hiding\" is wrong", (ROOT / "CLEAN_CORE.md").read_text(encoding="utf-8"))


class TheLoader(unittest.TestCase):
    def test_an_old_script_reads_this_checkout(self):
        """The scripts up to R573 name one computer's folder, for what they open and for what they import; _load() reads
        their text with this checkout in its place."""
        spec = importlib.util.spec_from_file_location("r747_loader",
                                                      ROOT / "analysis" / "r747_headline_claims_reread.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "analysis").mkdir()
            (Path(d) / "data.txt").write_text("here", encoding="utf-8")
            (Path(d) / "analysis" / "old.py").write_text(
                "TEXT = open('Q" + ":/OneDrive/Coding/LinA/data.txt', encoding='utf-8').read()\n"
                "OTHER = open(__file__, encoding='utf-8').read()\n"
                "import sys\nsys.path.insert(0, 'Q" + ":/OneDrive/Coding/LinA/analysis')\n"
                "import made_up_for_r747\n", encoding="utf-8")
            (Path(d) / "analysis" / "made_up_for_r747.py").write_text("X = 5\n", encoding="utf-8")
            mod.ROOT, keep = Path(d), list(sys.path)
            try:
                old = mod._load("r747_old_script", "analysis/old.py")
            finally:
                sys.path[:] = keep
        self.assertEqual((old.TEXT, old.OTHER[:4], old.made_up_for_r747.X), ("here", "TEXT", 5))

    def test_no_script_comes_from_another_checkout(self):
        for name, mod in list(sys.modules.items()):
            path = (getattr(mod, "__file__", None) or "").replace("\\", "/")
            if re.search(r"/r\d{3}_\w+\.py$", path):
                self.assertTrue(path.lower().startswith(ROOT.as_posix().lower()), (name, path))


if __name__ == "__main__":
    unittest.main()
