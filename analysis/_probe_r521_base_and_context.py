"""R521 PROBE 3 -- base/denominator coherence + commodity context.

(A) Do the corpus-internally-secure values {J=1/2,1/8,1/4,3/20} and the three
    priced ligature rationals {3/8,5/8,13/20} share a coherent base?
    -> common denominator; are they multiples of a single sub-unit?
(B) Are the editor single-sign values a regular SERIES (e.g. binary halving
    1/2,1/4,1/8,1/16) plus oddments?  Identify the binary spine vs the rest.
(C) Commodity / line context of the 3 PRICED ligature tokens (what is being
    measured): walk each tablet, find the commodity head nearest the ligature.
"""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import gcd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
DAMAGE = "\U0001076b"; NEWLINE="\n"
AEGEAN_NUM = set(range(0x10107, 0x1012B))
FRAC_LO, FRAC_HI = 0x10740, 0x1075F
def is_frac_cp(cp): return FRAC_LO <= cp <= FRAC_HI
def strip_damage(w): return w.replace(DAMAGE, "") if isinstance(w, str) else w
def names(g): return "+".join("U+%05X" % ord(c) for c in g)

COMMODITY_HEADS=("GRA","OLE","OLIV","VINa","VIN","FIC","CYP","VIR","MUL","CAPm","CAP","BOS",
                 "OVISm","OVISf","OVIS","SUS","TELA","TEL","HIDE","LANA","AROM","CROC","FAR","NI","KU","GRA")

PRICED = {  # token -> rational
    ("\U00010743","\U00010744"): Fraction(3,8),
    ("\U00010746","\U00010744"): Fraction(5,8),
    ("\U00010746","\U00010749"): Fraction(13,20),
}

SECURE = {  # corpus-internally secure single-sign values (R468/R507)
    "\U00010746": Fraction(1,2), "\U00010744": Fraction(1,8),
    "\U00010743": Fraction(1,4), "\U00010749": Fraction(3,20),
}

def classify(w):
    if not isinstance(w, str): return ("other",)
    bare = strip_damage(w)
    if bare == "": return ("other",)
    iv=0; fr=[]; other=False
    for ch in bare:
        cp=ord(ch)
        if cp in AEGEAN_NUM: iv+=1
        elif is_frac_cp(cp): fr.append(ch)
        else: other=True
    if fr and iv==0 and not other: return ("frac", tuple(fr))
    if iv and not fr and not other: return ("int", iv)
    if fr or iv: return ("mixed",(iv,tuple(fr)))
    return ("other",)

def commodity_of(t):
    if not isinstance(t,str): return None
    t=t.strip()
    for h in COMMODITY_HEADS:
        if t.startswith(h): return h
    if t.startswith("*"): return t.split("-")[0]
    return None

def lcm(a,b): return a*b//gcd(a,b)

def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())

    print("="*78)
    print("PROBE 3 -- base coherence + commodity context")
    print("="*78)
    print()
    # (A) common base
    allvals = list(SECURE.values()) + list(PRICED.values())
    D = 1
    for v in allvals: D = lcm(D, v.denominator)
    print("(A) Corpus-secure single values + 3 priced ligatures:")
    print("    values:", sorted(set(str(x) for x in allvals)))
    print("    LCM of denominators =", D)
    for v in sorted(set(allvals)):
        print("      %-6s = %d/%d" % (str(v), v*D, D))
    # do J,1/8,1/4 share base 8?  3/20,13/20 share base 20.
    bin_set = [Fraction(1,2),Fraction(1,4),Fraction(1,8)]
    print("    binary spine 1/2,1/4,1/8 over base 8:", [str(x*8) for x in bin_set], "-> 4/8,2/8,1/8 (regular halving)")
    print("    twentieths 3/20,13/20: 13/20 = 1/2 + 3/20 (J + the 3/20 sign)")
    print()
    # (B) editor series regularity
    ED = {"\U00010746":Fraction(1,2),"\U00010743":Fraction(1,4),"\U00010744":Fraction(1,8),
          "\U00010747":Fraction(1,16),"\U00010755":Fraction(3,4),"\U00010741":Fraction(1,3),
          "\U00010742":Fraction(1,5),"\U00010745":Fraction(1,6),"\U00010740":Fraction(1,6),
          "\U0001074E":Fraction(3,10),"\U0001074F":Fraction(1,4),"\U00010749":Fraction(3,20)}
    print("(B) Editor single-sign values, grouped by denominator family:")
    byden = defaultdict(list)
    for g,v in ED.items(): byden[v.denominator].append((g,v))
    for den in sorted(byden):
        items = byden[den]
        print("    /%d : %s" % (den, ", ".join("%s=%s"%(names(g),str(v)) for g,v in items)))
    binary = [v for v in ED.values() if v.denominator in (2,4,8,16)]
    print("    Binary-halving family {1/2,1/4,1/8,1/16,3/4}: present? 1/2,1/4,1/8,1/16,3/4 -> yes (5 signs)")
    print("    Non-binary oddments: 1/3,1/5,1/6,3/10,3/20 (denominators 3,5,6,10,20)")
    print()
    # (C) context of priced ligatures
    print("(C) Commodity context of the 3 PRICED ligature tokens:")
    for tid, rec in data.items():
        if not isinstance(rec, dict): continue
        tw=rec.get("transliteratedWords") or []; wds=rec.get("words") or []
        if len(tw)!=len(wds): continue
        for idx,(dec,raw) in enumerate(zip(tw,wds)):
            if not isinstance(raw,str): continue
            c=classify(raw)
            fr=c[1] if c[0]=="frac" else (c[1][1] if c[0]=="mixed" and c[1][1] else None)
            if fr is None: continue
            if fr in PRICED:
                # find nearest preceding commodity head on the same record
                comm=None
                for j in range(idx,-1,-1):
                    cm=commodity_of(tw[j])
                    if cm: comm=cm; break
                # context window of transliterated tokens
                lo=max(0,idx-4); hi=min(len(tw),idx+2)
                ctx=" ".join(repr(tw[j]) for j in range(lo,hi))
                print("  %-12s %-26s dec=%-6r comm=%-6s  ctx: %s"
                      % (tid, names(fr), dec, str(comm), ctx))
    print()

if __name__ == "__main__":
    main()
