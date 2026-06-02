#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe: learn exact field names + encoding of *NNN-VS / VAS / *164 / *322 etc."""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
RAW = json.load(open(PATH, encoding="utf-8"))
print("N records:", len(RAW))

# field names
k0 = list(RAW.keys())[0]
print("first key:", k0)
print("fields of first rec:", list(RAW[k0].keys()))

# union of all field names
allfields = collections.Counter()
for r in RAW.values():
    for f in r.keys():
        allfields[f] += 1
print("\nALL fields (count of records with field):")
for f, c in allfields.most_common():
    print(f"   {f:<28} {c}")

# support vocabulary
print("\nSupport vocabulary:")
sup = collections.Counter(r.get("support", "<none>") for r in RAW.values())
for s, c in sup.most_common():
    print(f"   {s!r:<24} {c}")

# print a roundel record fully
print("\n" + "="*70)
print("SAMPLE ROUNDEL RECORDS (full dump of key fields)")
print("="*70)
nshown = 0
for rid, r in RAW.items():
    if r.get("support") == "Roundel":
        print(f"\n--- id={rid}  site={r.get('site')!r} support={r.get('support')!r}")
        for f in ("transliteratedWords", "words", "transliteration", "text"):
            if f in r:
                print(f"   {f} = {r[f]!r}")
        nshown += 1
        if nshown >= 6:
            break

# Look for *164, *322, VAS, *NNN-VS, O, GAL tokens across whole corpus
print("\n" + "="*70)
print("TOKEN ENCODING probe: where do object-class signs appear?")
print("="*70)
targets_substr = ["164", "322", "VAS", "VS", "GAL", "401", "402", "403"]
seen = collections.Counter()
examples = collections.defaultdict(list)
for rid, r in RAW.items():
    tw = r.get("transliteratedWords", [])
    if not isinstance(tw, list):
        continue
    for t in tw:
        if not isinstance(t, str):
            continue
        for sub in targets_substr:
            if sub in t:
                seen[t] += 1
                if len(examples[sub]) < 8:
                    examples[sub].append((rid, r.get("support"), r.get("site"), t))
for sub in targets_substr:
    print(f"\n  substring {sub!r}: example tokens (id, support, site, token):")
    for ex in examples[sub][:8]:
        print(f"     {ex}")
