"""Probe inscriptions.json structure for R456 closing-formula work."""
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    data = json.load(f)

print("N records:", len(data))
# fields
sample = next(iter(data.values()))
print("sample keys:", list(sample.keys()))
print()

# damage marker U+1076B
DAMAGE = "\U0001076b"
n_dmg = sum(1 for v in data.values()
            if any(DAMAGE in str(t) for t in (v.get("transliteratedWords") or [])))
print("records containing U+1076B:", n_dmg)
print()

# show a few admin tablets w/ KU-RO and a few cult inscriptions
shown_admin = 0
shown_cult = 0
for k, v in data.items():
    tw = v.get("transliteratedWords") or []
    sup = (v.get("support") or "").strip()
    site = (v.get("site") or "").strip()
    if "KU-RO" in tw and shown_admin < 3:
        print(f"ADMIN {k} site={site} support={sup}")
        print("  ", tw)
        print()
        shown_admin += 1
    if "SI-RU-TE" in tw and shown_cult < 3:
        print(f"CULT  {k} site={site} support={sup}")
        print("  ", tw)
        print()
        shown_cult += 1
    if shown_admin >= 3 and shown_cult >= 3:
        break

# support-class distribution (raw)
sup_dist = Counter((v.get("support") or "?").strip() for v in data.values())
print("Support raw (top 30):")
for s, c in sup_dist.most_common(30):
    print(f"  {c:>5}  {s!r}")
