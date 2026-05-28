#!/usr/bin/env python3
"""Quick probe: check if I-DA-MA-TE has any ME-variants."""
from __future__ import annotations
import json, re, sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
INSCR_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

freq = Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    for w in tw:
        s = str(w).strip()
        if 'DA-MA' in s or 'DA-ME' in s or 'I-DA' in s:
            freq[s] += 1

for tok, c in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0])):
    print(f"  {tok:<28} {c:>3}")
