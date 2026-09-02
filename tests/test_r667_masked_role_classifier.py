import importlib.util
import json
import os
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "analysis" / "r667_masked_context_role_classifier.py"


def load_round_module():
    spec = importlib.util.spec_from_file_location("r667_masked", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class MaskedRoleClassifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.round = load_round_module()
        cls.corpus = json.loads(
            (ROOT / "data/lineara.xyz/LinearAInscriptions.json").read_text(
                encoding="utf-8"
            )
        )
        cls.r655 = json.loads(
            (ROOT / "reports/r655/clean_core.json").read_text(encoding="utf-8")
        )
        cls.calibration = cls.round.build_calibration(cls.corpus)
        cls.targets = cls.round.locate_r655_targets(cls.corpus, cls.r655)

    def test_inherited_and_controlled_anchor_totals(self):
        self.assertEqual(len(self.corpus), 1721)
        self.assertEqual(self.r655["clean_core_count"], 93)
        self.assertEqual(len(self.targets), 93)
        self.assertEqual(len(self.calibration), 1532)
        self.assertEqual(
            {row.physical_object for row in self.calibration}.__len__(), 467
        )
        counts = {}
        for row in self.calibration:
            counts[row.role] = counts.get(row.role, 0) + 1
        self.assertEqual(
            counts,
            {
                "COMMODITY_LOGOGRAM_SLOT": 586,
                "SYLLABIC_LABEL_SLOT": 891,
                "TOTAL_OPERATOR_CONTEXT": 55,
            },
        )

    def test_target_mutation_cannot_change_features(self):
        target = self.targets[5]  # HT102 WI: a nontrivial administrative line.
        occurrence = target["occurrence"]
        original = self.round.masked_features(
            self.corpus[target["record"]], occurrence
        )
        mutated_tokens = list(occurrence.line_tokens)
        mutated_tokens[occurrence.line_position] = (
            "TARGET-IDENTITY-AND-LENGTH-MUST-NOT-LEAK-*999"
        )
        mutated_occurrence = replace(
            occurrence, line_tokens=tuple(mutated_tokens)
        )
        mutated = self.round.masked_features(
            self.corpus[target["record"]], mutated_occurrence
        )
        self.assertEqual(original, mutated)

    def test_star_identifier_is_not_a_number(self):
        self.assertEqual(
            self.round.visible_shape("*317"), "STAR_OR_UNKNOWN"
        )
        self.assertEqual(self.round.visible_shape("317"), "NUMBER")

    def test_face_collapsing_is_narrow(self):
        self.assertEqual(self.round.physical_object_id("HT9a"), "HT9")
        self.assertEqual(
            self.round.physical_object_id("HT123+124b"), "HT123+124"
        )
        self.assertEqual(
            self.round.physical_object_id("HTWc3006"), "HTWc3006"
        )
        self.assertEqual(
            self.round.physical_object_id("ARKHZc8"), "ARKHZc8"
        )

    def test_declared_paths_survive_non_repo_working_directory(self):
        declared = (
            self.round.BASELINE_PATH,
            self.round.R655_PATH,
            self.round.REPORT_PATH,
            self.round.TSV_PATH,
            self.round.RESULTS_PATH,
        )
        self.assertTrue(all(path.is_absolute() for path in declared))
        self.assertTrue(all(self.round.REPO in path.parents for path in declared))
        original_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as temporary:
            try:
                os.chdir(temporary)
                self.assertEqual(
                    len(
                        json.loads(
                            self.round.BASELINE_PATH.read_text(encoding="utf-8")
                        )
                    ),
                    1721,
                )
                self.assertEqual(
                    json.loads(
                        self.round.R655_PATH.read_text(encoding="utf-8")
                    )["clean_core_count"],
                    93,
                )
            finally:
                # leave the directory before TemporaryDirectory removes it (Windows)
                os.chdir(original_cwd)

    def test_grouped_folds_have_no_physical_object_leakage(self):
        folds = self.round.deterministic_group_folds(self.calibration)
        object_folds = {}
        for row, fold in zip(self.calibration, folds):
            object_folds.setdefault(row.physical_object, set()).add(fold)
        self.assertTrue(all(len(values) == 1 for values in object_folds.values()))
        self.assertEqual(set(folds), set(range(5)))
        for fold in range(5):
            heldout_roles = {
                row.role
                for row, assigned_fold in zip(self.calibration, folds)
                if assigned_fold == fold
            }
            self.assertEqual(heldout_roles, set(self.round.ROLE_ORDER))

    def test_optimized_null_refit_matches_audited_model(self):
        folds = self.round.deterministic_group_folds(self.calibration)
        cv = self.round.cross_validated_predictions(
            self.calibration, fixed_fold_ids=folds
        )
        label_to_code = {
            label: index for index, label in enumerate(self.round.ROLE_ORDER)
        }
        features = [row.features for row in self.calibration]
        encoded, key_counts = self.round._encoded_context_keys(features)
        fast = self.round._crossfit_model_codes_fast(
            [label_to_code[row.role] for row in self.calibration],
            folds,
            encoded,
            key_counts,
        )
        audited = [label_to_code[label] for label in cv["predictions"]]
        self.assertEqual(fast, audited)

    def test_report_records_failed_gate_and_wholesale_abstention(self):
        report = json.loads(
            (ROOT / "reports/r667/masked_role_classifier.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(report["round"], "r667")
        self.assertEqual(report["conditional_permutation"]["simulations"], 5000)
        self.assertIn(
            "refit on permuted training labels",
            report["conditional_permutation"]["scheme"],
        )
        self.assertFalse(report["promotion_gate"]["validated"])
        self.assertEqual(
            report["promotion_gate"]["observed_minimum_per_class_recall"], 0.0
        )
        self.assertEqual(
            report["r655_application"]["decision_counts"], {"ABSTAIN": 93}
        )
        self.assertEqual(len(report["r655_application"]["records"]), 93)
        allowed_record_keys = {
            "r655_index",
            "record",
            "physical_object",
            "site",
            "support",
            "position_r655",
            "masked_context",
            "context_role",
            "max_probability",
            "top_two_margin",
            "critical_category_ood",
            "calibration_cell_n",
            "decision",
            "reason",
            "target_token_id_only",
        }
        for row in report["r655_application"]["records"]:
            self.assertEqual(set(row), allowed_record_keys)
            self.assertEqual(row["context_role"], "ABSTAIN")
            self.assertEqual(row["decision"], "ABSTAIN")


if __name__ == "__main__":
    unittest.main()
