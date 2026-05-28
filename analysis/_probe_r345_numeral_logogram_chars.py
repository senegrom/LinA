"""Identify the LinA numeral and logogram unicode ranges and figure out their classification."""
from __future__ import annotations
import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.loads(DATA.read_text(encoding="utf-8"))

# Find all tokens that are entirely outside ASCII A-Z
non_ascii_tokens = Counter()
for k, e in d.items():
    twords = e.get("transliteratedWords") or []
    for w in twords:
        if not isinstance(w, str):
            continue
        ws = w.strip()
        if not ws:
            continue
        # categorize by character ranges
        if any(c > "\x7f" for c in ws) and not any('A' <= c <= 'Z' for c in ws):
            non_ascii_tokens[ws] += 1

print("Top 40 non-ASCII-only tokens (likely numerals/symbols):")
for t, c in non_ascii_tokens.most_common(40):
    # print codepoints
    cps = " ".join(f"U+{ord(ch):05X}" for ch in t)
    print(f"  {c:5d}  {t!r}  [{cps}]")

# What is U+0001076b
print("\nU+1076b is the LinA numeral '1' (unit). Linear A numerals are U+10140-U+101FF and U+1076B (unit)")
print("Linear A Unicode block: U+10600-U+1077F (syllabograms + numerals)")

# Let's identify ranges
print("\nUnicode range scan:")
char_ranges = Counter()
for t in non_ascii_tokens:
    for c in t:
        cp = ord(c)
        if cp < 128:
            continue
        # Bucket
        if 0x10140 <= cp <= 0x1018F:
            char_ranges["10140-1018F (Aegean numbers)"] += 1
        elif 0x10600 <= cp <= 0x107FF:
            char_ranges[f"10600-107FF (LinA range)"] += 1
        else:
            char_ranges[f"other (U+{cp:05X})"] += 1
print(char_ranges.most_common())
