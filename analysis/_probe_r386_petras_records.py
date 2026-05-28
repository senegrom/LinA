"""Probe: Petras records detail."""
import json
import sys
import re
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

petras = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    if site == "Petras":
        petras.append((tid, rec))

print(f"PETRAS: {len(petras)} inscriptions")
print()
for tid, rec in petras:
    print(f"=== {tid} ===")
    print(f"  keys: {list(rec.keys())}")
    for k, v in rec.items():
        if k in ("transliteratedWords", "rawText", "comments"):
            print(f"  {k}: {v!r}")
        else:
            print(f"  {k}: {v!r}")
    print()
