"""R512 probe 3: full line context for *305 (the integer-only candidate), *131C /
*316 (the fraction-prone candidates), and confirm whether *305's neighbours are
staples (would it be a measure RIDING grain) or whether it carries its own column.
Also check *305's HT33 '90' line and whether *305 ever takes a fraction anywhere."""
from __future__ import annotations
import json, re, sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

def lines_for(tid):
    rec=data.get(tid)
    if not rec: return []
    tw=[str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    out=[]; cur=[]
    for t in tw:
        if t=="\n":
            if cur: out.append(cur); cur=[]
        else: cur.append(t)
    if cur: out.append(cur)
    return out

for tid in ["HT33","HT45a","HT45b","HT57b","HT88","HT100","HT110a","HT122a"]:
    ls=lines_for(tid)
    hit=[" ".join(l) for l in ls if any("*305" in t for t in l)]
    if hit:
        print(tid, (data[tid].get("site") or "?"), "::", " | ".join(hit))

print("\n--- *131C / *131B context (the GORILA *131=VAS/wine-jar vessel series?) ---")
for tid in ["KH18","KH60","KN54","PH7b","KH11","ARKH2","ARKH3a","ARKH5"]:
    ls=lines_for(tid)
    hit=[" ".join(l) for l in ls if any(("*131C" in t or "*131B" in t) for t in l)]
    if hit:
        print(tid, (data[tid].get("site") or "?"), "::", " | ".join(hit))

print("\n--- *316 context ---")
for tid in ["KH91","PH1a","PH8b"]:
    ls=lines_for(tid)
    hit=[" ".join(l) for l in ls if any("*316" in t for t in l)]
    if hit:
        print(tid, (data[tid].get("site") or "?"), "::", " | ".join(hit))

print("\n--- *312 context (TELA+*312 ligature per R440?) ---")
for tid in ["HT49a","HT123+124b","KH8","ARKH3a"]:
    ls=lines_for(tid)
    hit=[" ".join(l) for l in ls if any("*312" in t for t in l)]
    if hit:
        print(tid, (data[tid].get("site") or "?"), "::", " | ".join(hit))

# does *305 EVER take a fraction (bare or in a run) anywhere in the whole corpus?
print("\n--- any '*305' token followed by a fraction-looking token, whole corpus ---")
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞")
cnt=0
for tid,rec in data.items():
    if not isinstance(rec,dict): continue
    tw=[str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    for i,t in enumerate(tw):
        if t=="*305":
            nxts=tw[i+1:i+4]
            if any(("/" in x or any(c in FRAC for c in x)) for x in nxts):
                print("  ", tid, " ".join(tw[max(0,i-1):i+4])); cnt+=1
print("  total *305+fraction:", cnt)

# *305 ligatures?
print("\n--- *305 in ligatures / compounds (whole corpus) ---")
from collections import Counter
forms=Counter()
for tid,rec in data.items():
    if not isinstance(rec,dict): continue
    for t in (rec.get("transliteratedWords") or []):
        ts=str(t).strip()
        if "*305" in ts and ts!="*305":
            forms[ts]+=1
print(" ", dict(forms.most_common(12)))
