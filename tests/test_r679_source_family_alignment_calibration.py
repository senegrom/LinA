from __future__ import annotations

import csv
import importlib.util
import json
import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r679_source_family_alignment_calibration.py"
REPORT = REPO / "reports/r679/source_family_alignment_calibration.json"
QUEUE = REPO / "reports/r679/transcription_review_queue.tsv"
LINEATION = REPO / "reports/r679/encoded_lineation_audit.tsv"
R678_REPORT = REPO / "reports/r678/semantic_frame_v2_audit.json"

SPEC = importlib.util.spec_from_file_location("r679", SCRIPT)
assert SPEC and SPEC.loader
R679 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R679
SPEC.loader.exec_module(R679)


class R679SourceFamilyAlignmentCalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.r678_before = R679.sha256(R678_REPORT)
        cls.report, cls.queue_rows, cls.line_rows = R679.evaluate()
        cls.r678_after = R679.sha256(R678_REPORT)
        cls.committed = json.loads(REPORT.read_text(encoding="utf-8"))

    def test_full_rebuild_and_checked_outputs_are_exact(self) -> None:
        self.assertEqual(self.report, self.committed)
        self.assertEqual(
            QUEUE.read_text(encoding="utf-8"),
            R679.tsv_text(self.queue_rows, R679.QUEUE_FIELDS),
        )
        self.assertEqual(
            LINEATION.read_text(encoding="utf-8"),
            R679.tsv_text(self.line_rows, R679.LINEATION_FIELDS),
        )
        for path, expected in R679.PINNED_SHA256.items():
            self.assertEqual(R679.pinned_sha256(path, expected), expected)

    def test_zolden_is_a_dependent_compilation_not_replication(self) -> None:
        ancestry = self.report["source_ancestry"]
        self.assertEqual(
            ancestry["classification"],
            "DERIVED_COMPILATION_NOT_INDEPENDENT_EPIGRAPHIC_WITNESS",
        )
        self.assertTrue(any(value.startswith("SigLA") for value in ancestry["upstream_sources"]))
        self.assertEqual(ancestry["independent_epigraphic_witnesses_directly_inspected"], 0)

        dependence = self.report["source_layer_dependence"]
        self.assertEqual(
            dependence["population"],
            {"one_to_one_exact_overlay_or_substitution_loci": 1138, "physical_artifacts": 318},
        )
        self.assertEqual(
            dependence["token_contingency"],
            {
                "neither_adverse": 921,
                "sigla_current_only_adverse": 85,
                "zolden_only_adverse": 0,
                "both_adverse": 132,
                "both_adverse_same_source_sign_sequence": 114,
            },
        )

    def test_restricted_null_preserves_artifact_blocks_and_rejects(self) -> None:
        null = self.report["source_layer_dependence"]["restricted_permutation"]
        self.assertEqual((null["exchangeable_strata"], null["physical_artifacts"], null["rows"]), (62, 49, 267))
        self.assertEqual(null["observed_same_locus_adverse_overlap"], 77)
        self.assertAlmostEqual(null["conditional_null_expectation"], 28.573786181139123)
        self.assertAlmostEqual(null["null_mean"], 28.5518)
        self.assertEqual((null["null_min"], null["null_max"]), (13, 46))
        self.assertEqual(null["p_one_sided_overlap"], 1 / 10001)
        self.assertIn("physical artefact", null["exchangeability_block"])
        self.assertIn("current-layer damage", null["exchangeability_block"])
        self.assertIn("Zolden-layer damage", null["exchangeability_block"])
        self.assertNotIn("pooled", null["exchangeability_block"].lower())
        self.assertIn("computational layers", null["claim_ceiling"])

    def test_all_r677_slot_reviews_are_retained_and_reclassified(self) -> None:
        queue = self.report["r677_queue_reclassification"]
        self.assertEqual(queue["r677_slot_review_rows"], 157)
        self.assertEqual(
            queue["raw_layer_patterns"],
            {
                "BASELINE_AND_ZOLDEN_VS_SIGLA_CURRENT": 54,
                "SIGLA_AND_ZOLDEN_VS_BASELINE": 82,
                "THREE_WAY": 14,
                "WORD_BOUNDARY_DIFFERENCE": 7,
            },
        )
        self.assertEqual(
            queue["known_spine_nuisance_classes"],
            {
                "ALIAS_AND_UNCERTAINTY_COVERAGE": 3,
                "ALIAS_ONLY": 45,
                "NOT_APPLICABLE_BOUNDARY": 7,
                "RESIDUAL": 48,
                "UNCERTAINTY_COVERAGE_ONLY": 54,
            },
        )
        self.assertEqual(queue["known_sign_spine_convergence_rows"], 102)
        self.assertEqual(
            queue["residual_known_spine_patterns"],
            {"SOURCE_LAYER_CONSENSUS_VS_BASELINE": 47, "THREE_WAY": 1},
        )
        self.assertTrue(all(row["automatic_change"] == "false" for row in self.queue_rows))
        self.assertTrue(all(row["recommended_review_class"].startswith("REVIEW_") for row in self.queue_rows))

    def test_alias_candidates_pass_only_a_computational_gate(self) -> None:
        candidates = self.report["r677_queue_reclassification"]["alias_candidates"]
        pa3 = candidates["TXT:PA3->AB056"]
        zu = candidates["TXT:ZU->AB079"]
        self.assertEqual(
            (
                pa3["supported_rows"], pa3["supporting_physical_artifacts"],
                pa3["supporting_sites"], pa3["alignment_abstentions"],
            ),
            (27, 22, 4, 3),
        )
        self.assertEqual(
            (
                zu["supported_rows"], zu["supporting_physical_artifacts"],
                zu["supporting_sites"], zu["alignment_abstentions"],
            ),
            (22, 22, 7, 0),
        )
        self.assertEqual((pa3["contradictory_rows"], zu["contradictory_rows"]), (0, 0))
        self.assertEqual(
            (pa3["minimum_other_supporting_artifacts"], zu["minimum_other_supporting_artifacts"]),
            (21, 21),
        )
        self.assertTrue(pa3["gate"]["support_sensitivity_gate_pass"])
        self.assertTrue(zu["gate"]["support_sensitivity_gate_pass"])
        self.assertTrue(all("no mapping induction" in value["method"] for value in candidates.values()))
        self.assertTrue(all(value["status"].endswith("NOT_ADOPTED") for value in candidates.values()))

    def test_vs_is_a_guarded_parser_candidate(self) -> None:
        audit = self.report["vs_suffix_parser_audit"]
        self.assertEqual((audit["tokens"], audit["pass"], audit["fail"]), (34, 34, 0))
        self.assertTrue(audit["all_tokens_cardinality_exact"])
        vs_rows = [row for row in self.queue_rows if row["vs_suffix_candidate"]]
        self.assertEqual(len(vs_rows), 2)
        self.assertEqual(len({row["artifact_id"] for row in vs_rows}), 2)
        for row in vs_rows:
            self.assertEqual(row["sigla_pair_damage"], "false")
            self.assertEqual(row["zolden_pair_damage"], "false")
            baseline = row["baseline_signs"].split(";")
            current = row["sigla_signs"].split(";")
            self.assertEqual(baseline.count("TXT:VS"), 1)
            self.assertEqual([sign for sign in baseline if sign != "TXT:VS"], current)
            self.assertEqual(current, row["zolden_signs"].split(";"))
        self.assertTrue(all(row["recommended_review_class"] == "REVIEW_APPARATUS_PARSER_SUFFIX_CANDIDATE" for row in vs_rows))

    def test_strict_construct_is_encoded_ordinal_lineation(self) -> None:
        audit = self.report["strict_encoded_ordinal_lineation"]
        self.assertEqual(
            audit["r678_recomputed_counts"],
            {"HIGH": 343, "MEDIUM": 829, "NONE": 2741},
        )
        self.assertEqual(
            audit["strict_counts"],
            {"HIGH": 192, "MEDIUM": 980, "NONE": 2741},
        )
        self.assertEqual(audit["recommended_high_to_medium"], 151)
        self.assertIn("not direct physical placement", audit["construct"])
        strict_high = [row for row in self.line_rows if row["strict_encoded_ordinal_lineation"] == "HIGH"]
        self.assertEqual(len(strict_high), 192)
        self.assertTrue(all(row["line_relations"] == "SAME_INDEX" and row["source_pair_count"] == "2" for row in strict_high))
        self.assertTrue(all(row["automatic_change"] == "false" for row in self.line_rows))

    def test_controls_and_no_mutation_invariants(self) -> None:
        controls = self.report["mechanical_controls"]
        self.assertTrue(controls["pass"])
        self.assertEqual(controls["r636_overlay_ids_traceable"], 18)
        self.assertEqual(controls["r636_overlay_ids_missing"], [])
        self.assertTrue(controls["ht9a_boundary_event_ids"])
        self.assertEqual(self.r678_before, self.r678_after)
        self.assertEqual(
            self.report["audit_design"]["design_status"],
            "EXPLORATORY_OUTCOME_INSPECTED_NOT_PREREGISTERED",
        )
        self.assertNotIn("preregistered_design", self.report)
        self.assertFalse(self.report["promotion"])
        self.assertEqual(self.report["promotions"], [])
        self.assertEqual(self.report["invariants"]["automatic_changes"], 0)


if __name__ == "__main__":
    unittest.main()
