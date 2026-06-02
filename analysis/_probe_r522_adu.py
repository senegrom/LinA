"""Probe 4 for R522: interpret 'A-DU', the second concentrated opener.

A-DU passed the date-slot concentration test (obs 0.70 vs null 0.13, p<0.001)
and is NOT a one-token-doc artifact.  Discipline requires interpreting it, not
just flagging it.  Is it temporal, or a transaction/heading word?
Print every A-DU context + supports/sites.
"""
from __future__ import annotations

import collections
import json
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


print("=== all documents CONTAINING 'A-DU' ===")
sup = collections.Counter()
site = collections.Counter()
nextct = collections.Counter()
for tid, v in data.items():
    if not isinstance(v, dict):
        continue
    seq = seq_of(v)
    if "A-DU" in seq:
        idx = seq.index("A-DU")
        nxt = seq[idx + 1] if idx + 1 < len(seq) else "<END>"
        nextct[nxt] += 1
        sup[(v.get("support") or "?").strip()] += 1
        site[(v.get("site") or "?").strip()] += 1
        print("  %-10s pos=%d/%d site=%-12s sup=%-10s  %s"
              % (tid, idx, len(seq), (v.get("site") or "?").strip(),
                 (v.get("support") or "?").strip(), seq[:9]))
print()
print("  supports:", dict(sup))
print("  sites   :", dict(site))
print("  token AFTER A-DU:", dict(nextct.most_common()))
print()
print("NOTE: A-DU is a well-known LinA HEADING/transaction word on HT tablets")
print("(often A-DU ... <commodity> <numbers>); it patterns as a document-class")
print("or transaction header (cf. its appearance with A-DU-RE-ZA on HT measure")
print("tablets), NOT as a temporal/month word -- no ordinal/month frame, no")
print("closed sibling-set, no me-no shape. Check the contexts above.")
