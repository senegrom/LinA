from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, relative: str):
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


js_parser = load_module("lineara_js_to_json", "tools/lineara_js_to_json.py")
r617 = load_module("r617", "analysis/r617_external_corpus_reconciliation.py")
r618 = load_module("r618", "analysis/r618_knzg58_fraction_constraints.py")
r619 = load_module("r619", "analysis/r619_knzg57_iconographic_transfer.py")
r620 = load_module("r620", "analysis/r620_allograph_layer.py")
r621 = load_module("r621", "analysis/r621_recurrence_unlock.py")


class JavaScriptParserTests(unittest.TestCase):
    def test_extract_map_handles_es6_escape_and_trailing_commas(self):
        source = r'''var inscriptions = new Map([
          ["A1", {"words": ["\u{10600}",],}],
        ]);
        var other = new Map([["x", 1]]);'''
        result = js_parser.extract_map(source, "inscriptions")
        self.assertEqual(list(result), ["A1"])
        self.assertEqual(result["A1"]["words"], [chr(0x10600)])

    def test_duplicate_key_rejected_by_default(self):
        source = 'var inscriptions = new Map([["A", 1], ["A", 2]]);'
        with self.assertRaises(js_parser.JavaScriptMapError):
            js_parser.extract_map(source, "inscriptions")

    def test_duplicate_key_last_wins_and_is_audited(self):
        source = 'var inscriptions = new Map([["A", 1], ["B", 3], ["A", 2]]);'
        duplicate_log = []
        result = js_parser.extract_map(
            source,
            "inscriptions",
            duplicate_policy="last",
            duplicate_log=duplicate_log,
        )
        self.assertEqual(list(result), ["A", "B"])
        self.assertEqual(result["A"], 2)
        self.assertEqual(
            duplicate_log,
            [
                {
                    "key": "A",
                    "first_entry": 1,
                    "duplicate_entry": 3,
                    "values_identical": False,
                    "first_value_sha256": "6b86b273ff34fce19d6b804eff5a3f5747ada4eaa22f1d49c01e52ddb7875b4b",
                    "duplicate_value_sha256": "d4735e3a265e16eee03f59718b9b5d03019c07d8b6c51f90da3a666eec13ab35",
                    "differing_top_level_fields": ["<value>"],
                    "policy": "last",
                }
            ],
        )

    def test_identical_policy_rejects_conflicting_duplicate(self):
        source = 'var inscriptions = new Map([["A", 1], ["A", 2]]);'
        with self.assertRaises(js_parser.JavaScriptMapError):
            js_parser.extract_map(source, "inscriptions", duplicate_policy="identical")


class PredictionLedgerTests(unittest.TestCase):
    def test_ast_loader_accepts_dict_constant_without_execution(self):
        entries = ",\n".join(
            f'dict(id="P{i:02d}", title="t{i}", fc=["FC-J"], trigger="Any", '
            f'prediction="p", tests="x", severity="DETAIL", curated=True, sources="r1")'
            for i in range(1, 36)
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.py"
            path.write_text(f'LEDGER = [{entries}]\nraise RuntimeError("must not execute")\n', encoding="utf-8")
            ledger = r617.load_prediction_ledger(path)
        self.assertEqual(len(ledger), 35)
        self.assertEqual(ledger[0]["id"], "P01")
        self.assertEqual(ledger[-1]["id"], "P35")

    def test_corpus_growth_never_infers_bilingual_class(self):
        delta = {"added_records": ["KNZg57a"], "removed_records": [], "changed_records": []}
        candidate = {"KNZg57a": {"site": "Knossos", "support": "Ivory ring"}}
        classes, _ = r617.infer_find_classes(delta, candidate)
        self.assertIn("FC-J", classes)
        self.assertNotIn("FC-E", classes)
        self.assertNotIn("FC-I", classes)

    def test_correction_only_triggers_reedition_class(self):
        delta = {
            "added_records": [],
            "removed_records": [],
            "changed_records": [{"candidate_id": "HT107"}],
            "metadata_changes": [{"candidate_id": "ZA10a", "field": "support"}],
        }
        candidate = {
            "HT107": {"site": "Haghia Triada", "support": "Tablet"},
            "ZA10a": {"site": "Zakros", "support": "Tablet"},
        }
        classes, diagnostics = r617.infer_find_classes(delta, candidate)
        self.assertEqual(classes, {"FC-H"})
        self.assertEqual(diagnostics["added_ht_tablets"], 0)
        self.assertEqual(diagnostics["corrected_or_reclassified_records"], 2)


class FractionConstraintTests(unittest.TestCase):
    def test_unconstrained_six_signs_have_720_orders(self):
        signs = [f"S{i}" for i in range(6)]
        self.assertEqual(r618.count_linear_extensions(signs, []), 720)

    def test_partial_order_count(self):
        self.assertEqual(r618.count_linear_extensions(["A", "B", "C"], [("A", "B")]), 3)

    def test_cycle_rejected(self):
        with self.assertRaises(r618.FractionConstraintError):
            r618.count_linear_extensions(["A", "B"], [("A", "B"), ("B", "A")])


class IconographicTransferTests(unittest.TestCase):
    def test_fisher_enrichment(self):
        p_value = r619.fisher_exact_greater(5, 0, 0, 10)
        self.assertLess(p_value, 0.001)

    def test_knzg57_is_excluded(self):
        corpus = {
            "KNZg57a": {"transliteratedWords": ["*401+RU"], "site": "Knossos"},
            "HT1": {"transliteratedWords": ["*401+RU"], "site": "HT"},
        }
        compounds = r619.extract_compounds(corpus)
        self.assertEqual(len(compounds), 1)
        self.assertEqual(compounds[0].record_id, "HT1")


class AllographTests(unittest.TestCase):
    def test_exact_word_alignment(self):
        pairs = r620.align_pair("A-KA-RU", chr(0x10600) + chr(0x10601) + chr(0x10602))
        self.assertEqual([sign for sign, _ in pairs], ["A", "KA", "RU"])

    def test_mixed_compound_word_alignment_is_withheld(self):
        self.assertEqual(r620.align_pair("A-*401+RU", chr(0x10600) + chr(0x10601)), [])

    def test_crosswalk_marks_one_to_many(self):
        corpus = {
            "D1": {"site": "X", "transliteratedWords": ["A"], "words": [chr(0x10600)]},
            "D2": {"site": "Y", "transliteratedWords": ["A"], "words": [chr(0x10601)]},
        }
        rows, _, _ = r620.build_crosswalk(corpus)
        self.assertTrue(all(row.sign_mapping_status == "allograph_candidate" for row in rows))


    def test_knossos_target_records_excluded_from_suggestion_training(self):
        corpus = {
            "KNZg57a": {"site": "Knossos"},
            "KNZg58": {"site": "Knossos"},
            "HT1": {"site": "Haghia Triada"},
        }
        filtered = r620.suggestion_training_corpus(corpus)
        self.assertEqual(set(filtered), {"HT1"})


class RecurrenceGateTests(unittest.TestCase):
    def test_frequency_never_auto_promotes_reading(self):
        corpus = {
            "D1": {"site": "X", "transliteratedWords": ["A-RA", "B"]},
            "D2": {"site": "Y", "transliteratedWords": ["C", "A-RA"]},
            "D3": {"site": "Y", "transliteratedWords": ["A-RA", "D"]},
        }
        items = [("A-RA", 1, 3, (2, 3))]
        rows = r621.evaluate_candidates(items, corpus, {"A", "RA"}, {})
        self.assertEqual(rows[0].verdict, "FUNCTION_RETEST_ELIGIBLE")
        self.assertFalse(rows[0].gate4_two_correspondences_one_rule)
        self.assertNotEqual(rows[0].verdict, "READ_CANDIDATE_HUMAN_REVIEW")


if __name__ == "__main__":
    unittest.main()
