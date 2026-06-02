"""Probe: supports of the 'anonymous-census' KH VIR tablets (roundels vs tablets)."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

ids = ["HT68", "HT72", "HT100", "HT127b", "HT128b", "KH8", "KH19", "KH25",
       "KH26", "KHWc2004", "KHWc2029", "KHWc2030", "PH8a", "PH12a", "PEZb3",
       "KNZb56"]
for tid in ids:
    rec = INSCR.get(tid)
    if not isinstance(rec, dict):
        print(f"{tid}: NOT FOUND")
        continue
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or []) if str(t).strip()]
    print(f"{tid:12s} support={rec.get('support'):14s} ntok={len(tw):3d}  {tw[:12]}")
