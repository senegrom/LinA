"""Is NI-as-closer damaged (fragment) or clean (deliberate figs coda)?
Compare NI vs other single-sign closers on damage-marker co-occurrence."""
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


def final_tok(tw):
    for t in reversed([str(x).strip() for x in tw]):
        if not is_sep_or_num(t):
            return t
    return None


single = {'A', 'SI', 'KU', 'KI', 'I', 'NA', 'E', 'RE', 'DI', 'KA', 'TU',
          'TE', 'TA', 'SE', 'TI', 'DA', 'PA', 'QE', 'ZU', 'O', 'SU', 'RU'}

ni_dmg = ni_clean = 0
oth_dmg = oth_clean = 0
ni_after_kuro = 0
for k, v in data.items():
    tw = v.get('transliteratedWords') or []
    lex = [str(x).strip() for x in tw if not is_sep_or_num(str(x).strip())]
    if len(lex) < 2:
        continue
    f = final_tok(tw)
    has_dmg = any(DAMAGE in str(x) for x in tw)
    if f == 'NI':
        if has_dmg:
            ni_dmg += 1
        else:
            ni_clean += 1
        if 'KU-RO' in lex:
            ni_after_kuro += 1
    elif f in single:
        if has_dmg:
            oth_dmg += 1
        else:
            oth_clean += 1

print("NI-closers:    damaged=%d  clean=%d  (KU-RO on same tablet=%d)"
      % (ni_dmg, ni_clean, ni_after_kuro))
print("OTHER 1-sign:  damaged=%d  clean=%d" % (oth_dmg, oth_clean))
print()
# What immediately precedes NI when NI closes? (commodity? number? KU-RO?)
print("=== tokens/structure preceding a closing NI ===")
prec = Counter()
for k, v in data.items():
    tw = v.get('transliteratedWords') or []
    if final_tok(tw) != 'NI':
        continue
    lex = [str(x).strip() for x in tw if not is_sep_or_num(str(x).strip())]
    if len(lex) >= 2:
        prec[lex[-2]] += 1
for t, c in prec.most_common(15):
    print(f"  {c:>3}  ...{t} NI")
