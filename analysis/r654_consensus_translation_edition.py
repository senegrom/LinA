#!/usr/bin/env python3
"""Hash-locked loader for the full R654 consensus-edition generator source."""
from __future__ import annotations
import base64, hashlib, lzma
from pathlib import Path
_PARTS = tuple(sorted(Path(__file__).parent.glob("r654_consensus_translation_edition.source.py.xz.part*.b64")))
_SOURCE_SHA256 = "6b6241eea235bffa05da289743c590e82ecc05bb7237df7fed613249a16650ff"
_COMPRESSED_SHA256 = "72a2aa992e96746b1e42f0489f961568733fff147510591d401cee79157123ac"
if not _PARTS: raise SystemExit("ABORT: R654 generator payload missing")
compressed = base64.b64decode("".join(p.read_text(encoding="ascii").strip() for p in _PARTS), validate=True)
if hashlib.sha256(compressed).hexdigest() != _COMPRESSED_SHA256: raise SystemExit("ABORT: R654 generator payload compressed hash mismatch")
source = lzma.decompress(compressed, format=lzma.FORMAT_XZ)
if hashlib.sha256(source).hexdigest() != _SOURCE_SHA256: raise SystemExit("ABORT: R654 generator payload source hash mismatch")
exec(compile(source, str(_PARTS[0]), "exec"), globals(), globals())
