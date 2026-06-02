#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 4 for R516: the 'same hand/zone' prediction + KH roundel comparison.

Task prediction: a COMMODITY-class tag should correlate with commodities recorded
elsewhere for the SAME HAND/ZONE. Test directly:
  - Do the HT Wa scribes who write a given tag-block (e.g. *301 = HT Wa Scribe 10,
    KU = Scribes 84/87/90...) ALSO appear as HT TABLET scribes recording that
    commodity? (i.e. is the seal-tag scribe linkable to a ledger commodity?)
  - The Wa nodules are ALL one site (Haghia Triada), one findspot. There is no
    independent 'zone' axis. Document that (the zone test is structurally
    unavailable).
  - KH roundel tags: are the bare single-sign tags on Khania roundels (the OTHER
    category-tag medium) the same signs, and do THEY correlate with commodities?

Also: confirm the numeral/subscript guard and that we are testing the SINGLE-SIGN
per-CATEGORY tags, not the per-PERSON multi-sign head (DA-KA, I-RA2, SI-KA).
"""
import sys, json, re
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(PATH, encoding="utf-8"))

def toks(rec): return [str(t).strip() for t in (rec.get("transliteratedWords") or [])]

# 1) scribe overlap: HT Wa scribes vs HT tablet scribes
wa_scribes = set()
tab_scribes = set()
for tid, rec in raw.items():
    if not isinstance(rec, dict): continue
    sc = (rec.get("scribe") or "").strip()
    if not sc: continue
    if tid.startswith("HTWa"):
        wa_scribes.add(sc)
    elif tid.startswith("HT") and "tablet" in (rec.get("support") or "").lower():
        tab_scribes.add(sc)
print("HT Wa scribes (nodule archive):", len(wa_scribes))
print("HT tablet scribes              :", len(tab_scribes))
print("OVERLAP (same hand on both)    :", sorted(wa_scribes & tab_scribes))
print("  -> if empty, the Wa-nodule hands are a SEPARATE scribal cohort from the")
print("     ledger hands; the 'same hand records the commodity' link is BROKEN by")
print("     construction (cannot tie a seal-tag scribe to a ledger commodity).")

# 2) zone axis availability for the Wa nodules
wa = {tid:rec for tid,rec in raw.items() if tid.startswith("HTWa") and isinstance(rec,dict)}
print("\nWa-nodule sites    :", dict(Counter((r.get('site') or '?') for r in wa.values())))
print("Wa-nodule findspots:", dict(Counter((r.get('findspot') or '?') for r in wa.values())))
print("  -> single site/findspot: NO independent zone axis exists for the tags.")

# 3) KH roundel single-sign tags
print("\n" + "="*70)
print("KH ROUNDEL bare single-sign tags (the OTHER category-tag medium)")
print("="*70)
kh_round = {tid:rec for tid,rec in raw.items()
            if tid.startswith("KH") and "roundel" in (rec.get("support") or "").lower()
            and isinstance(rec,dict)}
print("KH roundels:", len(kh_round))
single = Counter()
multi = Counter()
for tid, rec in kh_round.items():
    ct = [t for t in toks(rec) if t not in {"","\n"} and t.strip()]
    # ignore pure numerals/separators for the 'head sign' notion
    nonnum = [t for t in ct if not re.fullmatch(r"[\d¹²³⁴⁵⁶⁷⁸⁹⁰⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾⁄.]+", t)]
    if len(nonnum)==1:
        single[nonnum[0]]+=1
    elif nonnum:
        multi["|".join(nonnum)]+=1
print("single-content-token roundels (tag types):")
for t,c in single.most_common(20):
    print(f"   {c:3d}  {t}")

# 4) confirm Wa head multi-sign vs single-sign split (self-correction guard)
print("\n" + "="*70)
print("Wa archive: single-sign vs multi-sign HEAD tags (R464 self-correction)")
print("="*70)
head_multi = []
bulk_single = Counter()
for tid, rec in wa.items():
    ct=[t for t in toks(rec) if t not in {"","\n"} and t.strip()]
    if len(ct)==1:
        t=ct[0]
        # multi-sign if it has a hyphen (e.g. DA-KA) -> per-PERSON head, EXCLUDE
        if "-" in t and "*" not in t.split("-")[0] and len(t.split("-"))>=2 \
           and all(not p.isdigit() for p in t.split("-")):
            head_multi.append((tid,t))
        else:
            bulk_single[t]+=1
print("multi-sign single-token (per-PERSON head, EXCLUDED from category test):")
for tid,t in head_multi[:15]:
    print(f"   {tid}: {t}")
print(f"   ... total multi-sign-head nodules: {len(head_multi)}")
print("\nsingle-SIGN per-category tags (the R516 subject), top:")
for t,c in bulk_single.most_common(20):
    print(f"   {c:4d}  {t}")
