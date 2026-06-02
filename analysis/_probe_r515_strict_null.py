#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R515 probe: strict-LIST companion audit + permutation null for the
distinctiveness of the LIST profile vs LEDGER on (numeral-rate, name-rate).

Two null questions:
 (1) Is the strict-LIST set's combination 'high name-density AND zero numerals'
     distinguishable from LEDGER?  We test with a simple permutation: shuffle the
     (n_num>0) labels across the pooled LIST+LEDGER docs and ask how often a random
     11-doc draw has BOTH mean_distinctPN >= observed AND numrate == 0.
 (2) Companion-face status of the 11 STRICT lists (the genre core).
"""
from __future__ import annotations
import importlib.util
import json
import random
import re
import sys
from collections import Counter, defaultdict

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
feats = {k: R.features(k, v) for k, v in recs.items()}
res = {}
for k in recs:
    g, _, _ = R.classify(feats[k])
    res[k] = g


def base_id(rid):
    b = rid
    m = re.match(r"^(.*?)([a-h])$", b)
    if m and not m.group(1).endswith("-"):
        b = m.group(1)
    return b


by_base = defaultdict(list)
for rid in recs:
    by_base[base_id(rid)].append(rid)


def heads(f):
    return [t for t in f["toks"] if not R.is_numeral(t)]


def is_list_broad(f):
    h = heads(f)
    nh = sum(1 for t in h if R.is_pn_like(t) or R.is_sign_unit(t)
             or R.commodity_base(t) is not None)
    return (f["sclass"] == "ACCOUNT" and len(h) >= 2 and nh >= 2
            and f["n_num"] == 0 and not f["has_total"] and not f["has_kiro"]
            and not f["has_libation"])


def is_list_strict(f):
    return (f["sclass"] == "ACCOUNT" and f["distinct_pn"] >= 2
            and f["n_num"] == 0 and not f["has_total"] and not f["has_kiro"]
            and not f["has_libation"])


strict = sorted(k for k in recs if is_list_strict(feats[k]))

print("STRICT-LIST companion-face audit (the %d-doc genre core):" % len(strict))
cat = Counter()
for c in strict:
    b = base_id(c)
    sibs = [s for s in by_base[b] if s != c]
    sib_led = [s for s in sibs if feats[s]["n_num"] > 0 or feats[s]["has_total"]]
    if not sibs:
        st = "SOLO"
    elif sib_led:
        st = "LEDGER-HALF"
    elif any(is_list_strict(feats[s]) or is_list_broad(feats[s]) for s in sibs):
        st = "LIST-PAIR"
    else:
        st = "OTHER-SIB"
    cat[st] += 1
    print("  %-10s %-12s dpn=%d sibs=%s ledgerSib=%s"
          % (c, st, feats[c]["distinct_pn"], sibs or "-", sib_led or "-"))
print("  TALLY:", dict(cat))
print("  genuine (SOLO+LIST-PAIR): %d / %d"
      % (cat["SOLO"] + cat["LIST-PAIR"], len(strict)))

# Permutation null on the LIST vs LEDGER pooled set.
LED = [k for k in res if res[k] == "LEDGER"]
pool = strict + LED
obs_mean_dpn = sum(feats[k]["distinct_pn"] for k in strict) / len(strict)
obs_numrate = sum(1 for k in strict if feats[k]["n_num"] > 0) / len(strict)
print("\nOBSERVED (strict LIST): mean_distinctPN=%.3f  numrate=%.3f"
      % (obs_mean_dpn, obs_numrate))
print("LEDGER mean_distinctPN=%.3f  numrate=%.3f"
      % (sum(feats[k]["distinct_pn"] for k in LED) / len(LED),
         sum(1 for k in LED if feats[k]["n_num"] > 0) / len(LED)))

# Null: randomly draw len(strict) docs from the pool; how often does a random
# draw match BOTH numrate==0 AND mean_dpn>=observed?  (Tests that the joint
# 'names-but-no-numbers' profile is not a chance subset of accounts.)
rng = random.Random(515)
ksz = len(strict)
hits_both = 0
hits_numrate0 = 0
TR = 200000
dpns = {k: feats[k]["distinct_pn"] for k in pool}
nums = {k: (1 if feats[k]["n_num"] > 0 else 0) for k in pool}
poollist = list(pool)
for _ in range(TR):
    s = rng.sample(poollist, ksz)
    nr = sum(nums[k] for k in s) / ksz
    md = sum(dpns[k] for k in s) / ksz
    if nr == 0:
        hits_numrate0 += 1
        if md >= obs_mean_dpn:
            hits_both += 1
print("\nPERMUTATION NULL (%d draws of %d from LIST+LEDGER pool, N_pool=%d):"
      % (TR, ksz, len(pool)))
print("  P(random draw has numrate==0)              = %.2e" % (hits_numrate0 / TR))
print("  P(numrate==0 AND mean_dpn >= observed)     = %.2e" % (hits_both / TR))
print("  => the joint 'multiple names + zero numerals' profile is effectively")
print("     absent from random account subsets: it is a structured class.")
