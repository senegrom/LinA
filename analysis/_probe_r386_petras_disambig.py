"""Probe: distinguish Petras (MM IIB sealing hoard) vs Petsofas (peak sanctuary)
   and check for any other archaic-era inscriptions."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

# Check all 'PE' / 'PR' / 'PRA' / 'PETS' tid prefixes
print("ALL tid that start with PE / PR / PRA / PETS:")
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    if isinstance(tid, str) and (tid.startswith("PE") or tid.startswith("PR") or tid.startswith("PRA") or tid.startswith("PETS")):
        site = rec.get("site", "")
        sup = rec.get("support", "")
        ctx = rec.get("context", "")
        twl = rec.get("transliteratedWords", [])
        print(f"  {tid:12s}  site={site:18s}  sup={sup:18s}  context={ctx:8s}  N_tokens={len(twl)}")

print()
print("CONTEXT-FIELD VALUES across whole corpus:")
import collections
ctx_count = collections.Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    ctx_count[(rec.get("context") or "").strip()] += 1
for c, n in sorted(ctx_count.items(), key=lambda kv: -kv[1])[:30]:
    print(f"  {n:5d}  context={c!r}")
