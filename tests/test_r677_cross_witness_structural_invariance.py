from __future__ import annotations

import csv
import importlib.util
import json
import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r677_cross_witness_structural_invariance.py"
REPORT = REPO / "reports/r677/cross_witness_structural_invariance.json"
SLOT_TSV = REPO / "reports/r677/structural_slot_alignment.tsv"
LINE_TSV = REPO / "reports/r677/structural_line_alignment.tsv"

SPEC = importlib.util.spec_from_file_location("r677", SCRIPT)
assert SPEC and SPEC.loader
R677 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R677
SPEC.loader.exec_module(R677)


class R677CrossWitnessStructuralInvarianceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.committed = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.rebuilt, cls.slot_rows, cls.line_rows = R677.evaluate()

    def test_full_rebuild_is_deterministic_and_pinned(self) -> None:
        self.assertEqual(self.rebuilt, self.committed)
        design = self.committed["preregistered_design"]
        self.assertEqual(design["bootstrap_seed"], 677)
        self.assertEqual(design["permutation_seed"], 678)
        self.assertEqual(design["simulations"], 10_000)
        self.assertEqual(design["bootstrap_resamples"], 10_000)
        for key, expected in R677.PINNED_SHA256.items():
            self.assertEqual(self.committed["inputs"][key]["sha256"], expected)

    def test_surface_linkage_is_exact_unique_and_composite_safe(self) -> None:
        self.assertNotEqual(R677.normalize_surface("A+B"), R677.normalize_surface("A-B"))
        self.assertEqual(R677.normalize_surface("QE-RA₂-U"), "QERA2U")
        direct = [
            row
            for row in self.slot_rows
            if row["link_status"] == "PRIMARY_DIRECT_SURFACE_LINK"
        ]
        self.assertEqual(len(direct), 2_314)
        self.assertTrue(all(row["diplomatic_candidate_count"] == 1 for row in direct))
        self.assertTrue(
            all(
                R677.normalize_surface(row["slot_surface"])
                == R677.normalize_surface(row["baseline_surface"])
                for row in direct
            )
        )
        token_keys = {(row["inscription_id"], row["baseline_word_index"]) for row in direct}
        self.assertEqual(len(token_keys), len(direct))

    def test_missing_surface_and_nonlexical_roles_are_not_imputed(self) -> None:
        counts = self.committed["slot_linkage"]["link_status_counts"]
        self.assertEqual(counts["EXCLUDED_QUANTITY_R664_OMITS_NUMERALS"], 1_781)
        self.assertEqual(counts["EXCLUDED_OPAQUE_NOT_STRUCTURAL_READING"], 503)
        self.assertEqual(counts["EXCLUDED_AMBIGUOUS_DIPLOMATIC_SURFACE"], 2)
        self.assertEqual(counts["EXCLUDED_NO_EXACT_DIPLOMATIC_SURFACE"], 689)
        self.assertEqual(
            self.committed["slot_linkage"]["primary_roles_with_zero_direct_links"],
            ["LIVESTOCK", "OPERATOR", "OPERATOR/HEADING", "PERSONNEL"],
        )

    def test_operation_strata_are_conservative(self) -> None:
        self.assertEqual(R677.operation_stratum("EXACT"), "EXACT")
        self.assertEqual(R677.operation_stratum("JOIN_IN_SOURCE"), "BOUNDARY_ONLY")
        self.assertEqual(R677.operation_stratum("SIGN_SUBSTITUTION"), "SUBSTITUTION")
        self.assertEqual(R677.operation_stratum("BASELINE_ONLY"), "MISSING_WITNESS")
        self.assertEqual(R677.operation_stratum("SURFACE_EQUIVALENT"), "ABSTAIN_NONPRIMARY")
        self.assertEqual(R677.tri_stratum("EXACT", "JOIN_IN_SOURCE"), "BOUNDARY_ONLY")
        self.assertEqual(R677.tri_stratum("EXACT", "SIGN_SUBSTITUTION"), "SUBSTITUTION")
        self.assertEqual(R677.tri_stratum("EXACT", "BASELINE_ONLY"), "ABSTAIN")

    def test_physical_faces_share_the_frozen_r664_artifact(self) -> None:
        ht9a = {row["artifact_id"] for row in self.line_rows if row["inscription_id"] == "HT9a"}
        ht9b = {row["artifact_id"] for row in self.line_rows if row["inscription_id"] == "HT9b"}
        self.assertEqual(ht9a, {"HT9"})
        self.assertEqual(ht9b, {"HT9"})
        self.assertEqual(
            self.committed["preregistered_design"]["independence_unit"],
            "R664 physical artefact",
        )

    def test_primary_gate_fails_without_hiding_boundary_support(self) -> None:
        primary = self.committed["primary_tri_witness_structural_token_test"]
        self.assertEqual(primary["rows"], 781)
        self.assertEqual(
            primary["tri_strata"],
            {"BOUNDARY_ONLY": 13, "EXACT": 611, "SUBSTITUTION": 157},
        )
        self.assertEqual(primary["physical_artifacts"], 260)
        self.assertFalse(primary["registered_gate"]["bootstrap_lower_pass"])
        self.assertFalse(primary["registered_gate"]["substitution_fraction_pass"])
        self.assertFalse(primary["registered_gate"]["overall_source_invariance_support"])
        ht9a_boundary = [
            row
            for row in self.slot_rows
            if row["inscription_id"] == "HT9a"
            and row["line_no"] == 8
            and row["role"] == "ENTITY/HEADING"
        ]
        self.assertEqual(len(ht9a_boundary), 1)
        self.assertEqual(ht9a_boundary[0]["tri_stratum"], "BOUNDARY_ONLY")
        self.assertEqual(
            ht9a_boundary[0]["r677_action"], "NO_CHANGE_STABLE"
        )

    def test_registered_null_has_no_preferential_role_stability(self) -> None:
        null = self.committed["restricted_role_vs_control_permutation"]
        self.assertEqual(null["status"], "SCORED")
        self.assertEqual(null["exchangeable_strata"], 119)
        self.assertEqual(null["physical_artifacts"], 90)
        self.assertLess(null["observed_role_minus_control"], 0.0)
        self.assertGreater(null["p_one_sided_role_more_stable"], 0.95)
        self.assertIn("physical artefact", null["preserves"])
        self.assertIn("R664 pooled damage flag", null["preserves"])

    def test_rule_and_divider_features_abstain_and_scope_never_promotes(self) -> None:
        feature = self.committed["r666_line_feature_robustness"]
        self.assertEqual(feature["RULE"]["tri_source_complete_lines"], 0)
        self.assertEqual(feature["DIVIDER_ONLY"]["tri_source_complete_lines"], 0)
        self.assertEqual(
            feature["RULE"]["disposition"],
            "ABSTAIN_NO_COMPLETE_LEXICAL_ALIGNMENT",
        )
        scope = self.committed["r666_scope_status_robustness"]
        self.assertEqual(scope["STRUCTURALLY_COMPATIBLE_CANDIDATE"]["lines"], 90)
        self.assertTrue(all(not metric["promotion_allowed"] for metric in scope.values()))

    def test_tsvs_are_complete_and_no_promotion_is_possible(self) -> None:
        with SLOT_TSV.open(encoding="utf-8", newline="") as handle:
            slot_rows = list(csv.DictReader(handle, delimiter="\t"))
        with LINE_TSV.open(encoding="utf-8", newline="") as handle:
            line_rows = list(csv.DictReader(handle, delimiter="\t"))
        self.assertEqual(len(slot_rows), self.committed["slot_linkage"]["slots"])
        self.assertEqual(len(line_rows), self.committed["population"]["lines"])
        self.assertEqual(
            self.committed["verdict"],
            "DIRECTLY_LINKED_STRUCTURAL_LOCUS_SET_FAILS_STRONG_SOURCE_INVARIANCE_GATE",
        )
        self.assertFalse(self.committed["promotion"])
        self.assertEqual(self.committed["promotions"], [])
        actions = self.committed["machine_actionable_recommendations"]
        self.assertTrue(actions["claim_provenance_is_separate_from_placement"])
        self.assertEqual(actions["edition_change"], "NO_AUTOMATIC_CHANGE")
        self.assertEqual(actions["transcription_review_queue"]["rows"], 157)
        review_rows = [
            row
            for row in slot_rows
            if row["r677_action"] == "REVIEW_TRANSCRIPTION"
        ]
        self.assertEqual(len(review_rows), 157)
        self.assertTrue(
            all(row["inscription_id"] and row["line_no"] and row["slot_index"] for row in review_rows)
        )
        self.assertTrue(all(row["claim_provenance_code"] for row in review_rows))


if __name__ == "__main__":
    unittest.main()
