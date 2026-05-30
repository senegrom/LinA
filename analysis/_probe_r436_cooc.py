"""Probe: co-occurrence of OLE-subtypes with aromatics/PN/cult; full OLE set."""
from __future__ import annotations
import json
import sys
import collections
import re
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.load(open(DATA, encoding="utf-8"))

SEP = {"", "\n", "\U0001076b", "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·"}

def clean(rec):
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s or s in SEP:
            continue
        out.append(s)
    return out

# For every inscription with OLE+X, list ALL tokens in that inscription so we
# can see scent/PN/cult co-occurrence.
arom_re = re.compile(r"(CYP|AROM|CROC|KA-NA-KO|KU-PA)", re.I)
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = clean(rec)
    if not any(t.startswith("OLE+") or t == "OLE" for t in toks):
        continue
    ole = sorted({t for t in toks if "OLE" in t})
    aroms = sorted({t for t in toks if arom_re.search(t)})
    print(f"{tid:10s} {rec.get('site','')[:14]:14s} OLE={ole}")
    if aroms:
        print(f"            -> AROM co-occur: {aroms}")

print()
print("=== Check 'words' field sample (segmentation) ===")
for tid in ["HT2", "HT14", "KH5"]:
    r = INSCR.get(tid)
    if r:
        print(tid, "words=", r.get("words"))
print()
print("=== inscriptions where OLE token has a numeral right after vs not ===")
def is_num(s):
    s=(s or '').strip()
    if not s: return False
    if s.isdigit(): return True
    if re.match(r'^\d+([/⁄]\d+)?$', s): return True
    if any(0x10740<=ord(c)<=0x1077F for c in s): return True
    if any(0x10100<=ord(c)<=0x1013F for c in s): return True
    if any(c in '¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾' for c in s): return True
    return False
num_after = collections.Counter()
total = collections.Counter()
for tid, rec in INSCR.items():
    if not isinstance(rec, dict): continue
    toks = clean(rec)
    for j,t in enumerate(toks):
        if "OLE" not in t: continue
        total[t]+=1
        nxt = toks[j+1] if j+1<len(toks) else ""
        if is_num(nxt): num_after[t]+=1
for t in sorted(total, key=lambda x:-total[x]):
    print(f"  {t:18s} num-after {num_after[t]}/{total[t]}")
