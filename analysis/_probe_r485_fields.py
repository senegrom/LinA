"""Probe: confirm inscriptions.json fields + admin-tablet counts for R485."""
from __future__ import annotations
import json, sys
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.loads(open(DATA, encoding="utf-8").read())
print("type:", type(raw), "len:", len(raw))
# raw[0] should KeyError per task; confirm dict semantics
keys = list(raw.keys())[:5]
print("first 5 ids:", keys)
rec = raw[keys[0]]
print("record keys:", sorted(rec.keys()))
print("sample support:", rec.get("support"))
print("sample site:", rec.get("site"))
tw = rec.get("transliteratedWords")
print("transliteratedWords type:", type(tw), "len:", len(tw) if tw else None)
print("sample tw (first 30):", tw[:30] if tw else None)

# support distribution
sup = Counter((r.get("support") or "(none)") for r in raw.values() if isinstance(r, dict))
print("\nsupport classes:")
for s, c in sup.most_common(25):
    print(f"  {c:5d}  {s}")

# admin filter (reuse R478 def)
ADMIN_PREFIXES = ("HT", "KH", "ZA", "KN", "PH", "PE", "SY", "ARKH", "MA", "GO",
                  "PK", "TY", "PS", "WY", "KE")
def is_admin(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()
            or "Lames" in sup):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

n_admin = sum(1 for tid, r in raw.items() if isinstance(r, dict) and is_admin(tid, r))
print("\nR478 is_admin count:", n_admin)

# Tablet-only admin (the ACCOUNT spine) -- likely the population for entry-template
def is_tablet_admin(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "bar" in sup.lower() or "Lames" in sup):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)
n_tab = sum(1 for tid, r in raw.items() if isinstance(r, dict) and is_tablet_admin(tid, r))
print("tablet/bar/lames admin count:", n_tab)
