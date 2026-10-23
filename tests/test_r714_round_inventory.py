"""R714: the inventory's KEEP / LEGACY / DISCARD split is safe on the current tree. Nothing kept (scripts, tests,
tools) references a script, file or report folder the inventory would remove; every round from R687 on, every round
of R664-R686 and every cited round classed as kept stays; the important-results table carries R712's and R713's
corrections; the recorded input hashes match. The checks read the committed lists, so they hold before and after a
discard runs."""
import csv
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r714"


def _module():
    spec = importlib.util.spec_from_file_location("r714_test", ROOT / "analysis" / "r714_round_inventory.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r714_test"] = mod
    spec.loader.exec_module(mod)
    return mod


def _tsv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))


class R714RoundInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _module()
        cls.data = json.loads((REPORT / "inventory.json").read_text(encoding="utf-8"))
        cls.rows = _tsv(REPORT / "discard_list.tsv")
        cls.current = {r["round"]: r for r in _tsv(REPORT / "current_results.tsv")}
        cls.keep, cls.legacy, cls.discard = (set(cls.data[k]) for k in ("keep", "legacy", "discard"))

    def test_input_hashes_match(self):
        for rel, digest in self.data["input_hashes"].items():
            self.assertEqual(self.mod.text_sha(ROOT / rel), digest, rel)

    def test_tiers_partition_the_scripts_and_the_list_names_them(self):
        self.assertFalse(self.keep & self.legacy or self.keep & self.discard or self.legacy & self.discard)
        self.assertEqual(len(self.keep | self.legacy | self.discard), self.data["scripts"])
        listed = {r["path"].removeprefix("analysis/"): r["tier"] for r in self.rows if r["kind"] == "script"}
        self.assertEqual(set(listed), self.legacy | self.discard)
        for n, tier in listed.items():
            self.assertEqual(tier, "LEGACY" if n in self.legacy else "DISCARD", n)

    def test_current_parallel_and_kept_class_rounds_stay(self):
        cls_ = self.mod.load_classification()
        for n in self.legacy | self.discard:
            r = self.mod.round_of(n)
            self.assertTrue(r is None or r < 664, f"{n}: R664 and later are never listed")
            if r in cls_:
                self.assertNotIn(cls_[r]["class"], self.mod.KEEP_CLASSES, n)
        for r in [self.mod.round_of(x["path"].rstrip("/").split("/")[-1] + "_") for x in self.rows
                  if x["kind"] == "report folder"]:
            self.assertTrue(r is None or r not in cls_ or cls_[r]["class"] not in self.mod.KEEP_CLASSES, r)

    def test_nothing_kept_references_what_would_go(self):
        names = {n: self.mod.round_of(n) for n in self.keep | self.legacy | self.discard}
        gone = {r["path"] for r in self.rows if r["kind"] in ("results", "generated file")}
        files = sorted(set(self.mod.data_files()) | gone)
        refs = self.mod.Refs(names, files, self.mod.generators(names, files))
        removable = self.legacy | self.discard
        folders = {int(r["path"].rstrip("/")[-3:]) for r in self.rows if r["kind"] == "report folder"}
        users = {f"analysis/{n}": ROOT / "analysis" / n for n in sorted(self.keep) if (ROOT / "analysis" / n).exists()}
        for folder in ("tests", "tools"):
            for p in sorted((ROOT / folder).rglob("*.py")):
                users[p.relative_to(ROOT).as_posix()] = p
        for rel in self.mod.SELF:
            users.pop(rel, None)
        self.assertGreater(len(users), 250)
        for user, p in users.items():
            own = p.name if user.startswith("analysis/") else None
            scr, reps, fil = refs(p.read_text(encoding="utf-8", errors="replace"), own)
            self.assertFalse(scr & removable, (user, sorted(scr & removable)))
            self.assertFalse(fil & gone, (user, sorted(fil & gone)))
            self.assertFalse(reps & folders, (user, sorted(reps & folders)))

    def test_generators_name_their_outputs(self):
        for table in (self.mod.GENERATED_DIRS, self.mod.LEGACY_ARTEFACTS):
            for artefact, gens in table.items():
                key = artefact.rstrip("/").split("/")[-1]
                for g in gens:
                    p = ROOT / "analysis" / g
                    if p.exists():
                        self.assertIn(key, p.read_text(encoding="utf-8", errors="replace"), g)

    def test_write_probe_tells_the_repository_root_from_a_subfolder(self):
        self.assertTrue(self.mod.at_top('Path("/srv/LinA/FINDINGS.md")', "FINDINGS.md"))
        self.assertTrue(self.mod.at_top('ROOT / "CLEAN_CORE.md"', "CLEAN_CORE.md"))
        self.assertFalse(self.mod.at_top('INDEX_DIR / "README.md"', "README.md"))
        if (ROOT / "analysis" / "update_findings.py").exists():
            self.assertIn("update_findings.py", self.data["hazards"])
        self.assertNotIn("corpus_index.py", self.data["hazards"])

    def test_important_results_carry_r712_and_r713(self):
        for rnd in self.data["downgraded"]:
            if rnd in self.current:
                self.assertEqual(self.current[rnd]["class"], "QUALIFIED", rnd)
                self.assertTrue(self.current[rnd]["corrected_by_r712_r713"], rnd)
        fixes = self.mod.corrections()
        r712 = json.loads(self.mod.R712_JSON.read_text(encoding="utf-8"))
        for row in r712["rows"]:
            if row["status"] != "HOLDS":
                texts = [t for t, _ in fixes[self.mod.round_of(row["source"] + ".py")]]
                self.assertTrue(any(f"R712 {row['id']} " in t for t in texts), row["id"])
        r713 = json.loads(self.mod.R713_JSON.read_text(encoding="utf-8"))
        x2 = r713["X2"]
        self.assertIn(f"{x2['baseline']['libation_total']:.0f} -> {x2['current']['libation_total']:.0f}",
                      self.current["R476"]["corrected_by_r712_r713"])
        self.assertIn("R713 X1", self.current["R433"]["corrected_by_r712_r713"])
        self.assertEqual(self.current["R433"]["class"], "QUALIFIED")
        for cid in [t["id"] for t in r713["text_corrections"]] + ["X1", "X2", "X3"]:
            self.assertIn(cid, self.mod.R713_TARGETS, cid)

    def test_corrections_tolerate_a_run_fail_row_without_current_values(self):
        """R732: a source that crashes on the current corpus leaves its R712 row with no current values (R712's C28:
        R564 on TY 2's separated *309 logograms). corrections() still classes the round as downgraded, and a moved
        row's values are read as before (a synthetic R712 report; R713's is the committed one)."""
        import tempfile
        r712 = json.loads(self.mod.R712_JSON.read_text(encoding="utf-8"))
        rows = [{"id": "C98", "source": "r998_synthetic", "status": "RUN_FAIL",
                 "why": "the current-corpus run failed or a quantity is missing", "committed": {"label": "X"},
                 "current": None},
                {"id": "C99", "source": "r999_synthetic", "status": "HOLDS_MOVED",
                 "why": "moved beyond tolerance: ['q']", "committed": {"q": 1.0, "r": 3.0}, "current": {"q": 2.0, "r": 3.0}}]
        real = self.mod.R712_JSON
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "synopsis_recheck.json"
            path.write_text(json.dumps({"rows": rows, "post_hoc": r712["post_hoc"]}), encoding="utf-8")
            self.mod.R712_JSON = path
            try:
                fixes = self.mod.corrections()
            finally:
                self.mod.R712_JSON = real
        self.assertEqual(fixes[998], [("R712 C98 cannot run on the current corpus", True)])
        self.assertEqual(fixes[999], [("R712 C99 holds; on the current corpus q 1.0 -> 2.0", False)])

    def test_d4_diagnostic_when_r564_does_not_run(self):
        """R732: R564 crashes on the current corpus, so R712's D4 records no current verdict; the text says so instead
        of printing None."""
        d = {"entries_with_glyph_damage": 7, "entries_on_TY2": 9, "current_verdict": None}
        self.assertEqual(self.mod.diagnostic("D4_r564", d),
                         "7 of 9 TY2 entries carry glyph damage; on the current corpus R564 does not run (R712 D4)")


if __name__ == "__main__":
    unittest.main()
