"""Probe: inspect data structure + find all *324 attestations and *324-DI-RA."""
from __future__ import annotations
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

print(f"n inscriptions: {len(INSCR)}")
# sample one record
k0 = next(iter(INSCR))
print("sample key:", repr(k0))
print("sample record keys:", list(INSCR[k0].keys()))
import pprint
pprint.pprint(INSCR[k0])
print("=" * 70)

# find all records containing *324 anywhere in transliteratedWords
hits = []
for k, e in INSCR.items():
    tw = e.get("transliteratedWords") or []
    joined = "|".join(str(t) for t in tw)
    if "*324" in joined:
        hits.append((k, e))

print(f"records containing '*324' token-substring: {len(hits)}")
for k, e in hits:
    tw = e.get("transliteratedWords") or []
    print("-" * 60)
    print("ID:", repr(k))
    print("  site:", e.get("site"), "| support:", e.get("support"))
    # print the token stream
    print("  tokens:", tw)
