#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R498 probe 3: build the FINAL partition logic and test it.

Partition the 154 UNCLASSIFIABLE into:
  A. EMPTY/DAMAGE-ONLY        n_tok==0 (no legible content)
  B. SINGLE-OPAQUE-TOKEN      n_tok==1 (lone sign / numeral / commodity)
  C. SHORT-FRAGMENT           n_tok==2 with damage OR no clear (head+number)
  D. GENUINELY-ANOMALOUS      a real multi-element doc the typology misses:
        - single-entry (head+numeral) line  (D1, micro-account)
        - quantity-less NAME LIST            (D2, roster w/o numbers)
        - quantity-less SIGN/commodity list  (D3)
        - other odd                          (D4)

Also flag:
  - off-island (non-Crete) records
  - the literal 'None' data artifact
  - PH11 stroke-tally
Cross-check each D against the R476 gate it failed.
"""
import sys, json, importlib.util, collections, re

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
RAW = json.load(open(PATH, encoding="utf-8"))

spec = importlib.util.spec_from_file_location(
    "r476", "E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py")
r476 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r476)

# off-island sites (non-Crete).  Crete sites: HT, Khania, Phaistos, Knossos,
# Malia, Zakros, Petras, Arkhalkhori, Mokhilos, Papourou, Psykhro, Pyrgos,
# Zominthos, Iouktas, Palaikastro, Gournia, Tylissos, etc.
OFF_ISLAND = {"Thera", "Kea", "Samothrace", "Milos", "Melos", "Kythera",
              "Naxos", "Keos"}

unc = []
for rid, rec in RAW.items():
    if not isinstance(rec, dict):
        continue
    f = r476.features(rid, rec)
    g, mix, reason = r476.classify(f)
    if g == "UNCLASSIFIABLE":
        unc.append((rid, rec, f, reason))

# Is the lone/all token literally the string 'None' (data artifact)?
def is_none_artifact(f):
    return all(t == "None" for t in f["toks"]) and f["n_tok"] >= 1

# head+numeral single entry: exactly one numeral + exactly one non-numeral
# content head (commodity OR sign-unit OR pn), regardless of n_tok==2.
def is_single_entry(f):
    if f["n_num"] != 1:
        return False
    heads = [t for t in f["toks"] if not r476.is_numeral(t)]
    if len(heads) != 1:
        return False
    h = heads[0]
    return (r476.is_real_commodity(h) or r476.is_sign_unit(h)
            or r476.is_pn_like(h) or r476.commodity_base(h) is not None)

# quantity-less name list: >=2 distinct PN, zero numerals, no commodity head
def is_namelist(f):
    return (f["distinct_pn"] >= 2 and f["n_num"] == 0)

partition = collections.OrderedDict()
for k in ("A_empty", "B_single", "C_shortfrag", "D1_microentry",
          "D2_namelist", "D3_signlist", "D4_other"):
    partition[k] = []

for rid, rec, f, reason in unc:
    n = f["n_tok"]
    if n == 0:
        partition["A_empty"].append((rid, f))
    elif n == 1:
        partition["B_single"].append((rid, f))
    elif is_single_entry(f):
        partition["D1_microentry"].append((rid, f))
    elif is_namelist(f):
        partition["D2_namelist"].append((rid, f))
    elif n == 2:
        partition["C_shortfrag"].append((rid, f))
    else:
        # n>=3 not a namelist and not single-entry -> inspect
        # is it a quantity-less list of >=3 content heads (signs/commod/mixed)?
        nheads = sum(1 for t in f["toks"] if not r476.is_numeral(t))
        if f["n_num"] == 0 and nheads >= 3:
            partition["D3_signlist"].append((rid, f))
        else:
            partition["D4_other"].append((rid, f))

print("=" * 78)
print("R498 PARTITION OF THE 154 UNCLASSIFIABLE")
print("=" * 78)
tot = 0
for k, lst in partition.items():
    print(f"  {k:16s} {len(lst):4d}")
    tot += len(lst)
print(f"  {'TOTAL':16s} {tot:4d}")

# off-island count overall
off = [(rid, f) for rid, rec, f, reason in unc if f["site"] in OFF_ISLAND]
print(f"\n  off-island (non-Crete) among UNCLASSIFIABLE: {len(off)}")
for rid, f in off:
    print(f"    {rid:14s} site={f['site']:12s} n_tok={f['n_tok']} toks={f['toks']}")

# None artifact
none_recs = [(rid, f) for rid, rec, f, reason in unc if is_none_artifact(f)]
print(f"\n  'None' data-artifact records: {len(none_recs)} -> {[r for r,_ in none_recs]}")

print("\n" + "=" * 78)
print("D-CLASS DETAIL (the genuinely-anomalous candidates)")
print("=" * 78)
for k in ("D1_microentry", "D2_namelist", "D3_signlist", "D4_other"):
    print(f"\n--- {k}  (N={len(partition[k])}) ---")
    for rid, f in partition[k]:
        off_flag = "  [OFF-ISLAND]" if f["site"] in OFF_ISLAND else ""
        print(f"  {rid:12s} site={f['site']:14s} sup={f['support']:24s} "
              f"dmg={f['has_damage']!s:5s} n_tok={f['n_tok']} toks={f['toks']}{off_flag}")

# Also: within B_single and C_shortfrag, how many are damaged vs clean?
print("\n" + "=" * 78)
print("DAMAGE within B_single / C_shortfrag (to gauge fragment-vs-real)")
print("=" * 78)
for k in ("B_single", "C_shortfrag"):
    dmg = sum(1 for _, f in partition[k] if f["has_damage"])
    clean = len(partition[k]) - dmg
    print(f"  {k}: total={len(partition[k])} damaged={dmg} clean={clean}")

# Within C_shortfrag clean ones, are some actually single-entry-ish that just
# didn't pass is_single_entry (e.g. numeral + commodity where head failed)?
print("\n  C_shortfrag CLEAN (no damage) detail:")
for rid, f in partition["C_shortfrag"]:
    if not f["has_damage"]:
        print(f"    {rid:12s} toks={f['toks']} n_num={f['n_num']} commod={f['commodities']} "
              f"sign_units={f['sign_units']} pn={f['pn_toks']}")

# Within B_single clean, detail
print("\n  B_single CLEAN (no damage) detail:")
for rid, f in partition["B_single"]:
    if not f["has_damage"]:
        print(f"    {rid:12s} site={f['site']:14s} tok={f['toks']}")
