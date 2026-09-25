"""R713: every text correction quotes its source, the re-run conclusions follow from the recorded numbers, and the
rows describe the committed inputs. The sandbox re-runs are not repeated here; running the round with unchanged
inputs carries them forward."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r713" / "inventory_corrections.json"
RESULTS = ROOT / "analysis" / "r713_inventory_corrections_results.txt"


def _module():
    spec = importlib.util.spec_from_file_location("r713_test", ROOT / "analysis" / "r713_inventory_corrections.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r713_test"] = mod
    spec.loader.exec_module(mod)
    return mod


class R713InventoryCorrections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _module()
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_every_text_correction_quotes_its_source(self):
        ids = [t["id"] for t in self.data["text_corrections"]]
        self.assertEqual(ids, [t[0] for t in self.mod.TEXT])
        for tid, _, rel, pat, _ in self.mod.TEXT:
            self.assertIsNotNone(self.mod.quote(rel, pat), tid)

    def test_r433_retraction_follows_from_the_reruns(self):
        x1 = self.data["X1"]
        lifts0 = [x1["w_findspot_0"][s]["lift"] for s in self.mod.SEEDS]
        self.assertTrue(all(v is not None for v in lifts0))
        self.assertEqual(self.data["X1_retract_1_87x"], max(lifts0) < 1.2)
        self.assertIn(x1["committed"]["lift"], [x1["as_committed"][s]["lift"] for s in self.mod.SEEDS])

    def test_zakros_reruns_recorded(self):
        self.assertIsNotNone(self.data["X2"]["current"]["zakros"])
        self.assertIsNotNone(self.data["X3"]["baseline"]["cult_head"])
        self.assertIsNotNone(self.data["X3"]["current"]["cult_head"])

    def test_rows_describe_the_committed_inputs(self):
        self.assertEqual(self.data["fingerprint"], self.mod.fingerprint())
        self.assertTrue(self.data["post_hoc"])
        self.assertIn("post hoc", RESULTS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
