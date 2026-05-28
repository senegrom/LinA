"""Probe *307 for cross-reference; also detail *301 contexts."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)


def tokens_of(rec):
    return [str(t) for t in (rec.get("transliteratedWords") or [])]


# *307 hunt
print("=== *307 ATTESTATIONS ===")
star307_count = 0
star307_seen = Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    found = False
    for t in tokens_of(rec):
        if "*307" in t:
            star307_seen[t] += 1
            found = True
    if found:
        star307_count += 1
print("Inscriptions with *307:", star307_count)
print("Forms with *307:")
for tok, cnt in star307_seen.most_common():
    print(f"  {cnt:3d}  {tok!r}")


# *301 standalone vs compound
print("\n=== *301 STANDALONE vs COMPOUND ===")
standalone_inscr = []     # token == '*301' exactly
compound_inscr = defaultdict(list)  # token containing *301 but != *301

for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    sup = rec.get("support") or ""
    site = rec.get("site") or ""
    for t in tokens_of(rec):
        if t == "*301":
            standalone_inscr.append((tid, site, sup))
        elif "*301" in t:
            compound_inscr[t].append((tid, site, sup))

print("STANDALONE '*301' attestations:", len(standalone_inscr))
sup_counter = Counter(x[2] for x in standalone_inscr)
print(" by support:")
for s, c in sup_counter.most_common():
    print(f"  {c:3d}  {s!r}")
site_counter = Counter(x[1] for x in standalone_inscr)
print(" by site (top 12):")
for s, c in site_counter.most_common(12):
    print(f"  {c:3d}  {s!r}")
print(" sample inscriptions (top 12):")
for tid, site, sup in standalone_inscr[:12]:
    print(f"   {tid} | {site} | {sup}")

print("\nCOMPOUND *301 forms (count of inscriptions):")
for tok, locs in sorted(compound_inscr.items(), key=lambda x: -len(x[1])):
    print(f"  {len(locs):3d}  {tok!r}")
    for tid, site, sup in locs[:4]:
        print(f"      {tid} | {site} | {sup}")


# What follows *301 in compounds?
print("\n=== WHAT FOLLOWS *301 IN COMPOUND TOKENS? ===")
# Crude pattern: split a compound token by hyphens (signs) and look at neighbors of *301
follows = Counter()
precedes = Counter()
for tok in compound_inscr.keys():
    # split by hyphens and pluses
    import re
    parts = re.split(r"[\-\+]", tok)
    for i, p in enumerate(parts):
        if p.strip("[]") == "*301":
            if i + 1 < len(parts):
                follows[parts[i + 1]] += 1
            if i - 1 >= 0:
                precedes[parts[i - 1]] += 1
print("Signs FOLLOWING *301:")
for s, c in follows.most_common(20):
    print(f"  {c:3d}  {s!r}")
print("Signs PRECEDING *301:")
for s, c in precedes.most_common(20):
    print(f"  {c:3d}  {s!r}")


# Check if *301 ever appears with numerals adjacent (logogram hypothesis)
print("\n=== NUMERAL ADJACENCY TEST ===")
import re
NUM_RE = re.compile(r"^\d+$")


def is_num(s):
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    return False


adj_num = 0
adj_examples = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    for i, t in enumerate(tw):
        if "*301" not in t:
            continue
        # Look at next 1-2 tokens
        nxt = tw[i + 1] if i + 1 < len(tw) else ""
        nxt2 = tw[i + 2] if i + 2 < len(tw) else ""
        # Skip whitespace
        if nxt.strip() in ("", "\n", "𐄁", "—"):
            nxt_clean = nxt2
        else:
            nxt_clean = nxt
        if is_num(nxt_clean):
            adj_num += 1
            if len(adj_examples) < 8:
                adj_examples.append((tid, t, nxt_clean))
print("*301 occurrences with adjacent numeral:", adj_num)
for tid, t, nxt in adj_examples:
    print(f"  {tid}: {t} -> {nxt}")
