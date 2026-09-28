"""R725: Linear B reference values for R528's phonotactic statistics. The script that ran is the one registered in
eddbb0b; its inputs are unchanged; the observed rates of Linear A and of the full Linear B lexicon are what R528's own
index engine gives (the Monte Carlo nulls are not re-run here); the comparison and the results file follow from the
committed blocks."""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "analysis/r725_lb_reference_phonotactics.py"
REGISTERED_SHA256_LF = "eb6343c3c637550dd00135ce6ff5648c9d9d17b429d211e56a6d8cf1d4e7e5e4"   # as committed in eddbb0b


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _lf_sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


class R725LBReferencePhonotactics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load("r725_test", SCRIPT)
        cls.data = json.loads((ROOT / "reports" / "r725" / "lb_reference_phonotactics.json").read_text(encoding="utf-8"))

    def test_script_is_the_registered_one(self):
        self.assertEqual(_lf_sha(SCRIPT), REGISTERED_SHA256_LF)

    def test_inputs_unchanged(self):
        for rel, digest in self.data["inputs_sha256_lf"].items():
            self.assertEqual(_lf_sha(rel), digest, rel)

    def test_fidelity(self):
        self.assertTrue(all(self.data["fidelity"].values()))
        self.assertEqual((self.data["linear_a"]["types"], self.data["linear_a"]["tokens"]), (763, 1074))

    def test_observed_rates_recomputed(self):
        m = self.mod
        tokens, _, _ = m.R528.load_corpus()
        la_typ = [m.R528.to_word(ws) for ws in sorted({ws for ws, _, _ in tokens})]
        strings, counts, census = m.lb_words()
        self.assertEqual((len(strings), sum(counts.values())), (self.data["lb_types"], self.data["lb_tokens"]))
        self.assertEqual(dict(census), self.data["census_lb"])
        lb_typ = [m.to_word(ws, m.LB_SIGNDEF) for ws in strings]
        for words, block in ((la_typ, self.data["linear_a"]), (lb_typ, self.data["linear_b_full"])):
            rates, npair, _ = m.R528.indices(words)
            for key, _, nulls in m.HEADLINE:
                for label in nulls:
                    self.assertAlmostEqual(block[f"{key}|{label}"]["obs"], rates[key], places=12)
                    self.assertEqual(block[f"{key}|{label}"]["n"], npair[key])

    def test_comparison_and_results_follow_from_blocks(self):
        m = self.mod
        self.assertEqual(m.compare(self.data["linear_a"], self.data["linear_b_draws"]), self.data["comparison"])
        text = (ROOT / "analysis" / "r725_lb_reference_phonotactics_results.txt").read_text(encoding="utf-8")
        self.assertEqual(m.render(self.data), text.replace("\r\n", "\n"))
        self.assertEqual(len(self.data["linear_b_draws"]), self.data["draws_n"])
        for d in self.data["linear_b_draws"]:
            self.assertEqual(d["types"], 763)


if __name__ == "__main__":
    unittest.main()
