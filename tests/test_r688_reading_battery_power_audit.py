"""Structural checks for the committed R688 outputs (no regeneration); the paper's five of 66 are counted again."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "r688"
JSON_PATH = REPORT_DIR / "power_audit.json"
CENSUS_PATH = REPORT_DIR / "gate_passability_census.tsv"
POWER_PATH = REPORT_DIR / "power_by_length.tsv"
CONTROLS_PATH = REPORT_DIR / "positive_controls.tsv"
RESULTS_PATH = ROOT / "analysis" / "r688_reading_battery_power_audit_results.txt"

ALLOWED_CLASSES = {
    "NO_COMPARAND", "UNPASSABLE_LENGTH", "UNPASSABLE_CATEGORY",
    "MATCH_BUT_GATED", "SUBSTANTIVE_FAIL", "PASS",
}
ALLOWED_LABELS = {
    "NEGATIVE_BATTERIES_UNDERPOWERED_RELABEL_AS_UNTESTED",
    "NEGATIVE_BATTERIES_ADEQUATELY_POWERED",
    "MIXED",
}
DENOMINATORS = {"r508": 26, "r518": 25, "r519": 18}
TASK_ANCHORS = {"PA-I-TO", "SE-TO-I-JA", "SU-KI-RI-TA"}


def read_tsv(path: Path) -> list[dict[str, str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    header = lines[0].split("\t")
    return [dict(zip(header, ln.split("\t"))) for ln in lines[1:] if ln.strip()]


class R688Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        cls.census = read_tsv(CENSUS_PATH)
        cls.power = read_tsv(POWER_PATH)
        cls.controls = read_tsv(CONTROLS_PATH)
        cls.text = RESULTS_PATH.read_text(encoding="utf-8")

    def test_outputs_exist(self):
        for path in (JSON_PATH, CENSUS_PATH, POWER_PATH, CONTROLS_PATH, RESULTS_PATH):
            self.assertTrue(path.is_file(), path)

    def test_census_classes_and_counts(self):
        classes = {r["class"] for r in self.census}
        self.assertTrue(classes <= ALLOWED_CLASSES, classes - ALLOWED_CLASSES)
        for battery, n in DENOMINATORS.items():
            rows = [r for r in self.census if r["battery"] == battery]
            self.assertEqual(len(rows), n, battery)
            summary = self.data["census"][battery]
            self.assertEqual(summary["denominator"], n)
            self.assertEqual(sum(summary["classes"].values()), n)
            for klass in ALLOWED_CLASSES:
                self.assertEqual(sum(1 for r in rows if r["class"] == klass),
                                 summary["classes"][klass], (battery, klass))
            testable = summary["classes"]["SUBSTANTIVE_FAIL"] + summary["classes"]["PASS"]
            self.assertEqual(summary["substantively_testable"], testable)
            self.assertEqual(summary["passes"], summary["classes"]["PASS"])
            self.assertAlmostEqual(summary["testable_fraction"], testable / n)
            self.assertIn(f"{summary['passes']} of {testable} substantively testable", summary["headline"])
            self.assertEqual(sum(r["class"] in ("SUBSTANTIVE_FAIL", "PASS") and r["n_syl"] == r["comparand_n_syl"]
                                 for r in rows), summary["testable_with_same_length_comparand"], battery)
        for r in self.census:
            self.assertTrue(r["deciding_gate"].strip(), r)
            if r["class"] == "MATCH_BUT_GATED":
                self.assertEqual(r["strict_match"], "True", r)
                self.assertTrue(r["failed_gates"], r)
            if r["class"] in {"SUBSTANTIVE_FAIL", "PASS"}:
                self.assertNotEqual(r["comparand"], "", r)

    def test_a_testable_case_against_its_comparand(self):
        """PAPER.md: of 66 cases only five could have passed at all, those whose word has as many syllables as the word
        it is held against. Counted from the lengths in the committed rows, and by the script's own summary of them."""
        spec = importlib.util.spec_from_file_location(
            "r688_test", ROOT / "analysis" / "r688_reading_battery_power_audit.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["r688_test"] = mod
        spec.loader.exec_module(mod)
        rows, could = self.data["census_rows"], {}
        cut = lambda table: [[str(r[k]) for k in ("battery", "candidate", "class", "n_syl", "comparand_n_syl")]
                             for r in table]
        self.assertEqual(cut(rows), cut(self.census))
        for r in rows:
            if r["comparand"]:
                self.assertEqual(r["comparand_length_mismatch"], r["n_syl"] != r["comparand_n_syl"], r["candidate"])
        for battery in DENOMINATORS:
            mine = [r for r in rows if r["battery"] == battery]
            could[battery] = sum(r["class"] in ("SUBSTANTIVE_FAIL", "PASS") and r["n_syl"] == r["comparand_n_syl"]
                                 for r in mine)
            self.assertEqual(mod.census_summary(mine), self.data["census"][battery], battery)
        self.assertEqual(could, {"r508": 4, "r518": 1, "r519": 0})
        self.assertEqual(sum(r["category"] != "CONTROL" for r in rows), 66)

    def test_power_curves(self):
        for battery in DENOMINATORS:
            rows = {int(r["n_syl"]): r for r in self.power if r["battery"] == battery}
            self.assertEqual(sorted(rows), [2, 3, 4, 5, 6], battery)
            for r in rows.values():
                p = float(r["p_pass_as_implemented"])
                self.assertGreaterEqual(p, 0.0)
                self.assertLessEqual(p, 1.0)
        r508_n2 = next(r for r in self.power if r["battery"] == "r508" and r["n_syl"] == "2")
        self.assertEqual(float(r508_n2["p_pass_as_implemented"]), 0.0)
        self.assertIn("length>=3", r508_n2["binding_gates"])
        r519_n2 = next(r for r in self.power if r["battery"] == "r519" and r["n_syl"] == "2")
        self.assertEqual(float(r519_n2["p_pass_as_implemented"]), 0.0)
        self.assertEqual(self.data["verdict"]["power_n2"]["r508"], 0.0)

    def test_verdict_label_allowed_and_consistent_with_rule(self):
        verdict = self.data["verdict"]
        self.assertIn(verdict["label"], ALLOWED_LABELS)
        c1 = sum(1 for f in verdict["testable_fraction"].values() if f < 0.5) >= 2
        c2 = bool(self.data["anchors_failed_task_specified"])
        c3 = verdict["power_n2"]["r508"] == 0.0 and verdict["power_n2"]["r519"] == 0.0
        conds = verdict["conditions"]
        self.assertEqual(conds["C1_testable_fraction_below_half_in_two_batteries"], c1)
        self.assertEqual(conds["C2_any_task_specified_anchor_fails_r508_stack"], c2)
        self.assertEqual(conds["C3_power_zero_at_n2_for_r508_and_r519"], c3)
        if c1 or c2 or c3:
            expected = "NEGATIVE_BATTERIES_UNDERPOWERED_RELABEL_AS_UNTESTED"
        elif all(v >= 0.8 for v in verdict["min_power_n3_to_6"].values()):
            expected = "NEGATIVE_BATTERIES_ADEQUATELY_POWERED"
        else:
            expected = "MIXED"
        self.assertEqual(verdict["label"], expected)

    def test_positive_controls_cover_task_anchors(self):
        r508_rows = {r["anchor"]: r for r in self.controls if r["stack"] == "r508"}
        self.assertTrue(TASK_ANCHORS <= set(r508_rows), set(r508_rows))
        for anchor in TASK_ANCHORS:
            row = r508_rows[anchor]
            self.assertEqual(row["task_specified"], "True")
            self.assertIn(row["verdict_as_implemented"], {"NULL", "SUPPORTED (SPECULATIVE)"})
            if row["verdict_as_implemented"] == "NULL":
                self.assertNotEqual(row["rejecting_gates_as_implemented"], "none")
        failed = {a for a in TASK_ANCHORS if r508_rows[a]["verdict_as_implemented"] == "NULL"}
        self.assertEqual(failed, set(self.data["anchors_failed_task_specified"]))

    def test_kuro_fact_is_reported_not_promoted(self):
        kuro = self.data["r519_kuro"]
        self.assertTrue(kuro["strict_match_ku_lu"])
        self.assertEqual(kuro["rejecting_gate"], "length>=3")
        self.assertIn("UNADJUDICATED", kuro["status"])
        self.assertEqual(self.data["claim_ceiling"],
                         "changes no reading; re-labels evidentiary status of negatives only")

    def test_results_file_carries_verdict_hashes_and_headlines(self):
        self.assertIn(self.data["verdict"]["label"], self.text)
        self.assertIn(self.data["inputs_sha256"]["data/lineara.xyz/inscriptions.json"], self.text)
        for battery in DENOMINATORS:
            self.assertIn(f"CORRECTED HEADLINE ({battery.upper()})", self.text)
            self.assertIn(self.data["census"][battery]["headline"], self.text)


if __name__ == "__main__":
    unittest.main()
