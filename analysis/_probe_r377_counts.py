#!/usr/bin/env python3
"""Quick probe: counts of -SE, -NA, -DE, -JE, -DU final tokens (N>=2 signs)."""
from __future__ import annotations
import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
INSCR_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '',
             '?', '–'}
COMMODITY_LOGOS = {
    'GRA', 'VIN', 'OLE', 'CYP', 'OLIV', 'VIR', 'FIC', 'VAS', 'TEL',
    'BOS', 'OVIS', 'SUS', 'CAP', 'EQU', 'FAR', 'LANA', 'AROM', 'CROC',
    'RICE', 'GRA-S',
}
re_syl = re.compile(r'^[A-Z]{1,3}[₀-₉]?[₀-₉]?$')
re_int = re.compile(r'^\d+$')

TOKEN_WHITELIST_WITH_ASTERISK = {
    'A-TA-I-*301-WA-JA', 'TA-NA-I-*301-U-TI-NU', 'A-NA-TI-*301-WA-JA',
    '*301-WA', '*28B-NU-MA-RE',
}


def is_logogram(s):
    if s in COMMODITY_LOGOS: return True
    if s in TOKEN_WHITELIST_WITH_ASTERISK: return False
    if s.startswith('*'): return True
    if '+' in s: return True
    if re.search(r'\*\d', s): return True
    if 'AROM' in s and '-' in s: return True
    return False


def looks_like_token(s):
    if s in TOKEN_WHITELIST_WITH_ASTERISK: return True
    if is_logogram(s): return False
    if '-' in s:
        parts = s.split('-')
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))


def is_token(s):
    if s in SEP_CHARS: return False
    if not s.strip() or s == 'None': return False
    if re_int.fullmatch(s): return False
    if is_logogram(s): return False
    return looks_like_token(s)


def token_signs(token):
    if token in TOKEN_WHITELIST_WITH_ASTERISK: return []
    if '-' in token: return token.split('-')
    return [token]


with open(INSCR_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

all_tokens = []  # list of tokens (all occurrences)
for tid, rec in data.items():
    if not isinstance(rec, dict): continue
    tw = rec.get('transliteratedWords') or []
    for w in tw:
        s = str(w).strip()
        if is_token(s):
            all_tokens.append(s)


print(f"Total token occurrences: {len(all_tokens)}")
print(f"Distinct tokens         : {len(set(all_tokens))}")
print()
for suff in ['SE', 'NA', 'DE', 'JE', 'DU']:
    matched_occ = 0
    matched_tokens = set()
    for tok in all_tokens:
        signs = token_signs(tok)
        if len(signs) >= 2 and signs[-1] == suff:
            matched_occ += 1
            matched_tokens.add(tok)
    print(f"-{suff} (N>=2): distinct={len(matched_tokens):4d}  occurrences={matched_occ:4d}")
    if matched_tokens:
        c = Counter()
        for tok in all_tokens:
            signs = token_signs(tok)
            if len(signs) >= 2 and signs[-1] == suff:
                c[tok] += 1
        print(f"   top 5: {c.most_common(5)}")
print()
