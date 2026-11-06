"""R714: the inventory's KEEP / LEGACY / DISCARD split is safe on the current tree. Nothing kept (scripts, tests,
tools) references a script, file or report folder the inventory would remove; every round from R687 on, every round
of R664-R686 and every cited round classed as kept stays; the important-results table carries R712's and R713's
corrections; the recorded input hashes match. The checks read the committed lists, so they hold before and after a
discard runs.
Since 2026-10-26 (the user's decision): R525's downgrade (R712's C22 FAILS) is marked as a notation artefact, citing
R733. The mark is on R525 only; its values are R733's report's; its note says what the artefact is and that R712's
FAILS row stays a true record; R712's FAILS text and the downgrade stay, so R525 stays QUALIFIED and no class or count
moves; a refresh on scratch copies writes the mark in all three outputs (the correction text in current_results.tsv;
the 'CURRENT -> QUALIFIED' line with a MARKED line and R525's line in the HIGH list, in the results file's tail;
inventory.json's downgrades_marked) and moves nothing else; a report that is missing, not the registered run or not
NOTATION_ARTEFACT, or an R712 row whose status and labels are not those of the row R733 examined, is refused before
anything is written. The committed outputs carry the mark once R734's adoption has regenerated them."""
import contextlib
import csv
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r714"
R733_REPORT = ROOT / "reports" / "r733" / "notation_retest.json"
# the refreshes that wrote R714's outputs before the marks existed (R716's default name, then R728-R732)
BEFORE_MARKS = ("r716", "r728", "r729", "r730", "r731", "r732")
# the note R714 writes for R525 on R733's committed report (the decision's "L: HOLDS; LB: FAILS; C22 fragile per A2")
NOTE_R525 = ("the downgrade is marked as a notation artefact (the user's decision of 2026-10-26): R525's committed parser "
             "does not read R732's notation, and R712's FAILS row stays a true record of what that code reads; citing "
             "R733's registered verdict NOTATION_ARTEFACT: parser L ([?] read as damage, QI read as OVIS; label "
             "NOTATION_ARTEFACT) C22 HOLDS on R731's and R732's layers; sensitivity LB (no weight in the verdict; label "
             "FAILS_UNDER_NOTATION) C22 FAILS on R731's and R732's layers; for H2 and H4 the two layers are one "
             "computation under L and LB (G9), so their agreement is not a replication; C22 fragile (A2 under L: 23 of "
             "H2's 47 and 9 of H4's 13 single-tablet removals give another decided label)")
# how the 'CURRENT -> QUALIFIED' line and the HIGH list name R525's mark
TAG_R525 = " (marked as a notation artefact, citing R733)"


def _module():
    spec = importlib.util.spec_from_file_location("r714_test", ROOT / "analysis" / "r714_round_inventory.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r714_test"] = mod
    spec.loader.exec_module(mod)
    return mod


def _tsv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))


@contextlib.contextmanager
def _patched(mod, **attrs):
    """Set module attributes for the block and restore them after it."""
    real = {k: getattr(mod, k) for k in attrs}
    for k, v in attrs.items():
        setattr(mod, k, v)
    try:
        yield
    finally:
        for k, v in real.items():
            setattr(mod, k, v)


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

    # ------------------------------------------------------------- the marks (the user's decision of 2026-10-26)

    def _scratch_outputs(self, td: Path) -> dict:
        """Copies of the three outputs a refresh rewrites, in `td`, keyed by the module attribute that names each."""
        outs = {"OUT_JSON": td / "inventory.json", "OUT_CUR": td / "current_results.tsv",
                "OUT_RESULTS": td / "r714_round_inventory_results.txt"}
        for k, p in outs.items():
            shutil.copy(getattr(self.mod, k), p)
        return outs

    def test_input_hashes_include_r733s_report(self):
        """R733's report is an input since the marks, hashed as the other inputs are (LF text sha)."""
        hashes = self.mod.input_hashes()
        self.assertEqual(list(hashes), ["reports/r714/cited_rounds_classification.tsv", "reports/r712/synopsis_recheck.json",
                                        "reports/r713/inventory_corrections.json", "reports/r733/notation_retest.json"])
        for rel, digest in hashes.items():
            self.assertEqual(self.mod.text_sha(ROOT / rel), digest, rel)

    def test_mark_is_on_r525_only_and_keeps_the_fails_text_and_the_downgrade(self):
        """R712's C22 row is the only marked one; the mark's note is appended to its FAILS text, which stays, as does its
        downgrade; every other correction is the same with and without the marks."""
        marks = self.mod.later_marks()
        self.assertEqual(sorted(marks), ["C22"])
        m = marks["C22"]
        self.assertEqual((m["round"], m["claim"], m["r712_status"], m["mark"], m["marked_by"], m["verdict"], m["source"]),
                         ("R525", "C22", "FAILS", "a notation artefact", "R733", "NOTATION_ARTEFACT",
                          "reports/r733/notation_retest.json"))
        self.assertEqual(m["decision"], "the user's decision of 2026-10-26")
        fixes = self.mod.corrections()
        with _patched(self.mod, LATER_MARKS={}):
            plain = self.mod.corrections()
        self.assertEqual(sorted(fixes), sorted(plain))
        for rnd in plain:
            if rnd != 525:
                self.assertEqual(fixes[rnd], plain[rnd], rnd)
        self.assertEqual(sorted(r for r, fx in fixes.items() if any(m["note"] in t for t, _ in fx)), [525])
        c22 = [(t, down) for t, down in plain[525] if t.startswith("R712 C22 ")]
        self.assertEqual(len(c22), 1)
        self.assertTrue(c22[0][0].startswith("R712 C22 fails as registered on the current corpus ("), c22)
        self.assertTrue(c22[0][1])                                   # the downgrade stays
        self.assertEqual(fixes[525], [(t + "; " + m["note"], down) if t.startswith("R712 C22 ") else (t, down)
                                      for t, down in plain[525]])

    def test_mark_values_are_r733s_report(self):
        """Every value of the mark is R733's report's: the registered verdict, parser L's and the sensitivity LB's labels
        and C22 statuses on R731's and R732's layers, the parsers under which G9 (fresh) found H2 and H4 identical on the
        two layers (one computation: their agreement is not a replication), and A2's counts under L; the note states
        them, and says what the artefact is and that R712's FAILS row stays a true record of what R525's code reads."""
        rep = json.loads(R733_REPORT.read_text(encoding="utf-8"))
        self.assertEqual((rep["round"], rep["mode"], rep["verdict"]), ("R733", "registered", "NOTATION_ARTEFACT"))
        m = self.mod.later_marks()["C22"]
        a2 = rep["A2"]["L on r731"]
        g9 = rep["gates"]["G9 (fresh)"]
        self.assertEqual(m["values"], {
            "verdict": rep["verdict"],
            "L": {"label": rep["labels"]["L"], "C22": rep["label_statuses"]["L"]},
            "LB": {"label": rep["labels"]["LB"], "C22": rep["label_statuses"]["LB"]},
            "G9_H2_H4_one_computation": [arm for arm in ("L", "LB") if g9[arm]["passes"]],
            "A2_L": {h: {"tablets": a2[h]["tablets"],
                         "removals_with_another_decided_label": a2[h]["removals with another decided label"]}
                     for h in ("H2", "H4")}})
        for arm in ("L", "LB"):                                      # G9 (fresh): H2's and H4's results identical
            self.assertEqual(g9[arm]["fresh H2 and H4 identical"], {"H2": True, "H4": True}, arm)
            for h in ("H2", "H4"):
                self.assertEqual(rep["states"]["r731"][arm]["fresh"][h], rep["states"]["r732"][arm]["fresh"][h], (arm, h))
        v = m["values"]
        self.assertIn(f"citing R733's registered verdict {v['verdict']}: ", m["note"])
        for arm in ("L", "LB"):
            self.assertIn(f"label {v[arm]['label']}) C22 ", m["note"], arm)
        self.assertIn(f"one computation under {' and '.join(v['G9_H2_H4_one_computation'])} (G9), so their agreement is "
                      "not a replication", m["note"])
        for h in ("H2", "H4"):
            self.assertIn(f"{v['A2_L'][h]['removals_with_another_decided_label']} of {h}'s {v['A2_L'][h]['tablets']}",
                          m["note"], h)
        self.assertIn(": R525's committed parser does not read R732's notation, and R712's FAILS row stays a true record "
                      "of what that code reads; citing R733's", m["note"])
        self.assertEqual(m["note"], NOTE_R525)

    def test_r525_stays_qualified_and_no_class_or_count_moves(self):
        """The mark changes no class: R525 stays QUALIFIED, the downgraded rounds and the important results that hold are
        the same with and without the marks, and the count is the committed one."""
        cls_ = self.mod.load_classification()
        with tempfile.TemporaryDirectory() as td:
            with _patched(self.mod, OUT_CUR=Path(td) / "marked.tsv"):
                _, eff, cur, down, marked = self.mod.important_results(cls_)
            with _patched(self.mod, OUT_CUR=Path(td) / "plain.tsv", LATER_MARKS={}):
                _, eff0, cur0, down0, marked0 = self.mod.important_results(cls_)
        self.assertEqual((cls_[525]["class"], eff[525]), ("CURRENT", "QUALIFIED"))
        self.assertIn(525, down)
        self.assertEqual(([x["round"] for x in marked], marked0), (["R525"], []))
        self.assertEqual((eff, down, [r for r, _ in cur]), (eff0, down0, [r for r, _ in cur0]))
        self.assertEqual(len(cur), self.data["important_results_that_hold"])
        self.assertEqual([f"R{r:03d}" for r in down], self.data["downgraded"])

    def test_refresh_writes_the_mark_in_all_three_outputs(self):
        """A refresh on scratch copies of R714's outputs (the repository's are not written) writes the mark in all three:
        the C22 text in current_results.tsv carries the note; in the results file's tail the 'CURRENT -> QUALIFIED' line
        marks R525, a MARKED line with the note follows it, and R525's line in the HIGH list is marked; inventory.json
        names the marked downgrade with its note and source in downgrades_marked (its downgraded list keeps plain round
        ids). Nothing else moves but the refresh's name and the new input hash (and, while the committed outputs predate
        the mark, R525's note and tags)."""
        m = self.mod.later_marks()["C22"]
        with tempfile.TemporaryDirectory() as td:
            outs = self._scratch_outputs(Path(td))
            with _patched(self.mod, **outs), contextlib.redirect_stdout(io.StringIO()):
                data = self.mod.refresh_corrections("test")
            written = json.loads(outs["OUT_JSON"].read_text(encoding="utf-8"))
            cur = {r["round"]: r for r in _tsv(outs["OUT_CUR"])}
            results = outs["OUT_RESULTS"].read_text(encoding="utf-8")
        self.assertEqual(written, data)
        self.assertEqual(written["downgrades_marked"], [m])
        self.assertEqual(written["input_hashes"], self.mod.input_hashes())
        self.assertEqual(written["corrections_refreshed_by"], "test")
        for key in set(self.data) - {"input_hashes", "corrections_refreshed_by", "downgrades_marked"}:
            self.assertEqual(written[key], self.data[key], key)
        self.assertEqual(cur["R525"]["class"], "QUALIFIED")
        self.assertEqual(sorted(r for r, row in cur.items() if m["note"] in row["corrected_by_r712_r713"]), ["R525"])
        self.assertEqual(sorted(cur), sorted(self.current))
        for rnd, row in self.current.items():
            got = dict(cur[rnd])
            if rnd == "R525" and m["note"] not in row["corrected_by_r712_r713"]:      # committed before the mark
                got["corrected_by_r712_r713"] = got["corrected_by_r712_r713"].replace("; " + m["note"], "")
            self.assertEqual(got, row, rnd)
        self.assertEqual(written["downgraded"], self.data["downgraded"])                # plain round ids
        self.assertIn("R525", written["downgraded"])
        lines = results.splitlines()
        corrected = [x for x in lines if x.startswith("CORRECTED ")]
        self.assertEqual(len(corrected), 1)
        self.assertIn("R525" + TAG_R525, corrected[0])
        self.assertEqual(lines[lines.index(corrected[0]) + 1],
                         f"MARKED   R525 (R712 C22 FAILS): {m['note']} (reports/r733/notation_retest.json)")
        self.assertEqual(sum(m["note"] in x for x in lines), 1)
        high = [x for x in lines if x.startswith("  R525")]                           # R525's line in the HIGH list
        self.assertEqual(len(high), 1)
        self.assertTrue(high[0].startswith("  R525* QUALIFIED" + TAG_R525 + " "), high)
        self.assertEqual(sum(TAG_R525 in x for x in lines), 2)                        # the CORRECTED line, the HIGH line
        committed = self.mod.OUT_RESULTS.read_text(encoding="utf-8")
        head = committed.split("\nCORRECTED ", 1)[0]
        self.assertTrue(results.startswith(head + "\nCORRECTED "))
        scratch = Path(td).as_posix() + "/"            # the redirected outputs are named as they are (rel())

        def unmarked(text: str) -> list:
            """The tail without the marks, with the scratch outputs named as the repository's are."""
            return [x.replace(TAG_R525, "").replace(scratch, "reports/r714/") for x in text.splitlines()
                    if not x.startswith("MARKED   ")]
        self.assertEqual(unmarked(results), unmarked(committed))         # nothing else in the tail moves

    def test_a_mark_that_cannot_be_read_is_refused_before_anything_is_written(self):
        """R733's report with another verdict, a report that is not the registered run, a missing report, and an R712 C22
        row with other labels than the row R733 examined: corrections() raises, and a refresh raises before it writes
        anything."""
        rep = json.loads(R733_REPORT.read_text(encoding="utf-8"))
        spec = self.mod.LATER_MARKS["C22"]
        r712 = json.loads(self.mod.R712_JSON.read_text(encoding="utf-8"))
        for row in r712["rows"]:
            if row["id"] == "C22":
                row["current"] = dict(row["current"], H1="UNDETERMINED")
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            cases = []
            for name, bad in (("verdict", dict(rep, verdict="FAILS_UNDER_NOTATION")), ("mode", dict(rep, mode="synthetic"))):
                path = td / f"r733_{name}.json"
                path.write_text(json.dumps(bad), encoding="utf-8")
                cases.append((name, {"LATER_MARKS": {"C22": dict(spec, report=path)}}, ValueError))
            cases.append(("missing", {"LATER_MARKS": {"C22": dict(spec, report=td / "absent.json")}}, FileNotFoundError))
            path = td / "synopsis_recheck.json"
            path.write_text(json.dumps(r712), encoding="utf-8")
            cases.append(("another row", {"R712_JSON": path}, ValueError))
            outs = self._scratch_outputs(td)
            before = {k: p.read_bytes() for k, p in outs.items()}
            for name, attrs, exc in cases:
                with _patched(self.mod, **attrs):
                    with self.assertRaises(exc, msg=name) as ctx:
                        self.mod.corrections()
                    self.assertIn("R714 refuses to mark R712 C22", str(ctx.exception), name)
                    with _patched(self.mod, **outs), self.assertRaises(exc, msg=name):
                        self.mod.refresh_corrections("test")
                self.assertEqual({k: p.read_bytes() for k, p in outs.items()}, before, name)
            self.assertIn("verdict is FAILS_UNDER_NOTATION, not NOTATION_ARTEFACT", self._refusal(cases[0][1]))
            self.assertIn("does not carry the status and labels of the row R733 examined", self._refusal(cases[3][1]))

    def _refusal(self, attrs: dict) -> str:
        with _patched(self.mod, **attrs):
            try:
                self.mod.later_marks()
            except (ValueError, FileNotFoundError) as e:
                return str(e)
        return ""

    def test_committed_outputs_carry_the_mark(self):
        """Once R714 has been regenerated with the marks (R734's adoption, --refresh-corrections r734, is the first such
        refresh, and every later adoption refreshes with its own name: R735's with r735), its committed outputs carry
        them in all three: the correction text in current_results.tsv, the 'CURRENT -> QUALIFIED' line with its MARKED
        line and the round's line in the HIGH list (where the round is HIGH), and inventory.json's downgrades_marked
        (its downgraded list names the round plainly). Outputs refreshed before the marks have none (skipped)."""
        if "downgrades_marked" not in self.data:
            self.assertIn(self.data.get("corrections_refreshed_by"), BEFORE_MARKS)
            self.skipTest(f"R714's outputs predate the marks (refreshed by {self.data.get('corrections_refreshed_by')}); "
                          "R734's adoption regenerates them")
        self.assertRegex(self.data.get("corrections_refreshed_by") or "", r"^r7\d\d$")    # an adoption round's name
        self.assertNotIn(self.data["corrections_refreshed_by"], BEFORE_MARKS)
        marks = self.mod.later_marks()
        self.assertEqual(self.data["downgrades_marked"], [marks[c] for c in sorted(marks)])
        self.assertIn("reports/r733/notation_retest.json", self.data["input_hashes"])
        results = self.mod.OUT_RESULTS.read_text(encoding="utf-8")
        lines = results.splitlines()
        corrected = next(x for x in lines if x.startswith("CORRECTED "))
        for m in self.data["downgrades_marked"]:
            tag = f" (marked as {m['mark']}, citing {m['marked_by']})"
            self.assertIn(m["round"], self.data["downgraded"])
            self.assertIn(m["note"], self.current[m["round"]]["corrected_by_r712_r713"], m["round"])
            self.assertIn(f"{m['round']}{tag}", corrected)
            self.assertIn(f"MARKED   {m['round']} (R712 {m['claim']} {m['r712_status']}): {m['note']} ({m['source']})",
                          results)
            high = [x for x in lines if x.startswith(f"  {m['round']}")]
            self.assertEqual(len(high), int(self.current[m["round"]]["importance"] == "HIGH"), m["round"])
            for x in high:
                self.assertTrue(x.startswith(f"  {m['round']}* {self.current[m['round']]['class']:<9}{tag} "), x)


if __name__ == "__main__":
    unittest.main()
