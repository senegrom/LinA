"""Quick probe: confirm the data file path + count of -NE-final tokens."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(INSCR, 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Total records: {len(data)}")

SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '', '?', '–'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾')
COMMODITY_LOGOS = {
    'GRA', 'VIN', 'OLE', 'CYP', 'OLIV', 'VIR', 'FIC', 'VAS', 'TEL',
    'BOS', 'OVIS', 'SUS', 'CAP', 'EQU', 'FAR', 'LANA', 'AROM', 'CROC',
    'RICE', 'GRA-S',
}
re_syl = re.compile(r'^[A-Z]{1,3}[₀-₉]?[₀-₉]?$')
re_int = re.compile(r'^\d+$')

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


ne_tokens = Counter()
single_ne = 0
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    for w in tw:
        s = str(w).strip()
        if not s or s in SEP_CHARS or s == 'None':
            continue
        if not looks_like_token(s):
            continue
        # token: check -NE final, len >=2
        if '-' in s:
            parts = s.split('-')
            if len(parts) >= 2 and parts[-1] == 'NE':
                ne_tokens[s] += 1
        else:
            if s == 'NE':
                single_ne += 1

print(f"Distinct -NE-final TOKENS (len>=2): {len(ne_tokens)}")
print(f"Total occurrences: {sum(ne_tokens.values())}")
print(f"Single-sign 'NE' tokens: {single_ne}")
print()
for tok, c in sorted(ne_tokens.items(), key=lambda kv: -kv[1]):
    print(f"  {tok:<22} {c}")
