"""Probe: verify the candidate READ-tier reference sets against the live corpus.
Confirm token frequencies for the secure-read items, commodity logograms, toponyms,
KU-RO family, count-units; and sanity-check the numeral guard."""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
from collections import Counter

P = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(P, encoding="utf-8"))
vals = [v for v in raw.values() if isinstance(v, dict)]

SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm(t): return "".join(SUB.get(c,c) for c in (t or "")).strip()

# Token frequency over transliteratedWords (occurrence-level), normalised
occ = Counter()
docs = Counter()
for v in vals:
    tw = [t for t in (v.get("transliteratedWords") or []) if isinstance(t,str)]
    seen=set()
    for t in tw:
        nt = norm(t)
        occ[nt]+=1
        seen.add(nt)
    for nt in seen: docs[nt]+=1

def show(label, items):
    print(f"\n=== {label} ===")
    for it in items:
        nt=norm(it)
        print(f"  {it:<18} occ={occ.get(nt,0):>4}  docs={docs.get(nt,0):>4}")

# READ candidates - chancery control words (functional gloss, value debated)
show("CHANCERY control words", ["KU-RO","PO-TO-KU-RO","KI-RO","SA-RA2","A-DU"])
# READ - secure toponyms
show("Secure toponyms", ["PA-I-TO","KU-DO-NI","SU-KI-RI-TA","SE-TO-I-JA","U-MI-NA-SI","I-DA"])
# READ - commodity logograms (bare)
show("Commodity logograms (bare)", ["GRA","OLE","VIN","NI","CYP","OLIV","FIC","FAR","AROM","HORD","TELA","LANA","VAS","HIDE"])
# READ - livestock + personnel
show("Livestock/personnel logograms", ["VIR","MUL","BOS","OVIS","CAP","SUS","EQU","BOSf","BOSm","OVISf","OVISm","CAPf","CAPm","SUSf","SUSm"])
# READ-ish cult formula
show("Cult formula (libation)", ["JA-SA-SA-RA-ME","A-SA-SA-RA-ME","I-PI-NA-MA","U-NA-KA-NA-SI","A-TA-I-*301-WA-JA","I-DA-MA-TE","DA-MA-TE"])
# count-unit stars
show("Count-unit *NNN", ["*301","*304","*305","*306","*307","*308","*118","*86","*164"])

# How are commodity logograms actually written? sample +compounds
print("\n=== sample OLE/GRA/CYP compound forms (occ-level top) ===")
comp = Counter()
for v in vals:
    for t in (v.get("transliteratedWords") or []):
        if not isinstance(t,str): continue
        nt=norm(t)
        head = re.split(r"[\-\+]", nt)[0]
        if head in ("OLE","GRA","CYP","VIN","NI","FIC","OLIV") and ("+" in nt or nt==head):
            comp[nt]+=1
for k,c in comp.most_common(25):
    print(f"  {k:<14} {c}")

# total occurrence count of all tokens (for token-level denominator sanity)
print("\n=== token totals ===")
print("distinct normalised tokens:", len(occ))
print("total token occurrences   :", sum(occ.values()))
