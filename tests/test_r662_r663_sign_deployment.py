from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


r662 = load_module("test_r662_module", ROOT / "analysis/r662_sign_deployment_classifier.py")
r663 = load_module("test_r663_module", ROOT / "analysis/r663_star118_function_dossier.py")


class DeploymentClassifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(
            (ROOT / "reports/r662/sign_deployment_classifier.json").read_text(encoding="utf-8")
        )
        cls.targets = {row["sign"]: row for row in cls.payload["targets"]}

    def test_control_calibration(self):
        held = self.payload["held_out_validation"]
        self.assertAlmostEqual(held["balanced_accuracy"], 0.9181286549707601)
        self.assertEqual(
            held["confusion"],
            {
                "true_syll_pred_syll": 54,
                "true_syll_pred_logo": 3,
                "true_logo_pred_syll": 1,
                "true_logo_pred_logo": 8,
            },
        )
        self.assertLessEqual(held["permutation_p"], 1 / 10_000)

    def test_target_gate(self):
        passed = [
            sign for sign, row in self.targets.items()
            if row["verdict"] == "SYLLABOGRAM_CONTROL_LIKE_DEPLOYMENT"
        ]
        self.assertEqual(passed, ["*118"])
        self.assertEqual(self.targets["*306"]["verdict"], "IN_DISTRIBUTION_AMBIGUOUS")
        self.assertEqual(self.targets["*47"]["verdict"], "IN_DISTRIBUTION_AMBIGUOUS")
        for sign in ("*301", "*314", "*333", "*805"):
            self.assertEqual(self.targets[sign]["verdict"], "OUT_OF_DISTRIBUTION_ABSTAIN")

    def test_classifier_measures_use_not_intrinsic_type(self):
        errors = {
            row["sign"]: row["true_inventory_class"]
            for row in self.payload["held_out_validation"]["control_errors"]
        }
        self.assertEqual(errors["NI"], "SYLLABOGRAM")
        self.assertEqual(errors["QI"], "SYLLABOGRAM")
        self.assertEqual(errors["QA2"], "SYLLABOGRAM")
        self.assertEqual(errors["AROM"], "NAMED_LOGOGRAM")


class Star118DossierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(
            (ROOT / "reports/r663/star118_function_dossier.json").read_text(encoding="utf-8")
        )

    def test_census(self):
        census = self.payload["census"]
        self.assertEqual(census["occurrences"], 26)
        self.assertEqual(census["documents"], 24)
        self.assertEqual(
            census["positions"],
            {"standalone": 3, "final": 18, "medial": 3, "initial": 2},
        )
        self.assertEqual(census["standalone_quantified"], 3)

    def test_repeated_forms(self):
        forms = {
            row["token"]: row["occurrences"]
            for row in self.payload["repeated_complete_forms"]
        }
        self.assertEqual(forms["*118"], 3)
        self.assertEqual(forms["DA-SI-*118"], 4)
        self.assertEqual(forms["*21F-*118"], 3)
        self.assertEqual(forms["I-QA-*118"], 2)

    def test_no_productive_suffix_promotion(self):
        tests = self.payload["finite_population_tests"]
        self.assertGreater(tests["bare_pair_enrichment_p"], 0.9)
        self.assertGreater(tests["repeated_form_enrichment_p"], 0.05)
        self.assertEqual(
            self.payload["verdict"],
            "DUAL_DEPLOYMENT_CONFIRMED_PRODUCTIVE_SUFFIX_NOT_IDENTIFIED",
        )


if __name__ == "__main__":
    unittest.main()
