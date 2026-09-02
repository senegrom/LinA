"""Structural checks for the committed R695 outputs (no regeneration)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r695" / "register_subinventory_collapsed.json"
FAM_PATH = ROOT / "reports" / "r695" / "variant_families.tsv"
RESULTS_PATH = ROOT / "analysis" / "r695_register_subinventory_collapsed_results.txt"
ALLOWED = {"REGISTER_SUBINVENTORY_ROBUST", "REGISTER_SUBINVENTORY_NOT_ROBUST", "INDETERMINATE", "UNDERPOWERED"}


class R695Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_verdict_follows_rule(self):
        d = self.data
        self.assertIn(d["verdict"], ALLOWED)
        ps = [d["t1_counts"]["p"], d["t2_presence"]["p"], d["t3_presence_len3to5"]["p"]]
        if d["census"]["libation_families"] < 20:
            self.assertEqual(d["verdict"], "UNDERPOWERED")
        elif all(p < 0.01 for p in ps):
            self.assertEqual(d["verdict"], "REGISTER_SUBINVENTORY_ROBUST")
        elif any(p >= 0.05 for p in ps):
            self.assertEqual(d["verdict"], "REGISTER_SUBINVENTORY_NOT_ROBUST")
        else:
            self.assertEqual(d["verdict"], "INDETERMINATE")

    def test_families_partition_the_types(self):
        d = self.data
        rows = [r.split("\t") for r in FAM_PATH.read_text(encoding="utf-8").splitlines()[1:]]
        lib = [r for r in rows if r[0] == "LIBATION"]
        adm = [r for r in rows if r[0] == "ADMIN"]
        self.assertEqual(len(lib), d["census"]["libation_families"])
        self.assertEqual(len(adm), d["census"]["admin_families"])
        self.assertEqual(sum(int(r[2]) for r in lib), d["census"]["libation_only_types"])
        self.assertEqual(sum(int(r[2]) for r in adm), d["census"]["admin_only_types"])
        for r in rows:
            self.assertEqual(int(r[2]), len(r[3].split()))
            self.assertIn(r[1], r[3].split())

    def test_results_file(self):
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertIn(self.data["input_hashes"]["corpus"], text)


if __name__ == "__main__":
    unittest.main()
