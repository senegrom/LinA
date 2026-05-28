"""Quick: count short admin-tokens A-DA, A-DU, A-KU, A-RU etc. to see whether A-DU
clusters with other 'A-X' chancery signs, or is unique."""
from __future__ import annotations
import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.load(open(INSCR_PATH, 'r', encoding='utf-8'))

SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '', '?', '–'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾')
COMMODITY_LOGOS = {
    'GRA', 'VIN', 'OLE', 'CYP', 'OLIV', 'VIR', 'FIC', 'VAS', 'TEL',
    'BOS', 'OVIS', 'SUS', 'CAP', 'EQU', 'FAR', 'LANA', 'AROM', 'CROC',
    'RICE', 'GRA-S',
}
re_syl = re.compile(r'^[A-Z]{1,3}[₀-₉]?[₀-₉]?$')
re_int = re.compile(r'^\d+$')
re_frac_only = re.compile(r'^[' + re.escape(''.join(FRAC_CHARS)) + r'\s]+$')


def is_linA_number_char(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s):
    if s in COMMODITY_LOGOS:
        return True
    if s.startswith('*') or '+' in s or re.search(r'\*\d', s):
        return True
    if 'AROM' in s and '-' in s:
        return True
    return False


def looks_like_token(s):
    if is_logogram(s):
        return False
    if '-' in s:
        return all(re_syl.fullmatch(p) for p in s.split('-'))
    return bool(re_syl.fullmatch(s))


def classify(s):
    if s in SEP_CHARS or not s.strip() or s == 'None':
        return 'SEP'
    if re_int.fullmatch(s) or is_linA_number_char(s):
        return 'INT'
    if re_frac_only.fullmatch(s) or s.startswith('≈'):
        return 'FRAC'
    if is_logogram(s):
        return 'LOGO'
    if looks_like_token(s):
        return 'TOKEN'
    return 'OTHER'


# All short A-X tokens (length 2 signs starting with A-)
short_a = Counter()
header_count = Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    full = []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls = classify(s)
        if cls != 'SEP':
            full.append((cls, s))
    tokens = [v for k, v in full if k == 'TOKEN']
    for i, t in enumerate(tokens):
        if t.startswith('A-') and len(t.split('-')) == 2:
            short_a[t] += 1
            # Is it in HEADER position (top 25% of token-sequence)?
            if len(tokens) >= 4 and i / len(tokens) < 0.25:
                header_count[t] += 1
            elif len(tokens) < 4 and i == 0:
                header_count[t] += 1

print("Short A-X tokens (length 2 signs):")
print(f"{'TOKEN':<10}  {'TOTAL':>6}  {'HEADER':>6}  {'%HDR':>6}")
print("-" * 35)
for t, c in sorted(short_a.items(), key=lambda kv: -kv[1]):
    h = header_count[t]
    print(f"{t:<10}  {c:>6}  {h:>6}  {h*100/c if c else 0:>5.1f}%")
