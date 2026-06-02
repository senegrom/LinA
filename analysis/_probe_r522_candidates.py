"""Probe 2 for R522: inspect the top opener candidates as potential temporal
markers, and look at the closed-set / month-list hypothesis more carefully.

  - For the leading non-numeric, non-logogram openers (KA, KU, SI, RO, ZE, ...),
    print the supports + sites they head, and a few example inscriptions, to see
    whether they look like (a) commodity/count abbreviations, (b) cult-formula
    openers, or (c) anything date-like.
  - Check the libation/cult formula opener 'A-TA-I-*301-WA-JA' contexts.
  - Tabulate the small bare-syllabogram opener SET {KA,KU,SI,RO,ZE,TE,...}: do
    they pattern like a closed month-list (mutually exclusive, each heading a
    block of docs, with low ordinals)?  Or are they transaction/commodity tags?

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

DIVIDER = "\U00010101"
RULE = "—"
DAMAGE = "\U0001076b"
WS_SEP = {"", "\n", DIVIDER, RULE, "–", "·", "・", "[", "]", "?", ":", "|",
          "\U00010100", "\U00010102", DAMAGE}


def seq_of(v):
    tw = [str(t).strip() for t in (v.get("transliteratedWords") or [])]
    return [t for t in tw if t and t not in WS_SEP]


CANDS = ["KA", "KU", "SI", "RO", "ZE", "TE", "I", "TA", "*301"]

for cand in CANDS:
    docs = []
    sup = collections.Counter()
    site = collections.Counter()
    for tid, v in data.items():
        if not isinstance(v, dict):
            continue
        seq = seq_of(v)
        if seq and seq[0] == cand:
            docs.append((tid, v, seq))
            sup[(v.get("support") or "?").strip()] += 1
            site[(v.get("site") or "?").strip()] += 1
    print("=" * 70)
    print("OPENER %r  -- heads %d documents" % (cand, len(docs)))
    print("  supports:", dict(sup.most_common(6)))
    print("  sites   :", dict(site.most_common(6)))
    print("  example heads (first 6 tokens):")
    for tid, v, seq in docs[:6]:
        print("     %-10s %s" % (tid, seq[:6]))
    print()

# ---- libation/cult formula opener ----
print("#" * 70)
print("CULT FORMULA opener 'A-TA-I-*301-WA-JA' contexts:")
for tid, v in data.items():
    if not isinstance(v, dict):
        continue
    seq = seq_of(v)
    if seq and seq[0] == "A-TA-I-*301-WA-JA":
        print("  %-10s site=%-14s support=%-14s  %s"
              % (tid, (v.get("site") or "?").strip(),
                 (v.get("support") or "?").strip(), seq[:8]))
print()

# ---- mutual-exclusivity of the bare-syllabogram opener set ----
# A month-list would be (near-)mutually-exclusive: a doc headed by month-1 would
# rarely also contain month-2 etc.  A commodity/abbrev tag set would co-occur
# freely.  Measure pairwise co-occurrence within documents.
print("#" * 70)
print("Pairwise co-occurrence of opener-set tokens WITHIN documents")
print("(a month-list would be near-mutually-exclusive; a tag/commodity set co-occurs):")
SET = ["KA", "KU", "SI", "RO", "ZE", "TE", "TA"]
present = {s: set() for s in SET}
for tid, v in data.items():
    if not isinstance(v, dict):
        continue
    toks = set(seq_of(v))
    for s in SET:
        if s in toks:
            present[s].add(tid)
print("   token  ndocs")
for s in SET:
    print("   %-5s  %d" % (s, len(present[s])))
print("   pairwise co-occurrence (docs sharing both):")
for i, a in enumerate(SET):
    for b in SET[i + 1:]:
        co = len(present[a] & present[b])
        print("     %-5s & %-5s : %d" % (a, b, co))
