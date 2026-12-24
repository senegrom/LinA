from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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

# The frozen legacy scripts that hold a machine path, pinned as a set: their number,
# their path lines, and the sha256 of the sorted lines 'repository path TAB sha256 of
# the script's text' (the text as the audit reads it, so the pin holds on any
# checkout).  A count alone would not notice a legacy script that is rewritten, or one
# that goes while another comes.  If a legacy script is removed or re-pinned on
# purpose, update the three values from the failing test's message.
LEGACY_PATH_SCRIPTS = 144
LEGACY_PATH_LINES = 367
LEGACY_PATH_SET_SHA256 = "1b3356478c162f753ff6e7c8acf869c73914dfd41393699cdc04b958d5c4639b"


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
                "PAPER.md",
                "START_HERE.md",
                "STATE.md",
                "FINDINGS.md",
                "PAPER_admin_system.md",
                "CORPUS_TRANSLATION.md",
                "analysis/README.md",
                "docs/README.md",
                "docs/REPOSITORY_GUIDE.md",
                "docs/CORPUS_PROVENANCE.md",
                "docs/DECIPHERMENT_ROADMAP.md",
                "data/corpus_current/linear_a_current.json",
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
        slash = "/"
        lines = (
            'DATA = r"' + "E" + ':/data/lineara.xyz/inscriptions.json"',
            'DATA = r"' + "e" + ':/data/lineara.xyz/inscriptions.json"',
            "DATA = r'" + "C" + ":" + backslash + "data" + backslash + "inscriptions.json'",
            'SHARE = r"' + backslash * 2 + "fileserver" + backslash + 'share"',
            'SHARE = "' + backslash * 4 + "fileserver" + backslash * 2 + 'share"',
            # Home folders, the form a machine path takes on Linux and macOS.
            'HOME = "' + slash + "home" + slash + 'someone/data/x.json"',
            'HOME = "' + slash + "Users" + slash + 'someone/data/x.json"',
            # Drive paths as Git Bash, WSL and Cygwin write them.
            'DATA = "' + slash + "e" + slash + 'work/data/x.json"',
            'DATA = "' + slash + "mnt" + slash + "e" + slash + 'work/data/x.json"',
            'DATA = "' + slash + "cygdrive" + slash + "e" + slash + 'work/data/x.json"',
        )
        for line in lines:
            self.assertEqual([hit for hit, _ in repo_audit._path_hits(line + "\n")], [1], line)

    def test_lookalikes_of_drive_paths_are_not_flagged(self) -> None:
        # A slash, one letter and a slash inside a URL, a substitution, a closing tag,
        # a fraction, a date format, a relative path or a path under the home folder.
        lookalikes = (
            'URL = "https://example.org/a/b/c.html"',
            'SUBSTITUTE = "s/a/b/g"',
            "TAG = '</a/b/>'",
            'RATIO = "1/2/3/"',
            'FORMAT = "%d/%m/%Y/"',
            'RELATIVE = "x/y/zz/"',
            'UNDER_HOME = "~/a/bb/"',
        )
        for line in lookalikes:
            self.assertEqual(repo_audit._path_hits(line + "\n"), [], line)

    def test_excerpt_is_the_line_of_the_hit(self) -> None:
        # str.splitlines() also splits at a form feed and at U+2028; the excerpt must
        # still be the text of the line whose number is reported.
        for separator in ("\x0c", " "):
            text = "x = 1" + separator + "\ny = 2\n" + MACHINE_PATH_LINE
            self.assertEqual(
                repo_audit._path_hits(text), [(3, MACHINE_PATH_LINE.strip())], repr(separator)
            )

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

    def test_current_tree_has_its_entry_points_and_no_broken_link(self) -> None:
        # The audit on GitHub checks both as well (.github/workflows/repo-audit.yml).
        self.assertEqual(repo_audit.audit_canonical_paths(ROOT), [])
        needed = {"PAPER.md", "START_HERE.md", "data/corpus_current/linear_a_current.json"}
        self.assertLessEqual(needed, set(repo_audit.CANONICAL_PATHS))
        broken = repo_audit.audit_markdown_links(ROOT)
        self.assertEqual([(item.path, item.line, item.detail) for item in broken], [])

    def test_a_symbolic_link_to_a_page_is_not_a_page(self) -> None:
        # is_symlink() is played, since Windows makes symbolic links only with a privilege.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / "links" / "README.md"
            page.parent.mkdir()
            page.write_text("[x](.hidden/x.yml)\n", encoding="utf-8")
            broken = repo_audit.audit_markdown_links(root)
            self.assertEqual([item.path for item in broken], ["links/README.md"])
            with mock.patch.object(Path, "is_symlink", lambda path: path.name == page.name):
                self.assertEqual(repo_audit.audit_markdown_links(root), [])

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
        self.assertIn("tools/run_here.py runs them in their own checkout", legacy[0].detail)
        # The frozen set is pinned (LEGACY_PATH_SET_SHA256 above): a machine path added
        # to a legacy script, a legacy script rewritten, a new script given an old
        # round number, or a legacy script removed changes the set, also where the two
        # counts stay the same.
        counts = re.match(r"(\d+) machine-specific .*? in (\d+) frozen ", legacy[0].detail)
        self.assertIsNotNone(counts, legacy[0].detail)
        entries = []
        for path in sorted(repo_audit._iter_python_files(ROOT)):
            text = repo_audit._read_text(path)
            if text is None:
                continue
            rel = path.relative_to(ROOT)
            if repo_audit._path_hits(text) and repo_audit.is_legacy_analysis_script(rel, text):
                entries.append(f"{rel.as_posix()}\t{repo_audit._text_sha256(text)}\n")
        digest = hashlib.sha256("".join(sorted(entries)).encode("utf-8")).hexdigest()
        self.assertEqual(
            (len(entries), int(counts.group(2)), int(counts.group(1)), digest),
            (
                LEGACY_PATH_SCRIPTS,
                LEGACY_PATH_SCRIPTS,
                LEGACY_PATH_LINES,
                LEGACY_PATH_SET_SHA256,
            ),
            "the frozen legacy set changed (scripts with a machine path, scripts and path "
            "lines in the audit's note, the set's sha256)",
        )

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
        # A script named like a legacy round in another top-level folder is not in the
        # archive: it warns as maintained code does, without the archive's rule.
        elsewhere = {"tools/r100_named_like_a_round.py": new_text}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, text in {**legacy, **outside}.items():
                path = root / "analysis" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            for name, text in elsewhere.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            findings = repo_audit.audit_absolute_paths(root)
        warnings = [item for item in findings if item.severity == "WARNING"]
        expected = sorted(
            [
                (f"analysis/{name}", line)
                for name, text in outside.items()
                for line, _ in repo_audit._path_hits(text)
            ]
            + [
                (name, line)
                for name, text in elsewhere.items()
                for line, _ in repo_audit._path_hits(text)
            ]
        )
        self.assertEqual(sorted((item.path, item.line) for item in warnings), expected)
        for item in warnings:
            self.assertEqual(item.code, "MACHINE_SPECIFIC_PATH")
            in_archive = item.path.startswith("analysis/")
            self.assertEqual(
                " -- outside the frozen legacy set, so use a repo-relative path. "
                in item.detail,
                in_archive,
                item.path,
            )
            self.assertEqual(
                "Rule: " + repo_audit.LEGACY_PATH_RULE in item.detail, in_archive, item.path
            )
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
        # The unnumbered scripts are pinned by their text, not by their name: the
        # pinned script, edited under its own name, is outside the set.
        edited_text = pinned_text + "# edited\n"
        with tempfile.TemporaryDirectory() as tmp:
            analysis = Path(tmp) / "analysis"
            analysis.mkdir()
            (analysis / pinned.name).write_text(edited_text, encoding="utf-8")
            findings = repo_audit.audit_absolute_paths(Path(tmp))
        self.assertEqual(
            sorted((item.severity, item.code, item.path, item.line) for item in findings),
            sorted(
                ("WARNING", "MACHINE_SPECIFIC_PATH", f"analysis/{pinned.name}", line)
                for line, _ in repo_audit._path_hits(edited_text)
            ),
        )
        self.assertTrue(findings)

    def test_python_file_that_is_not_utf8_warns(self) -> None:
        # A script the audit cannot read is reported, not passed over: here a Latin-1
        # script with a coding line, which Python would run.
        with tempfile.TemporaryDirectory() as tmp:
            analysis = Path(tmp) / "analysis"
            analysis.mkdir()
            (analysis / "r736_latin1.py").write_bytes(
                b"# -*- coding: latin-1 -*-\nNAME = '\xe9'\n"
            )
            (analysis / "r737_utf8.py").write_text("NAME = 'é'\n", encoding="utf-8")
            findings = repo_audit.audit_absolute_paths(Path(tmp))
        self.assertEqual(
            [(item.severity, item.code, item.path, item.line) for item in findings],
            [("WARNING", "UNREADABLE_PYTHON_FILE", "analysis/r736_latin1.py", None)],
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
