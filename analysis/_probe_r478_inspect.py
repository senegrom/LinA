"""Probe: inspect a few HT ledger tablets in FULL to learn the field names and
how ENTRIES/lines are delimited (word-dividers, line markers, the `words`/glyph
layout vs transliteratedWords). Throwaway."""
from __future__ import annotations
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

print("N records:", len(data))

# what are the top-level fields on a record?
sample_key = None
for k, v in data.items():
    if isinstance(v, dict):
        sample_key = k
        break
print("first key:", sample_key)
print("fields on a record:", sorted(data[sample_key].keys()))
print()

# Inspect several canonical HT GRA/personnel/allocation ledgers in full.
TARGETS = ["HT1", "HT2", "HT9a", "HT9b", "HT13", "HT88", "HT100", "HT116a",
           "HT123a", "HT86a", "HT94a", "HT85a", "KH7a"]
for tid in TARGETS:
    rec = data.get(tid)
    if rec is None:
        # try a/b variants
        print(f"--- {tid}: NOT FOUND ---")
        continue
    print("=" * 70)
    print(f"TABLET {tid}")
    print("  site    :", rec.get("site"))
    print("  support :", rec.get("support"))
    print("  scribe  :", rec.get("scribe"))
    tw = rec.get("transliteratedWords") or []
    print("  transliteratedWords (len=%d):" % len(tw))
    # show with explicit markers for newline / dividers
    rendered = []
    for t in tw:
        if t == "\n":
            rendered.append("<NL>")
        elif t == "\U00010101":
            rendered.append("<DIV>")
        elif t == "\U00010100":
            rendered.append("<DIV2>")
        elif t == "":
            rendered.append("<EMPTY>")
        else:
            rendered.append(repr(t))
    print("    ", " ".join(rendered))
    # also check if there's a 'words' / glyph field
    for fld in ("words", "glyph", "glyphs", "text", "inscription"):
        if fld in rec:
            print(f"  field '{fld}':", repr(rec[fld])[:300])
    print()

# Tabulate the inventory of separator-ish tokens across the whole corpus
sep_counter = Counter()
for v in data.values():
    if not isinstance(v, dict):
        continue
    for t in (v.get("transliteratedWords") or []):
        if not isinstance(t, str):
            continue
        if t == "\n":
            sep_counter["<NL>"] += 1
        elif t == "\U00010101":
            sep_counter["<DIV 10101>"] += 1
        elif t == "\U00010100":
            sep_counter["<DIV 10100>"] += 1
        elif t == "":
            sep_counter["<EMPTY>"] += 1
        elif t in ("—", "–", "|", ":", "·"):
            sep_counter[f"<{t}>"] += 1
print("=" * 70)
print("Separator-token frequencies across the whole corpus:")
for k, c in sep_counter.most_common():
    print(f"  {k:<14} {c}")
