"""R439 probe: inspect *301 attestation shapes for the homophony test."""
import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
data = json.loads(DATA.read_text(encoding="utf-8"))

print("total inscriptions:", len(data))
sample = next(iter(data.values()))
print("keys:", list(sample.keys()))

# every token (whole token) that contains *301, and the support/site
tokforms = Counter()
supports = Counter()
sites = Counter()
n_inscr = 0
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    hits = [str(t).strip() for t in tw if "*301" in str(t)]
    if not hits:
        continue
    n_inscr += 1
    for h in hits:
        tokforms[h] += 1
    supports[(rec.get("support") or "").strip()] += 1
    sites[(rec.get("site") or "").strip()] += 1

print("\ninscriptions with *301:", n_inscr)
print("\nall distinct *301 token-forms (count):")
for t, c in tokforms.most_common():
    print(f"  {c:5d}  {t!r}")
print("\nsupport distribution (per inscription):")
for s, c in supports.most_common():
    print(f"  {c:5d}  {s!r}")
print("\nsite distribution (per inscription):")
for s, c in sites.most_common():
    print(f"  {c:5d}  {s!r}")
