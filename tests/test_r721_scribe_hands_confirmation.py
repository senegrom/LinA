"""R721: R720's silhouette lead on documents R720 never saw. The script that ran is the one registered in 028199e
before its data existed; the observed statistic reproduces from the committed similarity table; the verdict follows
the registered rule."""
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTERED = "028199e"
SCRIPT = "analysis/r721_scribe_hands_confirmation.py"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R721ScribeHandsConfirmation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r721_test", SCRIPT)
        cls.r720 = cls.mod._r720()
        cls.data = json.loads(cls.mod.OUT_JSON.read_text(encoding="utf-8"))
        cls.sim = json.loads(cls.mod.SIM_JSON.read_text(encoding="utf-8"))

    def test_script_is_the_registered_one(self):
        registered = subprocess.run(["git", "-C", str(ROOT), "show", f"{REGISTERED}:{SCRIPT}"],
                                    capture_output=True, check=True).stdout.replace(b"\r\n", b"\n")
        self.assertEqual((ROOT / SCRIPT).read_bytes().replace(b"\r\n", b"\n"), registered)

    def test_primary_statistic_reproduces(self):
        info = self.sim["info"]
        labels = self.r720.tablet_labels(info)
        pos, neg = self.r720.t1_sets(info, self.mod.held_out_pairs(self.sim, "sim_iou"), labels)
        self.assertAlmostEqual(self.r720.auc(pos, neg), self.data["primary"]["auc"], places=12)
        self.assertEqual((len(pos), len(neg)), (self.data["primary"]["n_same"], self.data["primary"]["n_diff"]))

    def test_held_out_documents_were_not_in_r720(self):
        r720_docs = set(json.loads((ROOT / "reports" / "r720" / "scribe_doc_similarity.json")
                                   .read_text(encoding="utf-8"))["docs"])
        self.assertFalse(set(self.data["held_out_docs"]) & r720_docs)
        self.assertEqual(len(self.data["held_out_docs"]), 70)

    def test_verdict_follows_the_rule(self):
        p = self.data["primary"]["p"]
        self.assertEqual(self.data["verdict"], "CONFIRMED" if p < self.mod.ALPHA else "NOT_CONFIRMED")
        self.assertEqual(self.data["verdict"], "NOT_CONFIRMED")


if __name__ == "__main__":
    unittest.main()
