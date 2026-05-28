#!/usr/bin/env python3
"""Probe ZA admin supports."""
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

za_sups = Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get('site') or '').strip()
    if site != 'Zakros':
        continue
    sup = (rec.get('support') or '').strip()
    za_sups[sup] += 1

print("Zakros support breakdown:")
for s, n in za_sups.most_common():
    print(f"  {s:30s}  n={n}")

# Note: ZA tablets named ZA1, ZA2, ... in some catalogs would be ZAW or ZAZ
ht_sups = Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get('site') or '').strip()
    if site != 'Haghia Triada':
        continue
    sup = (rec.get('support') or '').strip()
    ht_sups[sup] += 1

print()
print("HT support breakdown:")
for s, n in ht_sups.most_common():
    print(f"  {s:40s}  n={n}")

# Check what kind of inscriptions other ZA items are
print()
print("Sample Zakros (non-stone-vessel) inscriptions:")
za_others = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get('site') or '').strip()
    if site != 'Zakros':
        continue
    sup = (rec.get('support') or '').strip().lower()
    if 'stone vessel' in sup:
        continue
    za_others.append(tid)
print(f"  Total Zakros non-stone-vessel: {len(za_others)}")
for tid in sorted(za_others)[:20]:
    rec = data[tid]
    tw = rec.get('transliteratedWords') or []
    print(f"  {tid:14s} support={rec.get('support','')!r}  tw[:8]={tw[:8]}")
