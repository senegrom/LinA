"""Check whether Akrotiri inscriptions are tagged 'Thera' or 'Akrotiri'."""
from __future__ import annotations
import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.loads(DATA.read_text(encoding="utf-8"))

sites = Counter()
findspots_for_thera = Counter()
for k, v in d.items():
    s = v.get("site") or "?"
    sites[s] += 1
    if "Thera" in s or "Akro" in s.lower():
        fs = v.get("findspot", "")
        findspots_for_thera[(s, fs)] += 1

print("Sites containing 'Thera' or 'Akrotiri':")
for k, c in sorted(sites.items()):
    if "Thera" in k or "kro" in k.lower():
        print(f"  {c:5d}  {k!r}")
print("\nFindspots for those sites:")
for (s, fs), c in findspots_for_thera.most_common(20):
    print(f"  {c:5d}  site={s!r}  fs={fs!r}")

# Also check Iouktas count
print("\nSite=Iouktas keys:")
for k, v in d.items():
    if v.get("site") == "Iouktas":
        print(f"  {k}  support={v.get('support')!r}")
