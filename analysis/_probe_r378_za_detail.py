"""Probe Zakros logogram-by-support breakdown."""
import json
import collections
from pathlib import Path

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

TARGETS = ["GRA", "VIN", "OLIV", "*22F", "OLE", "VIR", "CYP", "NI"]

for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    if site != "Zakros":
        continue
    sup = (rec.get("support") or "").strip()
    tw = rec.get("transliteratedWords") or []
    bases = set()
    for t in tw:
        t = str(t).strip()
        if not t:
            continue
        base = t.split("+")[0]
        bases.add(base)
    found = [b for b in TARGETS if b in bases]
    if found:
        print(f"  {tid:<10} [{sup:<20}] {found}")
