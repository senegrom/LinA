from __future__ import annotations

import hashlib
import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "analysis/r654_consensus_translation_edition.py"
_spec = importlib.util.spec_from_file_location("r654_safe", SCRIPT)
assert _spec and _spec.loader
r654 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r654)


class R654SafeGenerationTests(unittest.TestCase):
    def test_preserved_source_is_readable_and_hash_pinned(self) -> None:
        self.assertTrue(r654.LEGACY_SOURCE.is_file())
        self.assertEqual(r654.LEGACY_SOURCE.suffix, ".txt")
        self.assertEqual(r654._source_blob, r654.PRESERVED_SOURCE_GIT_BLOB)
        self.assertIn(
            "R654 -- consensus transcription overlay",
            r654.LEGACY_SOURCE.read_text(encoding="utf-8"),
        )

    def test_default_outputs_are_quarantined(self) -> None:
        root = r654.DEFAULT_ARTIFACT_ROOT.resolve()
        for path in r654._iter_output_paths():
            path.resolve().relative_to(root)
        self.assertNotEqual(
            r654.OUT_CANONICAL.resolve(), r654.CANONICAL_FLAGSHIP.resolve()
        )

    def test_generation_preserves_canonical_and_builds_complete_browser(self) -> None:
        before = hashlib.sha256(r654.CANONICAL_FLAGSHIP.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            root = r654.configure_artifact_root(Path(tmp))
            stats = r654.generate()
            self.assertEqual(stats["records"], 1721)
            html_path = r654.OUT_COMPARISON_HTML
            self.assertTrue(html_path.is_file())
            html = html_path.read_text(encoding="utf-8")
            sidecars = re.findall(r'<script src="([^"]+)"', html)
            self.assertEqual(len(sidecars), 8)
            for rel in sidecars:
                self.assertTrue((html_path.parent / rel).is_file(), rel)
            for path in r654._iter_output_paths():
                path.resolve().relative_to(root)
        r654.configure_artifact_root(r654.DEFAULT_ARTIFACT_ROOT)
        after = hashlib.sha256(r654.CANONICAL_FLAGSHIP.read_bytes()).hexdigest()
        self.assertEqual(after, before)

    def test_external_artifact_root_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                r654.configure_artifact_root(Path(tmp))
        r654.configure_artifact_root(r654.DEFAULT_ARTIFACT_ROOT)


if __name__ == "__main__":
    unittest.main()
