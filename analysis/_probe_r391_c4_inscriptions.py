"""Probe C4 cluster inscriptions in LinA corpus."""
import json
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

# C4 cluster tokens from R383
C4_TOKENS = {
    "DU-RE-ZA-SE",
    "KU-RA",
    "RU-MA-TA",
    "PA-JA-RE",
    "SA-MA",
    "MA-ZA",
    "MA-KI-DE-TE",
    "A-MI-TA",
    "RA₂-RO-RE",
    "MI",          # high-lift but a single sign
    "*131B",       # logogram, high-lift
    "U",           # high-lift but ubiquitous; probably not specific
    "U-*49",       # logogram-bearing token
}

# Variant spellings of RA2 with subscript may matter
C4_TOKENS_BASE = {
    "DU-RE-ZA-SE",
    "KU-RA",
    "RU-MA-TA",
    "PA-JA-RE",
    "SA-MA",
    "MA-ZA",
    "MA-KI-DE-TE",
    "A-MI-TA",
    "RA₂-RO-RE",
    "RA2-RO-RE",
    "*131B",
}

with open(INSCR_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"Total inscriptions: {len(data)}")

token_inscr = defaultdict(list)
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    seen = set()
    for w in tw:
        s = str(w).strip()
        if s in C4_TOKENS_BASE:
            seen.add(s)
    for t in seen:
        token_inscr[t].append(tid)

print("\nPer-token attestation:")
for t in sorted(C4_TOKENS_BASE):
    lst = token_inscr.get(t, [])
    print(f"  {t}: n={len(lst)} -> {sorted(lst)}")

# Inscriptions containing >= 2 of these tokens
inscr_to_tokens = defaultdict(set)
for t, tids in token_inscr.items():
    for tid in tids:
        inscr_to_tokens[tid].add(t)

print("\nInscriptions with >= 2 C4-tokens:")
for tid, ts in sorted(inscr_to_tokens.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    if len(ts) >= 2:
        rec = data[tid]
        print(f"  {tid}: site={rec.get('site')} support={rec.get('support')} -> {sorted(ts)}")

print("\nInscriptions with exactly 1 C4-token:")
for tid, ts in sorted(inscr_to_tokens.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    if len(ts) == 1:
        rec = data[tid]
        print(f"  {tid}: site={rec.get('site')} support={rec.get('support')} -> {sorted(ts)}")
