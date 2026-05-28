"""R399 probe: identify early MM I-II inscriptions across the LinA corpus."""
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
    inscr = json.load(f)

# Examine field schema
sample_key = next(iter(inscr))
print("SAMPLE KEY:", sample_key)
print("SAMPLE TYPE:", type(inscr[sample_key]))
if isinstance(inscr[sample_key], dict):
    print("FIELDS:", list(inscr[sample_key].keys()))
    print("EXAMPLE:")
    for k, v in inscr[sample_key].items():
        print(f"   {k}: {v!r}")

# Site frequencies
sites = collections.Counter()
contexts = collections.Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    sites[(rec.get("site") or "").strip() or "(blank)"] += 1
    contexts[(rec.get("context") or "").strip() or "(blank)"] += 1

print(f"\nTotal records: {sum(1 for r in inscr.values() if isinstance(r, dict))}")
print(f"\nSITES (N={len(sites)}):")
for s, n in sites.most_common():
    print(f"   {n:5d}  {s}")

print(f"\nCONTEXTS (N={len(contexts)}):")
for c, n in contexts.most_common():
    print(f"   {n:5d}  {c}")
