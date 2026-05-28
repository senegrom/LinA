"""Probe: what's in the MMII context records (truly archaic stratum)?"""
import json
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

mmii = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    ctx = (rec.get("context") or "").strip()
    if ctx in ("MMII", "MMIIB", "MMIIIA", "MMIIIB", "MMIII"):
        mmii.append((tid, rec, ctx))

print(f"MMII* TOTAL: {len(mmii)}")
print()
site_ct = collections.Counter()
for tid, rec, ctx in mmii:
    site = (rec.get("site") or "").strip()
    sup = (rec.get("support") or "").strip()
    site_ct[(ctx, site, sup)] += 1
    twl = rec.get("transliteratedWords", [])
    print(f"  {tid:14s}  ctx={ctx:8s}  site={site:18s}  sup={sup:18s}  N={len(twl)}")
print()
print("SUMMARY (ctx, site, support):")
for k, n in sorted(site_ct.items(), key=lambda kv: -kv[1]):
    print(f"  {n:3d}  {k}")
