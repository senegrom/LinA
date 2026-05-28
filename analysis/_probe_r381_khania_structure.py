"""Quick probe: inspect Khania (KH*) inscription structure in the corpus.
Lists per-inscription support, scribe (if any), findspot, context, and which
of the 4 signature logograms (*411-VS, *164, CYP, *401) it contains.
"""
from __future__ import annotations

import collections
import io
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

# Show one record fully to understand schema
sample_tid = next(iter(inscr))
print("=== Sample record keys ===")
print(list(inscr[sample_tid].keys()))
print()

# Show fields seen across all records
all_keys = collections.Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    for k in rec.keys():
        all_keys[k] += 1
print("=== All keys, frequency ===")
for k, c in all_keys.most_common():
    print(f"  {k:<30} {c}")
print()

NUM_RE = re.compile(r"^\d+$")
def is_numeral_token(s):
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    return False

def is_punct_or_blank(s):
    s = (s or "").strip()
    return (not s) or s == "\n" or s == "𐄁" or s == "—"

SIG_LOGOS = {"*411-VS", "*164", "CYP", "*401"}

# Collect Khania inscriptions
def is_khania(rec):
    site = (rec.get("site") or "").strip()
    findspot = (rec.get("findspot") or "").strip()
    return site == "Khania" or findspot.startswith("KH")

kh_records = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    if not is_khania(rec):
        continue
    kh_records.append((tid, rec))

print(f"=== Khania records: {len(kh_records)} ===")

# Tally scribe field presence
scribe_filled = 0
scribe_empty = 0
support_counter = collections.Counter()
findspot_prefix_counter = collections.Counter()
context_counter = collections.Counter()
for tid, rec in kh_records:
    sc = (rec.get("scribe") or "").strip()
    if sc:
        scribe_filled += 1
    else:
        scribe_empty += 1
    support_counter[(rec.get("support") or "").strip() or "(none)"] += 1
    fs = (rec.get("findspot") or "").strip()
    # First 2-3 chars of findspot
    m = re.match(r"^([A-Z]+\s*\d*)", fs)
    findspot_prefix_counter[m.group(1) if m else "?"] += 1
    context_counter[(rec.get("context") or "").strip() or "(none)"] += 1

print(f"scribe filled: {scribe_filled}, empty: {scribe_empty}")
print()
print("Support distribution at Khania:")
for k, v in support_counter.most_common():
    print(f"  {k:<32} {v}")
print()
print("Findspot prefix distribution:")
for k, v in findspot_prefix_counter.most_common(20):
    print(f"  {k:<20} {v}")
print()
print("Context distribution (top 30):")
for k, v in context_counter.most_common(30):
    print(f"  {k:<60} {v}")
print()

# Tally signature-logogram presence per inscription
sig_per_inscr = []
for tid, rec in kh_records:
    tw = rec.get("transliteratedWords") or []
    bases = set()
    for t in tw:
        s = str(t).strip()
        if is_punct_or_blank(s) or is_numeral_token(s):
            continue
        base = s.split("+")[0]
        bases.add(base)
        bases.add(s)
    sig_here = bases & SIG_LOGOS
    if sig_here:
        sig_per_inscr.append((tid, rec, sig_here))

print(f"=== Khania inscriptions containing >=1 signature logogram: {len(sig_per_inscr)} ===")
print()
n_with_sig = collections.Counter()
for tid, rec, sig in sig_per_inscr:
    n_with_sig[len(sig)] += 1
print("Distribution by N of distinct signature logos per inscription:")
for k in sorted(n_with_sig):
    print(f"  {k}-logo inscriptions: {n_with_sig[k]}")
print()
print("Inscriptions with >=3 signature logograms:")
for tid, rec, sig in sig_per_inscr:
    if len(sig) >= 3:
        fs = rec.get("findspot")
        sup = rec.get("support")
        sc = rec.get("scribe")
        ctx = rec.get("context")
        print(f"  {tid:<10} sig={sorted(sig)}  findspot={fs!s}  support={sup!s}  scribe={sc!s}")
        print(f"             context={ctx!s}")
print()

# Sample 10 KH records' full transliteratedWords
print("=== Sample 5 Khania records (transliteratedWords) ===")
for tid, rec in kh_records[:5]:
    print(f"--- {tid} ---")
    print(f"  findspot   : {rec.get('findspot')!s}")
    print(f"  support    : {rec.get('support')!s}")
    print(f"  scribe     : {rec.get('scribe')!s}")
    print(f"  context    : {rec.get('context')!s}")
    print(f"  trans      : {rec.get('transliteratedWords')!s}")
    print()
