import json, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

# Survey: what do numeral / fraction tokens look like in transliteratedWords?
# Collect tokens that are NOT pure syllabic (contain digit, fraction char, or are non-ASCII)
num_like = Counter()
frac_like = Counter()
weird = Counter()

FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾≈./')

def is_int(t):
    try:
        int(t); return True
    except: return False

for k, v in raw.items():
    tw = v.get("transliteratedWords", []) or []
    for t in tw:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if ts in ('\n', '𐄁', '', '|', '—', '·'):
            continue
        if is_int(ts):
            num_like[ts] += 1
        elif any(ch in FRAC_CHARS for ch in ts) and not any(c.isalpha() and c.isascii() for c in ts):
            frac_like[ts] += 1

print("Distinct INTEGER tokens (top 40 by count):")
for t, c in num_like.most_common(40):
    print(f"   {t!r:>10}  x{c}")
print("  ... total distinct integer tokens:", len(num_like))
print()
print("ALL FRACTION-LIKE tokens (the fraction sign vocabulary in transliteratedWords):")
for t, c in sorted(frac_like.items(), key=lambda kv: -kv[1]):
    # show codepoints
    cps = " ".join(f"U+{ord(ch):04X}" for ch in t)
    print(f"   {t!r:>14}  x{c:<4}  [{cps}]")
print("  ... total distinct fraction-like tokens:", len(frac_like))
