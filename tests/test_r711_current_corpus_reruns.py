"""R711: the committed re-run rows match the pre-registered design, the verdict follows mechanically from the rows,
and the fingerprint still matches the inputs (so the rows describe the committed code and data). The re-runs
themselves are not repeated here (they take hours); running the round with unchanged inputs carries them forward."""
import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "reports" / "r711" / "current_corpus_reruns.json"
TSV_PATH = ROOT / "reports" / "r711" / "reruns.tsv"
RESULTS_PATH = ROOT / "analysis" / "r711_current_corpus_reruns_results.txt"


def _module():
    spec = importlib.util.spec_from_file_location("r711_test", ROOT / "analysis" / "r711_current_corpus_reruns.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r711_test"] = mod
    spec.loader.exec_module(mod)
    return mod


class R711Reruns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _module()
        cls.data = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    def test_design_is_the_preregistered_one(self):
        self.assertEqual(self.data["rounds"], [r for r, _ in self.mod.r709.RERUN_ROUNDS])
        self.assertEqual(len(self.data["rounds"]), 17)
        self.assertEqual(self.data["hash_dependent"], ["r692", "r693", "r697", "r701", "r704", "r705", "r706"])
        audit = json.loads((ROOT / "reports" / "r709" / "plate_collation_errata.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(audit["hash_order_audit"]), self.data["hash_dependent"])
        for row in self.data["rows"]:
            expect = [0, 1, 2] if row["round"] in self.data["hash_dependent"] else [0]
            self.assertEqual(row["seeds"], expect, row["round"])
            self.assertEqual(len(row["labels_baseline"]), len(expect))
            self.assertEqual(len(row["labels_current"]), len(expect))

    def test_verdict_follows_the_rule(self):
        rows = self.data["rows"]
        repro = [r["round"] for r in rows if not r["reproduced"]]
        fail = [r["round"] for r in rows if r["run_fail"]]
        changed = [r["round"] for r in rows if r["labels_changed_on_seeds"]]
        for r in rows:
            if not r["run_fail"]:
                moved = [s for s, a, b in zip(r["seeds"], r["labels_baseline"], r["labels_current"]) if a != b]
                self.assertEqual(moved, r["labels_changed_on_seeds"], r["round"])
        expect = ("REPRODUCTION_FAIL" if repro else "CURRENT_CORPUS_RUN_FAIL" if fail else
                  "CURRENT_CORPUS_VERDICTS_CHANGED" if changed else "CURRENT_CORPUS_VERDICTS_UNCHANGED")
        self.assertEqual(self.data["verdict"], expect)
        self.assertEqual((self.data["reproduction_failures"], self.data["run_failures"], self.data["changed"]),
                         (repro, fail, changed))

    def test_the_first_of_two_values_is_the_baselines(self):
        """A moved value is written [path, baseline, current], and the paper takes the last: the first has to be the one
        that the round itself committed."""
        seen = 0
        for row in self.data["rows"]:
            if row["round"] in self.data["hash_dependent"] or row["run_fail"]:
                continue
            committed = json.loads(self.mod.r709.committed_json_path(row["round"]).read_text(encoding="utf-8"))
            for path, baseline, current in row["moved_p_or_power"]:
                x = committed
                for key in path[1:].split("."):
                    x = x[key]
                self.assertEqual(x, baseline, (row["round"], path))
                self.assertNotEqual(baseline, current, (row["round"], path))
                seen += 1
        self.assertGreater(seen, 40)

    def test_the_table_of_moved_values_by_hand(self):
        """Made-up runs that give what is committed, but for one value of R690 on the current corpus."""
        mod, done = self.mod, {}
        for rnd in mod.ROUNDS:
            result = json.loads(mod.r709.committed_json_path(rnd).read_text(encoding="utf-8"))
            for s in mod.seeds_of(rnd):
                done[rnd, "raw", s] = done[rnd, "cur", s] = {"result": result, "labels": mod.r709.labels_of(result)}
        path, baseline, current = next(r for r in self.data["rows"] if r["round"] == "r690")["moved_p_or_power"][0]
        other = copy.deepcopy(done["r690", "cur", 0])
        *way, last = path[1:].split(".")
        x = other["result"]
        for key in way:
            x = x[key]
        x[last] = current
        done["r690", "cur", 0] = other
        rows = {r["round"]: r for r in mod.build_rows(done)}
        self.assertEqual({k: r["moved_p_or_power"] for k, r in rows.items() if r["moved_p_or_power"]},
                         {"r690": [[path, baseline, current]]})
        self.assertTrue(all(r["reproduced"] and not r["labels_changed_on_seeds"] for r in rows.values()))

    def test_post_hoc_diagnostic_only_after_the_r703_failure(self):
        diag = self.data["post_hoc_r703"]
        self.assertEqual(diag is not None, "r703" in self.data["run_failures"])
        if diag:
            self.assertNotIn("error", diag)
            self.assertEqual(len(diag["pk_pairs"]), 6)
            self.assertEqual(diag["labels_equal"], diag["labels_current"] == diag["labels_baseline"])
            current = json.loads(self.mod.CURRENT.read_text(encoding="utf-8"))
            # words PK Za 11 joins across a corner: since R730 (step G2) A | SA-SA-RA-ME, since R731 (step G3)
            # A-DI-KI-TE-TE with RE across faces a-b
            joined = {"SA-SA-RA-ME": "A-SA-SA-RA-ME", "A-DI-KI-TE-TE": "A-DI-KI-TE-TE-[?]-[?]-RE"}
            for p in diag["pk_pairs"]:  # the stand-in found every aligned word by its legible signs
                if p["current_PKZa11"] is None:
                    self.assertIn(p["PKZa11"], joined)
                    self.assertIn(joined[p["PKZa11"]], current["PKZa11"]["transliteratedWords"])
                else:
                    self.assertEqual(self.mod.legible(p["current_PKZa11"]), p["PKZa11"])
                self.assertEqual(self.mod.legible(p["current_PKZa12"]), p["PKZa12"])
        self.assertEqual(self.mod.legible("]A-[?]-NE"), "A-NE")
        self.assertEqual(self.mod.damage_sites("A-DI-KI-TE-TE["), ["right"])

    def test_rows_describe_the_committed_inputs(self):
        self.assertEqual(self.data["fingerprint"], self.mod.fingerprint())
        self.assertEqual(self.data["input_hashes"]["current"], self.mod.sha256(self.mod.CURRENT))
        self.assertEqual(self.data["input_hashes"]["baseline"], self.mod.sha256(self.mod.BASELINE))

    def test_tsv_and_transcript(self):
        rows = TSV_PATH.read_text(encoding="utf-8").strip().split("\n")
        self.assertEqual(len(rows) - 1, 17)
        text = RESULTS_PATH.read_text(encoding="utf-8")
        self.assertIn(self.data["verdict"], text)
        self.assertNotIn("[job]", text)  # progress lines stay out of the committed transcript


if __name__ == "__main__":
    unittest.main()
