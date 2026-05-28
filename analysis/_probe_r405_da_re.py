"""Quick probe: find DA-RE attestations + DA bare + DA-RE within longer tokens."""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(INSCR, "r", encoding="utf-8") as f:
    data = json.load(f)

SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '', '?', '–'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾')
COMMODITY_LOGOS = {
    'GRA', 'VIN', 'OLE', 'CYP', 'OLIV', 'VIR', 'FIC', 'VAS', 'TEL',
    'BOS', 'OVIS', 'SUS', 'CAP', 'EQU', 'FAR', 'LANA', 'AROM', 'CROC',
    'RICE', 'GRA-S',
}
WL = {
    'A-TA-I-*301-WA-JA', 'TA-NA-I-*301-U-TI-NU', 'A-NA-TI-*301-WA-JA',
    '*301-WA', '*28B-NU-MA-RE',
}
re_syl = re.compile(r'^[A-Z]{1,3}[₀-₉]?[₀-₉]?$')
re_int = re.compile(r'^\d+$')
re_frac_only = re.compile(r'^[' + re.escape(''.join(FRAC_CHARS)) + r'\s]+$')


def is_linA_num(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logo(s):
    if s in COMMODITY_LOGOS:
        return True
    if s in WL:
        return False
    if s.startswith('*') or '+' in s:
        return True
    if re.search(r'\*\d', s):
        return True
    if 'AROM' in s and '-' in s:
        return True
    return False


def looks_token(s):
    if s in WL:
        return True
    if is_logo(s):
        return False
    if '-' in s:
        return all(re_syl.fullmatch(p) for p in s.split('-'))
    return bool(re_syl.fullmatch(s))


def classify(s):
    if s in SEP_CHARS or not s.strip() or s == 'None':
        return 'SEP'
    if re_int.fullmatch(s) or is_linA_num(s):
        return 'INT'
    if re_frac_only.fullmatch(s) or s.startswith('≈'):
        return 'FRAC'
    if is_logo(s):
        return 'LOGO'
    if looks_token(s):
        return 'TOKEN'
    return 'OTHER'


print(f"Corpus: {len(data)} inscriptions")
tok_freq = {}
da_re_tids = []
da_tids = []
da_re_in_long = []  # longer tokens containing DA-RE as a substring
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    tokens = []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        if classify(s) == 'TOKEN':
            tokens.append(s)
    for t in tokens:
        tok_freq[t] = tok_freq.get(t, 0) + 1
    if 'DA-RE' in tokens:
        da_re_tids.append(tid)
    if 'DA' in tokens:
        da_tids.append(tid)
    for t in tokens:
        signs = t.split('-')
        if len(signs) >= 3:
            for i in range(len(signs) - 1):
                if signs[i] == 'DA' and signs[i+1] == 'RE':
                    da_re_in_long.append((tid, t))
                    break

print(f"DA-RE attestations: {sum(1 for tid in da_re_tids for tw in [data[tid].get('transliteratedWords') or []] for x in tw if str(x).strip() == 'DA-RE')}")
print(f"DA-RE distinct tids: {len(set(da_re_tids))}")
print(f"DA-RE tids: {da_re_tids}")
print(f"")
print(f"DA bare (token DA): freq = {tok_freq.get('DA', 0)}, distinct tids = {len(set(da_tids))}")
print(f"DA bare tids: {sorted(set(da_tids))[:20]}")
print(f"")
print(f"DA-RE inside longer tokens: {len(da_re_in_long)}")
for tid, tok in da_re_in_long:
    print(f"  tid={tid}  token={tok}")
print()
print("Tokens starting with DA-:")
da_prefix = [(t, c) for t, c in tok_freq.items() if t.startswith('DA-') or t == 'DA']
for t, c in sorted(da_prefix, key=lambda x: -x[1])[:30]:
    print(f"  {t:<25} {c}")
print()
print("Tokens ending with -RE:")
re_suffix = [(t, c) for t, c in tok_freq.items() if t.endswith('-RE') and '-' in t]
for t, c in sorted(re_suffix, key=lambda x: -x[1])[:15]:
    print(f"  {t:<25} {c}")
