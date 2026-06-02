"""Validate: binomial values + header_commodity (PN-only line 0) handling.
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Re-implement binom to cross-check against scipy-known values.
def binom_two_sided(k, n, p=0.5):
    if n == 0:
        return 1.0
    kk = max(k, n - k)
    tail = sum(math.comb(n, i) * (0.5 ** n) for i in range(kk, n + 1))
    return min(1.0, 2.0 * tail)

# Known: 18/18 one-sided = 0.5^18 = 3.8147e-06; two-sided = 7.629e-06. Matches report.
print("18/18 two-sided:", binom_two_sided(18, 18), "(expect 7.629e-06)")
# 20/23: cross-check
print("20/23 two-sided:", binom_two_sided(20, 23), "(report 0.0004883)")
# 11/11
print("11/11 two-sided:", binom_two_sided(11, 11), "(report 0.0009766)")
# 19/21
print("19/21 two-sided:", binom_two_sided(19, 21), "(report 0.0002213)")
# sanity: 5/10 should be ~1.0
print("5/10 two-sided:", binom_two_sided(5, 10), "(expect 1.0)")
print()

# header_commodity check on HT28a (line0 is PN-only) and HT14
ROOT = Path("E:/OneDrive/Coding/LinA")
data = json.loads((ROOT/"data"/"lineara.xyz"/"inscriptions.json").read_text(encoding="utf-8"))
WORD_DIV="\U00010101"; WORD_DIV2="\U00010100"
BASE={"GRA":"GRA","OLE":"OLE","OLIV":"OLIV","VIN":"VIN","NI":"FIG","FIC":"FIG",
 "VIR":"VIR","MUL":"VIR","CYP":"CYP","*304":"*30x","*305":"*30x","*306":"*30x",
 "*307":"*30x","*308":"*30x"}
def com(t): return BASE.get(t.split("+")[0]) if isinstance(t,str) else None
def split_lines(tw):
    L,c=[],[]
    for t in tw:
        if not isinstance(t,str): continue
        if t=="\n":
            if c: L.append(c); c=[]
        elif t in (WORD_DIV,WORD_DIV2) or t.strip()=="": continue
        else: c.append(t)
    if c: L.append(c)
    return L
for tid in ("HT28a","HT14","HT100"):
    tw=data[tid]["transliteratedWords"]
    L=split_lines(tw)
    hc=None
    for ln in L:
        comms=[com(x) for x in ln if com(x)]
        if comms: hc=comms[0]; break
    print(f"{tid}: line0={L[0][:3]}  header_commodity={hc}")
