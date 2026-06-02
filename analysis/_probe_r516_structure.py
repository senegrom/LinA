#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe for R516: understand corpus structure + how the Wa category-tag signs
(KU KA SI RO ZE TE I O TA A DA *301) appear in HT TABLET LEDGER contexts.

The R516 question: do the SINGLE-SIGN Wa category tags DENOTE something
externally? A commodity-class tag should recur as a commodity context elsewhere
(same hand/zone); an admin/filing-index would not. Cross-reference vs HT ledgers.
"""
import sys, json, re
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(PATH, encoding="utf-8"))
print("top-level type:", type(raw).__name__, "len:", len(raw))

# one sample record
ks = list(raw.keys())
print("\nsample ids:", ks[:8])
r = raw[ks[0]]
print("\nfields of a record:", list(r.keys()))
for k, v in r.items():
    s = repr(v)
    if len(s) > 120:
        s = s[:120] + "..."
    print(f"   {k}: {s}")

# support distribution across whole corpus
sup = Counter((rec.get("support") or "?").strip() for rec in raw.values()
              if isinstance(rec, dict))
print("\nsupport types (whole corpus):")
for s, c in sup.most_common():
    print(f"   {c:5d}  {s}")

# site distribution
site = Counter((rec.get("site") or "?").strip() for rec in raw.values()
               if isinstance(rec, dict))
print("\ntop sites:")
for s, c in site.most_common(15):
    print(f"   {c:5d}  {s}")

# how many HT* records, and how many are tablets vs Wa nodules
ht = {tid: rec for tid, rec in raw.items() if tid.startswith("HT") and isinstance(rec, dict)}
print(f"\nHT* records: {len(ht)}")
ht_wa = {tid: rec for tid, rec in ht.items() if tid.startswith("HTWa")}
print(f"   HTWa* (nodules): {len(ht_wa)}")
ht_nonwa = {tid: rec for tid, rec in ht.items() if not tid.startswith("HTWa")}
print(f"   HT* non-Wa: {len(ht_nonwa)}")
htsup = Counter((rec.get("support") or "?").strip() for rec in ht_nonwa.values())
print("   HT non-Wa supports:")
for s, c in htsup.most_common():
    print(f"      {c:5d}  {s}")

# show a couple of HT tablet records to understand transliteratedWords structure
print("\n--- sample HT tablet records (transliteratedWords) ---")
shown = 0
for tid, rec in ht_nonwa.items():
    sup = (rec.get("support") or "").lower()
    if "tablet" in sup or "page" in sup:
        tw = rec.get("transliteratedWords")
        print(f"\n{tid} [{rec.get('support')}] scribe={rec.get('scribe')!r}")
        print("   transliteratedWords:", tw)
        print("   words:", repr(rec.get("words"))[:200])
        shown += 1
        if shown >= 5:
            break
