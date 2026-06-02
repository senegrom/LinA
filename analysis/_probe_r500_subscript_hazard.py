"""R500: how are subscript-bearing syllabic signs represented in the RAW data?

Question: does the corpus store 'RA2' (digit) or 'RA₂' (subscript) for the
syllabogram ra2?  If subscript, the R425 is_numeral() would wrongly strip them
because subscripts are in FRAC_CHARS.  Find every raw transliteratedWords token
that (a) contains a subscript/superscript char AND (b) also contains a letter
(i.e. is a SYLLABIC sign with a numeric modifier, not a true fraction/numeral).
"""
from __future__ import annotations
import json, re, sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

SUB_SUP = set("¹²³⁴⁵⁶⁷⁸⁹⁰₀₁₂₃₄₅₆₇₈₉")
FRAC_ONLY = set("⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LETTER = re.compile(r"[A-Za-z*]")

# Tokens with a subscript/superscript AND a latin letter or '*' (sign tokens)
sign_with_subnum = Counter()
# Tokens that are subscript/superscript but NO letter (candidate true numerals)
pure_subnum = Counter()
for rec in INSCR.values():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s:
            continue
        has_subsup = any(c in SUB_SUP for c in s)
        has_frac = any(c in FRAC_ONLY for c in s)
        if has_subsup and LETTER.search(s):
            sign_with_subnum[s] += 1
        elif (has_subsup or has_frac) and not LETTER.search(s):
            pure_subnum[s] += 1

print("=" * 70)
print("SYLLABIC SIGNS carrying a subscript/superscript (letter + sub/sup):")
print("  -> these MUST be kept as word-types, NOT stripped as numerals")
print("=" * 70)
for s, c in sign_with_subnum.most_common(60):
    print(f"  {s!r:18s} n={c}")
print(f"\n  total distinct such sign-types: {len(sign_with_subnum)}")
print(f"  total occurrences: {sum(sign_with_subnum.values())}")

print("\n" + "=" * 70)
print("PURE sub/sup tokens (no letter) -- true numerals/fractions, OK to strip:")
print("=" * 70)
for s, c in pure_subnum.most_common(30):
    print(f"  {s!r:14s} n={c}")
print(f"  total distinct: {len(pure_subnum)}")

# Show how the worst offenders normalize: subscript digit -> ascii digit
SUBSCRIPT_MAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                 "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
def norm_sign(s):
    return "".join(SUBSCRIPT_MAP.get(c, c) for c in s)

print("\n" + "=" * 70)
print("NORMALIZATION of sign-with-subscript (subscript digit -> ascii):")
print("=" * 70)
for s, _ in sign_with_subnum.most_common(15):
    print(f"  {s!r:18s} -> {norm_sign(s)!r}")
