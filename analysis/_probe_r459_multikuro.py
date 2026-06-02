import json, sys
from fractions import Fraction
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

for tid in ["HT25a","HT25b","HT127a","HT127b"]:
    v = raw.get(tid)
    if v is None:
        print(tid,"MISSING"); continue
    print("="*72)
    print(tid, v.get("support"))
    tw=v.get("transliteratedWords"); line=[]
    for t in tw:
        if t=="\n":
            print("   ",line); line=[]
        else: line.append(t)
    if line: print("   ",line)
    print()

# HT122a entries sum check
print("#"*60)
print("HT122a entries (excluding KU-RO and trailing KU-DA):")
print("  2+2+2+1+2+3+1+1+1+1+1+1+1+1+1+1 = ", 2+2+2+1+2+3+1+1+1+1+1+1+1+1+1+1)
print("  KU-RO(a) = 31")
print("HT122b entries: 7+2+2+2+2 =", 7+2+2+2+2, " KU-RO(b)=65")
print("  31+65 =", 31+65, " vs PO-TO-KU-RO=97")
