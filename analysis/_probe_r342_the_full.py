#!/usr/bin/env python3
"""Probe Thera entries in full."""
import json
from pathlib import Path
from collections import Counter

p = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.load(p.open(encoding="utf-8"))

# THE entries
print("--- All Thera entries ---")
the_entries = [(k, v) for k, v in data.items() if v.get("site") == "Thera"]
print(f"Total Thera: {len(the_entries)}")
sup = Counter(v.get("support", "?") for k, v in the_entries)
print("Supports:", dict(sup))
print()
for k, v in the_entries:
    tw = v.get("transliteratedWords", [])
    tw_words = [w for w in tw if w and w not in ("\n",) and not w.startswith("𐄁")]
    # filter pure numerals out
    print(f"  {k}  support={v.get('support','?')!r}  tw={tw_words!r}")

# get a sense of what counts as a "token"
print("\n--- examples of transliteratedWords from HT ---")
ht_entries = [(k, v) for k, v in data.items() if v.get("site") == "Haghia Triada"][:3]
for k, v in ht_entries:
    print(f"  {k}: tw={v.get('transliteratedWords',[])[:30]}")
