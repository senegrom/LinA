#!/usr/bin/env python3
"""Check what U+10700+ characters appear as 'tokens' -- syllables vs separators."""
import json
from pathlib import Path
from collections import Counter
import unicodedata

p = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.load(p.open(encoding="utf-8"))

c = Counter()
for k, v in data.items():
    for w in v.get("transliteratedWords", []) or []:
        if not w:
            continue
        # only consider tokens entirely in U+10700..U+1077F or U+10100..U+101FF range
        for ch in w:
            cp = ord(ch)
            if cp >= 0x10000:
                c[(ch, cp)] += 1
                break

# Print all distinct chars in U+10000+ range
for (ch, cp), n in c.most_common(30):
    try:
        name = unicodedata.name(ch)
    except ValueError:
        name = "?"
    # use ascii-safe printing
    print(f"  U+{cp:05X}  count={n:5d}  name={name!r}")
