"""Probe for R477 completeness: are there ANY other recurring AB-syllabic tokens
that behave like SA-RA2/KU-RO (line-initial on TABLETS, >=80% line-initial,
>=4 docs) that we might have missed?  This is the safety net for the census.
Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

DIV = {"𐄁", "\U00010101", "\U00010100", "\U00010102", "—", "–", "", "\U0001076b",
       "[", "]", "?", ":", "|"}
SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
AB = {"A","E","I","O","U","DA","DE","DI","DO","DU","JA","JE","JU","JO","JI","KA",
      "KE","KI","KO","KU","MA","ME","MI","MO","MU","NA","NE","NI","NO","NU","PA",
      "PE","PI","PO","PU","QA","QE","QI","QO","RA","RE","RI","RO","RU","SA","SE",
      "SI","SO","SU","TA","TE","TI","TO","TU","WA","WE","WI","WO","ZA","ZE","ZO",
      "ZU","RA2","RA3","PA3","PU2","TA2","QA2","A2","AI","AU"}
TABLET = {"Tablet","Lames (short thin tablet)","3-sided bar","4-sided bar"}

def norm(t): return "".join(SUB.get(c,c) for c in t)
def ab_syll(t):
    t=norm(t)
    if "+" in t or "*" in t: return False
    u=t.split("-")
    return len(u)>=2 and all(x in AB for x in u)
def split_lines(tw):
    L,c=[],[]
    for t in tw:
        if t=="\n":
            if c: L.append(c); c=[]
        else: c.append(t)
    if c: L.append(c)
    return L
def content(ln): return [t for t in ln if str(t).strip() not in DIV and str(t).strip()!=""]

# token -> (#docs on tablets, #line-initial occ, #total occ-on-tablets)
docs=collections.defaultdict(set)
init=collections.Counter()
tot=collections.Counter()
for tid,v in data.items():
    if not isinstance(v,dict): continue
    if (v.get("support") or "") not in TABLET: continue
    for ln in split_lines(v.get("transliteratedWords") or []):
        cl=content(ln)
        for i,t in enumerate(cl):
            s=str(t)
            if not ab_syll(s): continue
            tot[s]+=1
            docs[s].add(tid)
            if i==0: init[s]+=1

print("=== AB-syllabic tokens on TABLETS, >=4 docs, sorted by line-initial fraction ===")
print("(operators expected near top with high init-frac; names lower)")
rows=[]
for s in docs:
    nd=len(docs[s]); ni=init[s]; nt=tot[s]
    if nd>=4:
        rows.append((s,nd,nt,ni,ni/nt if nt else 0))
rows.sort(key=lambda r:(-r[4],-r[1]))
print("  %-16s %5s %5s %5s %6s" % ("token","#docs","#occ","#init","init%"))
for s,nd,nt,ni,fr in rows:
    print("  %-16s %5d %5d %5d %5.0f%%" % (s,nd,nt,ni,100*fr))
