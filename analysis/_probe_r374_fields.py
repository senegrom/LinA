"""Probe R374 - distribution of support, findspot, site fields."""
import json
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.load(open(DATA, encoding="utf-8"))

sup_c = collections.Counter()
fs_c = collections.Counter()
site_c = collections.Counter()
ctx_c = collections.Counter()

for tid, rec in d.items():
    if not isinstance(rec, dict):
        continue
    sup_c[rec.get("support", "") or "(none)"] += 1
    fs_c[(rec.get("findspot", "") or "(none)")[:50]] += 1
    site_c[rec.get("site", "") or "(none)"] += 1
    ctx_c[rec.get("context", "") or "(none)"] += 1


print("=== SUPPORTS (top 20) ===")
for k, v in sup_c.most_common(20):
    print(f"  {v:5d}  {k!r}")
print()
print("=== SITES (top 30) ===")
for k, v in site_c.most_common(30):
    print(f"  {v:5d}  {k!r}")
print()
print("=== CONTEXTS (top 10) ===")
for k, v in ctx_c.most_common(10):
    print(f"  {v:5d}  {k!r}")
