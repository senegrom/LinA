"""R712: the claim table's patterns read the committed results files, the committed rows follow the verdict rule,
the rows describe the committed inputs, and the sandbox leaves the repository untouched. The sandbox runs themselves
are not repeated here (they take about an hour); running the round with unchanged inputs carries them forward."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r712" / "synopsis_recheck.json"
TSV_PATH = ROOT / "reports" / "r712" / "claims.tsv"
NULLS = ROOT / "reports" / "r712" / "null_controls.tsv"
RESULTS = ROOT / "analysis" / "r712_synopsis_recheck_results.txt"


def _module():
    spec = importlib.util.spec_from_file_location("r712_test", ROOT / "analysis" / "r712_synopsis_recheck.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r712_test"] = mod
    spec.loader.exec_module(mod)
    return mod


class R712SynopsisRecheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _module()
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_patterns_read_every_committed_results_file(self):
        for c in self.mod.CLAIMS:
            text = (ROOT / "analysis" / f"{c['source']}_results.txt").read_text(encoding="utf-8", errors="replace")
            vals = self.mod.values(c, text)
            self.assertFalse([k for k, v in vals.items() if v is None], c["id"])
            crit = eval(c["criterion"], {"__builtins__": {}, "abs": abs, "min": min, "max": max}, dict(vals))  # noqa: S307
            self.assertTrue(crit, f"{c['id']}: the criterion must hold on the committed values")

    def test_quote_check(self):
        self.assertTrue(self.mod.quote_ok(61.54, "61.5"))
        self.assertFalse(self.mod.quote_ok(61.6, "61.5"))
        self.assertTrue(self.mod.quote_ok(45.7, "~46"))
        self.assertFalse(self.mod.quote_ok(42.3, "~48"))

    def test_verdict_follows_the_rule(self):
        rows = self.data["rows"]
        self.assertEqual([r["id"] for r in rows], [c["id"] for c in self.mod.CLAIMS])
        fails = [r["id"] for r in rows if r["status"] == "FAILS"]
        unver = [r["id"] for r in rows if r["status"] in ("NOT_REPRODUCED", "RUN_FAIL")]
        expect = "SYNOPSIS_REVISED" if fails else "SYNOPSIS_UNVERIFIED_IN_PART" if unver else "SYNOPSIS_HOLDS"
        self.assertEqual(self.data["verdict"], expect)
        self.assertEqual((self.data["fails"], self.data["unverified"]), (fails, unver))
        self.assertEqual(self.data["stale_text"], [r["id"] for r in rows if r["stale_text"]])

    def test_rows_describe_the_committed_inputs(self):
        self.assertEqual(self.data["fingerprint"], self.mod.fingerprint())
        self.assertEqual(self.data["input_hashes"]["current"], self.mod.sha256(self.mod.CURRENT))

    def test_post_hoc_block_and_tables(self):
        d1 = self.data["post_hoc"]["D1_coverage_actual_denominators"]
        for key in ("types", "tokens"):
            c = d1[key]
            self.assertEqual(c["read"] + c["function"] + c["opaque"], c["total"])
        self.assertEqual(len(TSV_PATH.read_text(encoding="utf-8").strip().split("\n")) - 1, len(self.mod.CLAIMS))
        header = NULLS.read_text(encoding="utf-8").split("\n")[0].split("\t")
        self.assertEqual(header, ["claim", "source_rounds", "control_status", "evidence", "proposed_wording"])
        self.assertNotIn("[run]", RESULTS.read_text(encoding="utf-8"))

    def test_sandbox_redirects_reads_and_writes(self):
        """A tiny script run in the sandbox reads the baseline path but gets the corpus under test, and its write
        inside the repository lands in the sandbox folder."""
        import os
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            fake = td / "corpus.json"
            fake.write_text('{"X": 1}', encoding="utf-8")
            script = td / "probe.py"
            target = ROOT / "analysis" / "__r712_sandbox_probe_results.txt"
            script.write_text(
                "import json\n"
                f"d = json.load(open(r'{self.mod.BASELINE}', encoding='utf-8'))\n"
                f"open(r'{target}', 'w', encoding='utf-8').write(str(sorted(d)))\n", encoding="utf-8")
            out = td / "run"
            out.mkdir()
            subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "analysis" / "r712_synopsis_recheck.py"),
                            "--sandbox", str(script), str(fake), str(out)], check=True, cwd=str(ROOT),
                           env=dict(os.environ, PYTHONHASHSEED="0"))
            self.assertFalse(target.exists(), "the sandbox wrote into the repository")
            man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            self.assertIsNone(man["error"])
            written = Path(man["written"]["analysis/__r712_sandbox_probe_results.txt"])
            self.assertEqual(written.read_text(encoding="utf-8"), "['X']")


if __name__ == "__main__":
    unittest.main()
