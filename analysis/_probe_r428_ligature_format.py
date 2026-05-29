"""Probe: inspect the actual ligature token format in the corpus.

Look for '+' joined tokens, see what the base/adjunct structure looks like,
and characterise the raw glyph names.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

# What keys does a record have?
sample = next(v for v in INSCR.values() if isinstance(v, dict))
print("RECORD KEYS:", sorted(sample.keys()))
print()
print("SAMPLE RECORD:")
for k, v in sample.items():
    print(f"  {k!r}: {v!r}"[:200])
print()

# Collect all '+' tokens
plus_tokens = collections.Counter()
n_inscr = 0
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    n_inscr += 1
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if "+" in s:
            plus_tokens[s] += 1

print(f"N inscriptions: {n_inscr}")
print(f"Distinct '+' tokens: {len(plus_tokens)}")
print(f"Total '+' attestations: {sum(plus_tokens.values())}")
print()
print("ALL '+' TOKENS (sorted by frequency):")
for tok, c in plus_tokens.most_common():
    # show the codepoints of each token to detect hidden unicode
    print(f"  {c:4d}  {tok!r}")
