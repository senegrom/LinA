"""R470 probe 2: catch commodity-sign VARIANTS the base-split misses, esp.
VINb / VINa (KH5 had 'VINb+WI'), OLIVa/b, GRAa/b, and any 'AROM'/'CROC'/'FAR'
type signs. We look at the leading-letters of tablet tokens to be thorough.
"""
from __future__ import annotations
import collections, json, re, sys
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
raw = json.loads((ROOT / "data/lineara.xyz/inscriptions.json").read_text(encoding="utf-8"))
TABLET_SUPPORTS = {"Tablet", "Lames (short thin tablet)"}

# Stems that denote known commodity ideograms (incl. case/letter variants).
STEMS = ["GRA", "OLE", "OLIV", "VIN", "NI", "FIC", "FIG", "CYP", "AROM", "CROC",
         "VIR", "MUL", "HIDE", "TELA", "LANA", "FAR", "BOS", "OVIS", "CAP",
         "SUS", "EQU", "*30", "*16", "*21", "*22", "*23", "AES", "AUR", "VAS"]

hits = collections.defaultdict(collections.Counter)
for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    if str(rec.get("support") or "").strip() not in TABLET_SUPPORTS:
        continue
    for tok in rec.get("transliteratedWords") or []:
        if not isinstance(tok, str):
            continue
        t = tok.strip()
        for stem in STEMS:
            if t.startswith(stem):
                hits[stem][t] += 1
                break

for stem in STEMS:
    if hits[stem]:
        print(f"=== tokens starting '{stem}' on tablets ===")
        for t, n in hits[stem].most_common():
            print(f"   {n:>4}  {t!r}")
        print()
