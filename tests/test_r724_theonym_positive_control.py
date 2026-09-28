"""R724: R518's theonym test, positive-controlled. The script that ran is the one registered in 668d0dd; re-running it
(outputs redirected) reproduces the committed report and results; each comparand is R718's spelling of its Classical
form; the verdict follows the registered rule."""
import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "analysis/r724_theonym_positive_control.py"
REGISTERED_SHA256_LF = "3181b41fb2d36023caa66bf88759b8f25fdd73be83ee3d0a15d4f4fd704775bd"   # as committed in 668d0dd


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class R724TheonymPositiveControl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "reports" / "r724" / "theonym_positive_control.json").read_text(encoding="utf-8"))
        cls.results = (ROOT / "analysis" / "r724_theonym_positive_control_results.txt").read_text(encoding="utf-8")

    def test_script_is_the_registered_one(self):
        raw = (ROOT / SCRIPT).read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(hashlib.sha256(raw).hexdigest(), REGISTERED_SHA256_LF)

    def test_inputs_unchanged(self):
        for rel, digest in self.data["inputs_sha256_lf"].items():
            raw = (ROOT / rel).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(hashlib.sha256(raw).hexdigest(), digest, rel)

    def test_rerun_reproduces_report(self):
        mod = _load("r724_test", SCRIPT)
        with tempfile.TemporaryDirectory() as tmp:
            mod.OUT_DIR = Path(tmp)
            mod.OUT_JSON = Path(tmp) / "report.json"
            mod.OUT_RESULTS = Path(tmp) / "results.txt"
            mod.main()
            self.assertEqual(json.loads(mod.OUT_JSON.read_text(encoding="utf-8")), self.data)
            self.assertEqual(mod.OUT_RESULTS.read_text(encoding="utf-8"), self.results.replace("\r\n", "\n"))

    def test_comparands_follow_r718_rule(self):
        r718 = _load("r724_test_r718", "analysis/r718_affiliation_null_controls.py")
        for row in self.data["controls"]:
            self.assertEqual(row["comparand"], r718.lb_spelling(row["classical"]).lower(), row["token"])

    def test_verdict_rule(self):
        rows = self.data["controls"]
        self.assertTrue(self.data["fidelity"]["results_file_reproduced"])
        self.assertEqual(len(rows), 9)
        passed = sum(r["outcome"] == "PASS" for r in rows)
        self.assertEqual(self.data["passed"], passed)
        self.assertAlmostEqual(self.data["power"], passed / len(rows))
        self.assertEqual(self.data["verdict"], "POWERED" if passed / len(rows) >= 0.8 else "UNPOWERED")
        for r in rows:
            self.assertEqual(r["outcome"] == "PASS", not r["failed_gates"], r["token"])


if __name__ == "__main__":
    unittest.main()
