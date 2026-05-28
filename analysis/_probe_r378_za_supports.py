"""Probe Zakros supports: why does admin-only filter wipe out Zakros?"""
import json
import collections
from pathlib import Path

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

ADMIN_SUPPORTS = {
    "Tablet", "Roundel", "Nodule", "Sealing", "Inked inscription",
    "Lames (short thin tablet)", "3-sided bar", "4-sided bar", "Label",
}

for target_site in ["Zakros", "Khania", "Malia", "Haghia Triada"]:
    sup_counter = collections.Counter()
    n = 0
    for tid, rec in inscr.items():
        if not isinstance(rec, dict):
            continue
        site = (rec.get("site") or "").strip()
        if site != target_site:
            continue
        sup = (rec.get("support") or "").strip()
        sup_counter[sup] += 1
        n += 1
    print(f"\n--- {target_site} (n={n}) ---")
    for sup, c in sup_counter.most_common():
        admin_flag = "[ADMIN]" if sup in ADMIN_SUPPORTS else "       "
        print(f"  {admin_flag} {sup:<40} {c}")
    n_admin = sum(c for s, c in sup_counter.items() if s in ADMIN_SUPPORTS)
    print(f"  TOTAL admin: {n_admin}/{n}")
