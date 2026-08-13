from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STALE_HANDOFFS = {
    Path("reports/r654/BRANCH_HANDOFF.md"),
    Path("reports/r663/BRANCH_HANDOFF.md"),
}
FORBIDDEN_AUTOMATIC_RESEARCH = Path(".github/workflows/research-rounds.yml")
ACTIVE_DIALOGUE_OUTPUTS = {
    Path("experiments/linear_a_dialogue/PROMPT_CORPUS.md"),
    Path("experiments/linear_a_dialogue/KEY_DO_NOT_SHOW.md"),
    Path("experiments/linear_a_dialogue/MESSAGE_PURE.txt"),
    Path("experiments/linear_a_dialogue/MESSAGE_INDEXED.txt"),
}
MAINTAINED_HTML_SURFACES = {Path("CORPUS_TRANSLATION_COMPARISON.html")}
CACHE_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
JUNK_NAMES = {".DS_Store", "Thumbs.db"}
JUNK_SUFFIXES = {".pyc", ".pyo", ".swp", ".tmp", ".bak"}
BUNDLE_SUFFIXES = (".zip", ".tar", ".tgz", ".tar.gz", ".tar.xz", ".tar.bz2", ".7z")
HTML_ASSET_RE = re.compile(r'''(?:src|href)=["']([^"'#]+)["']''', re.IGNORECASE)
EXTERNAL_SCHEMES = ("http://", "https://", "data:", "javascript:", "mailto:", "tel:")


class RepositoryHygieneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        result = subprocess.run(
            ["git", "ls-files", "-z"],
            cwd=ROOT,
            check=True,
            capture_output=True,
        )
        cls.paths = [Path(raw.decode("utf-8")) for raw in result.stdout.split(b"\0") if raw]

    def test_merged_branch_handoffs_are_not_tracked(self) -> None:
        self.assertEqual(sorted(STALE_HANDOFFS & set(self.paths)), [])

    def test_automatic_research_workflow_is_absent(self) -> None:
        self.assertNotIn(FORBIDDEN_AUTOMATIC_RESEARCH, self.paths)

    def test_active_dialogue_outputs_are_generated_not_tracked(self) -> None:
        self.assertEqual(sorted(ACTIVE_DIALOGUE_OUTPUTS & set(self.paths)), [])

    def test_no_cache_or_editor_junk_is_tracked(self) -> None:
        bad: list[str] = []
        for path in self.paths:
            if (
                any(part in CACHE_DIRS for part in path.parts)
                or path.name in JUNK_NAMES
                or path.name.endswith("~")
                or path.suffix.lower() in JUNK_SUFFIXES
            ):
                bad.append(path.as_posix())
        self.assertEqual(bad, [])

    def test_no_maintenance_bundle_archives_are_tracked(self) -> None:
        bad = [
            path.as_posix()
            for path in self.paths
            if path.name.lower().endswith(BUNDLE_SUFFIXES)
            and any(part in {"reports", "analysis", "data", "tools"} for part in path.parts)
        ]
        self.assertEqual(bad, [])

    def test_no_zero_byte_run_artifacts_are_tracked(self) -> None:
        bad = [
            path.as_posix()
            for path in self.paths
            if path.parts and path.parts[0] == "experiments"
            and "runs" in path.parts
            and (ROOT / path).is_file()
            and (ROOT / path).stat().st_size == 0
        ]
        self.assertEqual(bad, [])

    def test_maintained_html_assets_exist(self) -> None:
        bad: list[str] = []
        tracked = set(self.paths)
        for rel in MAINTAINED_HTML_SURFACES:
            self.assertIn(rel, tracked)
            source = (ROOT / rel).read_text(encoding="utf-8")
            for raw in HTML_ASSET_RE.findall(source):
                target = raw.split("?", 1)[0]
                if target.lower().startswith(EXTERNAL_SCHEMES):
                    continue
                candidate = (ROOT / rel).parent / target
                if not candidate.exists():
                    bad.append(f"{rel.as_posix()} -> {raw}")
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
