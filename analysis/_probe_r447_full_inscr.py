"""Probe: dump the FULL token sequence + metadata for every inscription that
carries a *313-graded VIR form, to reconstruct rosters and co-occurrence."""
from __future__ import annotations

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

TARGET = ["HT89", "HT100", "HT94a", "HT94b", "HT127a", "HT127b", "KH7a", "KH7b"]

# Also find any OTHER inscriptions in the same tablet (HT94, HT127, KH7).
print("=== Inscriptions whose id starts with HT94 / HT127 / KH7 / HT89 / HT100 ===")
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    if any(tid.startswith(p) for p in ("HT94", "HT127", "KH7", "HT89", "HT100")):
        print(f"  found id: {tid}")

print()
for tid in TARGET:
    rec = INSCR.get(tid)
    if not isinstance(rec, dict):
        print(f"\n### {tid}: NOT FOUND")
        continue
    print(f"\n{'='*70}")
    print(f"### {tid}")
    print(f"  site     : {rec.get('site')}")
    print(f"  support  : {rec.get('support')}")
    print(f"  scribe   : {rec.get('scribe')}")
    print(f"  findspot : {rec.get('findspot')}")
    print(f"  museum   : {rec.get('museum')}")
    toks = [str(t) for t in (rec.get('transliteratedWords') or [])]
    print(f"  tokens ({len(toks)}):")
    # print with line breaks shown
    line = []
    for t in toks:
        if t.strip() == "" and not line:
            continue
        line.append(repr(t.strip()))
    print("    " + " ".join(line))
    # also show keys available
    print(f"  keys: {list(rec.keys())}")
