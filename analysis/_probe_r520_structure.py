"""R520 probe -- confirm inscriptions.json structure and the fields the
record-linkage round will use (transliteratedWords, words, site, support).
Stdlib only.  Python 3.14.  No PYTHONIOENCODING."""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
raw = json.load(open(DATA, "r", encoding="utf-8"))
print("top-level type:", type(raw).__name__)
recs = [r for r in raw.values() if isinstance(r, dict)]
print("n dict records:", len(recs))

keys = collections.Counter()
for r in recs:
    for k in r.keys():
        keys[k] += 1
print("FIELDS (field -> #records carrying it):")
for k, c in keys.most_common():
    print(f"   {k:30s} {c}")

# support distribution
sup = collections.Counter((r.get("support") or "(none)").strip() for r in recs)
print("\nSUPPORT distribution:")
for s, c in sup.most_common(25):
    print(f"   {s:35s} {c}")

# site distribution
site = collections.Counter((r.get("site") or "(none)").strip() for r in recs)
print("\nSITE distribution:")
for s, c in site.most_common(25):
    print(f"   {s:25s} {c}")

# sample a few HT tablets
print("\nSAMPLE HT tablets:")
shown = 0
for tid, r in raw.items():
    if not isinstance(r, dict):
        continue
    if r.get("support") == "Tablet" and r.get("site") == "Haghia Triada":
        print(f"  --- {tid}  scribe={r.get('scribe')!r} findspot={r.get('findspot')!r}")
        print(f"      transliteratedWords: {r.get('transliteratedWords')}")
        print(f"      words: {repr(r.get('words'))[:160]}")
        shown += 1
        if shown >= 4:
            break

# how many records carry a 'findspot'?
fs = sum(1 for r in recs if (r.get("findspot") or "").strip())
print(f"\nrecords with non-empty findspot: {fs}")
# key type of 'words'
wtypes = collections.Counter(type(r.get("words")).__name__ for r in recs)
print("type of 'words' field:", dict(wtypes))
twtypes = collections.Counter(type(r.get("transliteratedWords")).__name__ for r in recs)
print("type of 'transliteratedWords':", dict(twtypes))
