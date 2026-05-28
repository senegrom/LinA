"""Probe: confirm corpus loads & basic A-TA-NA family detection works."""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ROOT = Path("E:/OneDrive/Coding/LinA")
INSCR_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

data = json.load(INSCR_PATH.open(encoding="utf-8"))
print(f"Loaded {len(data)} inscriptions.")

# Verify ata-na presence
target = ["A-TA-NA", "A-TA-NA-JE", "A-TA-NA-TE"]
hits = []
for tab_id, entry in data.items():
    if not isinstance(entry, dict):
        continue
    tw = entry.get("transliteratedWords") or []
    for t in target:
        if t in tw:
            hits.append((tab_id, t, entry.get("site"), entry.get("support")))
for h in hits:
    print(h)
