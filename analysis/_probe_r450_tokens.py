"""Probe 2: full token inventory of KH roundels + numeral presence + scribes."""
from __future__ import annotations
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

DIVIDERS = {"𐄁", "—", "\n", "", "≈", " "}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")


def is_numeral(tok):
    s = (tok or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "-" in s or any(c.isascii() and c.isalpha() for c in s):
        return False
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def clean_tokens(rec):
    tw = rec.get("transliteratedWords") or []
    return [t for t in tw if (t or "").strip() not in DIVIDERS]


# KH roundels
kh_roundels = {tid: rec for tid, rec in inscr.items()
               if (rec.get("site") or "").strip() == "Khania"
               and (rec.get("support") or "").strip() == "Roundel"}

print(f"=== KH ROUNDELS: {len(kh_roundels)} ===\n")

# Token-per-document distribution
tok_per_doc = Counter()
all_toks = Counter()
roundels_with_numeral = 0
roundels_with_damage = 0
for tid, rec in kh_roundels.items():
    toks = clean_tokens(rec)
    tok_per_doc[len(toks)] += 1
    has_num = any(is_numeral(t) for t in toks)
    has_dmg = any(DAMAGE in t for t in toks)
    if has_num:
        roundels_with_numeral += 1
    if has_dmg:
        roundels_with_damage += 1
    for t in toks:
        all_toks[t] += 1

print("Token-per-document distribution (after divider removal):")
for k in sorted(tok_per_doc):
    print(f"  {k} tokens: {tok_per_doc[k]} roundels")
print(f"\nRoundels carrying a NUMERAL token: {roundels_with_numeral}")
print(f"Roundels carrying a DAMAGE mark: {roundels_with_damage}")

print(f"\nFull token inventory on KH roundels ({len(all_toks)} distinct):")
for t, c in all_toks.most_common():
    flag = "NUM" if is_numeral(t) else ("DMG" if DAMAGE in t else "")
    print(f"  {t!r:30s} x{c:3d}  {flag}")

# Scribes on KH roundels
print("\n=== KH ROUNDEL SCRIBES ===")
def norm_scribe(s):
    s = (s or "").strip()
    if s == "H Wc Scribe 54":
        return "KH Wc Scribe 54"
    return s

scribe_ct = Counter()
scribe_toks = defaultdict(Counter)
for tid, rec in kh_roundels.items():
    sc = norm_scribe(rec.get("scribe")) or "(unattributed)"
    scribe_ct[sc] += 1
    for t in clean_tokens(rec):
        scribe_toks[sc][t] += 1
for sc, c in scribe_ct.most_common():
    toks = ", ".join(f"{t}x{n}" for t, n in scribe_toks[sc].most_common(5))
    print(f"  {sc:<24} {c:>3} roundels  | {toks}")

# Now compare: HT Wa nodules
print("\n\n=== HT Wa NODULES ===")
ht_wa = {tid: rec for tid, rec in inscr.items() if tid.startswith("HTWa")}
print(f"Count: {len(ht_wa)}")
ht_tok_per_doc = Counter()
ht_all_toks = Counter()
ht_with_num = 0
for tid, rec in ht_wa.items():
    toks = clean_tokens(rec)
    ht_tok_per_doc[len(toks)] += 1
    if any(is_numeral(t) for t in toks):
        ht_with_num += 1
    for t in toks:
        ht_all_toks[t] += 1
print("Token-per-document distribution:")
for k in sorted(ht_tok_per_doc):
    print(f"  {k} tokens: {ht_tok_per_doc[k]} nodules")
print(f"Nodules carrying a NUMERAL: {ht_with_num}")
print(f"\nTop 25 HT Wa nodule tokens ({len(ht_all_toks)} distinct):")
for t, c in ht_all_toks.most_common(25):
    flag = "NUM" if is_numeral(t) else ("DMG" if DAMAGE in t else "")
    print(f"  {t!r:30s} x{c:3d}  {flag}")

# What support do *164, *411-VS, CYP, *401 appear on at Khania?
print("\n\n=== KHANIA SIGNATURE LOGOGRAMS BY SUPPORT ===")
SIG = ["*411-VS", "*164", "CYP", "*401", "*401-VS"]
for lg in SIG:
    sup_ct = Counter()
    for tid, rec in inscr.items():
        if (rec.get("site") or "").strip() != "Khania":
            continue
        toks = clean_tokens(rec)
        bases = set()
        for t in toks:
            bases.add(t.strip())
            bases.add(t.split("+")[0].strip())
        if lg in bases:
            sup_ct[(rec.get("support") or "").strip()] += 1
    print(f"  {lg:<10}: {dict(sup_ct)}")
