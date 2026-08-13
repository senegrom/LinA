from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


r656 = load("r656", "analysis/r656_clean_core_recurrence_audit.py")
r657 = load("r657", "analysis/r657_support_conditioned_low_frequency_labels.py")
r658 = load("r658", "analysis/r658_clean_core_sign_catalogue_audit.py")
r659 = load("r659", "analysis/r659_numbered_sign_ecology_priority.py")


class CleanCoreRecurrenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = r656.audit()
        r656.write_outputs(cls.a)
        cls.b = r657.analyse()
        r657.write_outputs(cls.b)

    def test_r656_census(self):
        self.assertEqual(self.a["clean_core_occurrences"], 93)
        self.assertEqual(self.a["distinct_exact_types"], 85)
        self.assertEqual(self.a["hapax_types"], 77)
        self.assertEqual(self.a["repeated_exact_types"], 8)
        self.assertEqual(self.a["independent_repeated_types"], 7)
        self.assertEqual(self.a["same_object_face_repeat_types"], 1)

    def test_exact_repeated_inventory(self):
        found = {row["token"] for row in self.a["repeated_types"]}
        self.assertEqual(found, r656.EXPECTED_REPEATED)
        same_object = [row["token"] for row in self.a["repeated_types"]
                       if row["recurrence_class"] == "SAME_OBJECT_FACE_REPEAT"]
        self.assertEqual(same_object, ["*659"])

    def test_r657_support_result(self):
        self.assertEqual(self.b["independent_repeated_types"], 7)
        self.assertEqual(self.b["exact_support_matches"], 6)
        self.assertEqual(self.b["broad_support_matches"], 7)
        self.assertEqual(self.b["broad_support_test"]["tail_pairings"], 45)
        self.assertEqual(self.b["broad_support_test"]["total_pairings"], 135135)
        self.assertAlmostEqual(self.b["broad_support_test"]["exact_p_greater_equal"], 1/3003)

    def test_no_individual_promotion(self):
        self.assertEqual(self.b["individual_promotions"], [])
        self.assertTrue(all(row["individual_promotion"] == "NONE_FREQUENCY_TWO"
                            for row in self.b["candidates"]))

    def test_prediction_is_frozen(self):
        pred = json.loads(r657.OUT_PRED.read_text(encoding="utf-8"))
        self.assertEqual(pred["prediction_id"], "P38")
        self.assertEqual(pred["targets"]["*306-TA-JE"], "INKED_INSCRIPTION")
        self.assertEqual(pred["targets"]["QI"], "ROUNDEL")
        self.assertEqual(pred["targets"]["PU2"], "VESSEL")


class CleanCoreSignCatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = r658.audit()
        r658.write_outputs(cls.a)
        cls.b = r659.analyse()
        r659.write_outputs(cls.b)

    def test_r658_mapping_census(self):
        self.assertEqual(self.a["star_bearing_token_occurrences"], 84)
        self.assertEqual(self.a["distinct_star_sign_ids"], 55)
        self.assertEqual(self.a["star_sign_occurrences"], 93)
        self.assertEqual(self.a["mapped_distinct_sign_ids"], 48)
        self.assertEqual(self.a["mapped_sign_occurrences"], 86)
        self.assertEqual(self.a["fully_codepoint_mapped_star_tokens"], 77)
        self.assertEqual(set(self.a["unmapped_sign_ids"]), r658.EXPECTED_UNMAPPED)

    def test_r659_classes_and_coverage(self):
        classes = {row["sign"]: row["class"] for row in self.b["high_burden_signs"]}
        self.assertEqual(classes["*301"], "MOBILE_COMPOSITIONAL_SIGN_CANDIDATE")
        self.assertEqual(classes["*805"], "SUPPORT_RESTRICTED_LABEL_BASE_CANDIDATE")
        self.assertEqual(self.b["top_sign_token_coverage"], {"1": 12, "4": 27, "7": 36, "10": 42})
        self.assertEqual(self.b["top_10_token_coverage_pct"], 50.0)

    def test_no_value_promotion(self):
        self.assertTrue(all(row["value_status"] == "UNVALUED" for row in self.b["high_burden_signs"]))
        pred = json.loads(r659.OUT_PRED.read_text(encoding="utf-8"))
        self.assertEqual(pred["prediction_id"], "P39")

# R660/R661 are loaded after the earlier test classes so the same module stays
# a single regression surface for the clean-frontier correction programme.
r660 = load("r660", "analysis/r660_star_syllable_logography_sensitivity.py")
r661 = load("r661", "analysis/r661_priority_sign_deployment_modes.py")


class StarSyllableSensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = r660.analyse()
        r660.write_outputs(cls.a)
        cls.b = r661.analyse()
        r661.write_outputs(cls.b)

    def test_r660_control_and_target_census(self):
        self.assertEqual(self.a["r530_control_counts"], r660.EXPECTED_BASE)
        self.assertEqual(
            {key: self.a["star_syllable"][key] for key in ("occurrences", "types", "documents")},
            r660.EXPECTED_STAR_SYLL,
        )
        self.assertEqual(self.a["star_syllable"]["directly_followed_by_numeral"], 79)
        self.assertEqual(
            self.a["star_syllable"]["placements"],
            {"STAR_INITIAL": 70, "STAR_FINAL": 55, "STAR_MEDIAL": 53, "MULTIPLE_STAR": 5},
        )

    def test_r660_index_sensitivity(self):
        observed = {key: value["index"] for key, value in self.a["variants"].items()}
        expected = {
            "R530_PRIMARY": 0.44921552436003304,
            "STAR_SYLL_HELD_OUT": 0.4859312192943278,
            "STAR_SYLL_SPLIT_1_PLUS_1": 0.48790786948176584,
            "STAR_SYLL_LOGO_BASED": 0.5247729149463254,
        }
        self.assertEqual(observed, expected)
        self.assertTrue(self.a["stable_major_support_rank_order"])

    def test_r661_deployment_classes(self):
        classes = {row["sign"]: row["deployment_class"] for row in self.b["priority_signs"]}
        self.assertEqual(classes["*301"], "DUAL_DEPLOYMENT_MOBILE_SIGN_CANDIDATE")
        self.assertEqual(classes["*314"], "WORD_MOBILE_WITH_SINGLE_STANDALONE_CANDIDATE")
        self.assertEqual(classes["*333"], "WORD_BOUND_INITIAL_BASE_CANDIDATE")
        self.assertEqual(classes["*805"], "SUPPORT_RESTRICTED_WORD_BASE_CANDIDATE")
        self.assertTrue(all(row["mapping_status"] == "stable_unique_r620" for row in self.b["priority_signs"]))
        self.assertTrue(all(row["value_status"] == "UNVALUED" for row in self.b["priority_signs"]))

    def test_p40_is_frozen(self):
        prediction = json.loads(r661.OUT_PRED.read_text(encoding="utf-8"))
        self.assertEqual(prediction["prediction_id"], "P40")
        self.assertEqual(set(prediction["targets"]), {"*301", "*306", "*118", "*314", "*47"})

if __name__ == "__main__":
    unittest.main()
