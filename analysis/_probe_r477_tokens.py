"""Probe for R477: confirm exact token spellings of the chancery operators and
inspect data structure before building the function-word census.
Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

print("N records:", len(data))
print("record value types:", collections.Counter(type(v).__name__ for v in data.values()))

# raw[0] KeyErrors -> confirm dict keys are string ids
ks = list(data.keys())
print("first 5 keys:", ks[:5])

# field inventory
fields = collections.Counter()
for v in data.values():
    if isinstance(v, dict):
        for f in v.keys():
            fields[f] += 1
print("\nFIELDS (count of records carrying each):")
for f, c in fields.most_common():
    print("  %-26s %d" % (f, c))

# sample a record with transliteratedWords
for tid, v in data.items():
    if isinstance(v, dict) and v.get("transliteratedWords"):
        print("\nSAMPLE record id=%s site=%s support=%s" % (tid, v.get("site"), v.get("support")))
        print("  transliteratedWords:", v.get("transliteratedWords")[:30])
        print("  words:", (v.get("words") or [])[:10] if "words" in v else "(no 'words')")
        print("  glyph keys present:", [k for k in v.keys() if "glyph" in k.lower() or "word" in k.lower()])
        break

# ----- exact spelling confirmation for the candidate operators -----
# Build a global token frequency over transliteratedWords, then probe the
# variants we care about.
tok_records = collections.defaultdict(set)   # token -> set of record-ids
tok_count = collections.Counter()            # token -> raw occurrences
for tid, v in data.items():
    if not isinstance(v, dict):
        continue
    for t in (v.get("transliteratedWords") or []):
        s = str(t)
        tok_count[s] += 1
        tok_records[s].add(tid)

def show(label, predicate):
    print("\n--- %s ---" % label)
    hits = sorted(((t, tok_count[t], len(tok_records[t])) for t in tok_count if predicate(t)),
                  key=lambda x: -x[1])
    for t, c, d in hits[:25]:
        # show repr so we can see hidden subscripts / unicode
        print("  %-22r occ=%-4d docs=%d" % (t, c, d))
    if not hits:
        print("  (none)")

show("contains 'KU-RO'", lambda t: "KU-RO" in t)
show("contains 'KI-RO'", lambda t: "KI-RO" in t)
show("contains 'PO-TO'", lambda t: "PO-TO" in t)
show("starts 'SA-RA'", lambda t: t.startswith("SA-RA"))
show("starts 'A-DU'", lambda t: t.startswith("A-DU") or t == "A-DU")
show("contains 'TO-SO'", lambda t: "TO-SO" in t)
show("contains subscript RA2/RA₂", lambda t: "RA2" in t or "RA₂" in t)

# top 60 tokens overall (to eyeball what's frequent: names? logograms? operators?)
print("\n--- TOP 60 tokens overall (occ) ---")
for t, c in tok_count.most_common(60):
    print("  %-22r occ=%-4d docs=%d" % (t, c, len(tok_records[t])))
