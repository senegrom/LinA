#!/usr/bin/env python3
"""Probe sanctuary stone vessels for R361 contrast set."""
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check remaining ZA targets
print("--- ZA21a and ZAZb3 ---")
for tid in ['ZA21a', 'ZAZb3']:
    if tid in data:
        rec = data[tid]
        print(f"\n{tid}: site={rec.get('site')}, support={rec.get('support')}")
        print(f"  tw: {rec.get('transliteratedWords')}")
    else:
        print(f"\n[MISSING] {tid}")

# Find Iouktas / Syme / Palaikastro stone vessels
print()
print("=" * 60)
print("SANCTUARY STONE VESSELS")
print("=" * 60)

sanctuaries = ['Iouktas', 'Syme', 'Palaikastro', 'Apodoulou',
               'Troullos', 'Vrysinas', 'Psykhro', 'Kophinas', 'Prassa']

for sanc in sanctuaries:
    matches = []
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        site = (rec.get('site') or '').strip()
        sup = (rec.get('support') or '').strip().lower()
        if site == sanc and 'stone vessel' in sup:
            matches.append(tid)
    print(f"\n{sanc} stone vessels: n={len(matches)}")
    for m in sorted(matches)[:20]:
        rec = data[m]
        tw = rec.get('transliteratedWords') or []
        print(f"  {m}: {tw[:30]}")

# Inspect ZA admin tablets, HT/KH admin tablets
print()
print("=" * 60)
print("HT/KH/ZA ADMIN TABLET TOKEN COUNT")
print("=" * 60)
ht_tokens = set()
kh_tokens = set()
za_tokens = set()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    sup = (rec.get('support') or '').strip().lower()
    site = (rec.get('site') or '').strip()
    if 'tablet' not in sup and 'sided' not in sup and 'lames' not in sup:
        continue
    tw = rec.get('transliteratedWords') or []
    import re
    re_syl = re.compile(r'^[A-Z]{1,3}[₀-₉]?[₀-₉]?$')
    for w in tw:
        s = str(w).strip()
        if not s or s.startswith('\\'):
            continue
        # Simple token detection
        if '-' in s:
            parts = s.split('-')
            if all(re_syl.fullmatch(p) for p in parts):
                if site == 'Haghia Triada':
                    ht_tokens.add(s)
                elif site == 'Khania':
                    kh_tokens.add(s)
                elif site == 'Zakros':
                    za_tokens.add(s)
        elif re_syl.fullmatch(s) and len(s) >= 2:
            if site == 'Haghia Triada':
                ht_tokens.add(s)
            elif site == 'Khania':
                kh_tokens.add(s)
            elif site == 'Zakros':
                za_tokens.add(s)

print(f"HT admin tablet unique tokens: {len(ht_tokens)}")
print(f"KH admin tablet unique tokens: {len(kh_tokens)}")
print(f"ZA admin tablet unique tokens: {len(za_tokens)}")
