#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 6: final audit -- reconcile class totals, check no double-classification,
check the *4NN+adjunct STAR4 set isn't accidentally swallowing count-units or
commodity ligatures, and confirm 'O' dual-nature note is fair."""
import sys, json, collections, re, importlib.util
sys.stdout.reconfigure(encoding="utf-8")

# import the main module's classifiers by execing the relevant defs
spec = importlib.util.spec_from_file_location("r473", "E:/OneDrive/Coding/LinA/analysis/r473_object_class_signs.py")
# avoid running its report (it writes file + prints). We'll just re-derive here.

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
RAW = json.load(open(PATH, encoding="utf-8"))
DAMAGE="\U0001076b"
SEP={"","\n",DAMAGE,"\U00010101","\U00010100","\U00010102","—","–","?","𐄁","[","]","・","·"," ","≈","[ ]"}
SUBMAP={"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm(s): return "".join(SUBMAP.get(c,c) for c in s)
def clean(rec): return [norm(t.strip()) for t in (rec.get("transliteratedWords") or []) if isinstance(t,str) and t.strip() and t.strip() not in SEP]
def sgs(t): return [p for p in re.split(r"[-+]",t) if p]
COMMODITY={"GRA","OLE","OLIV","OLIVb","OLEA","VIN","VINb","NI","FIC","CYP","AROM","CROC","TELA","TEL","LANA","HORD","FAR","OVIS","OVISm","OVISf","CAP","CAPm","CAPf","SUS","SUSm","SUSf","BOS","BOSm","BOSf","EQU","HIDE","AES","AUR","ARG","GRA-S"}
def lbase(t):
    m=re.match(r"^\*?([A-Z]+)",t); return m.group(1) if m else None
def is_commod(t):
    if not t: return False
    b=lbase(t)
    if b is None: return False
    if b in COMMODITY: return True
    head=sgs(t)[0] if sgs(t) else ""
    return "+" in t and lbase(head) in COMMODITY
R440={"*301","*304","*305","*306","*307","*308","*309","*310","*311","*312","*316","*317","*86","*118","*188","*21F","*22F","*131B","*337","*387","*23M"}
def vbase(t):
    if "VS" in sgs(t):
        s=sgs(t); i=s.index("VS"); return s[i-1] if i>0 else None
    m=re.match(r"^(\*\d+)VAS",t)
    if m: return m.group(1)
    if t=="VAS": return "VAS"
    return None
S4=re.compile(r"\*4\d\d")
SINGLE={"*164","*322","O","GAL"}
def ocls(t):
    if is_commod(t): return None
    if t in R440: return None
    if vbase(t) is not None: return "VESSEL-VS"
    if S4.search(t): return "STAR4"
    if t in SINGLE: return "SINGLE-LABEL"
    return None

# 1. confirm no token gets >1 class (ocls is deterministic so fine; verify membership counts)
cnt=collections.Counter(); occ=collections.Counter()
for r in RAW.values():
    for t in clean(r):
        c=ocls(t)
        if c: cnt[c]+=1; occ[t]+=1
print("class occurrence totals:", dict(cnt), "sum=", sum(cnt.values()))
print("distinct types:", len(occ))

# 2. AUDIT the STAR4 set: list each *4NN+adjunct, show whether adjunct is a count-unit/commodity
print("\nSTAR4 tokens and their adjuncts (is the partner a count-unit/commodity?):")
for t,c in occ.items():
    if ocls(t)=="STAR4":
        parts=sgs(t)
        adj=[p for p in parts[1:]]
        tags=[("CU" if p in R440 else ("COMM" if is_commod(p) else "syl/other")) for p in adj]
        print(f"   {t!r:<16} n={c}  base={parts[0]} adjuncts={list(zip(adj,tags))}")

# 3. 'O' dual-nature: O is also the vowel syllabogram. How often is O word-internal vs sole-label?
print("\n'O' dual-nature audit:")
o_sole=0; o_combined=0; o_in_word=0
for r in RAW.values():
    toks=clean(r)
    for t in toks:
        if t=="O":
            if len(toks)==1: o_sole+=1
            else: o_combined+=1
    # O as a word-internal syllable (e.g. WA-O-MI, O-TI)
    for t in toks:
        if "-" in t and "O" in t.split("-"):
            o_in_word+=1
print(f"   bare 'O' sole-token: {o_sole}, bare 'O' combined: {o_combined}")
print(f"   'O' as a hyphen-word constituent (syllabic use, NOT counted as object-class): {o_in_word}")
print("   -> our object-class 'O' counts ONLY the bare standalone token, not WA-O-MI etc. (correct).")

# 4. confirm commodity baseline count (527) and count-unit (358) are sane: top types
print("\nCommodity baseline: distinct types & total")
ct=collections.Counter(); cc=0
for r in RAW.values():
    for t in clean(r):
        if is_commod(t): ct[lbase(t)]+=1; cc+=1
print("   total commodity occ:", cc, "top bases:", ct.most_common(8))
print("\nCount-unit baseline total:")
cu=collections.Counter()
for r in RAW.values():
    for t in clean(r):
        if t in R440: cu[t]+=1
print("   total:", sum(cu.values()), "top:", cu.most_common(8))
