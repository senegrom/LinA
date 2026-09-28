"""R726: Linear B reference values for R538's orthographic standardisation. The script that ran is the one registered in
768cfd9; its inputs are unchanged; R538 executed as R726 executes it reproduces its committed results and the Linear A
statistics in the report (in a fresh interpreter under PYTHONHASHSEED=0, as the round runs); the comparison and the
results file follow from the committed runs; the damage adapter behaves as documented. The Linear B source is a local
research copy, so its runs are not repeated here."""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "analysis/r726_lb_reference_orthography.py"
REGISTERED_SHA256_LF = "7e0fe47ad6e567be68c2199486b99b5272eaf8ecd9de0226b5df430566fda0d3"   # as committed in 768cfd9
LACUNA = "\U0001076B"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _lf_sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


class R726LBReferenceOrthography(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r726_test", SCRIPT)
        cls.data = json.loads((ROOT / "reports" / "r726" / "lb_reference_orthography.json").read_text(encoding="utf-8"))

    def test_script_is_the_registered_one(self):
        self.assertEqual(_lf_sha(SCRIPT), REGISTERED_SHA256_LF)

    def test_inputs_unchanged(self):
        for rel, digest in self.data["inputs_sha256_lf"].items():
            self.assertEqual(_lf_sha(rel), digest, rel)

    def test_linear_a_side_reproduces(self):
        code = ("import importlib.util, json, sys\n"
                f"spec = importlib.util.spec_from_file_location('r726', r'{(ROOT / SCRIPT).as_posix()}')\n"
                "m = importlib.util.module_from_spec(spec); sys.modules['r726'] = m; spec.loader.exec_module(m)\n"
                "ns, text = m.run_r538(None)\n"
                "committed = m.R538_RESULTS.read_text(encoding='utf-8').splitlines()\n"
                "ok = sorted(text.splitlines()) == sorted(committed)\n"
                "sys.stdout.write('JSON' + json.dumps({'ok': ok, 'la': m.statistics(ns)}))\n")
        env = dict(os.environ, PYTHONHASHSEED="0")
        out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stderr[-2000:])
        payload = json.loads(out.stdout.split("JSON", 1)[1])
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["la"], self.data["linear_a"])

    def test_comparison_and_results_follow_from_runs(self):
        m = self.mod
        self.assertEqual(m.compare(self.data["linear_a"], self.data["linear_b_draws"]), self.data["comparison"])
        text = (ROOT / "analysis" / "r726_lb_reference_orthography_results.txt").read_text(encoding="utf-8")
        self.assertEqual(m.render(self.data), text.replace("\r\n", "\n"))
        self.assertEqual(len(self.data["linear_b_draws"]), self.data["draws_n"])
        for d in self.data["linear_b_draws"]:
            self.assertGreaterEqual(d["multisign_tokens"], self.data["la_multisign_tokens"])

    def test_adapter(self):
        c = self.mod.convert
        self.assertEqual(c("["), LACUNA)
        self.assertEqual(c("mut."), LACUNA)
        self.assertEqual(c("ko-no-"), "KO-NO" + LACUNA)
        self.assertTrue(c("a-•-ro").endswith(LACUNA))
        self.assertEqual(c("pa-ro"), "PA-RO")
        self.assertEqual(c("\r"), "\n")
        self.assertEqual(c("12"), "12")

    def test_no_linear_b_text_in_report(self):
        blob = json.dumps(self.data)
        for word in ("PA-RO", "pa-ro", "KO-WO", "E-KE", "O-NA-TO"):
            self.assertNotIn(word, blob)


if __name__ == "__main__":
    unittest.main()
