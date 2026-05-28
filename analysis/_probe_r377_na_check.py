#!/usr/bin/env python3
"""Check if JA-SA-SA-RA-MA-NA is in the corpus."""
from __future__ import annotations
import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
INSCR_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

c = Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict): continue
    tw = rec.get('transliteratedWords') or []
    for w in tw:
        s = str(w).strip()
        if not s: continue
        c[s] += 1

for tok in ['JA-SA-SA-RA-MA-NA', 'JA-SA-SA-RA-NA', 'KI-RE-TA-NA',
            'JA-SA-SA-RA-ME', 'A-RE-SA-NA', 'PI-TE-RI']:
    print(f"{tok!r}: {c.get(tok, 0)}")
