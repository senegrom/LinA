"""Probe: learn the exact animal-logogram + M/F encoding in lineara.xyz.

Print every record bearing an animal logogram (OVIS/CAP/SUS/BOS/EQU and the
*21/*22 sign families), showing transliteratedWords, words/glyph codepoints,
site, support -- so we can see HOW male/female is written before the census.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))
vals = [r for r in data.values() if isinstance(r, dict)]
print("N records (dict):", len(vals))

# field-name discovery
allkeys = collections.Counter()
for r in vals:
    for k in r:
        allkeys[k] += 1
print("ALL KEYS (count):", dict(allkeys))
print()

# show a couple of full sample records verbatim
print("=" * 70)
print("SAMPLE RECORD #0:")
for k, v in list(vals[0].items()):
    print(f"  {k!r}: {v!r}")
print()

# Animal logogram patterns. The transliteratedWords use Latin tags like
# OVIS, CAP, SUS, BOS, EQU and *21/*22. Search broadly.
ANIMAL_RE = re.compile(r"(OVIS|CAP|SUS|BOS|EQU|\*2[12]|\*23|\*2[4-9])")


def tw_of(r):
    return [str(t) for t in (r.get("transliteratedWords") or [])]


# Collect all distinct transliterated tokens containing an animal tag.
animal_tokens = collections.Counter()
records_with_animal = []
for tid, r in data.items():
    if not isinstance(r, dict):
        continue
    toks = tw_of(r)
    hit = False
    for t in toks:
        if ANIMAL_RE.search(t):
            animal_tokens[t.strip()] += 1
            hit = True
    if hit:
        records_with_animal.append(tid)

print("=" * 70)
print(f"Records with >=1 animal-tag token: {len(records_with_animal)}")
print(f"Distinct animal-tag tokens: {len(animal_tokens)}")
print()
print("ALL animal-tag tokens (token -> count):")
for tok, n in animal_tokens.most_common():
    cps = " ".join(f"U+{ord(c):04X}" for c in tok)
    print(f"  {tok!r:30s} x{n:<4d} | {cps}")
print()

# Now print a handful of full records to see words/glyph fields alongside the
# transliteration, focusing on OVIS/CAP/SUS/BOS so we can read the M/F encoding.
print("=" * 70)
print("FULL RECORDS bearing OVIS/CAP/SUS/BOS (first 12):")
shown = 0
for tid in records_with_animal:
    r = data[tid]
    toks = tw_of(r)
    if not any(re.search(r"(OVIS|CAP|SUS|BOS)", t) for t in toks):
        continue
    print("-" * 66)
    print(f"  id={tid}  site={r.get('site')!r}  support={r.get('support')!r}")
    print(f"  scribe={r.get('scribe')!r}  findspot={r.get('findspot')!r}")
    print(f"  transliteratedWords ({len(toks)}): {toks}")
    # any 'words' / 'glyph' style field?
    for k in ("words", "glyph", "glyphs", "rawWords", "signs"):
        if k in r:
            v = r[k]
            print(f"  {k}: {v!r}")
            if isinstance(v, list):
                for item in v:
                    if isinstance(item, str):
                        cps = " ".join(f"U+{ord(c):04X}" for c in item)
                        print(f"      {item!r} -> {cps}")
    shown += 1
    if shown >= 12:
        break
print()
print("DONE PROBE")
