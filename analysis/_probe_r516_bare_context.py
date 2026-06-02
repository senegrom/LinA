#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 5 for R516: inspect the actual BARE-tag ledger contexts for KU/KA/TA/SI/
TE/I/A so we correctly characterise whether 'bare T + numeral' is a COMMODITY
quantity slot or something else (header position, transaction word abbrev)."""
import sys, json, re
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(PATH, encoding="utf-8"))
def toks(rec): return [str(t).strip() for t in (rec.get("transliteratedWords") or [])]

for T in ["KU","KA","TA","SI","TE","I","A","O","RO","ZE","DA"]:
    print(f"\n===== bare {T!r} contexts on NON-Wa ledgers (window +-2) =====")
    n=0
    for tid,rec in raw.items():
        if not isinstance(rec,dict) or tid.startswith("HTWa"): continue
        sup=(rec.get("support") or "").lower()
        if not ("tablet" in sup or "roundel" in sup): continue
        tk=toks(rec)
        for i,t in enumerate(tk):
            if t==T:
                lo=max(0,i-2); hi=min(len(tk),i+3)
                ctx=tk[lo:hi]
                print(f"   {tid}: ...{ctx}...")
                n+=1
                if n>=8: break
        if n>=8: break
