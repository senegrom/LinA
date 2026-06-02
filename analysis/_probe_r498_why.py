#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R498 probe 2: for EACH UNCLASSIFIABLE doc, dump the full feature vector so we
can see exactly WHICH genre feature was missing (the gate that failed).  Focus on
the n_tok>=2 set (the n_tok<=1 set is trivially fragment/single-token).
Also: examine the single-token (n_tok==1) set -- are any a recognizable
formula/commodity that SHOULD have classified?
"""
import sys, json, importlib.util, collections

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
RAW = json.load(open(PATH, encoding="utf-8"))

spec = importlib.util.spec_from_file_location(
    "r476", "E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py")
r476 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r476)

unc = []
for rid, rec in RAW.items():
    if not isinstance(rec, dict):
        continue
    f = r476.features(rid, rec)
    g, mix, reason = r476.classify(f)
    if g == "UNCLASSIFIABLE":
        unc.append((rid, rec, f, reason))

# ---- diagnose WHY each n_tok>=2 doc failed: walk the gates ----
def diagnose(f):
    """Return list of human-readable reasons each genre gate failed for an
    ACCOUNT/OTHER doc that ended up UNCLASSIFIABLE."""
    out = []
    sc = f["sclass"]
    if sc not in ("ACCOUNT", "OTHER", "LABEL"):
        out.append(f"sclass={sc} (not account/other/label -> no admin gate tried)")
    # LEDGER gate
    ledger_like = (f["has_numeral"] and (f["n_tok"] >= 3 or f["n_lines"] >= 2)
                   and (f["has_real_commodity"] or f["n_pn"] >= 1 or f["n_sign_units"] >= 1))
    if not ledger_like:
        bits = []
        if not f["has_numeral"]:
            bits.append("NO numeral")
        if not (f["n_tok"] >= 3 or f["n_lines"] >= 2):
            bits.append("too few tok/lines")
        if not (f["has_real_commodity"] or f["n_pn"] >= 1 or f["n_sign_units"] >= 1):
            bits.append("no commodity/PN/sign-unit head")
        out.append("LEDGER fail: " + ", ".join(bits))
    # NAMED_ALLOC gate
    if f["distinct_pn"] < 2:
        out.append(f"NAMED_ALLOC fail: distinct_pn={f['distinct_pn']} (<2)")
    elif not (f["has_real_commodity"] or f["has_vir"]):
        out.append("NAMED_ALLOC fail: no commodity/VIR")
    elif not f["has_numeral"]:
        out.append("NAMED_ALLOC fail: no numeral")
    elif f["n_num"] < f["distinct_pn"]:
        out.append(f"NAMED_ALLOC fail: n_num({f['n_num']})<distinct_pn({f['distinct_pn']})")
    # ARREARS / MUSTER / total
    if not f["has_kiro"]:
        out.append("no KI-RO (arrears)")
    if not f["has_vir"]:
        out.append("no VIR (muster)")
    if not f["has_total"]:
        out.append("no KU-RO/total")
    if not f["has_libation"]:
        out.append("no libation token")
    return out

print("=" * 78)
print("WHY-IT-FELL-THROUGH for every UNCLASSIFIABLE with n_tok>=2")
print("=" * 78)
for rid, rec, f, reason in unc:
    if f["n_tok"] < 2:
        continue
    print(f"\n[{rid}] n_tok={f['n_tok']} lines={f['n_lines']} dmg={f['has_damage']} "
          f"site={f['site']} sup={f['support']}")
    print(f"   toks={f['toks']}")
    print(f"   n_num={f['n_num']} n_pn={f['n_pn']} distinct_pn={f['distinct_pn']} "
          f"pn_toks={f['pn_toks']} sign_units={f['sign_units']} "
          f"commod={f['commodities']} has_total={f['has_total']} has_kiro={f['has_kiro']} "
          f"has_vir={f['has_vir']} has_lib={f['has_libation']}")
    for d in diagnose(f):
        print("     - " + d)

# ---- the single-token set: are any meaningful? ----
print("\n" + "=" * 78)
print("SINGLE-TOKEN (n_tok==1) UNCLASSIFIABLE -- what is the lone token?")
print("=" * 78)
single = [(rid, f) for rid, rec, f, reason in unc if f["n_tok"] == 1]
print(f"count={len(single)}")
lone_tokens = collections.Counter()
for rid, f in single:
    lone_tokens[f["toks"][0]] += 1
for rid, f in single:
    print(f"  {rid:14s} site={f['site']:16s} sup={f['support']:22s} dmg={f['has_damage']!s:5s} tok={f['toks']!r}")

# ---- the two-token set ----
print("\n" + "=" * 78)
print("TWO-TOKEN (n_tok==2) UNCLASSIFIABLE")
print("=" * 78)
two = [(rid, f) for rid, rec, f, reason in unc if f["n_tok"] == 2]
print(f"count={len(two)}")
for rid, f in two:
    print(f"  {rid:14s} site={f['site']:16s} sup={f['support']:20s} dmg={f['has_damage']!s:5s} toks={f['toks']!r}")

# ---- the empty set: confirm all are damage/empty ----
print("\n" + "=" * 78)
print("EMPTY (n_tok==0) UNCLASSIFIABLE -- confirm pure damage/empty")
print("=" * 78)
empty = [(rid, rec, f) for rid, rec, f, reason in unc if f["n_tok"] == 0]
print(f"count={len(empty)}")
# how many have ANY raw tw content at all?
truly_empty = 0
only_damage = 0
for rid, rec, f in empty:
    tw = rec.get("transliteratedWords") or []
    nonsep = [t for t in tw if isinstance(t, str) and t.strip() and t not in r476.SEP]
    has_dmg = any(isinstance(t, str) and r476.DAMAGE in t for t in tw)
    if not tw:
        truly_empty += 1
    elif all((t in r476.SEP) or (r476.DAMAGE in str(t)) or (not str(t).strip()) for t in tw):
        only_damage += 1
print(f"  truly empty tw=[]: {truly_empty}")
print(f"  only damage+sep   : {only_damage}")
# sample 10 of the empty raw
for rid, rec, f in empty[:10]:
    print(f"    {rid:14s} sup={f['support']:20s} tw={rec.get('transliteratedWords')!r}")
