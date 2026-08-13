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
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path
from typing import Iterable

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


def _parts(root: Path, stem: str, count: int) -> tuple[Path, ...]:
    return tuple(root / f"{stem}.part{i:02d}.b64" for i in range(count))


def configure_artifact_root(root: Path | str) -> Path:
    """Redirect every R654 output to an artifact root inside the checkout."""

    global SAFE_ARTIFACT_ROOT
    resolved = Path(root).resolve()
    try:
        resolved.relative_to(REPO.resolve())
    except ValueError as exc:
        raise ValueError(f"R654 artifact root must be inside {REPO}: {resolved}") from exc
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


def generate() -> dict:
    """Generate the R654 derivatives without modifying committed surfaces."""

    before = CANONICAL_FLAGSHIP.read_bytes()
    root = SAFE_ARTIFACT_ROOT.resolve()
    for path in _iter_output_paths():
        try:
            path.resolve().relative_to(root)
        except ValueError as exc:
            raise AssertionError(f"R654 output escapes artifact root: {path}") from exc
    stats = _unsafe_generate()
    after = CANONICAL_FLAGSHIP.read_bytes()
    if after != before:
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
