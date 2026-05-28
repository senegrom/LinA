"""R407 probe: *306 paired with *301, *307 and other signs."""
from __future__ import annotations

import collections
import json
from pathlib import Path
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

# All inscriptions containing *306 AND *301
both_306_301 = []
both_306_307 = []
both_306_VIR = []
both_306_TA_JE = []

# All cult markers
LIB_MARKERS = ("JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "JA-DI-KI-TE", "JA-SA-U-NA-KA-NA-SI",
               "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE", "A-TA-I-*301-WA-",
               "JA-TA-I-*301-U-JA", "A-DI-KI-TE", "I-DA-MA-", "PI-PI-TU-")

for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    if not any("*306" in str(t) for t in tw):
        continue
    site = rec.get("site") or ""
    sup = rec.get("support") or ""
    ctx = rec.get("context") or ""
    has301 = any("*301" in str(t) for t in tw)
    has307 = any("*307" in str(t) for t in tw)
    has_vir = any("VIR" in str(t) for t in tw)
    has_taje = any("TA-JE" in str(t) for t in tw)
    cult_markers = [t for t in tw for m in LIB_MARKERS if m in str(t)]
    if has301:
        both_306_301.append((tid, site, sup, ctx, [str(t) for t in tw]))
    if has307:
        both_306_307.append((tid, site, sup, ctx, [str(t) for t in tw]))
    if has_vir:
        both_306_VIR.append((tid, site, sup, ctx, [str(t) for t in tw]))
    if has_taje:
        both_306_TA_JE.append((tid, site, sup, ctx, [str(t) for t in tw]))

print(f"*306 + *301 co-occur in: {len(both_306_301)} inscriptions")
for tid, site, sup, ctx, tw in both_306_301:
    cleaned = [t.strip() for t in tw if t.strip() and t.strip() not in {"𐄁", "—", "\n"}]
    print(f"  {tid:14s} {site:18s} {sup:18s} {ctx:10s}")
    print(f"     tokens: {cleaned}")
print()

print(f"*306 + *307 co-occur in: {len(both_306_307)} inscriptions")
for tid, site, sup, ctx, tw in both_306_307:
    cleaned = [t.strip() for t in tw if t.strip() and t.strip() not in {"𐄁", "—", "\n"}]
    print(f"  {tid:14s} {site:18s} {sup:18s} {ctx:10s}")
    print(f"     tokens: {cleaned}")
print()

print(f"*306 + VIR co-occur in: {len(both_306_VIR)} inscriptions")
for tid, site, sup, ctx, tw in both_306_VIR:
    cleaned = [t.strip() for t in tw if t.strip() and t.strip() not in {"𐄁", "—", "\n"}]
    print(f"  {tid:14s} {site:18s} {sup:18s} {ctx:10s}")
    print(f"     tokens: {cleaned}")
print()

print(f"*306 + TA-JE co-occur in: {len(both_306_TA_JE)} inscriptions")
for tid, site, sup, ctx, tw in both_306_TA_JE:
    cleaned = [t.strip() for t in tw if t.strip() and t.strip() not in {"𐄁", "—", "\n"}]
    print(f"  {tid:14s} {site:18s} {sup:18s} {ctx:10s}")
    print(f"     tokens: {cleaned}")
