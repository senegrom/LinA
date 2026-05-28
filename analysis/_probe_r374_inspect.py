"""Probe R374 - inspect inscription data structure."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.load(open(DATA, encoding="utf-8"))
print(f"Total inscriptions: {len(d)}")
print()

# Sample first 5
keys = list(d.keys())
for k in keys[:3]:
    print(f"=== {k} ===")
    rec = d[k]
    for field, val in rec.items():
        val_repr = repr(val)[:200]
        print(f"  {field}: {val_repr}")
    print()
