"""R375 probe: inspect inscription JSON structure and NI attestations."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

print(f"Total inscriptions: {len(inscr)}")
ks = list(inscr.keys())
print(f"First key: {ks[0]}")
sample = inscr[ks[0]]
print(f"Sample keys: {list(sample.keys())}")
print()
print("Sample record:")
for k, v in sample.items():
    s = str(v)
    if len(s) > 100:
        s = s[:100] + "..."
    print(f"  {k} = {s}")

print()
print("=" * 60)
print("Scan for inscriptions containing NI as a token (raw)")
print("=" * 60)

ni_count = 0
ni_inscr = 0
sample_ni = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    norm = [str(w).strip() for w in tw]
    has_ni = False
    for t in norm:
        # Look for NI anywhere: as standalone or as part of hyphenated
        if t == "NI" or t.startswith("NI-") or t.endswith("-NI") or "-NI-" in t:
            ni_count += 1
            has_ni = True
    if has_ni:
        ni_inscr += 1
        if len(sample_ni) < 8:
            sample_ni.append((tid, rec.get("support"), rec.get("site"), norm))

print(f"NI-containing token positions: {ni_count}")
print(f"NI-containing inscriptions: {ni_inscr}")
print()
print("Sample inscriptions with NI:")
for tid, sup, site, norm in sample_ni:
    print(f"  {tid}  sup={sup}  site={site}")
    print(f"    tokens={norm}")
