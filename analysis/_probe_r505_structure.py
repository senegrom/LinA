#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe corpus structure + dump every occurrence-context for the R505 object-class signs."""
import sys, json, re, collections
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
raw = json.load(open(DATA, encoding="utf-8"))
print("type", type(raw), "len", len(raw))
k = next(iter(raw))
rec = raw[k]
print("first key", repr(k))
print("fields", list(rec.keys()))
for kk, vv in rec.items():
    print(f"  {kk!r}: {vv!r}")

# field census across records
field_ct = collections.Counter()
support_ct = collections.Counter()
site_ct = collections.Counter()
for rid, r in raw.items():
    if not isinstance(r, dict):
        continue
    for f in r:
        field_ct[f] += 1
    support_ct[r.get("support")] += 1
    site_ct[r.get("site")] += 1
print("\n=== FIELD CENSUS ===")
for f, c in field_ct.most_common():
    print(f"  {f}: {c}")
print("\n=== SUPPORT CENSUS ===")
for s, c in support_ct.most_common():
    print(f"  {s}: {c}")
print(f"\n=== N SITES: {len(site_ct)} ===")

# look for a record id / name field giving inscription id (e.g. KH Wc 2001)
print("\n=== sample 'name'/'id'-like fields on first 5 records ===")
for i, (rid, r) in enumerate(raw.items()):
    if i >= 5:
        break
    print(rid, {kk: r.get(kk) for kk in ("name", "id", "primaryId", "displayName", "support", "site") if kk in r})
