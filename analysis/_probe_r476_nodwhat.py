#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, json, collections, re, importlib.util
spec = importlib.util.spec_from_file_location("r476","E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py")
r476 = importlib.util.module_from_spec(spec); spec.loader.exec_module(r476)
sys.stdout.reconfigure(encoding="utf-8")
with open(r476.CORPUS, encoding="utf-8") as f: RAW=json.load(f)
c=collections.Counter()
for rid,rec in RAW.items():
    if rec.get("support")!="Nodule": continue
    f=r476.features(rid,rec); g,_,_=r476.classify(f)
    if g=="SEAL_WHAT":
        c[r476.normsub(f["toks"][0]) if f["toks"] else "(empty)"]+=1
print("Nodule SEAL_WHAT sole tokens:")
for t,n in c.most_common(): print(f"   {t!r:18s} x{n}")
# Which of these are bare single signs vs genuine compound commodity logograms?
print("\nClassification of each:")
for t,n in c.most_common():
    bare_single = bool(re.fullmatch(r"[A-Z]{1,4}", t)) and "+" not in t and "-" not in t
    print(f"   {t!r:18s} x{n:<4d} bare_single={bare_single}  is_consumable={r476.is_consumable_commodity(t)}")
