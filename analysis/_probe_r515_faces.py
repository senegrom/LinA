#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R515 probe: companion-face check + numeral-guard audit + null-pool sizing.

KEY FALSIFICATION: if a candidate LIST doc is face 'a' of a tablet whose face
'b' carries the numerals/total, then the 'list' is just the heads-half of a
LEDGER (damage/format artifact, not a genre).  So for each candidate, find sibling
records sharing the same base id (strip trailing a/b/c face letter) and report
whether a sibling face carries numerals or KU-RO.
"""
from __future__ import annotations
import importlib.util
import json
import re
import sys
from collections import defaultdict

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

CAND = ["HT54a", "HT81", "KH79+89", "KH99", "KN32a", "KN32b", "MA1b", "PH6",
        "PH7a", "PH28a", "ARKH6", "HT49b", "KH74", "MA1a", "MI2"]


def base_id(rid):
    """Strip a trailing single face letter (a-h) and bracket/dot markers to get
    the physical-object base id, so faces of one tablet group together."""
    b = rid
    # strip trailing single lowercase face letter
    m = re.match(r"^(.*?)([a-h])$", b)
    if m and not m.group(1).endswith("-"):
        b = m.group(1)
    return b


# group all records by base id
by_base = defaultdict(list)
for rid in recs:
    by_base[base_id(rid)].append(rid)

print("COMPANION-FACE / SIBLING analysis for each candidate:")
print("(does a sibling record from the SAME physical object carry numerals or KU-RO?)")
print()
for c in CAND:
    if c not in recs:
        print("  %-10s NOT FOUND" % c)
        continue
    b = base_id(c)
    sibs = [s for s in by_base[b] if s != c]
    fc = R.features(c, recs[c])
    g, _, _ = R.classify(fc)
    print("  %-10s base=%-10s genre=%s  sibs=%s" % (c, b, g, sibs or "(none)"))
    for s in sibs:
        fs = R.features(s, recs[s])
        gs, _, _ = R.classify(fs)
        print("       sib %-10s genre=%-14s n_num=%d has_total=%s toks=%s"
              % (s, gs, fs["n_num"], fs["has_total"], fs["toks"]))

# Numeral-guard audit: for every candidate, show RAW transliteratedWords and
# confirm none is a numeral under a LENIENT digit check, so "no numeral" is real.
print("\nNUMERAL-GUARD AUDIT (R464): raw tokens + lenient-digit scan")
print("(any token where ANY char .isdigit() OR .isdecimal() flagged; then judged)")
DAMAGE = "\U0001076b"
for c in CAND:
    if c not in recs:
        continue
    tw = recs[c].get("transliteratedWords") or []
    flags = []
    for t in tw:
        if not isinstance(t, str):
            continue
        has_digitish = any(ch.isdigit() or ch.isdecimal() for ch in t)
        is_num = R.is_numeral(t)
        if has_digitish or is_num:
            flags.append((t, has_digitish, is_num))
    print("  %-10s flagged=%s" % (c, flags if flags else "NONE -> genuinely numeral-free"))
