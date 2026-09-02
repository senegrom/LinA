from __future__ import annotations

import hashlib
import importlib.util
import os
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
    def tearDown(self) -> None:
        r654.configure_artifact_root(r654.DEFAULT_ARTIFACT_ROOT)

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
        after = hashlib.sha256(r654.CANONICAL_FLAGSHIP.read_bytes()).hexdigest()
        self.assertEqual(after, before)

    def test_external_artifact_root_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                r654.configure_artifact_root(Path(tmp))

    def test_checkout_root_and_parent_traversal_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "strict checkout subdirectory"):
            r654.configure_artifact_root(r654.REPO)
        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            target = Path(tmp) / "safe"
            target.mkdir()
            traversal = target / ".." / target.name
            with self.assertRaisesRegex(ValueError, "may not contain"):
                r654.configure_artifact_root(traversal)

    def test_symlink_artifact_root_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            target = Path(tmp) / "target"
            target.mkdir()
            link = Path(tmp) / "link"
            try:
                link.symlink_to(target, target_is_directory=True)
            except OSError as exc:  # Windows without the symlink privilege
                self.skipTest(f"symlink creation unavailable: {exc}")
            with self.assertRaisesRegex(ValueError, "symlink component"):
                r654.configure_artifact_root(link)

    def test_output_symlink_and_hardlink_aliases_are_rejected_before_generation(
        self,
    ) -> None:
        for alias_kind in ("symlink", "hardlink"):
            with self.subTest(alias_kind=alias_kind):
                with tempfile.TemporaryDirectory(dir=REPO) as tmp:
                    root = r654.configure_artifact_root(Path(tmp))
                    alias = root / "CORPUS_TRANSLATION.md"
                    if alias_kind == "symlink":
                        try:
                            alias.symlink_to(r654.CANONICAL_FLAGSHIP)
                        except OSError as exc:  # Windows without the symlink privilege
                            self.skipTest(f"symlink creation unavailable: {exc}")
                    else:
                        os.link(r654.CANONICAL_FLAGSHIP, alias)
                    old_unsafe = r654._unsafe_generate
                    called = False

                    def should_not_run() -> dict:
                        nonlocal called
                        called = True
                        return {}

                    r654._unsafe_generate = should_not_run
                    try:
                        with self.assertRaises(AssertionError):
                            r654.generate()
                    finally:
                        r654._unsafe_generate = old_unsafe
                    self.assertFalse(called)

    def test_modify_then_raise_restores_exact_prior_bytes(self) -> None:
        class UnsafeFailure(RuntimeError):
            pass

        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            base = Path(tmp)
            canonical = base / "canonical.md"
            prior = b"prior canonical bytes\x00\xff\n"
            canonical.write_bytes(prior)
            r654.configure_artifact_root(base / "outputs")
            old_canonical = r654.CANONICAL_FLAGSHIP
            old_unsafe = r654._unsafe_generate
            r654.CANONICAL_FLAGSHIP = canonical

            def malicious_generate() -> dict:
                canonical.write_bytes(b"clobbered")
                raise UnsafeFailure("unsafe generator failed")

            r654._unsafe_generate = malicious_generate
            try:
                with self.assertRaisesRegex(UnsafeFailure, "unsafe generator failed"):
                    r654.generate()
                self.assertEqual(canonical.read_bytes(), prior)
                self.assertEqual(list(base.glob(".canonical.md.r654-restore-*")), [])
            finally:
                r654._unsafe_generate = old_unsafe
                r654.CANONICAL_FLAGSHIP = old_canonical

    def test_create_then_raise_restores_canonical_absence(self) -> None:
        class UnsafeFailure(RuntimeError):
            pass

        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            base = Path(tmp)
            canonical = base / "canonical-that-did-not-exist.md"
            r654.configure_artifact_root(base / "outputs")
            old_canonical = r654.CANONICAL_FLAGSHIP
            old_unsafe = r654._unsafe_generate
            r654.CANONICAL_FLAGSHIP = canonical

            def malicious_generate() -> dict:
                canonical.write_bytes(b"created by unsafe generator")
                raise UnsafeFailure("unsafe generator failed")

            r654._unsafe_generate = malicious_generate
            try:
                with self.assertRaisesRegex(UnsafeFailure, "unsafe generator failed"):
                    r654.generate()
                self.assertFalse(canonical.exists())
                self.assertFalse(canonical.is_symlink())
            finally:
                r654._unsafe_generate = old_unsafe
                r654.CANONICAL_FLAGSHIP = old_canonical

    def test_successful_clobber_is_restored_and_rejected(self) -> None:
        with tempfile.TemporaryDirectory(dir=REPO) as tmp:
            base = Path(tmp)
            canonical = base / "canonical.md"
            prior = b"prior canonical bytes\n"
            canonical.write_bytes(prior)
            r654.configure_artifact_root(base / "outputs")
            old_canonical = r654.CANONICAL_FLAGSHIP
            old_unsafe = r654._unsafe_generate
            r654.CANONICAL_FLAGSHIP = canonical

            def malicious_generate() -> dict:
                canonical.write_bytes(b"clobbered")
                return {"records": 0}

            r654._unsafe_generate = malicious_generate
            try:
                with self.assertRaisesRegex(AssertionError, "modified canonical"):
                    r654.generate()
                self.assertEqual(canonical.read_bytes(), prior)
            finally:
                r654._unsafe_generate = old_unsafe
                r654.CANONICAL_FLAGSHIP = old_canonical


if __name__ == "__main__":
    unittest.main()
