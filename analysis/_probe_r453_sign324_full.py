"""Probe 2: *324 sign full profile, DI-RA independence, -RA/-RE forms, chancery position."""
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
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

SUBSCRIPT_MAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                 "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
def norm_sign(s):
    return "".join(SUBSCRIPT_MAP.get(c, c) for c in s)

DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈"}

def clean(rec):
    return [norm_sign(str(t).strip()) for t in (rec.get("transliteratedWords") or [])
            if norm_sign(str(t).strip()) and norm_sign(str(t).strip()) not in SEP]

def split_signs(tok):
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok) if p.strip("[]()?'\" ")]

import unicodedata
def is_num(s):
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if re.search(r"[A-Za-z]", s):
        return False
    if re.match(r"^\d+$", s):
        return True
    for c in s:
        if 0x10740 <= ord(c) <= 0x1077F and c != DAMAGE:
            try:
                unicodedata.numeric(c); return True
            except (ValueError, TypeError):
                pass
    if any(c in "¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾" for c in s):
        return True
    return False

# ----- 1. Every token containing the sign "324" (with or without star) -----
print("=" * 70)
print("1. ALL TOKENS CONTAINING *324 (as a sign-constituent)")
print("=" * 70)
form_counter = Counter()       # exact token form
standalone_324 = 0
standalone_324_numadj = 0
compound_324 = Counter()
sa_examples = []
for k, e in INSCR.items():
    toks = clean(e)
    for j, tok in enumerate(toks):
        signs = split_signs(tok)
        nsigns = [norm_sign(s) for s in signs]
        if "*324" in nsigns or tok == "*324":
            form_counter[tok] += 1
            nxt = toks[j+1] if j+1 < len(toks) else ""
            if tok == "*324":
                standalone_324 += 1
                if is_num(nxt):
                    standalone_324_numadj += 1
                    sa_examples.append((k, nxt))
            else:
                compound_324[tok] += 1
print("token forms containing *324:")
for f, c in form_counter.most_common():
    print(f"   {f!r:30} x{c}")
print(f"\nstandalone '*324' tokens: {standalone_324}  (numeral-adjacent: {standalone_324_numadj})")
print("standalone numeral examples:", sa_examples)
print("compound forms:", dict(compound_324))

# ----- 2. DI-RA independently? other -RA forms? -----
print("\n" + "=" * 70)
print("2. DI-RA INDEPENDENCE + -RA/-RE FORM FAMILY")
print("=" * 70)
dira_standalone = Counter()
dira_in = Counter()
for k, e in INSCR.items():
    toks = clean(e)
    for tok in toks:
        if tok == "DI-RA":
            dira_standalone[k] += 1
        if "DI-RA" in tok and tok != "DI-RA":
            dira_in[tok] += 1
print("standalone 'DI-RA' tokens:", dict(dira_standalone) or "(NONE)")
print("tokens containing 'DI-RA' (non-standalone):", dict(dira_in) or "(none)")

# all tokens ending in -RA or -RE (to situate *324-DI-RA / SI-DA-RE)
end_ra = Counter(); end_re = Counter()
for k, e in INSCR.items():
    for tok in clean(e):
        if "+" in tok:
            continue
        parts = tok.split("-")
        if len(parts) >= 2 and parts[-1] == "RA":
            end_ra[tok] += 1
        if len(parts) >= 2 and parts[-1] == "RE":
            end_re[tok] += 1
print(f"\ntokens ending in -RA ({len(end_ra)} types):")
for f, c in sorted(end_ra.items(), key=lambda x: -x[1])[:25]:
    print(f"   {f:22} x{c}")
print(f"\ntokens ending in -RE ({len(end_re)} types) [first 15]:")
for f, c in sorted(end_re.items(), key=lambda x: -x[1])[:15]:
    print(f"   {f:22} x{c}")

# SI-DA-RE specifically (R388 cross-ref)
print("\nSI-DA-RE attestations:")
for k, e in INSCR.items():
    if any(t == "SI-DA-RE" for t in clean(e)):
        print(f"   {k}: {clean(e)}")
