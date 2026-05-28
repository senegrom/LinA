"""Probe site labels and structure for R378."""
import json
import collections
from pathlib import Path

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

print(f"Total inscriptions: {len(inscr)}")

site_counter = collections.Counter()
sup_counter = collections.Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    sup = (rec.get("support") or "").strip()
    site_counter[site or "(blank)"] += 1
    sup_counter[sup or "(blank)"] += 1

print("\nTop sites:")
for site, c in site_counter.most_common(30):
    print(f"  {site:<40} {c}")

print("\nSupports:")
for sup, c in sup_counter.most_common(20):
    print(f"  {sup:<40} {c}")

# Show first record keys
first = list(inscr.items())[0]
print(f"\nFirst record id: {first[0]}")
print(f"Keys: {list(first[1].keys())}")
print(f"transliteratedWords sample: {first[1].get('transliteratedWords', [])[:20]}")
print(f"site: {first[1].get('site')}")
print(f"support: {first[1].get('support')}")
