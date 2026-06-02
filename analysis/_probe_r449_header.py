"""Probe: header-vs-body structure on multi-commodity tablets.

How is the first commodity positioned? Is there a "header" line (line 1, before
the body)? Look at several multi-commodity tablets with line structure.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
data = json.loads(DATA.read_text(encoding="utf-8"))

WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
DAMAGE = "\U0001076b"

BASE_CLASS = {
    "GRA": "GRA", "OLE": "OLE", "OLIV": "OLIV", "VIN": "VIN",
    "NI": "FIG", "FIC": "FIG",
    "VIR": "VIR", "MUL": "VIR",
    "CYP": "CYP", "AROM": "AROM", "CROC": "AROM",
    "HIDE": "HIDE", "TELA": "TELA", "TEL": "TELA", "*164": "TELA",
    "LANA": "TELA", "MA-RU": "TELA",
    "*21F": "LIVESTOCK", "*21M": "LIVESTOCK", "*22F": "LIVESTOCK",
    "*22M": "LIVESTOCK", "*23M": "LIVESTOCK", "*23F": "LIVESTOCK",
    "BOS": "LIVESTOCK", "OVIS": "LIVESTOCK", "CAP": "LIVESTOCK",
    "CAPm": "LIVESTOCK", "CAPf": "LIVESTOCK", "SUS": "LIVESTOCK", "EQU": "LIVESTOCK",
    "*304": "*30x", "*305": "*30x", "*306": "*30x", "*307": "*30x", "*308": "*30x",
}


def commodity_of(tok: str):
    return BASE_CLASS.get(tok.split("+")[0])


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if not isinstance(t, str):
            continue
        if t.strip() == "\n":
            if cur:
                lines.append(cur)
                cur = []
        elif t.strip() in (WORD_DIV, WORD_DIV2, ""):
            continue
        else:
            cur.append(t.strip())
    if cur:
        lines.append(cur)
    return lines


# How many multi-commodity tablets have a recognisable line structure (>1 line)?
n_multiline = 0
n_oneline = 0
examples = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    classes = [commodity_of(t.strip()) for t in tw
               if isinstance(t, str) and commodity_of(t.strip())]
    if len(set(classes)) < 2:
        continue
    lines = split_lines(tw)
    if len(lines) > 1:
        n_multiline += 1
    else:
        n_oneline += 1
    if len(examples) < 8:
        examples.append((tid, lines))

print(f"Multi-commodity tablets: multiline={n_multiline}, single-line={n_oneline}")
print()

for tid, lines in examples:
    print(f"=== {tid} ({len(lines)} lines) ===")
    for li, ln in enumerate(lines):
        comms = [commodity_of(t) for t in ln if commodity_of(t)]
        flag = f"  commodities={comms}" if comms else ""
        # truncate token display
        disp = " ".join(ln[:10]) + (" ..." if len(ln) > 10 else "")
        print(f"   L{li}: {disp}{flag}")
    print()
