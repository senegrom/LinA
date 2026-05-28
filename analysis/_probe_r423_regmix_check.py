"""Check: how many C1 register-mix hits are pure-libation-with-one-stray-numeral
(false positives) vs genuine cult+commodity hybrids?"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import importlib.util
spec = importlib.util.spec_from_file_location("r423", "E:/OneDrive/Coding/LinA/analysis/r423_anomaly_inscription_hunt.py")
# don't exec (it writes file); instead reimplement the relevant bits inline

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
recs = json.loads(DATA.read_text(encoding="utf-8"))

def num_count(r):
    c=0
    for t in r.get("transliteratedWords",[]):
        s=str(t).strip()
        if not s: continue
        if s.isdigit() or re.match(r"^\d+([/⁄.]\d+)?$",s): c+=1
        elif any(0x10740<=ord(ch)<=0x1077F for ch in s): c+=1
        elif any(ch in "½¼¾⅓⅔" for ch in s): c+=1
    return c

# the C1 members from the run that are tagged NEW with pure-libation look
suspects = ["IOZa2","KOZa1","IOZa3","IOZa14","IOZa15","APZa1","APZa2","SYZa2","IOZa16"]
for tid in suspects:
    r = recs.get(tid)
    if not r:
        print(tid,"NOT FOUND"); continue
    tw=[str(t) for t in r.get("transliteratedWords",[]) if str(t).strip() and str(t)!="\n"]
    # has commodity logogram?
    has_commod = any(re.match(r"^[A-Z]{3,}",x.split("+")[0]) or "+" in x and re.search(r"[A-Z]{3,}",x) for x in tw)
    print(f"{tid:8s} numerals={num_count(r):2d} commod?={has_commod}  :: {' '.join(tw)[:80]}")
