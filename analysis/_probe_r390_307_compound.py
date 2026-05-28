"""Analyze the compound-token structures bearing *307."""
from __future__ import annotations
import json
import sys
import re
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)


def tokens_of(rec):
    return [str(t) for t in (rec.get("transliteratedWords") or [])]


def split_signs(tok):
    parts = re.split(r"[\-\+]", tok)
    return [p.strip("[]") for p in parts]


# Compound parts
print("=== COMPOUND TOKENS BEARING *307: STRUCTURAL DECOMPOSITION ===")
print()
compound_struct = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    site = rec.get("site") or ""
    sup = rec.get("support") or ""
    for t in tw:
        if "*307" not in t:
            continue
        ts = t.strip()
        if ts == "*307":
            continue  # standalone
        parts = split_signs(ts)
        compound_struct.append((tid, site, sup, ts, parts))
        print(f"  {tid:12s}  {ts!r}")
        for i, p in enumerate(parts):
            mark = " <-- *307" if p == "*307" else ""
            print(f"     [{i}] {p!r}{mark}")
        print()


# Positional analysis (in compounds)
print()
print("=== POSITION OF *307 WITHIN COMPOUNDS ===")
pos_counter = Counter()
for tid, site, sup, ts, parts in compound_struct:
    for i, p in enumerate(parts):
        if p != "*307":
            continue
        if len(parts) == 1:
            cat = "lone"
        elif i == 0:
            cat = "initial"
        elif i == len(parts) - 1:
            cat = "final"
        else:
            cat = "medial"
        pos_counter[cat] += 1
        print(f"   {tid:12s}  {ts!r:32s}  parts={parts}  *307 at idx={i}/{len(parts) - 1} = {cat}")
total_pos = sum(pos_counter.values())
print()
print("Totals:")
for cat in ("initial", "medial", "final", "lone"):
    n = pos_counter[cat]
    print(f"   {cat:10s}: {n}")
print(f"   TOTAL    : {total_pos}")


# Inventory of partner-signs in compound positions
print()
print("=== PARTNER SIGNS (any compound position) ===")
partners = Counter()
for tid, site, sup, ts, parts in compound_struct:
    for p in parts:
        if p == "*307":
            continue
        partners[p] += 1
for p, c in partners.most_common():
    print(f"   {c:3d}  {p}")
