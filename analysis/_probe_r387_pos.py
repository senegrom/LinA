"""Position analysis of *301 in compound tokens; cooccurrence in compound-bearing inscriptions."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)


def tokens_of(rec):
    return [str(t) for t in (rec.get("transliteratedWords") or [])]


def split_sign_token(tok: str):
    """Return list of sign components — split on '-' and '+'."""
    return re.split(r"[\-\+]", tok)


# Build compound list
compound_list = []   # (tid, site, sup, token)
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    sup = rec.get("support") or ""
    site = rec.get("site") or ""
    for t in tokens_of(rec):
        if "*301" not in t:
            continue
        if t.strip() == "*301":
            continue
        compound_list.append((tid, site, sup, t.strip()))

print("=== POSITION ANALYSIS IN COMPOUND TOKENS ===")
pos_counter = Counter()  # initial / medial / final / lone
total = 0
for tid, site, sup, tok in compound_list:
    parts = split_sign_token(tok)
    parts_clean = [p.strip("[]") for p in parts]
    for i, p in enumerate(parts_clean):
        if p != "*301":
            continue
        total += 1
        if len(parts_clean) == 1:
            pos_counter["lone"] += 1
        elif i == 0:
            pos_counter["initial"] += 1
        elif i == len(parts_clean) - 1:
            pos_counter["final"] += 1
        else:
            pos_counter["medial"] += 1
print(f"Total *301 positions across compounds: {total}")
for k, v in pos_counter.most_common():
    print(f"  {k}: {v}  ({100.0*v/total:.1f}%)")


# Check WA-JA / U-JA / U-TI-NU continuation
print("\n=== '_-*301-WA-JA' / '_-*301-U-JA' / '_-*301-U-TI-NU' TEST ===")
patterns = ["WA-JA", "U-JA", "U-TI-NU"]
for pat in patterns:
    hits = []
    for tid, site, sup, tok in compound_list:
        if f"*301-{pat}" in tok:
            hits.append((tid, site, sup, tok))
    print(f"  *301-{pat}: {len(hits)}")
    for h in hits:
        print(f"    {h[0]} | {h[3]}")


# What signs follow *301 if anything?
print("\n=== ENTIRE SUFFIX (after *301) IN EVERY COMPOUND ===")
for tid, site, sup, tok in compound_list:
    parts = split_sign_token(tok)
    parts_clean = [p.strip("[]") for p in parts]
    try:
        idx = parts_clean.index("*301")
        suffix = "-".join(parts_clean[idx + 1:]) if idx + 1 < len(parts_clean) else "(none)"
        prefix = "-".join(parts_clean[:idx]) if idx > 0 else "(none)"
        print(f"  {tid:14s} {site:20s} | prefix={prefix!r:30s}  suffix={suffix!r}")
    except ValueError:
        pass


# Cooccurring tokens for stone-vessel libation contexts
print("\n=== COOCCURRING TOKENS in stone-vessel/compound-bearing inscriptions ===")
cult_sites = {"Iouktas", "Kophinas", "Palaikastro", "Psykhro", "Zakros",
              "Apodoulou", "Skoteino Cave", "Tylissos", "Tiryns", "Arkhalkhori"}
cult_inscriptions = set()
for tid, site, sup, tok in compound_list:
    if site in cult_sites or "Stone vessel" in sup or "vessel" in sup.lower():
        cult_inscriptions.add(tid)

print(f"Cult/vessel inscriptions with compound *301: {len(cult_inscriptions)}")
for tid in sorted(cult_inscriptions):
    rec = inscr[tid]
    print(f"\n  {tid} | {rec.get('site')} | {rec.get('support')}")
    tw = tokens_of(rec)
    cleaned = [t for t in tw if t.strip() not in ("", "\n", "𐄁", "—")]
    print(f"    tokens: {cleaned}")


# Check whether *301 ever appears in a clear paradigm (alternation)
print("\n\n=== ALTERNATION TEST: A-TA-I-*301-WA-JA vs analogues ===")
# Look for any token of form A-TA-I-X-WA-JA, A-TA-I-Y-WA-JA, etc.
ata_patterns = Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    for t in tokens_of(rec):
        ts = t.strip()
        m = re.match(r"^A-TA-I-(.+?)-WA-(JA|E)$", ts)
        if m:
            ata_patterns[ts] += 1
        m2 = re.match(r"^A-TA-I-(.+?)$", ts)
        if m2 and "WA" not in ts:
            ata_patterns[ts] += 1
        m3 = re.match(r"^JA-TA-I-(.+?)$", ts)
        if m3:
            ata_patterns[ts] += 1
print("All A-TA-I-* and JA-TA-I-* tokens:")
for tok, cnt in ata_patterns.most_common():
    print(f"  {cnt:3d}  {tok}")


# Cretan Hieroglyphic check — look for any references to CH
# (No CH corpus loaded, but we can document the position)
print("\n=== CRETAN HIEROGLYPHIC: any 'CH' or 'hieroglyphic' fields in records? ===")
ch_keys = Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    for k, v in rec.items():
        if isinstance(v, str) and ("hieroglyph" in v.lower() or "CHIC" in v):
            ch_keys[k] += 1
print("Fields containing 'hieroglyph'/'CHIC' references:")
for k, c in ch_keys.most_common():
    print(f"  {k}: {c}")
