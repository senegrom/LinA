#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe corpus structure + the R498 D2/D3 candidate LIST/ROSTER set for R515."""
from __future__ import annotations
import importlib.util
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
R476 = "E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R = load(R476, "r476")

raw = json.load(open(CORPUS, encoding="utf-8"))
recs = [(k, v) for k, v in raw.items() if isinstance(v, dict)]
print("N dict recs:", len(recs))
print("keys of rec0:", list(recs[0][1].keys()))

# support / site distributions
sup = Counter((v.get("support") or "").strip() for _, v in recs)
print("\nSUPPORTS:")
for s, c in sup.most_common():
    print("  %-30s %d" % (s, c))

# Re-derive genre for whole corpus
genre = Counter()
res = {}
feats = {}
for k, v in recs:
    f = R.features(k, v)
    g, mix, reason = R.classify(f)
    genre[g] += 1
    res[k] = (g, mix, reason)
    feats[k] = f
print("\nGENRE COUNTS:", dict(sorted(genre.items(), key=lambda kv: -kv[1])))

# The R498 candidate LIST set (D2 namelist + D3 signlist)
CAND = ["HT54a", "HT81", "KH79+89", "KH99", "KN32a", "KN32b", "MA1b", "PH6",
        "PH7a", "PH28a", "ARKH6",  # D2
        "HT49b", "KH74", "MA1a", "MI2"]  # D3
print("\nCANDIDATE LIST/ROSTER docs (R498 D2+D3):")
for c in CAND:
    if c in feats:
        f = feats[c]
        print("  %-10s g=%-14s n_tok=%d n_num=%d n_pn=%d dpn=%d nsign=%d dmg=%s site=%s"
              % (c, res[c][0], f["n_tok"], f["n_num"], f["n_pn"],
                 f["distinct_pn"], f["n_sign_units"], f["has_damage"], f["site"]))
        print("      toks=%s" % (f["toks"],))
    else:
        print("  %-10s NOT FOUND in corpus" % c)

# How many LEDGER docs, what do their token/numeral stats look like?
led = [k for k in res if res[k][0] == "LEDGER"]
na = [k for k in res if res[k][0] == "NAMED_ALLOC"]
print("\nLEDGER N=%d  NAMED_ALLOC N=%d" % (len(led), len(na)))

# Show ID series prefixes for candidate set (to gauge composite-fragment status)
print("\nID note: KH79+89 is a join; check whether '+' joins are common.")
joins = [k for k, _ in recs if "+" in k and not k.startswith("HTW")]
print("  ids containing '+' (non-HTW):", joins[:40])
