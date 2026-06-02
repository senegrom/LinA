"""Probe: inspect the inscriptions.json structure for R449 commodity-order work.

Find multi-commodity tablets, see how the tokens appear in reading order,
identify the full set of commodity logograms present.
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
print(f"Total inscriptions: {len(data)}")

# Look at a few records' keys
sample = next(iter(data.values()))
print("Sample record keys:", list(sample.keys()))
print()

WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
DAMAGE = "\U0001076b"

# Commodity base classification (from R422)
BASE_CLASS = {
    "GRA": "GRA", "OLE": "OLE", "OLIV": "OLIV", "VIN": "VIN",
    "NI": "FIG", "FIC": "FIG",
    "VIR": "VIR", "MUL": "VIR",
    "CYP": "CYP", "AROM": "AROM", "CROC": "AROM",
    "HIDE": "HIDE", "TELA": "TELA", "TEL": "TELA", "*164": "TELA",
    "LANA": "TELA", "MA-RU": "TELA",
    "*21F": "LIVESTOCK", "*21M": "LIVESTOCK", "*22F": "LIVESTOCK",
    "*22M": "LIVESTOCK", "*23M": "LIVESTOCK", "*23F": "LIVESTOCK",
    "BOS": "LIVESTOCK", "BOSm": "LIVESTOCK", "BOSf": "LIVESTOCK",
    "OVIS": "LIVESTOCK", "OVISm": "LIVESTOCK", "OVISf": "LIVESTOCK",
    "CAP": "LIVESTOCK", "CAPm": "LIVESTOCK", "CAPf": "LIVESTOCK",
    "SUS": "LIVESTOCK", "SUSm": "LIVESTOCK", "SUSf": "LIVESTOCK",
    "EQU": "LIVESTOCK",
    "*304": "*30x", "*305": "*30x", "*306": "*30x", "*307": "*30x",
    "*308": "*30x",
}


def base_of(tok: str) -> str:
    return tok.split("+")[0]


def commodity_of(tok: str):
    return BASE_CLASS.get(base_of(tok))


# Count how many tablets have >= 2 distinct commodity classes
multi = []
all_commodity_tokens = collections.Counter()
all_bases_seen = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    classes = []
    for t in tw:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        c = commodity_of(ts)
        if c:
            all_commodity_tokens[ts] += 1
            all_bases_seen[base_of(ts)] += 1
            classes.append(c)
    distinct = set(classes)
    if len(distinct) >= 2:
        multi.append((tid, classes, distinct))

print(f"Tablets with >= 2 distinct commodity classes: {len(multi)}")
print()

# Show the commodity token forms seen
print("Commodity token forms (top 40):")
for tok, n in all_commodity_tokens.most_common(40):
    print(f"  {tok!r:<20} {n}  -> {commodity_of(tok)}")
print()

# Show a few multi-commodity tablets in reading order
print("Sample multi-commodity tablets (commodity sequence, with repeats):")
for tid, classes, distinct in multi[:15]:
    print(f"  {tid:<12} ({len(distinct)} classes) seq={classes}")
print()

# Show raw transliteratedWords of one multi-commodity tablet
if multi:
    tid0 = multi[0][0]
    tw0 = data[tid0].get("transliteratedWords")
    print(f"Raw transliteratedWords of {tid0}:")
    for i, t in enumerate(tw0):
        marker = ""
        if isinstance(t, str):
            ts = t.strip()
            if ts == WORD_DIV:
                disp = "<WD>"
            elif ts == WORD_DIV2:
                disp = "<WD2>"
            elif ts == "\n":
                disp = "<NL>"
            elif DAMAGE in ts:
                disp = "<DMG>"
            else:
                disp = repr(ts)
            if commodity_of(ts):
                marker = f"  <-- COMMODITY {commodity_of(ts)}"
        else:
            disp = repr(t)
        print(f"   [{i:3}] {disp}{marker}")
