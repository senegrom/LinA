"""Probe: inspect the grain-dossier core tablets + QE-RA2 variants + GRA+KU-NI-SU lines."""
import collections
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    data = json.load(f)

WORD_DIV = "\U00010101"

def show(tid):
    rec = data.get(tid)
    if not rec:
        print(f"  {tid}: NOT FOUND")
        return
    tw = rec.get("transliteratedWords") or []
    site = rec.get("site")
    sup = rec.get("support")
    fs = rec.get("findspot")
    sc = rec.get("scribe")
    print(f"--- {tid}  site={site} support={sup} findspot={fs!r} scribe={sc!r} ---")
    # render lines
    line, lines = [], []
    for t in tw:
        if t == "\n":
            lines.append(line); line = []
        elif t == WORD_DIV:
            line.append("|")
        else:
            line.append(t)
    if line:
        lines.append(line)
    for i, ln in enumerate(lines):
        print(f"   L{i}: {' '.join(ln)}")
    print()

CORE = ["HT86a", "HT86b", "HT95a", "HT95b", "HT10a", "HT2", "HT120", "HT106",
        "HT94b", "HT123+124a", "HT102", "HT43", "HT8a", "HT108"]
for t in CORE:
    show(t)

# Search QE-RA2 / QE-RA spellings
print("=" * 60)
print("Search for QE-RA / QE-RA2 / QERA token variants")
print("=" * 60)
ct = collections.Counter()
tabs = collections.defaultdict(set)
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in rec.get("transliteratedWords") or []:
        if isinstance(t, str) and ("QE-RA" in t or "QERA" in t or t.startswith("QE-")):
            ct[t.strip()] += 1
            tabs[t.strip()].add(tid)
for t, n in ct.most_common(40):
    print(f"  {t!r:20} {n}  {sorted(tabs[t])[:8]}")
