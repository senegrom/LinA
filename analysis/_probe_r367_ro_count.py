"""Reconcile R367 -RO token count (74) with R348 RO-sign final count (86)."""
import json
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Token classification matching R348
SEP_CHARS = {'\n', '\U0001076b', '\U00010101', '\U00010100', '—', '',
             '?', '–'}
FRAC_CHARS = set('¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾')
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


with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json',
          'r', encoding='utf-8') as f:
    data = json.load(f)

# Count: all token occurrences (R348)
all_tok = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get('transliteratedWords') or []
    for w in tw:
        s = str(w).strip()
        if not s:
            continue
        if classify_entry(s) == 'TOKEN':
            all_tok.append((tid, s))

# Multi-sign tokens
multi = [(tid, t) for tid, t in all_tok if len(token_signs(t)) >= 2]
print(f"Total token occurrences: {len(all_tok)}")
print(f"Multi-sign (N>=2)        : {len(multi)}")

# R348-style: per-sign counts at FINAL position
RO_final = 0
ro_end_tokens = Counter()
for tid, t in multi:
    signs = token_signs(t)
    n = len(signs)
    if n < 2:
        continue
    if signs[-1] == 'RO':
        RO_final += 1
        ro_end_tokens[t] += 1

print(f"R348-style: RO in FINAL position (token-level): {RO_final}")
# Compare to my count
print(f"R367 sum of ro_end_token occurrences         : "
      f"{sum(ro_end_tokens.values())}")

print()
print("Tokens ending in RO that I observed:")
for t, c in sorted(ro_end_tokens.items(), key=lambda kv: -kv[1]):
    print(f"  {t:<24}  {c}")

# Double-check: how many 1-sign RO tokens are in the corpus?
single_ro = sum(1 for tid, t in all_tok if t == 'RO')
print()
print(f"Single-sign RO tokens (excluded from R367 multi-sign): {single_ro}")
print(f"Sum of -RO multi + single RO                          : "
      f"{RO_final + single_ro}")

# Also check if R348 reports 86 because some occurrences come from
# tokens with WORD-INTERNAL RO at position N-1 of a multi-sign token
# vs single-sign RO.  Let's also count RO at MEDIAL / INITIAL positions.
RO_init = 0
RO_med = 0
for tid, t in multi:
    signs = token_signs(t)
    n = len(signs)
    for i, sg in enumerate(signs):
        if sg != 'RO':
            continue
        if i == 0:
            RO_init += 1
        elif i == n - 1:
            pass
        else:
            RO_med += 1
print(f"R348 INITIAL RO  : {RO_init}")
print(f"R348 MEDIAL  RO  : {RO_med}")
# R348 reports total=#init+#med+#fin = ?  P_final = 86.05%
total = RO_init + RO_med + RO_final
print(f"R348 TOTAL RO    : {total}")
if total:
    print(f"P_final = {RO_final/total*100:.2f}%")

# Did R348 sum include 'RO' single-sign tokens too?  Per R348 code,
# it only counts multi-sign tokens (N>=2).  So 86 should = my multi count.
# But I'm getting 74. Let me check if some tokens have RO twice (would
# overcount in R348 since each token contributes one count per position).
# Actually R348 marks 'each constituent AB-sign' so a token like RO-RO
# would contribute one INITIAL and one FINAL.
# Let me also count token occurrences where ANY position has RO.
ro_appearances_per_token = []
for tid, t in multi:
    signs = token_signs(t)
    if 'RO' in signs:
        ro_appearances_per_token.append((tid, t, signs))
print(f"Token occurrences with 'RO' in any position: "
      f"{len(ro_appearances_per_token)}")
