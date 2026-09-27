"""R720: scribal hands from SigLA's sign drawings. The observed statistics reproduce from the committed similarity
table, and the registered verdict follows its rule (the permutation p-values are taken from the report)."""
import importlib.util
import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R720ScribeHands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r720_test", "analysis/r720_scribe_hands.py")
        cls.data = json.loads((ROOT / "reports" / "r720" / "scribe_hands.json").read_text(encoding="utf-8"))
        _, cls.info, cls.pairs = cls.mod.load("sim", cls.mod.MIN_SHARED)
        cls.labels = cls.mod.tablet_labels(cls.info)

    def test_observed_statistics_reproduce(self):
        pos, neg = self.mod.t1_sets(self.info, self.pairs, self.labels)
        self.assertAlmostEqual(self.mod.auc(pos, neg), self.data["t1"]["auc"], places=12)
        self.assertEqual((len(pos), len(neg)), (self.data["t1"]["n_same"], self.data["t1"]["n_diff"]))
        _, _, pairs_iou = self.mod.load("sim_iou", self.mod.MIN_SHARED)
        pos, neg = self.mod.t1_sets(self.info, pairs_iou, self.labels)
        self.assertAlmostEqual(self.mod.auc(pos, neg), self.data["secondary"]["t1_iou"]["auc"], places=12)

    def test_auc_is_a_probability_of_ordering(self):
        self.assertEqual(self.mod.auc([2.0, 3.0], [1.0]), 1.0)
        self.assertEqual(self.mod.auc([1.0], [1.0]), 0.5)
        self.assertEqual(self.mod.auc([0.0], [1.0, 2.0]), 0.0)

    def test_verdict_follows_the_rule(self):
        d = self.data
        expected = ("CONTROL_FAILS" if not d["t0"]["passes"] else
                    "HANDS_DETECTED" if d["t1"]["p"] < d["alpha"] else "HANDS_NOT_DETECTED")
        self.assertEqual(d["verdict"], expected)
        self.assertEqual(d["t0"]["passes"], d["t0"]["ci95"][0] > 0.5)
        self.assertEqual(d["verdict"], "CONTROL_FAILS")

    def test_similarity_table_is_consistent(self):
        s = json.loads((ROOT / "reports" / "r720" / "scribe_doc_similarity.json").read_text(encoding="utf-8"))
        n = len(s["docs"])
        self.assertEqual(n, 103)
        for key in ("sim", "sim_iou", "shared"):
            self.assertEqual(len(s[key]), n)
            self.assertTrue(all(s[key][i][j] == s[key][j][i] for i in range(n) for j in range(n)))


if __name__ == "__main__":
    unittest.main()
