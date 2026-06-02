"""Probe: test the 'final token' extraction logic on a sample."""
import json
import re
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    data = json.load(f)

# Reuse R380's classification ideas.
SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100',
             '—', '', '?', '–', '𐄁'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾')
re_int = re.compile(r'^\d+$')
re_frac_only = re.compile(r'^[' + re.escape(''.join(FRAC_CHARS)) + r'\s]+$')


def is_linA_number_char(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_sep_or_num(s):
    s = str(s).strip()
    if not s or s in SEP_CHARS or s == 'None':
        return True
    if re_int.fullmatch(s) or is_linA_number_char(s):
        return True
    if re_frac_only.fullmatch(s) or s.startswith('≈'):
        return True
    # mixed like "5 3/4"? these are separate tokens already.
    return False


# Inspect: what tokens appear AFTER KU-RO numerals at tablet-end (i.e. trailing)
# Look at supports raw containing odd chars in final position.
# Show 20 cult inscriptions ending tokens
print("=== Some final-token extractions ===")
shown = 0
for k, v in data.items():
    tw = v.get("transliteratedWords") or []
    site = (v.get("site") or "").strip()
    sup = (v.get("support") or "").strip()
    if sup != "Stone vessel":
        continue
    # strip trailing seps/nums
    cleaned = [str(t).strip() for t in tw]
    # final non-sep-non-num
    final = None
    for t in reversed(cleaned):
        if not is_sep_or_num(t):
            final = t
            break
    if shown < 25:
        print(f"{k:<10} final={final!r:<28} seq={cleaned}")
        shown += 1
    if shown >= 25:
        break

# Check: are there subscripted syllabograms in transliteratedWords like PA3?
print()
print("=== sample tokens with digits attached (subscript test) ===")
toks_with_digit = Counter()
for v in data.values():
    for t in (v.get("transliteratedWords") or []):
        s = str(t).strip()
        if re.search(r'[A-Z].*\d', s) and '-' not in s and not s.startswith('*'):
            toks_with_digit[s] += 1
for t, c in toks_with_digit.most_common(20):
    print(f"  {c:>4}  {t!r}")
