"""Probe: confirm newline segmentation (without .strip bug) and look at
header (line 0) vs body commodity for multi-commodity multiline tablets.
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

# Count newlines correctly (NO strip)
nl_total = 0
tablets_with_nl = 0
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    nls = sum(1 for t in tw if t == "\n")
    nl_total += nls
    if nls:
        tablets_with_nl += 1
print(f"Newline tokens (no strip): {nl_total} across {tablets_with_nl} tablets")
print()

BASE_CLASS = {
    "GRA": "GRA", "OLE": "OLE", "OLIV": "OLIV", "VIN": "VIN",
    "NI": "FIG", "FIC": "FIG", "VIR": "VIR", "MUL": "VIR",
    "CYP": "CYP", "AROM": "AROM", "CROC": "AROM",
    "HIDE": "HIDE", "TELA": "TELA", "TEL": "TELA", "*164": "TELA",
    "LANA": "TELA", "MA-RU": "TELA",
    "*21F": "LIVESTOCK", "*21M": "LIVESTOCK", "*22F": "LIVESTOCK",
    "*22M": "LIVESTOCK", "*23M": "LIVESTOCK", "*23F": "LIVESTOCK",
    "BOS": "LIVESTOCK", "OVIS": "LIVESTOCK", "CAP": "LIVESTOCK",
    "CAPm": "LIVESTOCK", "CAPf": "LIVESTOCK", "SUS": "LIVESTOCK", "EQU": "LIVESTOCK",
    "*304": "*30x", "*305": "*30x", "*306": "*30x", "*307": "*30x", "*308": "*30x",
}


def commodity_of(tok):
    return BASE_CLASS.get(tok.split("+")[0])


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if not isinstance(t, str):
            continue
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        elif t in (WORD_DIV, WORD_DIV2) or t.strip() == "":
            continue
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


# multiline multi-commodity tablets
nmulti_line = 0
nmulti_total = 0
line_counts = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    classes = [commodity_of(t) for t in tw if isinstance(t, str) and commodity_of(t)]
    if len(set(classes)) < 2:
        continue
    nmulti_total += 1
    lines = split_lines(tw)
    line_counts[len(lines)] += 1
    if len(lines) > 1:
        nmulti_line += 1

print(f"Multi-commodity tablets: {nmulti_total}, multiline: {nmulti_line}")
print("Line-count distribution:", dict(sorted(line_counts.items())))
print()

# Show first commodity per line for a few examples; commodity-per-line
for tid in ("HT14", "HT28a", "HT21", "HT44a", "HT100", "HT116a"):
    rec = data.get(tid)
    if not rec:
        continue
    tw = rec.get("transliteratedWords") or []
    lines = split_lines(tw)
    print(f"=== {tid} ({len(lines)} lines) ===")
    for li, ln in enumerate(lines):
        comms = [commodity_of(t) for t in ln if commodity_of(t)]
        disp = " ".join(ln[:8]) + (" ..." if len(ln) > 8 else "")
        print(f"   L{li}: {disp}    -> {comms}")
    print()
