"""Probe: full scribe attribution at Khania + signature-logogram distribution.
"""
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
    inscr = json.load(f)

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

SIG_LOGOS = ["*411-VS", "*164", "CYP", "*401"]

def is_khania(rec):
    site = (rec.get("site") or "").strip()
    return site == "Khania"

# Build per-Khania record info
records = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    if not is_khania(rec):
        continue
    tw = rec.get("transliteratedWords") or []
    bases = set()
    raw = set()
    for t in tw:
        s = str(t).strip()
        if is_punct_or_blank(s) or is_numeral_token(s):
            continue
        raw.add(s)
        base = s.split("+")[0]
        bases.add(base)
    # also include raw forms (so *411-VS is found)
    bases |= raw
    sig_here = [lg for lg in SIG_LOGOS if lg in bases]
    records.append((tid, rec.get("scribe") or "", rec.get("support") or "",
                    sig_here, bases, tw))

# Scribe distribution
scribe_count = collections.Counter()
for tid, sc, sup, sig, bases, tw in records:
    scribe_count[sc or "(unassigned)"] += 1

print("=== Khania scribe distribution ===")
for k, v in scribe_count.most_common():
    print(f"  {k:<32} {v}")
print()

# Per-scribe signature counts
per_scribe_sig = collections.defaultdict(lambda: collections.Counter())
per_scribe_total = collections.Counter()
for tid, sc, sup, sig, bases, tw in records:
    key = sc or "(unassigned)"
    per_scribe_total[key] += 1
    for lg in sig:
        per_scribe_sig[key][lg] += 1
    per_scribe_sig[key]["__any__"] += 1 if sig else 0

print("=== Signature-logogram occurrences per scribe ===")
print(f"{'Scribe':<25} {'N_inscr':>7} {'any_sig':>7} {'*411-VS':>8} {'*164':>5} {'CYP':>4} {'*401':>5}")
for k, _ in scribe_count.most_common():
    sigs = per_scribe_sig[k]
    print(f"  {k:<23} {per_scribe_total[k]:>7d} "
          f"{sigs.get('__any__',0):>7d} "
          f"{sigs.get('*411-VS',0):>8d} {sigs.get('*164',0):>5d} "
          f"{sigs.get('CYP',0):>4d} {sigs.get('*401',0):>5d}")
print()

# Per-support
print("=== Signature logograms by support ===")
per_sup_sig = collections.defaultdict(lambda: collections.Counter())
per_sup_total = collections.Counter()
for tid, sc, sup, sig, bases, tw in records:
    s = sup or "(none)"
    per_sup_total[s] += 1
    for lg in sig:
        per_sup_sig[s][lg] += 1
    per_sup_sig[s]["__any__"] += 1 if sig else 0
print(f"{'Support':<30} {'N_inscr':>7} {'any_sig':>7} {'*411-VS':>8} {'*164':>5} {'CYP':>4} {'*401':>5}")
for k, v in per_sup_total.most_common():
    sigs = per_sup_sig[k]
    print(f"  {k:<28} {v:>7d} "
          f"{sigs.get('__any__',0):>7d} "
          f"{sigs.get('*411-VS',0):>8d} {sigs.get('*164',0):>5d} "
          f"{sigs.get('CYP',0):>4d} {sigs.get('*401',0):>5d}")
print()

# Inscriptions with multiple signature logograms - full listing
print("=== Khania inscriptions with >=2 signature logograms ===")
for tid, sc, sup, sig, bases, tw in records:
    if len(sig) >= 2:
        print(f"  {tid:<10} scribe={sc!s:<22} support={sup!s:<14} sig={sig}")
        print(f"    trans = {tw}")
print()

# Tally raw token occurrence vs inscription occurrence (sanity)
print("=== Token-level vs inscription-level counts ===")
for lg in SIG_LOGOS:
    n_inscr = sum(1 for r in records if lg in r[4])
    n_tok = 0
    for tid, sc, sup, sig, bases, tw in records:
        for t in tw:
            s = str(t).strip()
            if s == lg or s.split("+")[0] == lg:
                n_tok += 1
    print(f"  {lg:<10} n_inscr={n_inscr:>3}  n_token={n_tok}")
