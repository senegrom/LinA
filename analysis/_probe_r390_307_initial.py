"""Initial probe: collect every *307 attestation with site/support and full token list."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)


def tokens_of(rec):
    return [str(t) for t in (rec.get("transliteratedWords") or [])]


# Full *307 inventory
star307_inscr = []
star307_forms = Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = tokens_of(rec)
    hits = [t.strip() for t in tw if "*307" in t]
    if hits:
        site = rec.get("site") or ""
        sup = rec.get("support") or ""
        scribe = rec.get("scribe") or ""
        star307_inscr.append((tid, site, sup, scribe, hits, tw))
        for h in hits:
            star307_forms[h] += 1

print(f"Inscriptions with *307: {len(star307_inscr)}")
print(f"Total *307 token attestations: {sum(star307_forms.values())}")
print()
print("All distinct *307 token-forms:")
for tok, cnt in star307_forms.most_common():
    print(f"  {cnt:3d}  {tok!r}")

print()
print("Per-inscription detail:")
for tid, site, sup, scribe, hits, tw in star307_inscr:
    print(f"  {tid:14s} site={site!r:20s} sup={sup!r:18s} scribe={scribe!r}")
    print(f"     *307 forms: {hits}")
    print(f"     full toks : {tw}")
    print()
