"""Probe the structure of inscriptions.json for *301 occurrences."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

print("Type:", type(inscr).__name__, "Count:", len(inscr))

# Pick a sample
keys = list(inscr.keys())[:3]
for k in keys:
    rec = inscr[k]
    print("\n", k)
    print(" keys:", list(rec.keys()) if isinstance(rec, dict) else "NOT_DICT")
    if isinstance(rec, dict):
        for kk in ("site", "support", "transliteratedWords", "transliteration", "scribe", "publicationName"):
            if kk in rec:
                v = rec[kk]
                if isinstance(v, list):
                    print(f"  {kk}: {v[:30]}")
                else:
                    print(f"  {kk}: {v!r}")

# Now look for *301
print("\n\n=== HUNTING *301 ===")
star301_count = 0
star301_seen_tokens = Counter()
star301_inscr_keys = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    found_here = False
    for t in tw:
        s = str(t)
        if "301" in s and "*" in s:
            star301_seen_tokens[s] += 1
            found_here = True
        # Also check raw *301
        if "*301" in s:
            found_here = True
    if found_here:
        star301_count += 1
        if len(star301_inscr_keys) < 5:
            star301_inscr_keys.append(tid)

print("Inscriptions with *301:", star301_count)
print("Token forms containing *301 (top 30):")
for tok, cnt in star301_seen_tokens.most_common(30):
    print(f"  {cnt:3d}  {tok!r}")
print("Sample inscription IDs:", star301_inscr_keys)

# Also check Unicode Linear A range for *301 sign
# Linear A is at U+10600-U+1077F
print("\n=== SCAN UNICODE 1060x-1077F ===")
unicode_signs = Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for t in tw:
        s = str(t)
        for c in s:
            if 0x10600 <= ord(c) <= 0x1077F:
                unicode_signs[c] += 1
print("Top 20 Linear A Unicode chars:")
for c, cnt in unicode_signs.most_common(20):
    print(f"  U+{ord(c):05X}  count={cnt}  char={c!r}")
