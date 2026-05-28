"""Probe what HIDE looks like in the corpus and where it appears (esp. non-Malia)."""
import json
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

# Count HIDE-containing tokens across the whole corpus
hide_by_site = collections.Counter()
hide_token_forms = collections.Counter()
hide_records = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()
    sup = (rec.get("support") or "").strip()
    ctx = (rec.get("context") or "").strip()
    findspot = (rec.get("findspot") or "").strip()
    tw = rec.get("transliteratedWords") or []
    has_hide = False
    forms_here = []
    for t in tw:
        if isinstance(t, str) and "HIDE" in t:
            has_hide = True
            forms_here.append(t)
            hide_token_forms[t] += 1
    if has_hide:
        hide_by_site[site] += 1
        hide_records.append((tid, site, sup, ctx, findspot, tw, forms_here))

print(f"Total inscriptions with HIDE: {sum(hide_by_site.values())}")
print()
print("HIDE inscriptions by site:")
for site, c in hide_by_site.most_common():
    print(f"  {site:<30} {c}")
print()
print(f"Distinct HIDE token forms: {len(hide_token_forms)}")
for form, c in hide_token_forms.most_common(30):
    print(f"  {form:<40} {c}")
print()
print("=" * 60)
print("All HIDE-bearing inscriptions outside Malia:")
non_malia = [r for r in hide_records if r[1] != "Malia"]
for tid, site, sup, ctx, findspot, tw, forms in non_malia[:30]:
    tw_str = " | ".join(str(t).strip() for t in tw if str(t).strip())
    print(f"  {tid:<10} [{site:<20}] [{sup:<25}] ctx={ctx:<10}")
    print(f"     tw: {tw_str}")
