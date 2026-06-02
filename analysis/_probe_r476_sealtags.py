#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 4: anatomy of the sole-tag inventory on Nodules vs Roundels, so the
R476 sealing-genre rules (WHO/WHAT/OTHER) align with R464 (nodule=WHO/person+
category) and R467 (roundel=WHAT/commodity). Decide how to treat *NNN signs."""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    RAW = json.load(f)

DAMAGE = "\U0001076b"
SEP = {"\U00010101","\U00010100","\U00010102","\n","","𐄁","—","–","·","?","≈"}
SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm(t): return "".join(SUB.get(c,c) for c in t)
def content(rec):
    return [t for t in (rec.get("transliteratedWords") or [])
            if isinstance(t,str) and t.strip() and t not in SEP and DAMAGE not in t]

# real commodity vocabulary (consumables/livestock/personnel) -- NOT bare *NNN
COMMOD = ("GRA","OLE","OLIV","VIN","FIC","CYP","AROM","TELA","TEL","LANA","HORD",
          "FAR","CROC","HIDE","GAL","BOS","OVIS","CAP","SUS","EQU","VIR","MUL")
def is_real_commod(t):
    n=norm(t); head=re.split(r"[\-\+]",n)[0]
    if n in ("NI","KU"): return True
    if head in COMMOD or n.startswith("VIR"): return True
    for p in re.split(r"[\-\+]",n):
        if p in COMMOD: return True
    return False
AB=set("A E I O U DA DE DI DO DU JA JE JU JO JI KA KE KI KO KU MA ME MI MO MU NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU TA TE TI TO TU WA WE WI WO ZA ZE ZO ZU RA2 RA3 PA3 PU2 TA2 QA2 A2 AI AU".split())
def is_pn(t):
    n=norm(t)
    if "+" in n or "*" in n: return False
    parts=n.split("-")
    if len(parts)<2: return False
    return all(p in AB for p in parts)
def is_star(t): return t.startswith("*")
def is_single_sign(t):
    n=norm(t)
    return bool(re.fullmatch(r"[A-Z]{1,4}(\+[A-Z0-9*]+)?", n)) and "-" not in n

for supp in ("Nodule","Roundel"):
    recs=[(rid,r) for rid,r in RAW.items() if r.get("support")==supp]
    sole=collections.Counter()
    cats=collections.Counter()
    for rid,r in recs:
        toks=content(r)
        if len(toks)==1:
            t=toks[0]; sole[t]+=1
            if is_pn(t): cats["PN (>=2 syll, name-shaped)"]+=1
            elif is_real_commod(t): cats["REAL commodity (GRA/CYP/VIR/...)"]+=1
            elif is_star(t): cats["*NNN sign"]+=1
            elif is_single_sign(t): cats["single uppercase sign"]+=1
            else: cats["other"]+=1
        elif len(toks)==0:
            cats["EMPTY"]+=1
        else:
            cats["multi-token"]+=1
    print("="*72)
    print(f"{supp}: N={len(recs)}  sole-tag category breakdown:")
    for c,n in cats.most_common():
        print(f"   {c:36s} {n}")
    print(f"\n  top 30 sole tags on {supp}:")
    for t,n in sole.most_common(30):
        kind = ("PN" if is_pn(t) else "COMMOD" if is_real_commod(t)
                else "*NNN" if is_star(t) else "1SIGN" if is_single_sign(t) else "?")
        print(f"   {norm(t)!r:18s} x{n:<4d} [{kind}]")
    print()
