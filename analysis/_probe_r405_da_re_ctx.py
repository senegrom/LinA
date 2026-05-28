"""Probe DA-RE context: full sequence on each tablet, immediate adjacency."""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(INSCR, "r", encoding="utf-8") as f:
    data = json.load(f)

target_tids = ['HT7a', 'HT10a', 'HT10b', 'HT85a', 'HT122b', 'PK3', 'KH104']
for tid in target_tids:
    rec = data.get(tid)
    if not rec:
        print(f"--- {tid}: NOT FOUND ---")
        continue
    print(f"--- {tid} ---")
    print(f"  site: {rec.get('site', '')}")
    print(f"  support: {rec.get('support', '')}")
    print(f"  findspot: {rec.get('findspot', '')}")
    tw = rec.get('transliteratedWords') or []
    print(f"  transliteratedWords ({len(tw)}):")
    for i, w in enumerate(tw):
        marker = ' <-- DA-RE' if str(w).strip() == 'DA-RE' else ''
        print(f"    [{i:3}] {str(w)!r}{marker}")
    print()
