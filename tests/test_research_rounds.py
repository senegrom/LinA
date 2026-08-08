from __future__ import annotations

import importlib.util
import json
import random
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
linear_a_research = load_module("linear_a_research", "tools/linear_a_research.py")
r625 = load_module(
    "r625_terminal_je_source_robustness",
    "analysis/r625_terminal_je_source_robustness.py",
)
r626 = load_module(
    "r626_formula_deletion_grammar",
    "analysis/r626_formula_deletion_grammar.py",
)
r628 = load_module(
    "r628_cross_site_isolated_labels",
    "analysis/r628_cross_site_isolated_labels.py",
)
r625_network = load_module(
    "r625_suffix_paradigm_network",
    "analysis/r625_suffix_paradigm_network.py",
)
r628_gap = load_module(
    "r628_formula_gap_induction",
    "analysis/r628_formula_gap_induction.py",
)
r617 = load_module("r617", "analysis/r617_external_corpus_reconciliation.py")
r618 = load_module("r618", "analysis/r618_knzg58_fraction_constraints.py")
r619 = load_module("r619", "analysis/r619_knzg57_iconographic_transfer.py")
r620 = load_module("r620", "analysis/r620_allograph_layer.py")
r621 = load_module("r621", "analysis/r621_recurrence_unlock.py")


class ResearchCorpusLoaderTests(unittest.TestCase):
    def test_conventional_transliteration_precedes_native_sign_text(self):
        record = {
            "transcription": "\U0001063f\U0001063d\U00010609",
            "transliteratedWords": ["RI-TA-JE", "1"],
        }
        text = linear_a_research._first_text(
            record,
            linear_a_research.TEXT_KEYS,
        )
        self.assertEqual(text, "RI-TA-JE\n1")


class R625PermutationEngineTests(unittest.TestCase):
    def test_precomputed_matcher_reproduces_reference_draws(self):
        rows = {
            "A-JE": {
                "ending": "JE", "frequency": 2, "length": 2,
                "frequency_bin": "2", "site_breadth": 1,
                "always_final": True, "always_nonadmin": True,
                "never_numeral_followed": True,
            },
            "B-C-JE": {
                "ending": "JE", "frequency": 1, "length": 3,
                "frequency_bin": "1", "site_breadth": 2,
                "always_final": True, "always_nonadmin": False,
                "never_numeral_followed": True,
            },
        }
        for index, suffix in enumerate(("TE", "TI", "NA", "SI", "RA", "KA")):
            rows[f"X{index}-{suffix}"] = {
                "ending": suffix,
                "frequency": 1 + index % 3,
                "length": 2 + index % 2,
                "frequency_bin": ("1", "2", "3-4")[index % 3],
                "site_breadth": 1 + index % 2,
                "always_final": index % 2 == 0,
                "always_nonadmin": index % 3 == 0,
                "never_numeral_followed": index % 4 != 0,
            }

        permutations = 250
        seed = 62599
        target = [row for row in rows.values() if row["ending"] == "JE"]
        universe = [row for row in rows.values() if row["ending"] != "JE"]
        observed_score = sum(r625.composite(row) for row in target)
        rng = random.Random(seed)
        reference_distribution = {}
        reference_extreme = 0
        for _ in range(permutations):
            value = r625.matched_group_score(target, universe, rng)
            reference_distribution[value] = reference_distribution.get(value, 0) + 1
            reference_extreme += value >= observed_score

        result = r625.matched_type_test(rows, "JE", permutations, seed)
        self.assertEqual(result["null_distribution"], reference_distribution)
        self.assertEqual(
            result["empirical_p"],
            (reference_extreme + 1) / (permutations + 1),
        )


class R626FormulaFamilyTests(unittest.TestCase):
    def test_frozen_fragment_and_ipina_variants_are_classified(self):
        self.assertEqual(r626.fallback_family("JA-SA-SA-RA"), "S3")
        self.assertEqual(r626.fallback_family("I-PI-NA-MI-NA"), "S5")


class R628GlobalNullTests(unittest.TestCase):
    def test_unknown_provenance_cannot_satisfy_cross_site_gate(self):
        sites = ["Kamilari", "Unknown", "", "N/A"]
        self.assertEqual(r628.known_site_names(sites), ["KAMILARI"])
        self.assertFalse(r628.has_cross_site_evidence(sites))
        self.assertTrue(r628.has_cross_site_evidence(["Kamilari", "Fourni"]))

    def test_circular_global_null_is_retired_before_execution(self):
        result = r628.retired_global_test(2)
        self.assertEqual(
            result["status"],
            "RETIRED_BEFORE_EXECUTION_CIRCULAR_SELECTION_NULL",
        )
        self.assertEqual(result["permutations"], 0)
        self.assertEqual(result["observed_promoted_candidates"], 2)
        self.assertEqual(
            r628.verdict_for_promotions([{"token": "X"}]),
            "ONE_OR_MORE_SOURCE_CLEAN_CROSS_SITE_LABEL_CANDIDATES",
        )


class QueuedMorphologyWorkflowTests(unittest.TestCase):
    def test_utf8_sign_and_fraction_tables_survive_workflow_extraction(self):
        self.assertEqual(r625_network.canonical_piece("RA₂"), "RA2")
        self.assertTrue(r625_network.is_numeral("¼"))

    def test_formula_gap_uses_frozen_split_s3_and_strict_metadata_gates(self):
        self.assertEqual(r628_gap.family("JA-SA-SA-RA"), "S3")
        self.assertEqual(
            r628_gap.known_site_names(["Kamilari", "Unknown", "", "N/A"]),
            ["KAMILARI"],
        )
        self.assertIsNone(r628_gap.unique_mode(r628_gap.Counter({"A": 2, "B": 2})))
        self.assertEqual(r628_gap.unique_mode(r628_gap.Counter({"A": 3, "B": 1})), "A")

    def test_formula_gap_anchor_inventory_reproduces_r623_document_count(self):
        records, _ = r625_network.load_records()
        ordered = [record for record in records if r628_gap.ordered_document(record)]
        self.assertEqual(
            {record.doc for record in ordered},
            r628_gap.FROZEN_ORDERED_DOCS,
        )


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
