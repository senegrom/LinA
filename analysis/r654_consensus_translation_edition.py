#!/usr/bin/env python3
"""Safe R654 compatibility wrapper.

The original readable R654 generator is preserved verbatim beside this file as
``r654_consensus_translation_edition_source.txt``. Its historical output
configuration targeted committed top-level files, including the canonical
``CORPUS_TRANSLATION.md``. This wrapper verifies that preserved source by Git
blob identity, loads it as a module, redirects every output into one rebuild-only
artifact root, and asserts that the canonical whole-corpus edition remains
byte-identical.

Default invocation:
    python analysis/r654_consensus_translation_edition.py

All generated files are written below ``artifacts/r654/``. Call
``configure_artifact_root(path)`` before ``generate()`` to use another temporary
or ignored destination inside this checkout.
"""
from __future__ import annotations

import hashlib
import importlib.util
import os
import shutil
import sys
import tempfile
from importlib.machinery import SourceFileLoader
from pathlib import Path
from typing import Iterable, NamedTuple

REPO = Path(__file__).resolve().parents[1]
LEGACY_SOURCE = REPO / "analysis/r654_consensus_translation_edition_source.txt"
PRESERVED_SOURCE_GIT_BLOB = "993aebc653987e6510d1b6adfdad589200fd7e2b"
CANONICAL_FLAGSHIP = REPO / "CORPUS_TRANSLATION.md"
DEFAULT_ARTIFACT_ROOT = REPO / "artifacts/r654"
SAFE_ARTIFACT_ROOT = DEFAULT_ARTIFACT_ROOT

_source_bytes = LEGACY_SOURCE.read_bytes()
_source_blob = hashlib.sha1(
    f"blob {len(_source_bytes)}\0".encode("ascii") + _source_bytes
).hexdigest()
if _source_blob != PRESERVED_SOURCE_GIT_BLOB:
    raise RuntimeError(
        "preserved R654 source hash mismatch: "
        f"expected {PRESERVED_SOURCE_GIT_BLOB}, got {_source_blob}"
    )

_loader = SourceFileLoader("_lina_r654_preserved_source", str(LEGACY_SOURCE))
_spec = importlib.util.spec_from_loader(_loader.name, _loader)
if _spec is None:
    raise ImportError(f"could not build module spec for {LEGACY_SOURCE}")
_legacy = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _legacy
_loader.exec_module(_legacy)
_unsafe_generate = _legacy.generate


class _CanonicalSnapshot(NamedTuple):
    existed: bool
    contents: bytes | None
    mode: int | None


def _lexists(path: Path) -> bool:
    """Return true for files, directories, and broken symlinks."""

    return path.exists() or path.is_symlink()


def _lexical_absolute(path: Path) -> Path:
    """Make *path* absolute without accepting explicit parent traversal."""

    if ".." in path.parts:
        raise ValueError(f"R654 paths may not contain '..': {path}")
    return path if path.is_absolute() else Path.cwd() / path


def _assert_no_symlink_components(path: Path, base: Path, *, label: str) -> None:
    """Reject symlinks at or below *base*, including a broken final link."""

    try:
        relative = path.relative_to(base)
    except ValueError as exc:
        raise ValueError(f"{label} is not lexically inside {base}: {path}") from exc
    cursor = base
    for part in relative.parts:
        cursor /= part
        if cursor.is_symlink():
            raise ValueError(f"{label} contains a symlink component: {cursor}")


def _validated_artifact_root(root: Path | str) -> Path:
    """Return a strict, symlink-free checkout descendant for R654 outputs."""

    repo = REPO.resolve(strict=True)
    lexical = _lexical_absolute(Path(root))
    try:
        relative = lexical.relative_to(repo)
    except ValueError as exc:
        raise ValueError(f"R654 artifact root must be inside {repo}: {lexical}") from exc
    if not relative.parts:
        raise ValueError("R654 artifact root must be a strict checkout subdirectory")
    _assert_no_symlink_components(lexical, repo, label="R654 artifact root")
    resolved = lexical.resolve(strict=False)
    try:
        resolved_relative = resolved.relative_to(repo)
    except ValueError as exc:
        raise ValueError(f"R654 artifact root must resolve inside {repo}: {resolved}") from exc
    if not resolved_relative.parts:
        raise ValueError("R654 artifact root must not resolve to the checkout root")
    if _lexists(lexical) and not lexical.is_dir():
        raise ValueError(f"R654 artifact root is not a directory: {lexical}")
    return resolved


def _capture_canonical() -> _CanonicalSnapshot:
    path = CANONICAL_FLAGSHIP
    if not _lexists(path):
        return _CanonicalSnapshot(False, None, None)
    if path.is_symlink() or not path.is_file():
        raise AssertionError(f"protected canonical must be a regular file: {path}")
    stat_result = path.stat()
    return _CanonicalSnapshot(True, path.read_bytes(), stat_result.st_mode & 0o7777)


def _canonical_matches(snapshot: _CanonicalSnapshot) -> bool:
    path = CANONICAL_FLAGSHIP
    if not snapshot.existed:
        return not _lexists(path)
    if path.is_symlink() or not path.is_file():
        return False
    try:
        return path.read_bytes() == snapshot.contents
    except OSError:
        return False


def _remove_canonical_entry(path: Path) -> None:
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def _restore_canonical(snapshot: _CanonicalSnapshot) -> None:
    """Restore the exact protected bytes, or restore the protected absence."""

    path = CANONICAL_FLAGSHIP
    if not snapshot.existed:
        _remove_canonical_entry(path)
        return

    assert snapshot.contents is not None
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.r654-restore-", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(snapshot.contents)
            stream.flush()
            os.fsync(stream.fileno())
        if snapshot.mode is not None:
            os.chmod(temporary, snapshot.mode)
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def _parts(root: Path, stem: str, count: int) -> tuple[Path, ...]:
    return tuple(root / f"{stem}.part{i:02d}.b64" for i in range(count))


def configure_artifact_root(root: Path | str) -> Path:
    """Redirect every R654 output to an artifact root inside the checkout."""

    global SAFE_ARTIFACT_ROOT
    resolved = _validated_artifact_root(root)
    SAFE_ARTIFACT_ROOT = resolved
    r = SAFE_ARTIFACT_ROOT
    mapping: dict[str, object] = {
        "OUT_CANONICAL": r / "CORPUS_TRANSLATION.md",
        "OUT_CONSENSUS": r / "CORPUS_TRANSLATION_CONSENSUS.md",
        "OUT_INTERPRETIVE": r / "CORPUS_TRANSLATION_INTERPRETIVE.md",
        "OUT_COMPARISON_MD": r / "CORPUS_TRANSLATION_COMPARISON.md",
        "OUT_COMPARISON_HTML": r / "CORPUS_TRANSLATION_COMPARISON.html",
        "OUT_DECISIONS": r / "data/consensus/transcription_decisions.tsv.xz.b64",
        "OUT_CONSENSUS_TSV_PARTS": _parts(r, "data/consensus/linear_a_consensus.tsv.xz", 6),
        "OUT_CONSENSUS_JSON_PARTS": _parts(r, "data/consensus/linear_a_consensus.json.xz", 7),
        "OUT_CONSENSUS_MD_PARTS": _parts(r, "packed/CORPUS_TRANSLATION_CONSENSUS.md.xz", 4),
        "OUT_INTERPRETIVE_MD_PARTS": _parts(r, "packed/CORPUS_TRANSLATION_INTERPRETIVE.md.xz", 6),
        "OUT_BROWSER_PAYLOAD_PARTS": tuple(
            r / f"data/consensus/corpus_translation_comparison_payload.part{i:02d}.js"
            for i in range(8)
        ),
        "OUT_MANIFEST": r / "data/consensus/manifest.json",
        "OUT_INTERPRETIVE_README": r / "data/interpretive/README.md",
        "OUT_INTERPRETIVE_MANIFEST": r / "data/interpretive/r653_interpretive_source_manifest.json",
        "OUT_OPEN": r / "reports/consensus/open_variants.tsv.xz.b64",
        "OUT_IMPACT_TSV": r / "reports/consensus/transcription_impact.tsv.xz.b64",
        "OUT_IMPACT_MD": r / "reports/consensus/transcription_impact.md",
        "OUT_README": r / "reports/consensus/README.md",
        "OUT_RESULTS": r / "r654_consensus_translation_edition_results.txt",
    }
    for name, value in mapping.items():
        setattr(_legacy, name, value)
        globals()[name] = value
    return r


def _iter_output_paths() -> Iterable[Path]:
    for name, value in vars(_legacy).items():
        if not name.startswith("OUT_"):
            continue
        if isinstance(value, Path):
            yield value
        elif isinstance(value, tuple):
            yield from (item for item in value if isinstance(item, Path))


def _validate_output_paths(root: Path) -> None:
    """Reject traversal, symlink, and inode aliases for every legacy output."""

    canonical_resolved = CANONICAL_FLAGSHIP.resolve(strict=False)
    canonical_exists = _lexists(CANONICAL_FLAGSHIP)
    for path in _iter_output_paths():
        try:
            lexical = _lexical_absolute(path)
            lexical.relative_to(root)
            _assert_no_symlink_components(lexical, root, label="R654 output")
            resolved = lexical.resolve(strict=False)
            resolved.relative_to(root)
        except ValueError as exc:
            raise AssertionError(f"R654 output escapes artifact root: {path}") from exc
        if resolved == canonical_resolved:
            raise AssertionError(f"R654 output aliases protected canonical: {path}")
        if canonical_exists and _lexists(lexical):
            try:
                if lexical.samefile(CANONICAL_FLAGSHIP):
                    raise AssertionError(
                        f"R654 output hard-links protected canonical: {path}"
                    )
            except FileNotFoundError:
                pass


def generate() -> dict:
    """Generate the R654 derivatives without modifying committed surfaces."""

    root = _validated_artifact_root(SAFE_ARTIFACT_ROOT)
    _validate_output_paths(root)
    snapshot = _capture_canonical()
    try:
        stats = _unsafe_generate()
    except BaseException as generation_error:
        alias_detected = False
        try:
            _validate_output_paths(root)
        except BaseException as guard_error:
            alias_detected = True
            if hasattr(generation_error, "add_note"):
                generation_error.add_note(f"R654 post-failure guard: {guard_error}")
        if alias_detected or not _canonical_matches(snapshot):
            _restore_canonical(snapshot)
        raise

    try:
        _validate_output_paths(root)
    except BaseException:
        # Replacing the canonical also breaks any hard-link alias manufactured
        # during the unsafe call, even when its bytes happen to be unchanged.
        _restore_canonical(snapshot)
        raise
    if not _canonical_matches(snapshot):
        _restore_canonical(snapshot)
        raise AssertionError("R654 generation modified canonical CORPUS_TRANSLATION.md")
    return stats


configure_artifact_root(DEFAULT_ARTIFACT_ROOT)
_legacy.generate = generate

# Preserve the historical module API for downstream readers and tests.
for _name, _value in vars(_legacy).items():
    if not _name.startswith("__") and _name not in {"generate", "main"}:
        globals().setdefault(_name, _value)


def main(argv: list[str] | None = None) -> int:
    """Preserve the original CLI, including ``--json``, with safe outputs."""

    return int(_legacy.main(argv))


if __name__ == "__main__":
    raise SystemExit(main())
