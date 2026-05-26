#!/usr/bin/env python3
"""Quick probe: list all sites and their tablet counts in inscriptions.json."""
import json
from pathlib import Path

p = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.load(p.open(encoding="utf-8"))
print("Total entries:", len(data))
sites = {}
for k, v in data.items():
    s = v.get("site", "")
    sites[s] = sites.get(s, 0) + 1
for s, c in sorted(sites.items(), key=lambda x: -x[1]):
    print(f"  {c:5d}  {s!r}")

# also look at id prefix distribution
print("\n--- ID prefix distribution ---")
prefixes = {}
for k in data.keys():
    # Find boundary between letters and digits/number
    pref = ""
    for ch in k:
        if ch.isalpha():
            pref += ch
        else:
            break
    prefixes[pref] = prefixes.get(pref, 0) + 1
for p, c in sorted(prefixes.items(), key=lambda x: -x[1]):
    print(f"  {c:5d}  {p!r}")

# look at THE entries
print("\n--- THE entries ---")
the_keys = [k for k in data.keys() if k.startswith("THE")]
print(f"Number THE*: {len(the_keys)}")
for k in the_keys[:20]:
    v = data[k]
    print(f"  {k}  site={v.get('site','?')!r}  support={v.get('support','?')!r}  "
          f"tw_len={len(v.get('transliteratedWords',[]))}")

# look at Thera as site value
print("\n--- entries with 'Thera' in site name ---")
for k, v in data.items():
    s = v.get("site", "")
    if "Thera" in s or "Akrotiri" in s or "thera" in s.lower():
        print(f"  {k}  site={s!r}  support={v.get('support','?')!r}")
