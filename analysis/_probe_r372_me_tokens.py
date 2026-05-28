#!/usr/bin/env python3
"""Quick probe: list all -ME-final tokens with frequency."""
from __future__ import annotations
import json, re, sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
INSCR_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '',
             '?', '–'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾')
COMMODITY_LOGOS = {
    'GRA', 'VIN', 'OLE', 'CYP', 'OLIV', 'VIR', 'FIC', 'VAS', 'TEL',
    'BOS', 'OVIS', 'SUS', 'CAP', 'EQU', 'FAR', 'LANA', 'AROM', 'CROC',
    'RICE', 'GRA-S',
}
re_syl = re.compile(r'^[A-Z]{1,3}[₀-₉]?[₀-₉]?$')
re_int = re.compile(r'^\d+$')
re_frac_only = re.compile(r'^[' + re.escape(''.join(FRAC_CHARS)) + r'\s]+$')

TOKEN_WHITELIST_WITH_ASTERISK = {
    'A-TA-I-*301-WA-JA',
    'TA-NA-I-*301-U-TI-NU',
    'A-NA-TI-*301-WA-JA',
    '*301-WA',
    '*28B-NU-MA-RE',
}


def is_linA_number_char(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s):
    if s in COMMODITY_LOGOS:
        return True
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return False
    if s.startswith('*'):
        return True
    if '+' in s:
        return True
    if re.search(r'\*\d', s):
        return True
    if 'AROM' in s and '-' in s:
        return True
    return False


def looks_like_token(s):
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return True
    if is_logogram(s):
        return False
    if '-' in s:
        parts = s.split('-')
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))


def classify_entry(s):
    if s in SEP_CHARS:
        return 'SEP'
    if not s.strip() or s == 'None':
        return 'SEP'
    if re_int.fullmatch(s):
        return 'INT'
    if re_frac_only.fullmatch(s):
        return 'FRAC'
    if s.startswith('≈'):
        return 'FRAC'
    if is_linA_number_char(s):
        return 'INT'
    if is_logogram(s):
        return 'LOGO'
    if looks_like_token(s):
        return 'TOKEN'
    return 'OTHER'


def token_signs(token):
    if token in TOKEN_WHITELIST_WITH_ASTERISK:
        return []
    if '-' in token:
        return token.split('-')
    return [token]


with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

freq = Counter()
single_ME = 0
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        cls = classify_entry(s)
        if cls != 'TOKEN':
            continue
        signs = token_signs(s)
        if signs and signs[-1] == 'ME':
            if len(signs) >= 2:
                freq[s] += 1
            else:
                single_ME += 1

print(f"Distinct -ME-final tokens (N>=2): {len(freq)}")
print(f"Total occurrences: {sum(freq.values())}")
print(f"Single-sign 'ME' tokens (excluded): {single_ME}")
print()
print("All -ME-final tokens:")
for tok, c in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0])):
    print(f"  {tok:<28} {c:>3}")
