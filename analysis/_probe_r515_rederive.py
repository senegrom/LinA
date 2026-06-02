#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R515 probe: RE-DERIVE the LIST/ROSTER candidate set corpus-wide from an
operational criterion (NOT just trust R498's hand-list), and size the null.

Operational LIST/ROSTER criterion (candidate, to be tested):
  - ACCOUNT support (Tablet / Lames / 3- or 4-sided bar)   [admin object]
  - >= 2 content tokens that are name-like OR sign/commodity HEADS
  - NO genuine numeral (R464-guarded is_numeral)
  - NO KU-RO / PO-TO-KU-RO / SA-RA2 total, NO KI-RO
  - NOT a sealing, NOT cult/libation
This is the "register of names/items with no amount column" shape.
We compare three sub-definitions and also count the comparison genres.
"""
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
recs = {k: v for k, v in raw.items() if isinstance(v, dict)}

ACCT = R.ACCOUNT_SUPPORTS


def is_list_strict(f):
    """LIST with >=2 NAME-shaped tokens (the personnel-roll reading)."""
    return (f["sclass"] == "ACCOUNT" and f["distinct_pn"] >= 2
            and f["n_num"] == 0 and not f["has_total"] and not f["has_kiro"]
            and not f["has_libation"])


def heads(f):
    return [t for t in f["toks"] if not R.is_numeral(t)]


def is_list_broad(f):
    """LIST with >=2 content HEADS (names OR signs/commodities), no amounts."""
    h = heads(f)
    n_headlike = sum(1 for t in h
                     if R.is_pn_like(t) or R.is_sign_unit(t)
                     or R.commodity_base(t) is not None)
    return (f["sclass"] == "ACCOUNT" and len(h) >= 2 and n_headlike >= 2
            and f["n_num"] == 0 and not f["has_total"] and not f["has_kiro"]
            and not f["has_libation"])


genre = Counter()
res = {}
feats = {}
for k, v in recs.items():
    f = R.features(k, v)
    g, mix, reason = R.classify(f)
    genre[g] += 1
    res[k] = g
    feats[k] = f

strict = sorted(k for k in recs if is_list_strict(feats[k]))
broad = sorted(k for k in recs if is_list_broad(feats[k]))

print("RE-DERIVED LIST/ROSTER candidate counts (corpus-wide):")
print("  strict (>=2 distinct PN, no num/total): N=%d" % len(strict))
print("    ", strict)
print("  broad  (>=2 content heads, no num/total): N=%d" % len(broad))
print("    ", broad)

# Of these, which are currently UNCLASSIFIABLE vs already assigned a genre?
print("\nGenre currently assigned to BROAD list candidates:")
gc = Counter(res[k] for k in broad)
print("  ", dict(gc))
print("  broad candidates NOT currently UNCLASSIFIABLE:")
for k in broad:
    if res[k] != "UNCLASSIFIABLE":
        print("     %-10s -> %-14s toks=%s" % (k, res[k], feats[k]["toks"]))

# Compare distributions: LIST(broad) vs LEDGER vs NAMED_ALLOC vs A+B+C fragments
def grp(keys):
    return keys
LED = [k for k in res if res[k] == "LEDGER"]
NA = [k for k in res if res[k] == "NAMED_ALLOC"]
# fragments: UNCLASSIFIABLE with n_tok<=2 (A/B/C) and NOT a broad list
FRAG = [k for k in res if res[k] == "UNCLASSIFIABLE" and feats[k]["n_tok"] <= 2
        and k not in set(broad)]


def stats(keys, label):
    import statistics
    nt = [feats[k]["n_tok"] for k in keys]
    nn = [feats[k]["n_num"] for k in keys]
    npn = [feats[k]["distinct_pn"] for k in keys]
    numrate = sum(1 for k in keys if feats[k]["n_num"] > 0) / len(keys)
    namerate = sum(1 for k in keys if feats[k]["distinct_pn"] >= 1) / len(keys)
    dmg = sum(1 for k in keys if feats[k]["has_damage"]) / len(keys)
    print("  %-14s N=%-4d  mean_tok=%.2f  mean_num=%.2f  numrate=%.2f  "
          "name>=1 rate=%.2f  mean_distinctPN=%.2f  dmg=%.2f"
          % (label, len(keys), statistics.mean(nt), statistics.mean(nn),
             numrate, namerate, statistics.mean(npn), dmg))


print("\nDISTRIBUTION COMPARISON:")
stats(broad, "LIST(broad)")
stats(strict, "LIST(strict)")
stats(LED, "LEDGER")
stats(NA, "NAMED_ALLOC")
stats(FRAG, "FRAGMENT")

# site/support of broad lists
print("\nLIST(broad) by site:", Counter(feats[k]["site"] for k in broad).most_common())
print("LIST(broad) by support:", Counter(feats[k]["support"] for k in broad).most_common())
print("LIST(broad) by damage:", Counter(feats[k]["has_damage"] for k in broad))
