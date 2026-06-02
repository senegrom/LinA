"""Probe: understand KH roundel vs HT Wa nodule data structure."""
from __future__ import annotations
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

print(f"Total inscriptions: {len(inscr)}")

# Look at one record's full schema
first = next(iter(inscr.values()))
print("\n=== SAMPLE RECORD KEYS ===")
print(list(first.keys()))

# Khania records by support
print("\n=== KHANIA SUPPORT TYPES ===")
kh_sup = Counter()
kh_recs = []
for tid, rec in inscr.items():
    if (rec.get("site") or "").strip() == "Khania":
        kh_sup[(rec.get("support") or "").strip()] += 1
        kh_recs.append((tid, rec))
for k, v in kh_sup.most_common():
    print(f"  {k!r}: {v}")

# Khania roundels: examine keys prefix + Wc series
print("\n=== KHANIA ROUNDEL RECORDS (key prefixes) ===")
kh_roundel_keys = Counter()
for tid, rec in kh_recs:
    if (rec.get("support") or "").strip() == "Roundel":
        # prefix = leading letters
        import re
        m = re.match(r"^([A-Za-z]+)", tid)
        kh_roundel_keys[m.group(1) if m else "?"] += 1
for k, v in kh_roundel_keys.most_common():
    print(f"  {k}: {v}")

# What key prefixes exist for Khania overall
print("\n=== ALL KHANIA KEY PREFIXES ===")
kh_keypref = Counter()
import re
for tid, rec in kh_recs:
    m = re.match(r"^([A-Za-z]+)", tid)
    kh_keypref[m.group(1) if m else "?"] += 1
for k, v in kh_keypref.most_common():
    print(f"  {k}: {v}")

# Wc-series across whole corpus (key contains Wc)
print("\n=== Wc-SERIES KEYS (whole corpus) ===")
wc_sites = Counter()
for tid, rec in inscr.items():
    if "Wc" in tid:
        wc_sites[(rec.get("site") or "").strip()] += 1
for k, v in wc_sites.most_common():
    print(f"  {k}: {v}")

# Sample some KH roundel records in full
print("\n=== SAMPLE KH ROUNDEL RECORDS (first 12) ===")
cnt = 0
for tid, rec in kh_recs:
    if (rec.get("support") or "").strip() == "Roundel":
        tw = rec.get("transliteratedWords")
        print(f"  {tid}: scribe={rec.get('scribe')!r} support={rec.get('support')!r}")
        print(f"      transliteratedWords={tw!r}")
        print(f"      context={rec.get('context')!r}")
        cnt += 1
        if cnt >= 12:
            break

# HT Wa nodule sample
print("\n=== SAMPLE HT Wa NODULE RECORDS (first 8) ===")
cnt = 0
for tid, rec in inscr.items():
    if tid.startswith("HTWa"):
        tw = rec.get("transliteratedWords")
        print(f"  {tid}: scribe={rec.get('scribe')!r} support={rec.get('support')!r}")
        print(f"      transliteratedWords={tw!r}")
        cnt += 1
        if cnt >= 8:
            break
