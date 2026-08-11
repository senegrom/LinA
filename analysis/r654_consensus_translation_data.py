"""Hash-locked loader for R654 static consensus-decision data."""
from __future__ import annotations

import base64
import hashlib
import lzma
from pathlib import Path

_PARTS = tuple(sorted(Path(__file__).parent.glob("r654_consensus_translation_data.source.py.xz.part*.b64")))
_COMPRESSED_SHA256 = "f1b6660cdac93e2e39937748b672613ff01d672bd42c9a1d14970de944575479"
_SOURCE_SHA256 = "0d9a75dfed2f1b266ccaa75078de70117cf82e03789a789d4217637557ca4dd5"
if not _PARTS:
    raise SystemExit("ABORT: R654 decision-data payload missing")
compressed = base64.b64decode("".join(p.read_text(encoding="ascii").strip() for p in _PARTS), validate=True)
if hashlib.sha256(compressed).hexdigest() != _COMPRESSED_SHA256:
    raise SystemExit("ABORT: R654 decision-data compressed hash mismatch")
source = lzma.decompress(compressed, format=lzma.FORMAT_XZ)
if hashlib.sha256(source).hexdigest() != _SOURCE_SHA256:
    raise SystemExit("ABORT: R654 decision-data source hash mismatch")
exec(compile(source, str(_PARTS[0]), "exec"), globals(), globals())
