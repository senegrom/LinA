"""Probe the H2 hoisting confound: recompute commodity-grouping G using the
LITERAL per-line commodity (NO header-hoisting) vs the hoisted version, and
show how many multi-commodity tablets even have >=2 LITERAL commodity ENTRIES
(vs getting their second commodity only via hoisting). This separates 'real
free-standing commodity entries are grouped' from 'the header layout makes
them grouped by construction'."""
from __future__ import annotations
import json, re, sys, random
from pathlib import Path

# reuse the r525 module
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r525_entry_ordering_conventions as R

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
random.seed(525)

data = json.loads(R.DATA.read_text(encoding="utf-8"))
tablets = []
for tid, rec in data.items():
    if not isinstance(rec, dict) or not R.is_admin(tid, rec):
        continue
    tw = rec.get("transliteratedWords") or []
    ents = R.build_entries(tid, tw)
    if ents:
        tablets.append({"tid": tid, "entries": ents})

def literal_commodity_sequence(entries):
    """Per-ENTRY commodity, LITERAL: only entries that overtly name a commodity
    contribute (NO hoisting). One symbol per entry (its first commodity)."""
    seq = []
    for e in entries:
        if e.is_rule or e.is_total or e.damaged:
            continue
        cc = []
        for c in e.commodities:
            if not cc or cc[-1] != c:
                cc.append(c)
        if cc:
            seq.append(cc[0])
    return seq

# Compare hoisted vs literal grouping pools
hoist_pool, lit_pool = [], []
hoist_obs, lit_obs = [], []
both_lit_ge2 = 0
hoist_only_ge2 = 0
detail = []
for t in tablets:
    hs = R.entry_commodity_sequence(t["entries"])
    ls = literal_commodity_sequence(t["entries"])
    hg = R.grouping_index(hs)
    lg = R.grouping_index(ls)
    if hg is not None:
        hoist_obs.append(hg); hoist_pool.append(hs)
    if lg is not None:
        lit_obs.append(lg); lit_pool.append(ls)
        both_lit_ge2 += 1
    elif hg is not None:
        hoist_only_ge2 += 1
    if hg is not None:
        detail.append((t["tid"], ls, lg, hs, hg))

def mean(xs):
    xs=[x for x in xs if x==x];
    return sum(xs)/len(xs) if xs else float("nan")

def null_mean_G(pool, nperm=5000):
    nm=[]
    for _ in range(nperm):
        vals=[]
        for s in pool:
            ss=list(s); random.shuffle(ss)
            g=R.grouping_index(ss)
            if g is not None: vals.append(g)
        if vals: nm.append(sum(vals)/len(vals))
    return sum(nm)/len(nm) if nm else float("nan")

print(f"tablets with >=2-commodity HOISTED entry seq : {len(hoist_obs)}")
print(f"tablets with >=2-commodity LITERAL entry seq : {len(lit_obs)}")
print(f"  (tablets that reach >=2 commodities ONLY via hoisting: {hoist_only_ge2})")
print()
print(f"HOISTED  mean G = {mean(hoist_obs):.4f}  null G ~ {null_mean_G(hoist_pool):.4f}")
print(f"LITERAL  mean G = {mean(lit_obs):.4f}  null G ~ {null_mean_G(lit_pool):.4f}")
print()
print("Sample tablets (literal seq | G_lit || hoisted seq | G_hoist):")
for tid, ls, lg, hs, hg in detail[:18]:
    lgs = f"{lg:.2f}" if lg is not None else " n/a"
    print(f"  {tid:9s} LIT[{' '.join(ls[:10])}] G={lgs}  ||  HOI[{' '.join(hs[:12])}] G={hg:.2f}")
