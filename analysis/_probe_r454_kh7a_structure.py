"""Probe: inspect KH7a and the raw token stream of candidate named-ration tablets."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

for tid in ["KH7a", "KH7b", "KH7", "KH8", "KH9", "KH10", "KH11", "KH88"]:
    rec = INSCR.get(tid)
    if not isinstance(rec, dict):
        print(f"{tid}: NOT FOUND")
        continue
    print("=" * 70)
    print(f"{tid}  site={rec.get('site')!r} scribe={rec.get('scribe')!r} "
          f"support={rec.get('support')!r}")
    print(f"  name={rec.get('name')!r} findspot={rec.get('findspot')!r}")
    tw = rec.get("transliteratedWords") or []
    print(f"  transliteratedWords ({len(tw)}):")
    print("   ", tw)
    print()

# Show the available keys on a sample record
print("=" * 70)
print("Sample record keys:")
sample = next(r for r in INSCR.values() if isinstance(r, dict))
print(sorted(sample.keys()))
