#!/usr/bin/env python3
"""Probe inscriptions.json structure for R361."""
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total inscriptions: {len(data)}")
print()

# Inspect a few keys
ks = list(data.keys())[:3]
for k in ks:
    print(f"--- {k} ---")
    rec = data[k]
    if isinstance(rec, dict):
        for key in rec:
            v = rec[key]
            vs = str(v)
            if len(vs) > 200:
                vs = vs[:200] + "..."
            print(f"  {key}: {vs}")
    print()

# Check the 11 ZA stone-vessel inscriptions
target = ['ZA4a', 'ZA8', 'ZA9', 'ZA10a', 'ZA10b', 'ZA11a', 'ZA14',
          'ZA15a', 'ZA20', 'ZA21a', 'ZAZb3']
print("=" * 60)
print("CHECKING 11 ZA STONE-VESSEL TARGETS")
print("=" * 60)
for tid in target:
    if tid in data:
        rec = data[tid]
        print(f"\n--- {tid} ---")
        print(f"  site:    {rec.get('site')}")
        print(f"  support: {rec.get('support')}")
        print(f"  period:  {rec.get('period')}")
        print(f"  transliteratedWords: {rec.get('transliteratedWords')}")
    else:
        print(f"\n[MISSING] {tid}")

print()
print("All ZA keys starting with 'ZA':")
za_keys = sorted([k for k in data.keys() if k.startswith('ZA')])
for k in za_keys:
    rec = data[k]
    sup = (rec.get('support') or '').strip() if isinstance(rec, dict) else '?'
    print(f"  {k:14s}  support='{sup}'")
