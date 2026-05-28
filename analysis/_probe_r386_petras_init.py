"""Probe: identify Petras inscriptions in the corpus."""
import json
import re
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

print(f"TOTAL INSCRIPTIONS: {len(inscr)}")
print()

# Inspect distinct site values
sites = collections.Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    sites[site] += 1

print("SITES (sorted):")
for s, n in sorted(sites.items()):
    print(f"  {n:4d}  {s!r}")
print()

# Look for any Petras / PE / PR / PRA tid prefix
print("INSCRIPTION ID PREFIXES (3-char):")
prefixes = collections.Counter()
for tid in inscr.keys():
    if isinstance(tid, str):
        pre = tid[:5]
        prefixes[pre] += 1
for p, n in sorted(prefixes.items(), key=lambda kv: -kv[1])[:60]:
    print(f"  {n:4d}  {p!r}")
print()

# Sample records that mention Petras anywhere
print("RECORDS MENTIONING 'Petras' OR 'PE' OR 'PR':")
petras_count = 0
for tid, rec in list(inscr.items())[:5]:
    print(f"  {tid}: keys={list(rec.keys()) if isinstance(rec, dict) else 'N/A'}")
