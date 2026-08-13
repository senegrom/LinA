from __future__ import annotations

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STALE_HANDOFFS = {
    Path("reports/r654/BRANCH_HANDOFF.md"),
    Path("reports/r663/BRANCH_HANDOFF.md"),
}
CACHE_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
JUNK_NAMES = {".DS_Store", "Thumbs.db"}
JUNK_SUFFIXES = {".pyc", ".pyo", ".swp", ".tmp", ".bak"}
BUNDLE_SUFFIXES = {".zip", ".tar", ".tgz"}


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
        tracked = set(self.paths)
        self.assertEqual(sorted(STALE_HANDOFFS & tracked), [])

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
            if path.suffix.lower() in BUNDLE_SUFFIXES
            and any(part in {"reports", "analysis", "data", "tools"} for part in path.parts)
        ]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
