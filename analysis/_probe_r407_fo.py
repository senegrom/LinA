"""R407 probe: FOZc1 and ARKHZc8 context details."""
from __future__ import annotations

import json
from pathlib import Path
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

for tid in ("FOZc1", "ARKHZc8", "KH84", "KH19", "KH11"):
    rec = inscr.get(tid)
    if not rec:
        print(f"{tid}: NOT FOUND")
        continue
    print(f"\n=== {tid} ===")
    for k in ("site", "support", "context", "scribe", "period", "comments", "linkage", "publication", "description"):
        v = rec.get(k)
        if v:
            print(f"  {k}: {v}")
    tw = [str(t) for t in (rec.get("transliteratedWords") or [])]
    cleaned = [t.strip() for t in tw if t.strip() and t.strip() not in {"𐄁", "—", "\n"}]
    print(f"  tokens: {cleaned}")
    print(f"  all fields: {sorted(rec.keys())}")
