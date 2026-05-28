"""Inspect the structure of inscription records to understand schema for R345."""
from __future__ import annotations
import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.loads(DATA.read_text(encoding="utf-8"))

print(f"Total inscriptions: {len(d)}")

# First record
first_key = next(iter(d))
print(f"\nFirst key: {first_key}")
print(f"First record keys: {list(d[first_key].keys())}")
print(f"First record value:")
for k, v in d[first_key].items():
    sv = repr(v)
    if len(sv) > 200:
        sv = sv[:200] + "..."
    print(f"  {k!r}: {sv}")

# Check a few more records for schema consistency
print("\n--- Sampling 5 records for schema fields ---")
schema_keys = Counter()
for i, (k, v) in enumerate(d.items()):
    for sk in v.keys():
        schema_keys[sk] += 1
    if i < 5:
        print(f"\n[{k}] keys: {sorted(v.keys())}")
print(f"\nTotal records: {sum(1 for _ in d)}")
print(f"Schema-key frequencies (across all records):")
for k, c in schema_keys.most_common(40):
    print(f"  {c:5d}  {k}")

# Inspect what's in 'site', 'support', 'transliteratedWords'
print("\n--- Sample sites ---")
sites = Counter()
supports = Counter()
for k, v in d.items():
    s = v.get("site")
    if s:
        sites[s] += 1
    sup = v.get("supportName") or v.get("support") or v.get("supportType")
    if sup:
        supports[sup] += 1
print(f"Sites (top 20):")
for s, c in sites.most_common(20):
    print(f"  {c:5d}  {s}")
print(f"\nSupport (top 20):")
for s, c in supports.most_common(20):
    print(f"  {c:5d}  {s}")

# Inspect what data they have around numerals / logograms
print("\n--- Sample record with content ---")
sample_with_content = None
for k, v in d.items():
    if v.get("transliteratedWords") and len(v.get("transliteratedWords", [])) > 2:
        sample_with_content = (k, v)
        break
if sample_with_content:
    k, v = sample_with_content
    print(f"key={k}")
    for kk, vv in v.items():
        sv = repr(vv)
        if len(sv) > 400:
            sv = sv[:400] + "..."
        print(f"  {kk}: {sv}")
