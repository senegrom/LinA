"""Probe: confirm data structure + look at a few multi-entry admin tablets, for R525."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))
print("type(data) =", type(data).__name__, "len =", len(data))

# field census
fld = Counter()
sample_keys = list(data.keys())[:5]
print("sample ids:", sample_keys)
for tid, rec in data.items():
    if isinstance(rec, dict):
        for k in rec.keys():
            fld[k] += 1
print("\nfields (count over records):")
for k, c in fld.most_common():
    print(f"  {k:30s} {c}")

# inspect a few well-known multi-entry HT tablets
print("\n=== sample tablets ===")
for tid in ("HT13", "HT2", "HT86a", "HT116a", "HT85a", "HT100", "HT9a", "HT88"):
    rec = data.get(tid)
    if not isinstance(rec, dict):
        print(f"\n{tid}: NOT FOUND")
        continue
    tw = rec.get("transliteratedWords") or []
    print(f"\n--- {tid}  site={rec.get('site')!r} support={rec.get('support')!r} ---")
    print("  transliteratedWords (repr):")
    # print line by line splitting on \n
    line = []
    for t in tw:
        if t == "\n":
            print("    LINE:", line)
            line = []
        else:
            line.append(t)
    if line:
        print("    LINE:", line)
