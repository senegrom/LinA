"""R407 probe: extract all *306 attestations + their inscription contexts."""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

TARGET = "*306"
hits_by_inscr: list = []
all_compound_tokens: collections.Counter = collections.Counter()
total_token_count = 0

for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    hits = [str(t).strip() for t in tw if TARGET in str(t)]
    if not hits:
        continue
    site = rec.get("site") or ""
    sup = rec.get("support") or ""
    ctx = rec.get("context") or ""
    scribe = rec.get("scribe") or ""
    hits_by_inscr.append((tid, site, sup, ctx, scribe, hits, tw))
    for h in hits:
        all_compound_tokens[h] += 1
        total_token_count += 1

print(f"TOTAL inscriptions with *306: {len(hits_by_inscr)}")
print(f"TOTAL *306 token attestations: {total_token_count}")
print()
print("All distinct *306-bearing tokens (count):")
for tok, n in all_compound_tokens.most_common():
    print(f"  {n:3d}  {tok}")
print()

print("Inscription inventory:")
print(f"{'tid':14s} {'site':18s} {'support':22s} {'context':10s} {'scribe':10s}  tokens")
print("-" * 120)
for tid, site, sup, ctx, scribe, hits, tw in hits_by_inscr:
    cleaned = [str(t).strip() for t in tw if str(t).strip() and str(t).strip() not in {"𐄁", "—", "\n"}]
    print(f"{tid:14s} {site:18s} {sup[:22]:22s} {ctx[:10]:10s} {scribe[:10]:10s}  {hits}")
    print(f"    full tokens: {cleaned[:20]}")
