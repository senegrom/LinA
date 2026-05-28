"""Inspect HTWa records where *301 appears in a compound or with other tokens."""
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(CORPUS_PATH, encoding="utf-8") as f:
    data = json.load(f)

ht_wa = {k: v for k, v in data.items() if k.startswith("HTWa")}

# Find all HTWa records that mention *301 in *any* form (compound or alone)
mentions_301 = []
for k, v in ht_wa.items():
    tw = v.get("transliteratedWords", []) or []
    for t in tw:
        if "*301" in t:
            mentions_301.append((k, v, tw))
            break

print(f"Total HTWa records mentioning *301 (in any form): {len(mentions_301)}")

# Tabulate which exact tokens carry *301
tok_counter = Counter()
for k, v, tw in mentions_301:
    for t in tw:
        if "*301" in t:
            tok_counter[t] += 1
print("\nDistinct *301-containing tokens on HTWa:")
for t, c in tok_counter.most_common():
    print(f"  {c:>4}  {t}")

# Show compound ones (not bare *301)
print("\n===== COMPOUND *301 RECORDS =====")
for k, v, tw in mentions_301:
    has_compound = any(("*301" in t and t != "*301") for t in tw)
    if has_compound:
        print(f"  {k} scribe={v.get('scribe')!r}")
        print(f"      tw={tw}")
        print(f"      pi={v.get('parsedInscription')!r}")
        print(f"      trans={v.get('transcription')!r}")

# Check also: are there HTWa records with *301 + other tokens together?
print("\n===== HTWa with *301 AND OTHER non-divider tokens =====")
DIVIDERS = {"𐄁", "—", "\n", ""}
for k, v in ht_wa.items():
    tw = v.get("transliteratedWords", []) or []
    if "*301" not in tw:
        continue
    other = [t for t in tw if t not in DIVIDERS and t != "*301"]
    if other:
        print(f"  {k}: other_tokens={other!r}  full_tw={tw}")

# Sanity check: nodules where ONLY *301 appears (and dividers)
only_301 = 0
for k, v in ht_wa.items():
    tw = v.get("transliteratedWords", []) or []
    if "*301" not in tw:
        continue
    other = [t for t in tw if t not in DIVIDERS and t != "*301"]
    if not other:
        only_301 += 1
print(f"\nHTWa nodules with ONLY *301 (no other tokens): {only_301}")

# Scribal breakdown of *301 nodules
print("\n===== *301 NODULES BY SCRIBE =====")
star301_only = [(k, v) for k, v in ht_wa.items() if "*301" in (v.get("transliteratedWords", []) or [])]
scribe_counter = Counter()
for k, v in star301_only:
    sc = (v.get("scribe") or "UNATTRIB").strip() or "UNATTRIB"
    scribe_counter[sc] += 1
for s, c in scribe_counter.most_common():
    print(f"  {c:>4}  {s}")

# Findspots for the *301 corpus
print("\n===== *301 NODULES BY FINDSPOT =====")
fs_counter = Counter()
for k, v in star301_only:
    fs = v.get("findspot") or "?"
    fs_counter[fs] += 1
for f, c in fs_counter.most_common():
    print(f"  {c:>4}  {f}")
