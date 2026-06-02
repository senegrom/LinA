#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R498 probe: fields, support vocab, and a fresh look at the tokens that the
R476 classifier marks UNCLASSIFIABLE.  Re-derive the genre via R476's own logic
imported, then bucket the residual.  Print raw token content so we can SEE what
'unclassifiable' actually contains (damage / empty / single opaque token / odd).
"""
import sys, json, collections, importlib.util, re

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    RAW = json.load(f)

print("N records:", len(RAW))

# --- field census ---
fc = collections.Counter()
ftypes = {}
for rec in RAW.values():
    if not isinstance(rec, dict):
        continue
    for k, v in rec.items():
        fc[k] += 1
        ftypes.setdefault(k, type(v).__name__)
print("\nFIELDS present:")
for k, c in fc.most_common():
    print(f"  {k:24s} {c:5d}  [{ftypes[k]}]")

# --- import the committed R476 classifier as a module so we reuse its EXACT logic ---
spec = importlib.util.spec_from_file_location(
    "r476", "E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py")
r476 = importlib.util.module_from_spec(spec)
# prevent its main() from running by guarding: it only runs under __main__, ok.
spec.loader.exec_module(r476)
print("\nR476 module imported OK. DAMAGE glyph repr:", repr(r476.DAMAGE))
print("SEP set:", r476.SEP)

# --- re-derive UNCLASSIFIABLE set via R476 classify() ---
unc = []
for rid, rec in RAW.items():
    if not isinstance(rec, dict):
        continue
    f = r476.features(rid, rec)
    g, mix, reason = r476.classify(f)
    if g == "UNCLASSIFIABLE":
        unc.append((rid, rec, f, reason))

print("\nR476-derived UNCLASSIFIABLE count:", len(unc))

# bucket by n_tok and damage
n0 = sum(1 for _, _, f, _ in unc if f["n_tok"] == 0)
n1 = sum(1 for _, _, f, _ in unc if f["n_tok"] == 1)
n2 = sum(1 for _, _, f, _ in unc if f["n_tok"] == 2)
n3p = sum(1 for _, _, f, _ in unc if f["n_tok"] >= 3)
print(f"  n_tok==0 (empty): {n0}")
print(f"  n_tok==1        : {n1}")
print(f"  n_tok==2        : {n2}")
print(f"  n_tok>=3        : {n3p}")
dmg = sum(1 for _, _, f, _ in unc if f["has_damage"])
print(f"  has_damage      : {dmg}")

# support distribution of the residual
sup = collections.Counter(f["support"] for _, _, f, _ in unc)
print("\n  support of UNCLASSIFIABLE:")
for s, c in sup.most_common():
    print(f"    {s:30s} {c}")

# site distribution
site = collections.Counter(f["site"] for _, _, f, _ in unc)
print("\n  site of UNCLASSIFIABLE:")
for s, c in site.most_common():
    print(f"    {s:24s} {c}")

# reason distribution
rc = collections.Counter(reason for _, _, _, reason in unc)
print("\n  reason of UNCLASSIFIABLE:")
for r, c in rc.most_common():
    print(f"    {r:50s} {c}")

# Show all the n_tok>=3 ones in FULL -- these are the candidates for "genuinely anomalous"
print("\n" + "=" * 78)
print("UNCLASSIFIABLE with n_tok >= 3  (candidates for genuinely anomalous)")
print("=" * 78)
for rid, rec, f, reason in unc:
    if f["n_tok"] >= 3:
        tw = rec.get("transliteratedWords")
        print(f"\n  [{rid}] site={f['site']} support={f['support']} sclass={f['sclass']} "
              f"series={f['series']} n_tok={f['n_tok']} n_lines={f['n_lines']} dmg={f['has_damage']}")
        print(f"     reason: {reason}")
        print(f"     toks: {f['toks']}")
        print(f"     raw tw: {tw}")
