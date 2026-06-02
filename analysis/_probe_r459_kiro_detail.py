import json, sys
from fractions import Fraction as F
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

def lines(tw):
    L=[];c=[]
    for t in tw:
        if t=="\n":
            if c: L.append(c);c=[]
        else: c.append(t)
    if c: L.append(c)
    return L

for tid in ["HT1","HT30","HT34","HT15","HT37","HT88","HT93b","HT94b","HT55a","HT117a"]:
    v=raw.get(tid)
    print("="*60, tid, "(has KU-RO:", "KU-RO" in (v.get("transliteratedWords") or []),")")
    for ln in lines(v.get("transliteratedWords") or []):
        print("   ", ln)
    print()

# HT123+124a: does KI-RO column = assessment(*308?) - delivered, or section residual?
print("#"*60)
print("HT123+124a deficit hypotheses:")
print("  Per-row OLIV and *308 and KI-RO:")
rows = [("OLIV",F(31),"*308",F(8)+F(1,4),"KI-RO",F(1)+F(3,10)),
        ("OLIV",F(63,2),"*308",F(8)+F(3,4),"KI-RO",F(3,10)),
        ("OLIV",F(16),"*308",F(4)+F(1,6),"KI-RO",F(3,4)),
        ("OLIV",F(15),"*308",F(4)+F(1,4),"KI-RO",F(3,4))]
for r in rows:
    oliv=r[1];st=r[3];ki=r[5]
    # try: does KI-RO relate to fractional part of OLIV or *308?
    print(f"    OLIV={oliv} *308={st} KI-RO={ki}   OLIV-int_frac={oliv-int(oliv)} *308_frac={st-int(st)}")
print("  KI-RO total (final, line15) = 6")
print("  Does KU-RO OLIV(93.5) - KU-RO *308(25 1/6) = something near a round # ?", F(187,2)-(F(25)+F(1,6)))
print("  KI-RO col sum =", sum((r[5] for r in rows),F(0)))
