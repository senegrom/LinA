"""Probe A-RE-PA forms, aromatic tokens, PN/toponym/cult markers for R436."""
from __future__ import annotations
import json
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.load(open(DATA, encoding="utf-8"))

# search broadly for any RE+PA / A-RE / unguent-like token
candidates = collections.Counter()
arepa_hits = []
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
    for t in toks:
        u = t.upper()
        if "RE" in u and "PA" in u:
            candidates[t] += 1
        # also catch A-RE-PA2, A-RE-PI etc
        if u.startswith("A-RE") or "A-RE-PA" in u:
            arepa_hits.append((tid, rec.get("site"), t, toks))

print("Tokens containing both RE and PA (top 50):")
for t, c in candidates.most_common(50):
    print(f"   {t!r:28s} {c}")
print()
print("A-RE* hits:", len(arepa_hits))
seen = set()
for tid, site, t, toks in arepa_hits:
    if tid in seen:
        continue
    seen.add(tid)
    print("  ", tid, site, "|", t, "| toks:", toks)

# Aromatic / additive tokens
print()
print("=== AROMATIC / ADDITIVE token scan ===")
arom_keys = ["AROM", "CYP", "KA-NA-KO", "KU-PA", "KO-RI", "PA-I-TO",
             "KA-NA", "*306", "CROC", "KANAKO"]
arom_counts = collections.Counter()
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
    for t in toks:
        u = t.upper().replace("₳", "")
        for k in arom_keys:
            if k.upper() in u:
                arom_counts[t] += 1
for t, c in arom_counts.most_common(50):
    print(f"   {t!r:24s} {c}")

# Sample some non-HT OLE sites
print()
print("=== OLE by site ===")
site_ole = collections.Counter()
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
    if any("OLE" in t for t in toks):
        site_ole[rec.get("site") or "(none)"] += 1
for s, c in site_ole.most_common():
    print(f"   {s:24s} {c}")
