"""Check bare-stem 'A' attestations (R377 says 25)."""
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


# Tally 'A' attestations by support
counts = Counter()
sites_for_A = Counter()
supports_for_A = Counter()
A_contexts = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    site = rec.get('site', '') or ''
    support = rec.get('support', '') or ''
    full = []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls = classify(s)
        if cls != 'SEP':
            full.append((cls, s))
    A_positions = [i for i, (k, v) in enumerate(full) if k == 'TOKEN' and v == 'A']
    if A_positions:
        for p in A_positions:
            counts['A'] += 1
            sites_for_A[site] += 1
            supports_for_A[support] += 1
            L = full[p - 1] if p > 0 else ('-', 'BOS')
            R = full[p + 1] if p + 1 < len(full) else ('-', 'EOS')
            A_contexts.append((tid, site, support, L, R))

print(f"A total occurrences: {counts['A']}")
print(f"Sites distribution: {sites_for_A.most_common()}")
print(f"Supports distribution: {supports_for_A.most_common()}")
print()
print("First 20 contexts (bare-stem 'A'):")
for c in A_contexts[:20]:
    print(c)
