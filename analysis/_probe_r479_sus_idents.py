"""Probe 4: is SUS (pig) attested as a logogram? Check 'SU'/'SUS' tokens, OVIS,
and dump the full ZA22 / PH31a / PH31b flock-list records to read sex-split
flock composition + support context (admin vs cult).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))


def tw_of(r):
    return [str(t) for t in (r.get("transliteratedWords") or [])]


# SUS / OVIS / EQU explicit search.
print("Search for SUS / OVIS / EQU as standalone logograms:")
for tag in ("SUS", "OVIS", "EQU"):
    hits = []
    for tid, r in data.items():
        if not isinstance(r, dict):
            continue
        for tok in tw_of(r):
            if tag in tok:
                hits.append((tid, tok.strip()))
    print(f"  {tag}: {len(hits)} hits -> {hits[:20]}")
print()

# 'SU' bare token (syllabogram) count, to make sure we don't conflate w/ SUS.
su_bare = sum(1 for r in data.values() if isinstance(r, dict)
              for tok in tw_of(r) if tok.strip() == "SU")
print(f"bare 'SU' (syllabogram) tokens: {su_bare}  (NOT pig)")
print()

# Dump the key flock records.
print("=" * 72)
for tid in ("PH(?)31a", "PH(?)31b", "ZA22", "ZA9", "ZA26a", "ZA26b",
            "HT132", "HT136a", "THEtab.4", "HT30"):
    r = data.get(tid)
    if not isinstance(r, dict):
        print(f"  {tid}: NOT FOUND")
        continue
    print(f"{tid}  site={r.get('site')!r}  support={r.get('support')!r}  "
          f"scribe={r.get('scribe')!r}")
    print(f"   tw: {tw_of(r)}")
    print()
print("DONE PROBE 4")
