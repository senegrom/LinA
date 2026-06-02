"""Probe 5: what are the big UNTAGGED entries (MA9=2000, KH81=1000)?
And characterise the untagged class so we can caveat it honestly."""
from __future__ import annotations
import json, sys
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

for tid in ("MA9","KH81"):
    print("="*60); print(tid, " support:", data[tid].get("support")); print("="*60)
    tw = data[tid].get("transliteratedWords") or []
    line=[]
    for t in tw:
        if t=="\n":
            print("   ", " | ".join(line)); line=[]
        else: line.append(t if isinstance(t,str) else repr(t))
    if line: print("   ", " | ".join(line))
