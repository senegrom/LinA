"""Validate R456 numbers: KU-RO admin count, suspicious single-sign closers."""
import json
import re
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    data = json.load(f)

DAMAGE = "\U0001076b"
SEP_CHARS = {'\n', DAMAGE, '\U00010101', '\U00010100',
             '—', '', '?', '–', '𐄁', '|', ':', '·', '≈'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾')
re_int = re.compile(r'^\d+$')
re_frac_only = re.compile(r'^[' + re.escape(''.join(FRAC_CHARS)) + r'\s./0-9]+$')


def is_linA_number_char(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_sep_or_num(s):
    s = str(s).strip()
    if not s or s in SEP_CHARS or s == 'None':
        return True
    if re_int.fullmatch(s) or is_linA_number_char(s):
        return True
    if re_frac_only.fullmatch(s):
        return True
    return False


# 1. How many tablets (any support) contain KU-RO in transliteratedWords?
n_kuro_any = sum(1 for v in data.values()
                 if 'KU-RO' in (v.get('transliteratedWords') or []))
print("Tablets containing KU-RO (any support):", n_kuro_any)

# Support distribution of KU-RO tablets
kuro_sup = Counter()
for v in data.values():
    if 'KU-RO' in (v.get('transliteratedWords') or []):
        kuro_sup[(v.get('support') or '?').strip()] += 1
print("KU-RO tablet supports:", dict(kuro_sup))
print()

# 2. Investigate suspicious single-sign closers: which inscriptions close
#    with NI / A / SI / KU, and what is the full sequence?
SUSPECT = {'NI', 'A', 'SI', 'KU', 'I', 'KI', 'TE'}
print("=== Inscriptions closing with single-sign suspects ===")
for k, v in data.items():
    tw = v.get('transliteratedWords') or []
    cleaned = [str(t).strip() for t in tw]
    final = None
    for t in reversed(cleaned):
        if not is_sep_or_num(t):
            final = t
            break
    if final in SUSPECT:
        # count lexical units
        lex = [t for t in cleaned if not is_sep_or_num(t)]
        if len(lex) >= 2:
            sup = (v.get('support') or '?').strip()
            print(f"  {k:<10} final={final:<4} sup={sup:<14} lex={lex}")
