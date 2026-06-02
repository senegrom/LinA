#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R494 probe: inspect where scribal-hand data lives and its coverage."""
import sys, json, collections
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

print(f"type(raw) = {type(raw)}")
vals = list(raw.values())
print(f"N records = {len(vals)}")

# All keys present across records
allkeys = collections.Counter()
for r in vals:
    if isinstance(r, dict):
        for k in r.keys():
            allkeys[k] += 1
print("\nALL FIELDS (key -> #records carrying it):")
for k, c in allkeys.most_common():
    print(f"  {k:30s} {c}")

# Which fields could be hand attribution?
print("\nCandidate hand fields present?:")
for cand in ("scribe", "hand", "scribalHand", "gorila", "hands", "writer"):
    print(f"  {cand!r:15s} -> {allkeys.get(cand,0)} records")

# Sample a few records' scribe values
print("\nSAMPLE scribe values (first 25 non-empty):")
seen = 0
for k, r in raw.items():
    if not isinstance(r, dict):
        continue
    sc = r.get("scribe")
    if sc:
        print(f"  {k:18s} support={r.get('support')!r:14s} site={r.get('site')!r:18s} scribe={sc!r}")
        seen += 1
        if seen >= 25:
            break

# Distinct support values
print("\nDISTINCT support values:")
for s, c in collections.Counter((r.get('support') or '(none)') for r in vals if isinstance(r, dict)).most_common():
    print(f"  {s!r:20s} {c}")

# Distinct site values
print("\nDISTINCT site values (top 30):")
for s, c in collections.Counter((r.get('site') or '(none)') for r in vals if isinstance(r, dict)).most_common(30):
    print(f"  {s!r:22s} {c}")
