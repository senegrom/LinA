"""Probe: findspot distribution among HT TABLETS only (the dossier units),
tablet ID/name pattern, and scribe coverage among tablets. Calibrates the
findspot-validation base rate."""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

ht = {k: r for k, r in data.items()
      if isinstance(r, dict) and (r.get("site") or "").strip() == "Haghia Triada"}
tablets = {k: r for k, r in ht.items() if (r.get("support") or "").strip() == "Tablet"}
roundels = {k: r for k, r in ht.items() if (r.get("support") or "").strip() == "Roundel"}

print(f"HT tablets: {len(tablets)}; HT roundels: {len(roundels)}")

# findspot distribution among tablets
fs = collections.Counter((r.get("findspot") or "").strip() for r in tablets.values())
print("\nHT TABLET findspot distribution:")
for f, n in fs.most_common():
    print(f"  {f!r:<40} {n}  ({100*n/len(tablets):.1f}%)")

# base rate: fraction of tablet-pairs sharing a findspot
import itertools
keys = [k for k, r in tablets.items() if (r.get("findspot") or "").strip()]
fsmap = {k: (tablets[k].get("findspot") or "").strip() for k in keys}
same = 0
tot = 0
for a, b in itertools.combinations(keys, 2):
    tot += 1
    if fsmap[a] == fsmap[b]:
        same += 1
print(f"\nfindspot base rate among tablets w/ findspot ({len(keys)} tablets):")
print(f"  same-findspot pairs: {same}/{tot} = {100*same/tot:.2f}%")

# scribe coverage among tablets
sc = sum(1 for r in tablets.values() if (r.get("scribe") or "").strip())
print(f"\ntablets with scribe: {sc}/{len(tablets)} ({100*sc/len(tablets):.0f}%)")
scc = collections.Counter((r.get("scribe") or "").strip() for r in tablets.values() if (r.get("scribe") or "").strip())
print(f"distinct tablet scribes: {len(scc)}")
for s, n in scc.most_common(15):
    print(f"  {s:<24} {n}")

# scribe base rate
keys2 = [k for k, r in tablets.items() if (r.get("scribe") or "").strip()]
scmap = {k: (tablets[k].get("scribe") or "").strip() for k in keys2}
same2 = sum(1 for a, b in itertools.combinations(keys2, 2) if scmap[a] == scmap[b])
tot2 = len(keys2) * (len(keys2) - 1) // 2
print(f"\nscribe base rate among scribe-attributed tablets ({len(keys2)}):")
print(f"  same-scribe pairs: {same2}/{tot2} = {100*same2/tot2:.2f}%")

# tablet name pattern (for GORILA-set cross-ref like HT 1-series, HT Wc, HT Zb)
names = sorted((r.get("name") or k) for k, r in tablets.items())
print(f"\nsample tablet names: {names[:30]}")
# does scribe field carry GORILA-set info (HT Wc, HT 1, etc.)?
print("\nscribe strings (these encode GORILA series/hand):")
for s in sorted(scc):
    print(f"  {s!r}")
