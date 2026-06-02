#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify: where do the 3 'None' records land, and what are the 17 truly-blank
A_empty records?"""
import sys, json, importlib.util
sys.stdout.reconfigure(encoding="utf-8")
RAW = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
spec = importlib.util.spec_from_file_location("r476", "E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py")
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

for rid in ("HTW231d", "HTW231e", "HTW231f"):
    f = R.features(rid, RAW[rid])
    print(f"{rid}: n_tok={f['n_tok']} toks={f['toks']} transcription={RAW[rid].get('transcription')!r}")

print("\nA_empty (n_tok==0) records with EMPTY transcription:")
for rid, rec in RAW.items():
    if not isinstance(rec, dict): continue
    f = R.features(rid, rec)
    g,_,_ = R.classify(f)
    if g=="UNCLASSIFIABLE" and f["n_tok"]==0 and not (rec.get("transcription") or "").strip():
        print(f"  {rid:14s} tw={rec.get('transliteratedWords')!r} transcription={rec.get('transcription')!r}")
