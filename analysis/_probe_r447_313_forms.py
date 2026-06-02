"""Probe: find every token containing *313 (any subscript a/b/c) in the corpus,
and inspect surrounding context, to plan the R447 main script."""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm(t):
    return "".join(SUB.get(c, c) for c in t)


tok_counter = collections.Counter()
tok_inscr = collections.defaultdict(set)
examples = collections.defaultdict(list)

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    for j, t in enumerate(toks):
        nt = norm(t)
        if "*313" in nt or "313" in nt:
            tok_counter[t] += 1
            tok_inscr[t].add(tid)
            if len(examples[t]) < 5:
                ctx = toks[max(0, j - 2):j + 3]
                examples[t].append((tid, rec.get("site"), ctx))

print("=== ALL TOKENS CONTAINING '313' ===")
for t, c in tok_counter.most_common():
    print(f"\n{t!r}   count={c}  inscr={len(tok_inscr[t])}")
    for tid, site, ctx in examples[t]:
        print(f"    {tid} @{site}: {ctx}")

# Also: how does lineara.xyz write the subscript? Check raw repr of one token.
print("\n=== RAW CHARS of each distinct *313 token ===")
for t in tok_counter:
    print(f"{t!r} -> chars: {[hex(ord(c)) for c in t]}")
