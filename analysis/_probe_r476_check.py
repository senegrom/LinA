#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 5: check (a) the 12 KI-RO records' current genre + whether MIXED is
right, (b) how many ACCOUNT 'LEDGER' docs rest only on KU/*301 vs a real
consumable, (c) the 177 UNCLASSIFIABLE accounts -- are they truly fragmentary?"""
import sys, json, collections, re
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import importlib.util
spec = importlib.util.spec_from_file_location(
    "r476", "E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py")
r476 = importlib.util.module_from_spec(spec)
# prevent main() running
import builtins
spec.loader.exec_module(r476)
sys.stdout.reconfigure(encoding="utf-8")

with open(r476.CORPUS, encoding="utf-8") as f:
    RAW = json.load(f)

feats={}; res={}
for rid,rec in RAW.items():
    f=r476.features(rid,rec); g,mix,reason=r476.classify(f)
    feats[rid]=f; res[rid]=(g,mix,reason)

print("="*72)
print("(a) The KI-RO records and their genre:")
for rid,rec in RAW.items():
    if rec.get("transliteratedWords") and "KI-RO" in [r476.normsub(t) for t in rec["transliteratedWords"] if isinstance(t,str)]:
        g,mix,reason=res[rid]
        print(f"   {rid:12s} support={feats[rid]['support']:8s} -> {g:14s} mix={mix}")

print("\n(b) ACCOUNT docs classed LEDGER: how many have a REAL consumable vs only KU/*NNN?")
led_real=0; led_staronly=0; examples_staronly=[]
for rid in res:
    if res[rid][0]!="LEDGER": continue
    f=feats[rid]
    real=[t for t in f["toks"] if r476.is_real_commodity(t) and not r476.commodity_base(t).startswith("*")]
    # consumable/livestock/personnel (non-star) real commodity?
    consumable=[t for t in f["toks"] if r476.commodity_base(t) in
                (set(r476.COMMODITY_HEADS)|set(r476.LIVESTOCK_HEADS)|r476.EXACT_COMMODITY|{r476.PERSON_LOGO})]
    if consumable: led_real+=1
    else:
        led_staronly+=1
        if len(examples_staronly)<10: examples_staronly.append((rid,f["toks"][:6]))
print(f"   LEDGER with a consumable/livestock/VIR commodity: {led_real}")
print(f"   LEDGER resting only on *NNN count-units (no consumable): {led_staronly}")
for rid,tk in examples_staronly: print(f"      {rid:12s} {tk}")

print("\n(c) UNCLASSIFIABLE accounts (sclass=ACCOUNT): sample 15 + reasons")
unc=[(rid,res[rid][2]) for rid in res if feats[rid]['sclass']=='ACCOUNT' and res[rid][0]=='UNCLASSIFIABLE']
print(f"   total = {len(unc)}")
rc=collections.Counter(r for _,r in unc); print("   reasons:",dict(rc))
for rid,reason in unc[:15]:
    print(f"      {rid:12s} ntok={feats[rid]['n_tok']} dmg={feats[rid]['has_damage']} "
          f"toks={feats[rid]['toks'][:8]} :: {reason}")

print("\n(d) nodules currently SEAL_WHAT (the inversion to fix): top sole-token")
nw=collections.Counter()
for rid in res:
    if feats[rid]['support']=='Nodule' and res[rid][0]=='SEAL_WHAT':
        if feats[rid]['toks']: nw[r476.normsub(feats[rid]['toks'][0])]+=1
print("   ",dict(nw.most_common(12)))
