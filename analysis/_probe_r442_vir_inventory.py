"""Probe: enumerate all VIR-bearing and MUL-bearing tokens in the corpus.

Inspect token forms, counts, sites, scribes, and immediate neighbours so the
main R442 script can be built on verified data shapes.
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

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

WS = {"", "\n", "𐄁", "—", "\U00010101", "\U0001076b"}


def toks(rec):
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() not in WS]


# Find every token that contains the substring 'VIR' or 'MUL'
vir_forms = collections.Counter()
mul_forms = collections.Counter()
vir_sites = collections.defaultdict(collections.Counter)
mul_sites = collections.defaultdict(collections.Counter)

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip() or "(none)"
    for t in toks(rec):
        if "VIR" in t:
            vir_forms[t] += 1
            vir_sites[t][site] += 1
        if "MUL" in t:
            mul_forms[t] += 1
            mul_sites[t][site] += 1

print("=== VIR-BEARING TOKEN FORMS (substring 'VIR') ===")
print(f"distinct forms: {len(vir_forms)}, total attestations: {sum(vir_forms.values())}")
for t, n in vir_forms.most_common():
    sites = ",".join(f"{s}:{c}" for s, c in vir_sites[t].most_common(4))
    print(f"  {t!r:30s} n={n:3d}  {sites}")

print()
print("=== MUL-BEARING TOKEN FORMS (substring 'MUL') ===")
print(f"distinct forms: {len(mul_forms)}, total attestations: {sum(mul_forms.values())}")
for t, n in mul_forms.most_common():
    sites = ",".join(f"{s}:{c}" for s, c in mul_sites[t].most_common(4))
    print(f"  {t!r:30s} n={n:3d}  {sites}")

# Also check for other person-like logograms / candidate female signs
print()
print("=== OTHER candidate person/female logograms (GAL, *21, etc.) ===")
cand = ["GAL", "*21", "*22", "*23", "*24", "*25", "*28", "MUL", "REC"]
for c in cand:
    cforms = collections.Counter()
    for tid, rec in INSCR.items():
        if not isinstance(rec, dict):
            continue
        for t in toks(rec):
            base = t.split("+")[0].split("-")[0]
            if t == c or base == c or t.startswith(c):
                cforms[t] += 1
    if cforms:
        print(f"  --- containing/starting {c!r} ---")
        for t, n in cforms.most_common(12):
            print(f"      {t!r:24s} n={n}")
