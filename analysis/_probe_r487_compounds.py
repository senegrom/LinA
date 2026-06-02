"""Probe 3: per-compound-form support/site/numeral-adjacency for the 27
in-compound *301 forms. Distinguish ligature (+), libation frame, syllabic word.
"""
import sys, json, re, unicodedata
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")
PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.loads(open(PATH, encoding="utf-8").read())
TARGET = "*301"

DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈"}
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SUB = set("₀₁₂₃₄₅₆₇₈₉")
LATIN = re.compile(r"[A-Za-z]")
NUM = re.compile(r"^\d+$")
def is_aeg_num(c):
    if not (0x10740 <= ord(c) <= 0x1077F): return False
    try: unicodedata.numeric(c); return True
    except (ValueError, TypeError): return False
def is_numeral(s):
    s=(s or "").strip()
    if not s or s in SEP: return False
    if LATIN.search(s) or "*" in s: return False
    if NUM.match(s): return True
    if any(is_aeg_num(c) for c in s): return True
    if any(c in FRAC for c in s) or "⁄" in s: return True
    if s and all(c in SUB for c in s): return True
    return False

rawtoks = lambda rec: [str(t).strip() for t in (rec.get("transliteratedWords") or [])]

# For each in-compound form, list host id/site/support and whether numeral-adjacent
forms = defaultdict(list)
for tid, rec in raw.items():
    if not isinstance(rec, dict): continue
    toks = rawtoks(rec)
    for i, t in enumerate(toks):
        if TARGET in t and t != TARGET:
            j=i+1
            while j<len(toks) and (not toks[j] or toks[j] in SEP): j+=1
            nxt = toks[j] if j<len(toks) else ""
            forms[t].append((tid,(rec.get("site") or "?").strip(),
                             (rec.get("support") or "?").strip(), is_numeral(nxt), nxt))

print("=== IN-COMPOUND *301 forms: host id / site / support / numeral-after ===")
for t in sorted(forms, key=lambda k:-len(forms[k])):
    print(f"\n{t}   (n={len(forms[t])})")
    for tid,site,sup,na,nxt in forms[t]:
        tag = f"  NUM-ADJ({nxt!r})" if na else ""
        print(f"    {tid:14s} {site:16s} {sup:14s}{tag}")

# *301+*311 ligature support breakdown specifically
print("\n=== *301+*311 ligature: support/site detail ===")
for tid,site,sup,na,nxt in forms.get("*301+*311", []):
    print(f"    {tid:14s} {site:16s} {sup}")
