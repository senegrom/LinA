"""R468 audit: am I missing fraction-bearing equations?

(1) Count tablets that carry BOTH a total-word (KU-RO/PO-TO-KU-RO) AND a fraction
    sign anywhere -- the universe of potentially-informative tablets.
(2) For each, show whether my harvest captured a section and why/why not.
(3) Specifically inspect HT122a/b (PO-TO-KU-RO + fractions) and any GRA/wine
    tablets with fractional totals that the strict local read might miss.
"""
import json, sys
from collections import Counter
from fractions import Fraction
sys.stdout.reconfigure(encoding="utf-8")
raw=json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json",encoding="utf-8"))
DAMAGE="\U0001076b"
AEGEAN_NUM={0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400}
def is_frac_cp(cp): return 0x10740<=cp<=0x1075F
def norm(w): return w.replace(DAMAGE,"")
TOTAL_WORDS={"KU-RO","PO-TO-KU-RO","KI-RO"}
ADMIN_PREFIXES=("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")
def is_admin(tid,rec):
    sup=(rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower() or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()): return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

def has_frac_glyph(words):
    for w in words:
        if not isinstance(w,str): continue
        for ch in norm(w):
            if is_frac_cp(ord(ch)): return True
    return False

# (1)+(2)
print("=== Admin tablets with a TOTAL word AND a fraction glyph ===")
n=0
for tid,rec in sorted(raw.items()):
    if not isinstance(rec,dict) or not is_admin(tid,rec): continue
    words=rec.get("words") or []; tw=rec.get("transliteratedWords") or []
    if len(words)!=len(tw): continue
    if not any(t in TOTAL_WORDS for t in tw): continue
    if not has_frac_glyph(words): continue
    n+=1
    totals=[t for t in tw if t in TOTAL_WORDS]
    print(f"  {tid:<12} totals={Counter(totals)}  support={rec.get('support','')[:20]}")
print("TOTAL such tablets:", n)
print()

# (3) HT122a/b full
for tid in ("HT122a","HT122b","HT131a","HT131b"):
    if tid not in raw: continue
    rec=raw[tid]
    print(f"=== {tid} ===")
    words=rec.get("words") or []; tw=rec.get("transliteratedWords") or []
    line=[]
    for w,t in zip(words,tw):
        if t=="\n":
            print("   ", " ".join(f"{tt}" for ww,tt in line))
            line=[]
        else:
            line.append((w,t))
    if line: print("   ", " ".join(f"{tt}" for ww,tt in line))
    print()
