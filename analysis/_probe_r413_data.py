"""Probe: inspect corpus structure for R413."""
from __future__ import annotations
import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.loads(DATA.read_text(encoding="utf-8"))
print("type", type(d).__name__, "len", len(d))
keys = list(d.keys())
print("first 5 keys:", keys[:5])
sample = d[keys[0]]
print("sample fields:", sorted(sample.keys()))
import pprint
pprint.pprint(sample)
print("=" * 60)

# Field coverage
fieldc = Counter()
for k, e in d.items():
    for f in e:
        fieldc[f] += 1
print("field coverage:")
for f, c in fieldc.most_common():
    print(f"  {f:<30s} {c}")
print("=" * 60)

# look for libation tokens
LIB = ["A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "U-NA-KA-NA-SI",
       "I-PI-NA-MA", "SI-RU-TE", "A-SA-SA-RA-ME", "SA-SA-RA-ME"]
for tok in LIB:
    cnt = 0
    sites = Counter()
    for k, e in d.items():
        tw = e.get("transliteratedWords") or []
        if isinstance(tw, list) and tok in tw:
            cnt += 1
            sites[(e.get("site") or "?")] += 1
    print(f"{tok:<22s} {cnt:>3d}  {dict(sites)}")
print("=" * 60)

# Show a libation inscription fully
for k, e in d.items():
    tw = e.get("transliteratedWords") or []
    if isinstance(tw, list) and "JA-SA-SA-RA-ME" in tw and "A-TA-I-*301-WA-JA" in tw:
        print("ID", k, "site", e.get("site"), "support", e.get("support"))
        print("  tw:", tw)
        print("  fields:", {f: e.get(f) for f in e if f != "transliteratedWords"})
        break
