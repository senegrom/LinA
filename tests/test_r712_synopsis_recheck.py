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

    def test_c12_patterns_match_the_literal_line_first(self):
        """R742: both of C12's patterns match first the literal v2 line of R572's header (script line 1076), before
        the lines R572 computes (6c and the v3 SIGNS line), so C12 reads the same numbers on every corpus."""
        import re
        text = (ROOT / "analysis" / "r572_coverage_v3_results.txt").read_text(encoding="utf-8")
        literal = "SIGNS  291 = 120 READ (41.2%) / 86 FUNC / 85 OPAQUE; READ signs carry 85.8% of occ"
        src = (ROOT / "analysis" / "r572_coverage_v3.py").read_text(encoding="utf-8").splitlines()
        self.assertIn(literal, src[1075])
        c12 = next(c for c in self.mod.CLAIMS if c["id"] == "C12")
        computed = min(text.index("6c. PRONOUNCEABILITY"), text.index("v3 SIGNS "))
        for q, (pat, _kind, _tol) in c12["q"].items():
            m = re.search(pat, text, re.M)
            line = text[text.rfind("\n", 0, m.start()) + 1:text.find("\n", m.start())]
            self.assertEqual(line.strip(), literal, q)
            self.assertLess(m.start(), computed, q)

    def test_post_hoc_d6_d7_d8_on_the_committed_results(self):
        """R742's D6, D7 and D8 read the committed (baseline) results files: D6 gives C13's committed figure and its
        identity (residue = core - oo_moved, the core = R559's count), D7's label is UNCHANGED iff the corrected
        order is the observed one, and D8's literal is C12's committed values while its computed share is R572's 6c."""
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            meta = {}
            for s in ("r572_coverage_v3", "r559_formulaicity_index", "r552_survivorship_corrected_economy"):
                d = Path(td) / s / "files" / "analysis"
                d.mkdir(parents=True)
                shutil.copy(ROOT / "analysis" / f"{s}_results.txt", d / f"{s}_results.txt")
                meta[s] = {"baseline_dir": str(Path(td) / s), "current_dir": str(Path(td) / s)}
            ph = self.mod.post_hoc(meta)
        c13 = next(r for r in self.data["rows"] if r["id"] == "C13")["committed"]
        c12 = next(r for r in self.data["rows"] if r["id"] == "C12")["committed"]
        for which in ("baseline", "current"):
            d6, d7, d8 = (ph[k][which] for k in ("D6_residue_own_core", "D7_r552_archive_order", "D8_c12_computed"))
            self.assertEqual((d6["core_tokens"], d6["core_types"], d6["oo_moved"], d6["everything_written"]),
                             (228, 204, 18, 5266))
            self.assertEqual(d6["residue"], d6["core_tokens"] - d6["oo_moved"])
            self.assertEqual(d6["core_tokens_r559"], d6["core_tokens"])
            self.assertEqual((float(d6["residue"]), d6["residue_pct"]), (c13["residue"], c13["residue_pct"]))
            self.assertEqual((d6["printed_residue"], d6["printed_pct"]), (210, 3.99))
            self.assertEqual(d7["label"] == "UNCHANGED", d7["corrected_order"] == d7["observed_order"])
            self.assertEqual((d7["label"], d7["closing"], d7["REST_minus_KH"]), ("UNCHANGED", "UNCHANGED", 107.6))
            self.assertEqual((d8["literal_share"], d8["literal_read_signs_pct"]), (c12["share"], c12["read_signs_pct"]))
            self.assertEqual((d8["share"], d8["signs"], d8["read_signs"], d8["final_line_signs"]),
                             (85.8, 291, 120, 291))
            self.assertIs(d8["criterion_met"], True)                    # C12's criterion (share > 80) on 85.8

    def test_post_hoc_d8_criterion_on_a_planted_current_text(self):
        """D8 on a planted results text for the current half, with another computed share in R572's line 6c: the
        literal that C12's patterns read stays 85.8, the computed share is the planted one, and C12's criterion
        (share > 80) is met at 82.7 and not at 79.9. No committed file exercises that branch."""
        import shutil
        import tempfile
        src = (ROOT / "analysis" / "r572_coverage_v3_results.txt").read_text(encoding="utf-8")
        line = "6c. PRONOUNCEABILITY: v3 READ signs carry 85.8% of sign occurrences"
        self.assertEqual(src.count(line), 1)
        stems = ("r572_coverage_v3", "r559_formulaicity_index", "r552_survivorship_corrected_economy")
        for share, met in ((82.7, True), (79.9, False)):
            with tempfile.TemporaryDirectory() as td:
                meta = {}
                for s in stems:
                    for half in ("baseline", "current"):
                        d = Path(td) / half / s / "files" / "analysis"
                        d.mkdir(parents=True)
                        shutil.copy(ROOT / "analysis" / f"{s}_results.txt", d / f"{s}_results.txt")
                    meta[s] = {"baseline_dir": str(Path(td) / "baseline" / s),
                               "current_dir": str(Path(td) / "current" / s)}
                planted = Path(td) / "current" / stems[0] / "files" / "analysis" / f"{stems[0]}_results.txt"
                planted.write_text(src.replace(line, line.replace("85.8", str(share))), encoding="utf-8")
                d8 = self.mod.post_hoc(meta)["D8_c12_computed"]
            self.assertEqual((d8["current"]["share"], d8["current"]["criterion_met"]), (share, met))
            self.assertEqual((d8["current"]["literal_share"], d8["baseline"]["share"]), (85.8, 85.8))
            self.assertIs(d8["baseline"]["criterion_met"], True)

    def test_post_hoc_d6_on_planted_failing_gates(self):
        """D6 on a planted results text for the current half whose two gate lines fail and print what they got
        ('<<< got'), as R572 prints them on a corpus that is not the baseline: the core, its types and the stream are
        read from what the gates got, not from the baseline's figures before it. With the lines that R572 prints on
        R742's layer (written out here): 250 - 8 = 242 tokens of 2,989 + 1,665 = 4,654, 5.2%, C13's line not met,
        where the printed line has 220 and 4.73%. No committed file exercises that branch."""
        import shutil
        import tempfile
        stems = ("r572_coverage_v3", "r559_formulaicity_index", "r552_survivorship_corrected_economy")
        src = (ROOT / "analysis" / "r572_coverage_v3_results.txt").read_text(encoding="utf-8")
        src559 = (ROOT / "analysis" / "r559_formulaicity_index_results.txt").read_text(encoding="utf-8")
        plant = (
            ("[PASS] r559 stream: lex 3591 / num 1675; repeated n-grams 11",
             "[FAIL] r559 stream: lex 3591 / num 1675; repeated n-grams 11   <<< got 2989/1665/12"),
            ("[PASS] r559 OO = 228 tokens / 204 types; by register 160/32/8/28",
             "[FAIL] r559 OO = 228 tokens / 204 types; by register 160/32/8/28   <<< got 250/222 "
             "{'ADMIN': 165, 'SEALING': 30, 'OTHER': 40, 'LIBATION': 15}"),
            ("-> 18 of the 228 OO tokens are no longer opaque", "-> 8 of the 228 OO tokens are no longer opaque"),
            ("shrinks 228 -> 210 tokens (4.3% -> 3.99% of", "shrinks 228 -> 220 tokens (4.9% -> 4.73% of"))
        planted = src
        for old, new in plant:
            self.assertEqual(planted.count(old), 1, old)
            planted = planted.replace(old, new)
        old559 = "228 tokens (204 types) are simultaneously OPEN"
        self.assertEqual(src559.count(old559), 1)
        with tempfile.TemporaryDirectory() as td:
            meta = {}
            for s in stems:
                for half in ("baseline", "current"):
                    d = Path(td) / half / s / "files" / "analysis"
                    d.mkdir(parents=True)
                    shutil.copy(ROOT / "analysis" / f"{s}_results.txt", d / f"{s}_results.txt")
                meta[s] = {"baseline_dir": str(Path(td) / "baseline" / s), "current_dir": str(Path(td) / "current" / s)}
            cur = Path(td) / "current"
            (cur / stems[0] / "files" / "analysis" / f"{stems[0]}_results.txt").write_text(planted, encoding="utf-8")
            (cur / stems[1] / "files" / "analysis" / f"{stems[1]}_results.txt").write_text(
                src559.replace(old559, "250 tokens (222 types) are simultaneously OPEN"), encoding="utf-8")
            d6 = self.mod.post_hoc(meta)["D6_residue_own_core"]
        self.assertEqual(d6["current"], {
            "core_tokens": 250, "core_types": 222, "core_tokens_r559": 250, "oo_moved": 8,
            "everything_written": 4654, "residue": 242, "residue_pct": 5.2, "criterion_met": False,
            "printed_residue": 220, "printed_pct": 4.73})
        self.assertEqual((d6["baseline"]["core_tokens"], d6["baseline"]["residue"], d6["baseline"]["residue_pct"],
                          d6["baseline"]["criterion_met"]), (228, 210, 3.99, True))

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
