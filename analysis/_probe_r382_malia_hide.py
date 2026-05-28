"""Probe: list all Malia inscriptions and identify HIDE-carrying ones."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

malia = [(tid, rec) for tid, rec in inscr.items()
         if isinstance(rec, dict) and (rec.get("site") or "").strip() == "Malia"]

print(f"Total Malia inscriptions: {len(malia)}")
print()

# Look for HIDE in transliteratedWords
hide_inscriptions = []
for tid, rec in malia:
    tw = rec.get("transliteratedWords") or []
    tw_str = [str(t).strip() for t in tw]
    if any("HIDE" in t for t in tw_str):
        hide_inscriptions.append((tid, rec))

print(f"Malia HIDE inscriptions: {len(hide_inscriptions)}")
print()

for tid, rec in malia:
    tw = rec.get("transliteratedWords") or []
    sup = rec.get("support", "")
    ctx = rec.get("context", "")
    findspot = rec.get("findspot", "")
    tw_str = " | ".join(str(t).strip() for t in tw if str(t).strip())
    has_hide = "[HIDE]" if any("HIDE" in str(t) for t in tw) else ""
    print(f"  {tid:<8} [{sup:<25}] ctx={ctx:<10} {has_hide}")
    print(f"      findspot: {findspot}")
    print(f"      tw: {tw_str}")
    print()
