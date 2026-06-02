"""Probe: inspect inscription record structure + find the targets' raw records."""
import json
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
d = json.loads(DATA.read_text(encoding="utf-8"))
ks = list(d.keys())
print("N =", len(d))
e = d[ks[0]]
print("KEYS:", list(e.keys()))
print()
# dump a few full records
for k in ks[:3]:
    print("===", k, "===")
    for kk, vv in d[k].items():
        s = repr(vv)
        if len(s) > 200:
            s = s[:200] + "..."
        print(f"  {kk}: {s}")
    print()

# field presence stats
field_present = Counter()
support_ct = Counter()
site_ct = Counter()
for e in d.values():
    if not isinstance(e, dict):
        continue
    for kk, vv in e.items():
        if vv not in (None, "", []):
            field_present[kk] += 1
    support_ct[(e.get("support") or "").strip()] += 1
    site_ct[(e.get("site") or "").strip()] += 1

print("FIELD PRESENCE (non-empty):")
for kk, c in field_present.most_common():
    print(f"  {kk:<24} {c}")
print()
print("SUPPORTS:", support_ct.most_common(20))
print()
print("SITES:", site_ct.most_common(25))
