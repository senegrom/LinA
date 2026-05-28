"""Verify *301 logogram-administrative role: numerals adjacent on HT nodules,
and document the *311 partner sign."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

# HT nodules: full token sequence around standalone *301
print("=== HT NODULES WITH STANDALONE '*301' (first 25) ===")
ht_nodules = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    if (rec.get("site") or "") != "Haghia Triada":
        continue
    if "Nodule" not in (rec.get("support") or ""):
        continue
    tw = [str(t) for t in (rec.get("transliteratedWords") or [])]
    if "*301" not in tw:
        continue
    ht_nodules.append((tid, tw))

print(f"HT nodules with standalone *301: {len(ht_nodules)}")
for tid, tw in ht_nodules[:12]:
    print(f"  {tid}: {[t for t in tw if t.strip() not in ('', chr(10))]}")


# *311 — what's it? Should appear as *301+*311 (Khania roundels)
print("\n=== *311 ATTESTATIONS ===")
star311_count = 0
star311_forms = Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    for t in [str(x) for x in (rec.get("transliteratedWords") or [])]:
        if "*311" in t:
            star311_forms[t] += 1
            star311_count += 1
print(f"Total *311 token-occurrences: {star311_count}")
for tok, cnt in star311_forms.most_common(20):
    print(f"  {cnt:3d}  {tok!r}")


# JA-SA-SA-RA-ME (well-known goddess attribute) cooccurrence with A-TA-I-*301-WA-JA
print("\n=== JA-SA-SA-RA-ME cooccurrence in *301-bearing inscriptions ===")
hit = 0
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t) for t in (rec.get("transliteratedWords") or [])]
    has301 = any("*301" in t for t in tw)
    has_jasasarame = any("JA-SA-SA-RA-ME" in t.replace(" ", "") for t in tw) or "JA-SA-SA-RA-ME" in tw
    if has301 and has_jasasarame:
        hit += 1
        print(f"  {tid}: {[t.strip() for t in tw if t.strip() not in ('', chr(10))]}")
print(f"Total: {hit}")


# I-PI-NA-MA / SI-RU-TE / U-NA-KA-NA-SI co-occurrence with the A-TA-I-*301-WA-JA token specifically
print("\n=== A-TA-I-*301-WA-JA cooccurring tokens (top tallies) ===")
cooccur = Counter()
ataican_inscr = 0
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    if not any("A-TA-I-*301" in t for t in tw):
        continue
    ataican_inscr += 1
    for t in tw:
        if t in ("", "\n", "𐄁", "—"):
            continue
        if re.match(r"^\d+$", t):
            continue
        if t.startswith("A-TA-I-*301"):
            continue
        cooccur[t] += 1
print(f"A-TA-I-*301-* inscriptions scanned: {ataican_inscr}")
print("Top cooccurring tokens (count >=2):")
for tok, cnt in cooccur.most_common():
    if cnt >= 2:
        print(f"  {cnt:3d}  {tok!r}")


# *307 detailed records
print("\n=== *307 full inscription records ===")
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t) for t in (rec.get("transliteratedWords") or [])]
    if any("*307" in t for t in tw):
        site = rec.get("site") or ""
        sup = rec.get("support") or ""
        cleaned = [t.strip() for t in tw if t.strip() not in ("", "\n", "𐄁", "—")]
        print(f"  {tid:14s} {site:18s} {sup:18s} | {cleaned}")


# *301 sign U+10672 in Linear A Unicode? Check 1067x
# Per Unicode chart, Linear A signs B301 area is at U+10672 (LINEAR A SIGN A301).
# Actually U+10641 = LINEAR A SIGN A301 according to standard, but encoding varies.
print("\n=== Unicode hits matching potential *301 codepoint ===")
candidates = [0x10670, 0x10671, 0x10672, 0x10673, 0x10641, 0x1068C]
for cp in candidates:
    ch = chr(cp)
    count = 0
    for tid, rec in inscr.items():
        if not isinstance(rec, dict):
            continue
        for t in [str(x) for x in (rec.get("transliteratedWords") or [])]:
            if ch in t:
                count += 1
    if count > 0:
        print(f"  U+{cp:05X} {ch}: {count}")
