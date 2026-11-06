from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


repo_audit = load_module("repo_audit", ROOT / "tools" / "repo_audit.py")
corpus_delta = load_module("corpus_delta", ROOT / "tools" / "corpus_delta.py")

# A machine path for the path-audit fixtures, built from pieces so that this file does
# not itself contain one.
MACHINE_PATH_LINE = 'DATA = r"' + "E" + ':/data/lineara.xyz/inscriptions.json"\n'


def pinned_unnumbered_script() -> Path:
    """The first unnumbered analysis script whose text LEGACY_UNNUMBERED_SHA256 pins,
    found by its hash, so that this file names no archive script."""
    for path in sorted((ROOT / "analysis").glob("*.py")):
        if repo_audit.ROUND_SCRIPT_RE.match(path.name):
            continue
        text = repo_audit._read_text(path)
        if text is None:
            continue
        if repo_audit._text_sha256(text) in repo_audit.LEGACY_UNNUMBERED_SHA256:
            return path
    raise AssertionError("no pinned unnumbered script in analysis/")


class RepoAuditTests(unittest.TestCase):
    def test_minimal_valid_repository(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            required_files = (
                "README.md",
                "STATE.md",
                "FINDINGS.md",
                "PAPER_admin_system.md",
                "CORPUS_TRANSLATION.md",
                "analysis/README.md",
                "docs/README.md",
                "docs/REPOSITORY_GUIDE.md",
                "docs/CORPUS_PROVENANCE.md",
                "docs/DECIPHERMENT_ROADMAP.md",
                "data/lineara.xyz/inscriptions.json",
                "data/provenance/corpus_sources.tsv",
                "tools/repo_audit.py",
                "tools/corpus_delta.py",
            )
            for rel in required_files:
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(
                    "{}\n" if path.suffix == ".json" else "# fixture\n",
                    encoding="utf-8",
                )
            (root / "analysis/r001_fixture.py").write_text(
                "print('ok')\n", encoding="utf-8"
            )
            (root / "analysis/r001_fixture_results.txt").write_text(
                "PASS\n", encoding="utf-8"
            )

            report = repo_audit.run_audit(root)
            self.assertEqual(report.errors, 0)
            self.assertEqual(report.warnings, 0)
            self.assertEqual(report.highest_analysis_round, 1)

    def test_escapes_in_source_are_not_unc_paths(self) -> None:
        # tools/lineara_js_to_json.py:33 and analysis/r478_admin_entry_template.py:753.
        escapes = (
            r'''_ES6_ESCAPE = re.compile(r"\\u\{([0-9A-Fa-f]+)\}")''',
            r'''wrap("SEGMENTATION RULE (non-circular): split on \"\\n\"; each line "''',
        )
        for line in escapes:
            self.assertEqual(repo_audit._path_hits(line + "\n"), [], line)

    def test_drive_and_unc_paths_are_still_flagged(self) -> None:
        # Built from pieces, so that this file does not itself contain a machine path.
        backslash = chr(92)
        lines = (
            'DATA = r"' + "E" + ':/data/lineara.xyz/inscriptions.json"',
            "DATA = r'" + "C" + ":" + backslash + "data" + backslash + "inscriptions.json'",
            'SHARE = r"' + backslash * 2 + "fileserver" + backslash + 'share"',
            'SHARE = "' + backslash * 4 + "fileserver" + backslash * 2 + 'share"',
        )
        for line in lines:
            self.assertEqual([hit for hit, _ in repo_audit._path_hits(line + "\n")], [1], line)

    def test_pairing_exception_is_one_note_and_other_orphans_still_warn(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            analysis = Path(tmp) / "analysis"
            analysis.mkdir()
            for name in (
                "r643_cretan_hieroglyphic_operator_screen.py",
                "r643_cretan_hieroglyphic_operator_screen_results.txt",
                "r643_cretan_hieroglyphic_operator_screen_core.py",
                "r002_orphan.py",
                "r003_orphan_results.txt",
            ):
                (analysis / name).write_text("# fixture\n", encoding="utf-8")
            findings, scripts, results, _ = repo_audit.audit_round_pairs(Path(tmp))
            codes = sorted((item.severity, item.code, item.path) for item in findings)
            self.assertEqual(
                codes,
                [
                    ("NOTE", "DUPLICATE_ANALYSIS_ROUND", "analysis"),
                    ("NOTE", "PAIRING_EXCEPTIONS", "analysis"),
                    ("WARNING", "ROUND_RESULT_MISSING", "analysis/r002_orphan.py"),
                    ("WARNING", "ROUND_SCRIPT_MISSING", "analysis/r003_orphan_results.txt"),
                ],
            )
            self.assertEqual((scripts, results), (3, 2))

    def test_pairing_exceptions_name_unpaired_archive_files(self) -> None:
        analysis = ROOT / "analysis"
        for name, reason in repo_audit.PAIRING_EXCEPTIONS.items():
            self.assertTrue(reason.strip(), name)
            self.assertTrue((analysis / name).is_file(), f"{name} is gone; drop its exception")
            if name.endswith("_results.txt"):
                partner = name.removesuffix("_results.txt") + ".py"
            else:
                partner = name.removesuffix(".py") + "_results.txt"
            self.assertFalse(
                (analysis / partner).exists(), f"{name} is paired now; drop its exception"
            )

    def test_current_tree_has_no_machine_path_warning(self) -> None:
        # Every machine path in the tree is in analysis/'s frozen legacy set or in a
        # run transcript under experiments/*/runs/, so the path audit gives notes only.
        findings = repo_audit.audit_absolute_paths(ROOT)
        self.assertEqual(
            [(item.path, item.line) for item in findings if item.severity != "NOTE"], []
        )
        legacy = [item for item in findings if item.code == "LEGACY_ABSOLUTE_PATHS"]
        self.assertEqual(len(legacy), 1)
        self.assertIn("Rule: " + repo_audit.LEGACY_PATH_RULE, legacy[0].detail)
        # The frozen set only shrinks (367 occurrences in 144 scripts on 2026-11-06): a
        # machine path added to a legacy script, or a new script given an old round
        # number, makes a count grow.
        counts = re.match(r"(\d+) machine-specific .*? in (\d+) frozen ", legacy[0].detail)
        self.assertIsNotNone(counts, legacy[0].detail)
        self.assertLessEqual(int(counts.group(1)), 367, legacy[0].detail)
        self.assertLessEqual(int(counts.group(2)), 144, legacy[0].detail)

    def test_machine_path_outside_the_legacy_set_warns(self) -> None:
        # In a temporary tree, never the repository: the legacy set's edges, and a
        # positive control for each way out of it.  The pinned unnumbered script is a
        # copy of the repository's; its edited copy is no longer pinned.
        pinned = pinned_unnumbered_script()
        pinned_text = pinned.read_text(encoding="utf-8")
        new_text = "import json\n" + MACHINE_PATH_LINE
        legacy = {
            "r001_first_round.py": new_text,
            "r573_last_legacy_round.py": new_text,
            pinned.name: pinned_text,
        }
        outside = {
            "r574_first_later_round.py": new_text,
            "r736_new_round.py": new_text,
            "new_unnumbered_helper.py": new_text,
            "sub/r100_in_a_subfolder.py": new_text,
            "edited_" + pinned.name: pinned_text + "# edited\n",
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, text in {**legacy, **outside}.items():
                path = root / "analysis" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            findings = repo_audit.audit_absolute_paths(root)
        warnings = [item for item in findings if item.severity == "WARNING"]
        expected = sorted(
            (f"analysis/{name}", line)
            for name, text in outside.items()
            for line, _ in repo_audit._path_hits(text)
        )
        self.assertEqual(sorted((item.path, item.line) for item in warnings), expected)
        for item in warnings:
            self.assertEqual(item.code, "MACHINE_SPECIFIC_PATH")
            self.assertIn(
                " -- outside the frozen legacy set, so use a repo-relative path. ",
                item.detail,
            )
            self.assertIn("Rule: " + repo_audit.LEGACY_PATH_RULE, item.detail)
        notes = [item for item in findings if item.severity == "NOTE"]
        self.assertEqual(
            [(item.code, item.path) for item in notes], [("LEGACY_ABSOLUTE_PATHS", "analysis")]
        )
        hits = sum(len(repo_audit._path_hits(text)) for text in legacy.values())
        self.assertTrue(
            notes[0].detail.startswith(
                f"{hits} machine-specific path occurrence(s) in 3 frozen archive script(s); "
            )
        )

    def test_legacy_script_gives_only_the_note(self) -> None:
        pinned = pinned_unnumbered_script()
        pinned_text = pinned.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            analysis = Path(tmp) / "analysis"
            analysis.mkdir()
            (analysis / "r573_last_legacy_round.py").write_text(
                MACHINE_PATH_LINE * 2, encoding="utf-8"
            )
            (analysis / pinned.name).write_text(pinned_text, encoding="utf-8")
            findings = repo_audit.audit_absolute_paths(Path(tmp))
        self.assertEqual(
            [(item.severity, item.code, item.path) for item in findings],
            [("NOTE", "LEGACY_ABSOLUTE_PATHS", "analysis")],
        )
        hits = 2 + len(repo_audit._path_hits(pinned_text))
        self.assertTrue(
            findings[0].detail.startswith(
                f"{hits} machine-specific path occurrence(s) in 2 frozen archive script(s); "
            )
        )
        self.assertIn("Rule: " + repo_audit.LEGACY_PATH_RULE, findings[0].detail)

    def test_strict_audit_fails_on_a_machine_path_in_a_new_round(self) -> None:
        # A minimal valid tree and one paired round script with a machine path:
        # --strict exits 2 for a new round and 0 for a legacy one.
        for name, expected in (("r736_new_round", 2), ("r573_last_legacy_round", 0)):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                for rel in repo_audit.CANONICAL_PATHS:
                    path = root / rel
                    if path.suffix:
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_text("# fixture\n", encoding="utf-8")
                    else:
                        path.mkdir(parents=True, exist_ok=True)
                analysis = root / "analysis"
                (analysis / f"{name}.py").write_text(MACHINE_PATH_LINE, encoding="utf-8")
                (analysis / f"{name}_results.txt").write_text("PASS\n", encoding="utf-8")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    status = repo_audit.main(["--root", str(root), "--no-links", "--strict"])
                self.assertEqual(status, expected, out.getvalue())
                warned = f"[WARNING] MACHINE_SPECIFIC_PATH analysis/{name}.py:1 -- "
                self.assertEqual(warned in out.getvalue(), expected == 2, out.getvalue())

    def test_pinned_hashes_are_unnumbered_scripts_with_machine_paths(self) -> None:
        # Each pinned hash is the text of exactly one unnumbered script in analysis/
        # with a machine path; a pinned script that is edited, cleaned or removed puts
        # its hash out of date (re-pin or drop it).
        found: dict[str, list[str]] = {}
        for path in sorted((ROOT / "analysis").glob("*.py")):
            if repo_audit.ROUND_SCRIPT_RE.match(path.name):
                continue
            text = repo_audit._read_text(path)
            if text is None:
                continue
            if repo_audit._path_hits(text):
                found.setdefault(repo_audit._text_sha256(text), []).append(path.name)
        for digest in sorted(repo_audit.LEGACY_UNNUMBERED_SHA256):
            self.assertEqual(len(found.get(digest, [])), 1, (digest, found.get(digest)))
        # The module docstring states the rule the constants implement.
        self.assertIn(
            f"numbered r{repo_audit.LEGACY_ROUND_MAX:03d} or lower", repo_audit.__doc__
        )


class CorpusDeltaTests(unittest.TestCase):
    def test_crosswalk_and_frequency_crossing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline_path = root / "baseline.json"
            candidate_path = root / "candidate.tsv"
            crosswalk_path = root / "crosswalk.tsv"

            baseline_path.write_text(
                json.dumps(
                    {
                        "HT1": {
                            "site": "Haghia Triada",
                            "support": "Tablet",
                            "transliteratedWords": ["A-DU", "1"],
                        },
                        "HT2": {
                            "site": "Haghia Triada",
                            "support": "Tablet",
                            "transliteratedWords": ["KU-RO", "10"],
                        },
                    }
                ),
                encoding="utf-8",
            )
            candidate_path.write_text(
                "id\ttransliteration\tsite\tsupport\n"
                "HT1\tA-DU 1\tHaghia Triada\tTablet\n"
                "HT2a\tKU-RO 10\tHaghia Triada\tTablet\n"
                "KNZg57\tA-DU PA-DE\tKnossos\tIvory ring\n",
                encoding="utf-8",
            )
            crosswalk_path.write_text(
                "baseline_id\tcandidate_id\tstatus\nHT2\tHT2a\texact\n",
                encoding="utf-8",
            )

            baseline = corpus_delta.load_corpus(baseline_path)
            candidate = corpus_delta.load_corpus(candidate_path)
            crosswalk, notes = corpus_delta.load_crosswalk(crosswalk_path)
            report = corpus_delta.compare_corpora(
                baseline,
                candidate,
                baseline_path=baseline_path,
                candidate_path=candidate_path,
                crosswalk_path=crosswalk_path,
                crosswalk=crosswalk,
                thresholds=(2, 3, 5, 10),
                notes=notes,
            )

            self.assertEqual(report.matched_records, 2)
            self.assertEqual(report.added_records, ["KNZg57"])
            crossing = {row.token_type: row for row in report.threshold_crossings}
            self.assertIn("A-DU", crossing)
            self.assertEqual(crossing["A-DU"].crossed, (2,))
            self.assertEqual(report.new_sites, ["Knossos"])

    def test_identifier_collision_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "collision.json"
            path.write_text(json.dumps({"HT 1": {}, "HT1": {}}), encoding="utf-8")
            with self.assertRaises(corpus_delta.CorpusDeltaError):
                corpus_delta.load_corpus(path)


if __name__ == "__main__":
    unittest.main()
