"""Structural checks for the committed R702 outputs (no regeneration)."""
import csv
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r702" / "zakros_mistag_correction.json"
TSV_PATH = ROOT / "reports" / "r702" / "register_changes.tsv"
RESULTS_PATH = ROOT / "analysis" / "r702_zakros_mistag_correction_results.txt"
ALLOWED = {"CORRECTED_VERDICTS_UNCHANGED", "CORRECTED_VERDICTS_CHANGED", "REPRODUCTION_FAIL"}


def r692_label(p, n_ok):
    if not n_ok:
        return "UNDERPOWERED"
    return "DETECTED" if p < 0.01 else "NOT_DETECTED"


def r695_label(res):
    ps = [res["t1_counts"]["p"], res["t2_presence"]["p"], res["t3_presence_len3to5"]["p"]]
    if res["census"]["libation_families"] < 20:
        return "UNDERPOWERED"
    if all(p < 0.01 for p in ps):
        return "REGISTER_SUBINVENTORY_ROBUST"
    if any(p >= 0.05 for p in ps):
        return "REGISTER_SUBINVENTORY_NOT_ROBUST"
    return "INDETERMINATE"


class R702Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_published_numbers_reproduced_before_correcting(self):
        self.assertTrue(self.data["reproduction"]["ok"], self.data["reproduction"]["mismatches"])
        self.assertEqual(self.data["reproduction"]["mismatches"], [])

    def test_labels_follow_the_original_rules(self):
        for side, key in (("raw", "labels_raw"), ("corrected", "labels_corrected")):
            res, lab = self.data[side], self.data[key]
            q2, q5 = res["q2"], res["q5"]
            self.assertEqual(lab["R692_Q2_ordering_initial_sign"], r692_label(q2["same_initial_sign"]["p"], q2["tablets"] >= 30))
            self.assertEqual(lab["R692_Q2_ordering_initial_series"], r692_label(q2["same_initial_series"]["p"], q2["tablets"] >= 30))
            self.assertEqual(lab["R692_Q5_register_subinventory"], r692_label(q5["p"], q5["libation_only_types"] >= 25))
            self.assertEqual(lab["R695_verdict"], r695_label(res["r695"]))

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        changed = [k for k in d["labels_raw"] if d["labels_raw"][k] != d["labels_corrected"][k]]
        self.assertEqual(changed, d["changed"])
        if not d["reproduction"]["ok"]:
            self.assertEqual(d["verdict"], "REPRODUCTION_FAIL")
        elif changed:
            self.assertEqual(d["verdict"], "CORRECTED_VERDICTS_CHANGED")
        else:
            self.assertEqual(d["verdict"], "CORRECTED_VERDICTS_UNCHANGED")

    def test_zakros_tablets_leave_the_libation_register(self):
        with TSV_PATH.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        za = [r for r in rows if re.fullmatch(r"ZA\d+[a-z]?", r["id"])]
        self.assertGreaterEqual(len(za), 40)
        for r in za:
            self.assertEqual(r["support_raw"], "Stone vessel", r["id"])
            self.assertEqual(r["support_corrected"], "Tablet", r["id"])
            self.assertEqual(r["register_raw"], "LIBATION", r["id"])
            self.assertEqual(r["register_corrected"], "ADMIN", r["id"])
        self.assertEqual(self.data["register_transitions"].get("LIBATION->ADMIN"), len(za))

    def test_results_file(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)
        self.assertIn("supersede", text.lower())


if __name__ == "__main__":
    unittest.main()
