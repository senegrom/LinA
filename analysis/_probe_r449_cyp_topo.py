"""Probe: scrutinise the CYP placement and the topo-sort artifact.

Questions:
1. Why does CYP rank #2 (Copeland) and lead the Holm topo sort? Is CYP/GRA ever
   directly co-attested, and in what direction?
2. The Holm topo sort 'CYP > FIG > GRA...' -- is that an alphabetical-tiebreak
   artifact (CYP has only out-edges, GRA has out-edges too, no CYP-GRA edge)?
3. Do CYP tablets and GRA tablets even overlap, or are they two separate
   tablet populations (aromatic ledgers vs agricultural ledgers)?
4. Verify HIDE / AROM presence among multi-commodity tablets.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
data = json.loads(DATA.read_text(encoding="utf-8"))

BASE_CLASS = {
    "GRA": "GRA", "OLE": "OLE", "OLIV": "OLIV", "VIN": "VIN",
    "NI": "FIG", "FIC": "FIG", "VIR": "VIR", "MUL": "VIR",
    "CYP": "CYP", "AROM": "AROM", "CROC": "AROM", "HIDE": "HIDE",
    "TELA": "TELA", "TEL": "TELA", "*164": "TELA", "LANA": "TELA", "MA-RU": "TELA",
    "*21F": "LIVESTOCK", "*21M": "LIVESTOCK", "*22F": "LIVESTOCK",
    "*22M": "LIVESTOCK", "*23M": "LIVESTOCK", "*23F": "LIVESTOCK",
    "BOS": "LIVESTOCK", "OVIS": "LIVESTOCK", "CAP": "LIVESTOCK",
    "CAPm": "LIVESTOCK", "CAPf": "LIVESTOCK", "SUS": "LIVESTOCK", "EQU": "LIVESTOCK",
    "*304": "*30x", "*305": "*30x", "*306": "*30x", "*307": "*30x", "*308": "*30x",
}


def commodity_of(tok):
    return BASE_CLASS.get(tok.split("+")[0]) if isinstance(tok, str) else None


multi = []
class_present = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    classes = [commodity_of(t) for t in tw if commodity_of(t)]
    dis = set(classes)
    if len(dis) >= 2:
        multi.append((tid, classes, dis))
        for c in dis:
            class_present[c] += 1

print("Classes present on multi-commodity tablets (tablet count):")
for c, n in class_present.most_common():
    print(f"   {c:<11} {n}")
print()

# CYP and GRA co-occurrence
cyp_gra = [(tid, classes) for tid, classes, dis in multi if {"CYP", "GRA"} <= dis]
print(f"Tablets with BOTH CYP and GRA: {len(cyp_gra)}")
for tid, classes in cyp_gra:
    collapsed = []
    for c in classes:
        if not collapsed or collapsed[-1] != c:
            collapsed.append(c)
    print(f"   {tid:<10} {' > '.join(collapsed)}")
print()

# CYP-bearing multi-commodity tablets: what do they contain (the aromatic ledger profile)?
cyp_tablets = [(tid, dis) for tid, classes, dis in multi if "CYP" in dis]
gra_tablets = [(tid, dis) for tid, classes, dis in multi if "GRA" in dis]
print(f"CYP multi-commodity tablets: {len(cyp_tablets)}")
print(f"GRA multi-commodity tablets: {len(gra_tablets)}")
cyp_set = {tid for tid, _ in cyp_tablets}
gra_set = {tid for tid, _ in gra_tablets}
print(f"  CYP-only (no GRA): {len(cyp_set - gra_set)}")
print(f"  GRA-only (no CYP): {len(gra_set - cyp_set)}")
print(f"  Both: {len(cyp_set & gra_set)}")
print()

# What classes co-occur with CYP (the aromatic-ledger commodity profile)
cyp_cooc = collections.Counter()
for tid, dis in cyp_tablets:
    for c in dis:
        if c != "CYP":
            cyp_cooc[c] += 1
print("Commodities co-occurring with CYP (its ledger profile):")
for c, n in cyp_cooc.most_common():
    print(f"   {c:<11} {n}")
print()

# What classes co-occur with GRA
gra_cooc = collections.Counter()
for tid, dis in gra_tablets:
    for c in dis:
        if c != "GRA":
            gra_cooc[c] += 1
print("Commodities co-occurring with GRA (its ledger profile):")
for c, n in gra_cooc.most_common():
    print(f"   {c:<11} {n}")
