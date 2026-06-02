#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 2: nail down the object-class sign inventory + encoding.

Questions:
  - All distinct tokens containing '-VS', 'VAS', and bare *164/*322/O/GAL.
  - Are *NNN-VS roundel-bound or also on tablets?  (R467 said roundel-bound)
  - What is 'O' as a token?  single-sign?  is it the vowel O or a special sign?
  - How is the VS segment encoded -- always '-VS' suffix, or also 'VAS', '*NNNVAS'?
  - Distinguish from R440 count-units (bare *NNN + numeral).
"""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
RAW = json.load(open(PATH, encoding="utf-8"))

def clean(rec):
    out = []
    for t in rec.get("transliteratedWords") or []:
        if isinstance(t, str):
            s = t.strip()
            if s:
                out.append(s)
    return out

# 1. all tokens whose any hyphen/plus segment is exactly 'VS' or contains 'VAS'
print("="*72)
print("1. ALL tokens with a 'VS' segment or 'VAS' substring (the vessel class)")
print("="*72)
vs_tokens = collections.Counter()
vas_tokens = collections.Counter()
vs_support = collections.defaultdict(collections.Counter)
vas_support = collections.defaultdict(collections.Counter)
for rid, r in RAW.items():
    sup = r.get("support")
    for t in clean(r):
        segs = re.split(r"[-+]", t)
        if "VS" in segs:
            vs_tokens[t] += 1
            vs_support[t][sup] += 1
        if "VAS" in t:
            vas_tokens[t] += 1
            vas_support[t][sup] += 1
print("\n-- tokens with a standalone 'VS' segment (the *NNN-VS series):")
for t, c in vs_tokens.most_common():
    print(f"   {t!r:<22} n={c:<3} supports={dict(vas_support.get(t, vs_support[t]))}")
print("\n-- tokens containing 'VAS':")
for t, c in vas_tokens.most_common():
    print(f"   {t!r:<22} n={c:<3} supports={dict(vas_support[t])}")

# 2. bare *164, *322, and single caps signs O, GAL
print("\n" + "="*72)
print("2. *164 / *322 / O / GAL token forms + supports")
print("="*72)
for target in ["164", "322"]:
    print(f"\n-- all tokens containing '{target}':")
    forms = collections.Counter()
    sups = collections.defaultdict(collections.Counter)
    for rid, r in RAW.items():
        for t in clean(r):
            if target in t:
                forms[t] += 1
                sups[t][r.get("support")] += 1
    for t, c in forms.most_common():
        print(f"   {t!r:<20} n={c:<3} supports={dict(sups[t])}")

for target in ["O", "GAL"]:
    print(f"\n-- token == '{target}' exactly:")
    sups = collections.Counter()
    sites = collections.Counter()
    for rid, r in RAW.items():
        for t in clean(r):
            if t == target:
                sups[r.get("support")] += 1
                sites[r.get("site")] += 1
    print(f"   total={sum(sups.values())} supports={dict(sups)} sites={dict(sites)}")

# 3. roundel-bound check: for each *NNN-VS sign, where does it appear?
print("\n" + "="*72)
print("3. Are *NNN-VS / VAS signs ROUNDEL-BOUND?  (support breakdown per base)")
print("="*72)
# base = *NNN before the VS/VAS
base_support = collections.defaultdict(collections.Counter)
for rid, r in RAW.items():
    sup = r.get("support")
    for t in clean(r):
        segs = re.split(r"[-+]", t)
        if "VS" in segs:
            # the base is the *NNN segment
            base = segs[0]
            base_support[base][sup] += 1
        m = re.match(r"^(\*\d+)VAS", t)
        if m:
            base_support[m.group(1)+"VAS"][sup] += 1
for base, d in sorted(base_support.items()):
    print(f"   {base:<12} {dict(d)}")

# 4. distinguish from R440 count-units: bare *NNN tokens (no VS, no VAS)
print("\n" + "="*72)
print("4. CONTRAST: bare numbered signs on Khania roundels (sole-token)")
print("="*72)
kh_sole = collections.Counter()
for rid, r in RAW.items():
    if r.get("support")=="Roundel" and r.get("site")=="Khania":
        toks = clean(r)
        if len(toks)==1:
            kh_sole[toks[0]] += 1
print("Khania roundel SOLE tokens (the WHAT vocabulary), full list:")
for t, c in kh_sole.most_common():
    print(f"   {t!r:<18} {c}")
