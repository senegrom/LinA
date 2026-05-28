"""Quick scan: every A-DU attestation -- tid, site, support, position, neighbours."""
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

TOKEN_WHITELIST_WITH_ASTERISK = {
    'A-TA-I-*301-WA-JA', 'TA-NA-I-*301-U-TI-NU', 'A-NA-TI-*301-WA-JA',
    '*301-WA', '*28B-NU-MA-RE',
}


def is_linA_number_char(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s):
    if s in COMMODITY_LOGOS:
        return True
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return False
    if s.startswith('*') or '+' in s:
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


# Build full sequences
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
    if not any(k == 'TOKEN' and v == 'A-DU' for k, v in full):
        continue
    site = rec.get('site', '') or ''
    support = rec.get('support', '') or ''
    seq_str = ' | '.join(f"{k}:{v}" for k, v in full)
    # Index of A-DU among tokens-only
    tokens = [v for k, v in full if k == 'TOKEN']
    n_tok = len(tokens)
    positions_tok = [i for i, v in enumerate(tokens) if v == 'A-DU']
    # Index of A-DU in full sequence
    positions_full = [i for i, (k, v) in enumerate(full) if k == 'TOKEN' and v == 'A-DU']
    print(f"=== tid={tid}")
    print(f"  site    : {site}")
    print(f"  support : {support}")
    print(f"  tokens(N={n_tok}): {tokens}")
    print(f"  A-DU token-pos (0..{n_tok-1}): {positions_tok}")
    print(f"  full(N={len(full)}): {seq_str}")
    # Adjacent entries in full sequence
    for p in positions_full:
        L = full[p - 1] if p > 0 else ('-', 'BOS')
        R = full[p + 1] if p + 1 < len(full) else ('-', 'EOS')
        print(f"   adj L={L} | A-DU | R={R}")
    print()
