"""Probe data shape for R382: inspect one inscription record and Malia HIDE inscriptions."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

print(f"Total: {len(inscr)}")
k = list(inscr.keys())[0]
print(f"First key: {k!r}")
print(json.dumps(inscr[k], indent=2, ensure_ascii=False)[:2000])
print()
print("=" * 60)
print("Field keys union:")
field_keys = set()
for tid, rec in list(inscr.items())[:100]:
    if isinstance(rec, dict):
        field_keys.update(rec.keys())
print(field_keys)
print()
print("=" * 60)
print("Malia inscriptions:")
malia = [(tid, rec) for tid, rec in inscr.items()
         if isinstance(rec, dict) and (rec.get("site") or "").strip() == "Malia"]
print(f"Total Malia: {len(malia)}")
for tid, rec in malia[:5]:
    print(f"  {tid}: site={rec.get('site')!r}  support={rec.get('support')!r}")
    print(f"    tw: {rec.get('transliteratedWords')}")
    print(f"    text: {rec.get('text', '')[:100] if rec.get('text') else 'none'}")
    print()
