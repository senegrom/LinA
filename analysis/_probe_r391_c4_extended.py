"""Get all inscriptions sharing any C4 token (broader set)."""
import json
import sys
from collections import defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

# C4 cluster tokens (core)
C4_TOKENS = {
    "DU-RE-ZA-SE",
    "KU-RA",
    "RU-MA-TA",
    "PA-JA-RE",
    "SA-MA",
    "MA-ZA",
    "MA-KI-DE-TE",
    "A-MI-TA",
    "RA₂-RO-RE",
    "*131B",
}

# Also include extended (high-lift)
C4_EXTRA = {
    "MI",          # but ubiquitous - skip
    "U",           # skip - too ubiquitous
    "U-*49",
}

with open(INSCR_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

# For each C4 token, list site/support distribution
print("=" * 70)
print("PER-TOKEN SITE/SUPPORT DISTRIBUTION")
print("=" * 70)
for t in sorted(C4_TOKENS | C4_EXTRA):
    sites = []
    sups = []
    tids = []
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        if t in (str(w).strip() for w in tw):
            sites.append((rec.get("site") or "?"))
            sups.append((rec.get("support") or "?"))
            tids.append(tid)
    print(f"\n{t}:  n={len(tids)}")
    from collections import Counter
    print(f"  sites: {dict(Counter(sites))}")
    print(f"  supports: {dict(Counter(sups))}")
    print(f"  tids: {tids}")
