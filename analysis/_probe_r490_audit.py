"""Audit: (1) which logogram signs land FUNCTION not READ; (2) what OPAQUE
word-types look like (are they really name-shaped hapaxes mis-sorted?)."""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
from collections import Counter
sys.path.insert(0,"E:/OneDrive/Coding/LinA/analysis")
import r490_decipherment_scorecard as R

data = R.load()
# rebuild sign populations
sign_occ=Counter()
for v in data.values():
    for ww in (v.get("transliteratedWords") or []):
        if isinstance(ww,str):
            for sg in ww.split("-"): sign_occ[sg]+=1
logo={};
for sg,c in sign_occ.items():
    if R.classify_sign(sg)=="LOGOGRAM": logo[sg]=c

print("=== LOGOGRAM signs that are FUNCTION (head not a READ commodity) ===")
func=[]; read=[]
for s,c in sorted(logo.items(), key=lambda x:-x[1]):
    head=re.split(r"[\-\+]", R.norm(s))[0]
    if head in R.READ_LOGOGRAM_HEADS: read.append((s,c,head))
    else: func.append((s,c,head))
print(f"READ logograms: {len(read)}   FUNCTION logograms: {len(func)}")
print("FUNCTION logogram signs (top 40):")
for s,c,h in func[:40]: print(f"   {s:<12} occ={c:<4} head={h}")
print("\nDistinct FUNCTION heads:", sorted(set(h for _,_,h in func)))

# (2) OPAQUE word-types
type_occ=Counter(); type_docs=Counter(); typeset=set()
for v in data.values():
    seen=set()
    for ww in (v.get("transliteratedWords") or []):
        if not isinstance(ww,str) or R.is_structural(ww): continue
        if R.is_numeral(ww): continue
        nt=R.norm(ww); type_occ[nt]+=1; typeset.add(nt); seen.add(nt)
    for nt in seen: type_docs[nt]+=1

tiers=Counter(); examples={"OPAQUE":[],"FUNCTION":[],"READ":[]}
for nt in typeset:
    t,r=R.type_tier(nt, type_occ[nt], type_docs[nt])
    tiers[t]+=1
    if len(examples[t])<40: examples[t].append((nt,type_occ[nt],r))
print("\n=== TYPE tiers ===", dict(tiers))
print("\n=== OPAQUE examples (40) ===")
for nt,c,r in sorted(examples["OPAQUE"], key=lambda x:-x[1]):
    print(f"   {nt:<22} occ={c:<3} :: {r}")

# How many OPAQUE are hapax single-sign vs multi-sign vs star?
op=[nt for nt in typeset if R.type_tier(nt,type_occ[nt],type_docs[nt])[0]=="OPAQUE"]
single=[t for t in op if "-" not in t and "*" not in t]
star=[t for t in op if R.tok_class(t)=="STAR"]
multi_pn_fail=[t for t in op if "-" in t and "*" not in t]
print(f"\nOPAQUE breakdown: total={len(op)} single-sign(no hyphen,no star)={len(single)} star={len(star)} hyphenated={len(multi_pn_fail)}")
print("OPAQUE single-sign examples:", single[:30])
print("OPAQUE hyphenated examples:", [(t,type_occ[t]) for t in sorted(multi_pn_fail,key=lambda x:-type_occ[x])[:30]])
# why do hyphenated ones fail PN-shape? check units
print("\n=== why hyphenated OPAQUE fail is_pn_shaped ===")
for t in multi_pn_fail[:25]:
    units=R.norm(t).split("-")
    bad=[u for u in units if u not in R.AB_SYLL]
    print(f"   {t:<22} units={units} non-AB={bad}")
