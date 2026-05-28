"""Locate the canonical sign label for 'RA2' in the LinA corpus.

R348 reports RA2 occurrences=49 with P_final=79.6%, chi-square p=2.2e-10.
That implies SOME label form must be present. Search broadly.
"""
import json
import re
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, "r", encoding="utf-8") as f:
    d = json.load(f)

# Variants of RA2 to look for
candidates = ["RA2", "RA₂", "RA2-", "-RA2", "RA-2", "RA²", "RA<2>"]

# Also: enumerate every sign that appears in the corpus and find ones
# containing letter 'R' followed by 'A' and a subscript digit.
sign_counter = Counter()
all_tokens = []

for tid, rec in d.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        all_tokens.append(s)
        if "-" in s:
            for p in s.split("-"):
                sign_counter[p] += 1
        else:
            sign_counter[s] += 1

# Filter signs whose strings start with 'RA' (any kind)
print("Signs starting with 'RA' (top 50):")
for sign, c in sorted(sign_counter.items(), key=lambda kv: -kv[1])[:200]:
    if sign.startswith("RA"):
        print(f"  {repr(sign):<20} count={c}")
print()

# Subscript-digit signs (any sign containing ₀-₉)
print("Signs containing subscript digits (top 50):")
for sign, c in sorted(sign_counter.items(), key=lambda kv: -kv[1])[:400]:
    if any(0x2080 <= ord(ch) <= 0x2089 for ch in sign):
        print(f"  {repr(sign):<20} count={c}")
print()

# Search across token strings for RA-then-subscript pattern
sub_pat = re.compile(r"RA[₀-₉]")
hits = Counter()
for tid, rec in d.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for w in tw:
        s = str(w).strip()
        if sub_pat.search(s):
            hits[s] += 1
print(f"Tokens containing RA + subscript-digit (count={len(hits)}):")
for tok, c in sorted(hits.items(), key=lambda kv: -kv[1])[:30]:
    print(f"  {repr(tok):<30} {c}")
