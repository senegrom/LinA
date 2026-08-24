import csv
import importlib.util
import json
import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r670_ch_la_domain_robustness.py"
REPORT = REPO / "reports/r670/ch_la_domain_robustness.json"
TSV = REPO / "reports/r670/material_transfer.tsv"

SPEC = importlib.util.spec_from_file_location("r670", SCRIPT)
R670 = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = R670
SPEC.loader.exec_module(R670)


class R670DomainRobustnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.committed = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.rebuilt = R670.evaluate()

    def test_confirmatory_rebuild_is_byte_model_deterministic(self):
        self.assertEqual(self.rebuilt, self.committed)
        self.assertEqual(self.committed["preregistered_design"]["simulations"], 10_000)
        self.assertEqual(self.committed["preregistered_design"]["seed"], R670.SEED)

    def test_numeral_identity_is_masked_from_features(self):
        raw_sign = "\U00010600"
        aegean_one = "\U00010107"
        aegean_hundred = "\U00010119"
        left = R670.masked_line_features([raw_sign, aegean_one], 0, 1)
        right = R670.masked_line_features([raw_sign, aegean_hundred], 0, 1)
        self.assertEqual(left, right)
        self.assertTrue(R670.is_numeral_token(aegean_one))
        self.assertTrue(R670.is_numeral_token(aegean_hundred))

    def test_physical_faces_group_only_with_metadata_agreement(self):
        records = {
            "X1a": {"site": "S", "support": "Tablet"},
            "X1b": {"site": "S", "support": "Tablet"},
            "Y2a": {"site": "S", "support": "Tablet"},
            "Z3a": {"site": "S", "support": "Tablet"},
            "Z3b": {"site": "T", "support": "Tablet"},
        }
        mapping = R670.physical_object_map(records)
        self.assertEqual(mapping["X1a"], "X1")
        self.assertEqual(mapping["X1b"], "X1")
        self.assertEqual(mapping["Y2a"], "Y2a")
        self.assertEqual(mapping["Z3a"], "Z3a")
        self.assertEqual(mapping["Z3b"], "Z3b")

    def test_source_positive_control_passes_but_targets_do_not(self):
        gates = self.committed["decision_gates"]
        self.assertTrue(gates["source_positive_control_pass"])
        self.assertFalse(gates["vessel_material_transfer_pass"])
        self.assertFalse(gates["sealing_material_transfer_pass"])
        self.assertFalse(gates["all_heldout_materials_pass"])

    def test_registered_object_site_support_null_is_used(self):
        for evaluation in self.committed["evaluations"].values():
            null = evaluation["null"]
            self.assertEqual(null["simulations"], 10_000)
            self.assertEqual(null["name"], "SITE_SUPPORT_OBJECT_VECTOR_PERMUTATION")
            self.assertIn("physical-object target vectors", null["preserves"])
            self.assertIn("site", null["preserves"])
            self.assertIn("exact support", null["preserves"])

    def test_heldout_failures_are_not_hidden_by_raw_accuracy(self):
        vessel = self.committed["evaluations"]["CLAY_TO_VESSEL"]
        sealing = self.committed["evaluations"]["CLAY_TO_SEALING"]
        self.assertGreater(vessel["metrics"]["balanced_accuracy"], 0.65)
        self.assertFalse(vessel["gates"]["minimum_effect_size"])
        self.assertFalse(vessel["gates"]["empirical_p"])
        self.assertFalse(vessel["gates"]["positive_site_concentration"])
        self.assertFalse(sealing["gates"]["minimum_positive_objects"])
        self.assertFalse(sealing["gates"]["repeated_impression_family_control"])
        self.assertFalse(sealing["gates"]["minimum_effect_size"])

    def test_degree_preserving_cross_script_test_abstains_for_missing_edges(self):
        audit = self.committed["cross_script_pair_input_audit"]
        missing = {item["field"] for item in audit["missing_fields"]}
        self.assertIn("source_pair_edge_identities", missing)
        self.assertIn("target_pair_edge_identities", missing)
        self.assertIn("scholarly_sign_mapping", missing)
        self.assertFalse(audit["degree_preserving_cross_script_null_scoreable"])
        self.assertFalse(audit["material_stratified_cross_script_transfer_scoreable"])

    def test_no_promotion_and_tsv_agrees(self):
        self.assertEqual(
            self.committed["verdict"],
            "CROSS_SCRIPT_STRUCTURAL_TRANSFER_NOT_IDENTIFIED",
        )
        self.assertFalse(self.committed["promotion"])
        self.assertEqual(self.committed["promotions"], [])
        with TSV.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        self.assertEqual(len(rows), 3)
        by_name = {row["evaluation"]: row for row in rows}
        self.assertEqual(by_name["SOURCE_CLAY_LEAVE_ONE_SITE_OUT"]["overall_pass"], "True")
        self.assertEqual(by_name["CLAY_TO_VESSEL"]["overall_pass"], "False")
        self.assertEqual(by_name["CLAY_TO_SEALING"]["overall_pass"], "False")


if __name__ == "__main__":
    unittest.main()
