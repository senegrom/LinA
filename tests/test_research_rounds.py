from __future__ import annotations

import importlib.util
import json
import math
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
r631 = load_module("r631", "analysis/r631_sigla_thera_reconciliation.py")
r632 = load_module("r632", "analysis/r632_downstream_prediction_adjudication.py")
r633 = load_module("r633", "analysis/r633_wola_named_hypotheses.py")
r634 = load_module("r634", "analysis/r634_epigraphic_3d_audit.py")
r636 = load_module(
    "r636",
    "analysis/r636_recent_results_and_corpus_corrections.py",
)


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


class SiglaTheraReconciliationTests(unittest.TestCase):
    def test_source_overlay_preserves_physical_object_unit(self):
        report = r631.run(
            r631.DEFAULT_BASELINE,
            r631.DEFAULT_SOURCE,
            r631.DEFAULT_SIGLA_DOCS,
            r631.DEFAULT_SIGLA_SIGNS,
        )
        self.assertEqual(report["summary"]["face_records"], 7)
        self.assertEqual(report["summary"]["physical_objects"], 6)
        self.assertEqual(report["summary"]["exact_objects"], 1)
        self.assertEqual(report["summary"]["conflicting_objects"], 5)
        self.assertEqual(report["physical_overlay"]["THE7"]["source_face_records"], 2)

    def test_conventional_labels_never_promote_a_reading(self):
        report = r631.run(
            r631.DEFAULT_BASELINE,
            r631.DEFAULT_SOURCE,
            r631.DEFAULT_SIGLA_DOCS,
            r631.DEFAULT_SIGLA_SIGNS,
        )
        self.assertEqual(
            report["promotion_verdict"],
            "NO_LEXICAL_PHONETIC_GRAMMATICAL_OR_AFFILIATION_PROMOTION",
        )
        self.assertEqual(report["physical_overlay"]["THE10"]["candidate_tokens"], ["KI"])
        self.assertIn("ERASURE_UNKNOWN", report["physical_overlay"]["THE11"]["candidate_tokens"])


class DownstreamPredictionAdjudicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = r632.run(
            r632.DEFAULT_BASELINE,
            r632.DEFAULT_PUBLIC_DELTA,
            r632.DEFAULT_THERA_OVERLAY,
            r632.DEFAULT_R552_RESULTS,
        )

    def test_registered_calibrations_and_exact_triggers(self):
        predictions = self.report["adjudication"]["predictions"]
        self.assertEqual(
            (predictions["P12"]["baseline"]["closed"], predictions["P12"]["baseline"]["testable"]),
            (16, 26),
        )
        self.assertEqual(
            (
                predictions["P33"]["baseline"]["positive_residuals"],
                predictions["P33"]["baseline"]["computable_sections"],
            ),
            (4, 4),
        )
        self.assertFalse(predictions["P12"]["trigger_met"])
        self.assertFalse(predictions["P33"]["trigger_met"])
        self.assertFalse(predictions["P34"]["trigger_met"])
        self.assertEqual(predictions["P12"]["new_undamaged_computable_sections"], ["ZA15b#1"])
        self.assertEqual(predictions["P12"]["new_registered_unit_count"], 1)

    def test_prior_support_labels_are_reclassified_not_erased(self):
        reconciliation = self.report["prior_r629_reconciliation"]
        self.assertEqual(reconciliation["p12"]["prior_text_only_measurement"], {"closed": 17, "testable": 26})
        self.assertEqual(
            (
                reconciliation["p12"]["full_delta_measurement"]["closed"],
                reconciliation["p12"]["full_delta_measurement"]["testable"],
            ),
            (17, 27),
        )
        self.assertEqual(reconciliation["p12"]["prior_verdict"], "SUPPORT")
        self.assertIn("RECLASSIFIED_AS_SENSITIVITY", reconciliation["p12"]["relation"])
        self.assertIn("RECLASSIFIED_AS_SENSITIVITY", reconciliation["p34"]["relation"])

    def test_thera_overlay_does_not_move_je_or_formula_calibrations(self):
        inventories = self.report["inventories"]
        self.assertEqual(
            (
                inventories["baseline"]["terminal_je_types"],
                inventories["baseline"]["terminal_je_occurrences"],
            ),
            (
                inventories["combined"]["terminal_je_types"],
                inventories["combined"]["terminal_je_occurrences"],
            ),
        )
        for key in ("documents", "comparisons", "inversions"):
            self.assertEqual(
                inventories["baseline"]["formula_inventory"][key],
                inventories["combined"]["formula_inventory"][key],
            )

    def test_public_patch_preserves_raw_line_separators(self):
        baseline = r632.load_json(r632.DEFAULT_BASELINE)
        public, diagnostics = r632.apply_public_delta(
            baseline,
            r632.load_json(r632.DEFAULT_PUBLIC_DELTA),
        )
        self.assertEqual(
            baseline["HT119"]["transliteratedWords"].count("\n"),
            public["HT119"]["transliteratedWords"].count("\n"),
        )
        self.assertEqual(diagnostics["text_records_changed"], 6)
        self.assertFalse(diagnostics["line_or_token_topology_changed"])


class WolaNamedHypothesisAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = r633.run()

    def test_named_inventory_and_literal_root_boundary(self):
        inventory = self.report["claim_inventory"]
        root = self.report["i_301_audit"]
        self.assertEqual(inventory["claims"], 31)
        self.assertEqual(len(root["source_forms_exactly_found"]), 7)
        self.assertEqual(root["source_forms_without_literal_i_301"], ["A-NA-TI-*301-WA-JA"])
        self.assertEqual(root["type_support"], 6)
        self.assertEqual(root["semantic_verdict"], "VERBHOOD_AND_LANGUAGE_FAMILY_NOT_IDENTIFIED")

    def test_vso_role_labels_are_not_identified_by_order(self):
        vso = self.report["vso_audit"]
        models = r633.audit_vso(
            r633.load_documents()[0],
            r633.DEFAULT_FORMULA_REPORT,
        )[1]
        self.assertEqual((vso["ordered_formula_documents"], vso["pairwise_comparisons"], vso["inversions"]), (16, 50, 0))
        self.assertEqual(len(models), 6)
        self.assertEqual(len({row["structural_order_score"] for row in models}), 1)
        self.assertTrue(all(not row["independent_role_identification"] for row in models))

    def test_roundel_pattern_is_exact_but_exploratory(self):
        roundel = self.report["roundel_a_audit"]
        self.assertEqual(roundel["roundel_records"], 151)
        self.assertEqual(roundel["roundels_with_parsable_multisign_word"], 61)
        self.assertEqual(roundel["first_multisign_words_beginning_a"], r633.ROUNDEL_TARGETS)
        self.assertEqual(roundel["verdict"], "EXPLORATORY_STRONG_PATTERN_NO_HELDOUT")
        self.assertAlmostEqual(roundel["raw_conditional_probability"], 1 / math.comb(61, 4))

    def test_global_controls_block_semantic_promotion(self):
        heldout = self.report["global_heldout_affix_control"]
        self.assertEqual((heldout["productivity_gates_passed"], heldout["registered_tests"]), (0, 100))
        self.assertEqual(
            self.report["promotion_verdict"],
            "NO_LEXICAL_PHONETIC_GRAMMATICAL_OR_LANGUAGE_FAMILY_PROMOTION",
        )


class Epigraphic3DAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = r634.run()

    def test_evidence_surfaces_are_not_conflated(self):
        summary = self.report["summary"]
        self.assertEqual(summary["manifest_targets"], 11)
        self.assertEqual(summary["direct_published_drawing_checks"], 7)
        self.assertEqual(summary["static_photo_facsimile_checks"], 2)
        self.assertEqual(summary["published_3d_metadata_checks"], 2)
        self.assertEqual(summary["direct_3d_model_visual_checks"], 0)
        self.assertEqual(summary["direct_artifact_autopsies"], 0)

    def test_sigla_drawings_reconcile_to_face_overlay(self):
        sigla = [row for row in self.report["targets"] if row["source_system"] == "SigLA"]
        self.assertEqual(len(sigla), 7)
        self.assertTrue(all(row["overlay_target_match"] is True for row in sigla))
        self.assertTrue(all(row["evidence_grade"].startswith("B_") for row in sigla))

    def test_static_targets_reproduce_registered_corpus_forms(self):
        by_id = {row["artifact_id"]: row for row in self.report["targets"]}
        self.assertEqual(by_id["KH6"]["corpus_target_form_count"], 1)
        self.assertEqual(by_id["IOZA2"]["corpus_target_form_count"], 6)

    def test_rights_firewall_and_no_promotion(self):
        self.assertTrue(all(row["rights_firewall"] for row in self.report["targets"]))
        self.assertEqual(
            self.report["promotion_verdict"],
            "NO_LEXICAL_PHONETIC_GRAMMATICAL_OR_LANGUAGE_FAMILY_PROMOTION",
        )


class RecentResultsAndCorpusCorrectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = r636.run()

    def test_ab21_ab22_overlay_is_exact_and_bidirectional(self):
        overlay = self.report["ab21_ab22_overlay"]
        self.assertEqual((overlay["correction_sites"], overlay["documents"]), (18, 14))
        self.assertEqual(
            overlay["direction_counts"],
            {"AB021->AB022": 4, "AB022->AB021": 14},
        )
        self.assertEqual(overlay["scope"], "AB021_AB022_FAMILY_IDENTITY_ONLY")
        self.assertFalse(overlay["frozen_baseline_modified"])

    def test_every_registered_correction_matches_the_frozen_codepoint(self):
        corpus = r636.load_json(r636.DEFAULT_BASELINE)
        rows = r636.read_tsv(r636.DEFAULT_CORRECTIONS)
        validated = r636.validate_corrections(corpus, rows)
        self.assertEqual(validated["correction_sites"], len(rows))
        self.assertTrue(
            all(
                row["baseline_sign_id"] == row["observed_baseline_sign_id"]
                for row in validated["rows"]
            )
        )

    def test_kh101_duplicate_is_resolved_without_a_baseline_rewrite(self):
        kh101 = self.report["kh101_adjudication"]
        self.assertEqual(
            kh101["outcome"],
            "RESOLVED_POPULATED_LAST_ENTRY_SOURCE_SUPPORTED",
        )
        self.assertTrue(kh101["baseline_already_contains_supported_variant"])
        self.assertFalse(kh101["baseline_content_change_required"])
        self.assertTrue(kh101["duplicate_parser_hazard_remains"])

    def test_damage_annex_reconciles_exactly_to_r547(self):
        damage = self.report["damage_marker_audit"]
        for key, expected in r636.EXPECTED_DAMAGE.items():
            self.assertEqual(damage[key], expected)
        self.assertEqual(damage["r547_reconciliation"], "EXACT")
        self.assertFalse(damage["mechanism_new_to_project"])
        self.assertFalse(damage["headline_retest_required"])

    def test_recent_work_changes_method_and_corrections_not_decipherment(self):
        self.assertFalse(self.report["source_currency"]["new_public_lineara_delta"])
        self.assertEqual(self.report["recent_results"]["lexical_or_phonetic_promotions"], 0)
        self.assertEqual(self.report["correction_queue"]["resolved_docs"], ["KH 101"])
        self.assertEqual(self.report["correction_queue"]["new_open_candidates"], 5)
        self.assertEqual(
            self.report["promotion_verdict"],
            "INGEST_EXACT_CORRECTION_OVERLAYS_AND_METHOD_CONTROLS; "
            "FROZEN_BASELINE_AND_DECIPHERMENT_HEADLINES_UNCHANGED",
        )


if __name__ == "__main__":
    unittest.main()
