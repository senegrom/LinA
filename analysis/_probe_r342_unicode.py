#!/usr/bin/env python3
"""Inspect non-syllabic 'tokens' to refine filter."""
import json
from pathlib import Path
from collections import Counter
import re

p = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.load(p.open(encoding="utf-8"))

# Find tokens that look suspicious
suspects = Counter()
for k, v in data.items():
    for w in v.get("transliteratedWords", []) or []:
        if not w or w in ("\n", "𐄁"):
            continue
        # if it's all-ASCII letters with hyphens it's a normal token; else flag
        if re.match(r"^[A-Z][A-Z0-9_₂₃₄₅₆₇₈₉/+\-\*]+$", w):
            continue
        suspects[w] += 1

print("Suspect tokens (non-standard):")
for tk, c in suspects.most_common(50):
    # print code point for short ones
    cps = " ".join(f"U+{ord(c):04X}" for c in tk)
    print(f"  {c:5d}  {tk!r:30s}  {cps}")
