#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 4: baselines for the functional contrast.
  - commodity logogram set (GRA/OLE/VIN/FIC/CYP...) feature profile.
  - count-unit set (R440 confirmed) feature profile.
  - the 4 tablet *4NN-VS+numeral cases (inspect context).
  - PN co-occurrence: do object signs share records with PNs?
"""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
RAW = json.load(open(PATH, encoding="utf-8"))

DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102", "—", "–",
       "?", "𐄁", "[", "]", "・", "·", " ", "≈"}
SUBMAP = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")
import unicodedata
def norm(s): return "".join(SUBMAP.get(c, c) for c in s)
def is_num(s):
    s = (s or "").strip()
    if not s or s in SEP: return False
    if LATIN.search(s): return False
    if re.fullmatch(r"\d+", s): return True
    for c in s:
        if 0x10740 <= ord(c) <= 0x1077F and c != DAMAGE:
            try: unicodedata.numeric(c); return True
            except Exception: pass
    if any(c in FRAC for c in s): return True
    if re.fullmatch(r"\.\d+", s): return True
    return False
def clean(rec):
    return [norm(t.strip()) for t in (rec.get("transliteratedWords") or [])
            if isinstance(t, str) and t.strip() and t.strip() not in SEP]

# the 4 tablet *4NN-VS cases with numeral adjacency
print("="*72)
print("1. Inspect tablet records bearing *4NN-VS (to see num adjacency context)")
print("="*72)
for rid, r in RAW.items():
    toks = clean(r)
    if any(t.startswith("*4") and "-VS" in t for t in toks) and r.get("support")=="Tablet":
        print(f"\n{rid} [{r.get('support')}, {r.get('site')}]:")
        print(f"   {toks}")

# PN detection (simple: hyphen-word of syllabograms, no numeral, no VS)
AB = {"A","E","I","O","U","DA","DE","DI","DO","DU","JA","JE","JU","JO","JI",
 "KA","KE","KI","KO","KU","MA","ME","MI","MO","MU","NA","NE","NI","NO","NU",
 "PA","PE","PI","PO","PU","QA","QE","QI","QO","RA","RE","RI","RO","RU",
 "SA","SE","SI","SO","SU","TA","TE","TI","TO","TU","WA","WE","WI","WO",
 "ZA","ZE","ZO","ZU","RA2","RA3","PA3","PU2","TA2","QA2","NWA","TWE","TWO",
 "DWE","DWO","RAI","SU2","TE2","AU","A2","AI"}
def is_pn(t):
    if "-" not in t or "+" in t: return False
    if is_num(t): return False
    if "VS" in re.split(r"[-+]", t): return False
    parts = t.split("-")
    if len(parts) < 2: return False
    syl = sum(1 for p in parts if norm(p) in AB)
    return syl >= 2

print("\n" + "="*72)
print("2. Do *4NN-VS / *164 / *322 share records with PNs?")
print("="*72)
for label, matcher in [
    ("*4NN-VS bearing records", lambda toks: any(t.startswith("*4") and "-VS" in t for t in toks)),
    ("*164 / *322 bearing records", lambda toks: any(t in ("*164","*322") for t in toks)),
]:
    n_rec = 0; n_with_pn = 0; recs=[]
    for rid, r in RAW.items():
        toks = clean(r)
        if matcher(toks):
            n_rec += 1
            if any(is_pn(t) for t in toks):
                n_with_pn += 1
                recs.append((rid, [t for t in toks if is_pn(t)]))
    print(f"\n[{label}] N={n_rec}, with a PN co-present: {n_with_pn}")
    for rid, pns in recs[:8]:
        print(f"     {rid}: PNs={pns}")

# commodity logogram baseline
COMMOD = {"GRA","OLE","OLIV","VIN","NI","FIC","CYP","AROM","TELA","LANA","HORD",
          "OVIS","CAP","SUS","BOS","HIDE","FAR","CROC","OLEA","VINb","OLIVb"}
def base(t):
    m = re.match(r"\*?([A-Z]+)", t)
    return m.group(1) if m else None
def is_commod(t):
    if LATIN.search(t) and "-" in t and not t.startswith("*"):
        # has lowercase? our tokens are uppercase; commodity logos uppercase
        pass
    return base(t) in COMMOD and "-" not in t.replace(base(t) or "","",1).strip("*") or base(t) in COMMOD

print("\n" + "="*72)
print("3. Commodity-logogram baseline: feature profile (numeral-adjacency etc.)")
print("="*72)
for comm in ["GRA","OLE","VIN","FIC","CYP","NI","OVIS","CAP","BOS","SUS","TELA","LANA"]:
    total=0; sole=0; num_adj=0; sup=collections.Counter()
    for rid, r in RAW.items():
        toks = clean(r)
        for j,t in enumerate(toks):
            if base(t)==comm:
                total+=1
                sup[r.get("support")]+=1
                if len(toks)==1: sole+=1
                nxt = toks[j+1] if j+1<len(toks) else ""
                if is_num(nxt): num_adj+=1
    if total:
        print(f"   {comm:<6} total={total:<4} sole={sole:<3} num_adj={num_adj:<4} "
              f"num_rate={num_adj/total:.0%} sole_rate={sole/total:.0%} top_sup={sup.most_common(3)}")

# count-unit baseline (R440 confirmed bare *NNN)
print("\n" + "="*72)
print("4. Count-unit baseline (R440): bare *NNN standalone+numeral behaviour")
print("="*72)
for cu in ["*301","*306","*305","*86","*118","*188","*21F","*312","*309","*307","*311","*304"]:
    total=0; sole=0; num_adj=0; sa=0; sup=collections.Counter()
    for rid, r in RAW.items():
        toks = clean(r)
        for j,t in enumerate(toks):
            if t==cu:
                total+=1; sa+=1
                sup[r.get("support")]+=1
                if len(toks)==1: sole+=1
                nxt = toks[j+1] if j+1<len(toks) else ""
                if is_num(nxt): num_adj+=1
    if total:
        print(f"   {cu:<6} standalone={sa:<4} sole={sole:<3} sa+num={num_adj:<4} "
              f"num_rate={num_adj/total:.0%} top_sup={sup.most_common(3)}")
