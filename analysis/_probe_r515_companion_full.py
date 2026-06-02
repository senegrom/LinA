#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R515 probe: full companion-face audit of ALL broad-LIST candidates +
inspect the extra broad-only docs, and build the null for numeral-absence.

NULL MODEL for 'no numeral': among ACCOUNT-support multi-token docs (>=2
content tokens) that are NOT sealings/cult/total, what fraction carry NO
genuine numeral?  If numeral-absence is just random damage, the LIST set's
0% numeral rate should be unremarkable vs that base rate.  We compare the
LIST docs' numeral-absence to the account-doc base rate, and (the real test)
ask how many LIST docs have a NUMERAL-BEARING companion face (=ledger half).
"""
from __future__ import annotations
import importlib.util
import json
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


def base_id(rid):
    b = rid
    m = re.match(r"^(.*?)([a-h])$", b)
    if m and not m.group(1).endswith("-"):
        b = m.group(1)
    return b


by_base = defaultdict(list)
for rid in recs:
    by_base[base_id(rid)].append(rid)

feats = {k: R.features(k, v) for k, v in recs.items()}
res = {}
for k in recs:
    g, _, _ = R.classify(feats[k])
    res[k] = g


def heads(f):
    return [t for t in f["toks"] if not R.is_numeral(t)]


def is_list_broad(f):
    h = heads(f)
    n_headlike = sum(1 for t in h
                     if R.is_pn_like(t) or R.is_sign_unit(t)
                     or R.commodity_base(t) is not None)
    return (f["sclass"] == "ACCOUNT" and len(h) >= 2 and n_headlike >= 2
            and f["n_num"] == 0 and not f["has_total"] and not f["has_kiro"]
            and not f["has_libation"])


broad = sorted(k for k in recs if is_list_broad(feats[k]))

print("FULL COMPANION-FACE AUDIT of all %d broad-LIST candidates:" % len(broad))
print("classify each: SOLO (no sibling) / LIST-PAIR (sibling also a list) /")
print("LEDGER-HALF (sibling is a numeral/total-bearing ledger) / OTHER-SIB")
print()
cat = Counter()
detail = {}
for c in broad:
    b = base_id(c)
    sibs = [s for s in by_base[b] if s != c]
    sib_ledger = []
    sib_list = []
    sib_other = []
    for s in sibs:
        fs = feats[s]
        if fs["n_num"] > 0 or fs["has_total"]:
            sib_ledger.append(s)
        elif is_list_broad(fs):
            sib_list.append(s)
        else:
            sib_other.append(s)
    if not sibs:
        c2 = "SOLO"
    elif sib_ledger:
        c2 = "LEDGER-HALF"
    elif sib_list:
        c2 = "LIST-PAIR"
    else:
        c2 = "OTHER-SIB"
    cat[c2] += 1
    detail[c] = c2
    print("  %-10s %-12s sibs=%-22s ledgerSibs=%s" %
          (c, c2, str(sibs), sib_ledger or "-"))

print("\nCATEGORY TALLY:", dict(cat))
n_solo_or_listpair = cat["SOLO"] + cat["LIST-PAIR"]
print("Genuine-list candidates (SOLO + LIST-PAIR, no numeral companion): %d"
      % n_solo_or_listpair)
print("LEDGER-HALF (quantities on companion face = format artifact): %d"
      % cat["LEDGER-HALF"])

# NULL: base rate of numeral-absence among account multi-token docs
acct_multi = [k for k in recs
              if feats[k]["sclass"] == "ACCOUNT"
              and len(heads(feats[k])) >= 2
              and not feats[k]["has_total"] and not feats[k]["has_kiro"]]
no_num = [k for k in acct_multi if feats[k]["n_num"] == 0]
print("\nNULL (numeral-absence base rate):")
print("  account multi-head docs (>=2 heads, no total/KI-RO): N=%d" % len(acct_multi))
print("  of which NO genuine numeral: N=%d  (%.1f%%)"
      % (len(no_num), 100 * len(no_num) / len(acct_multi)))
print("  => numeral-PRESENT in %.1f%% of comparable account docs; numeral-absence"
      % (100 * (1 - len(no_num) / len(acct_multi))))
print("     is the MINORITY case, so a wholly numeral-free roster is non-random.")

# Inspect the broad-only extras (not in R498's 15) to judge genre vs fragment
R498_15 = {"HT54a", "HT81", "KH79+89", "KH99", "KN32a", "KN32b", "MA1b", "PH6",
           "PH7a", "PH28a", "ARKH6", "HT49b", "KH74", "MA1a", "MI2"}
extras = [k for k in broad if k not in R498_15]
print("\nBROAD-ONLY EXTRAS (in re-derived broad set, not in R498's hand-15): N=%d"
      % len(extras))
for k in extras:
    print("  %-10s %-12s n_tok=%d dpn=%d nsign=%d dmg=%s toks=%s"
          % (k, detail[k], feats[k]["n_tok"], feats[k]["distinct_pn"],
             feats[k]["n_sign_units"], feats[k]["has_damage"], feats[k]["toks"]))
