"""R399 probe: enumerate the early sub-corpus."""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)


def collect(filter_fn):
    out = []
    for tid, rec in inscr.items():
        if not isinstance(rec, dict):
            continue
        if filter_fn(tid, rec):
            out.append((tid, rec))
    return out


# Early-context filter
EARLY_TAGS = {"MMI", "MMIA", "MMIB", "MMII", "MMIIA", "MMIIB",
              "MMIII", "MMIIIA", "MMIIIB"}

ctx_early = collect(lambda tid, rec: (rec.get("context") or "").strip() in EARLY_TAGS)
print(f"By context (MM* tag): {len(ctx_early)} records")

by_site = collections.Counter()
by_ctx = collections.Counter()
for tid, rec in ctx_early:
    by_site[rec.get("site", "")] += 1
    by_ctx[rec.get("context", "")] += 1
print("\nDistribution across sites:")
for s, n in by_site.most_common():
    print(f"   {n:3d}  {s}")
print("\nDistribution across contexts:")
for c, n in by_ctx.most_common():
    print(f"   {n:3d}  {c}")

# Petras records
petras = collect(lambda tid, rec: rec.get("site") == "Petras")
print(f"\nPetras records: {len(petras)}")
for tid, rec in petras:
    ctx = rec.get("context", "") or "(blank)"
    sup = rec.get("support", "") or "(blank)"
    findspot = (rec.get("findspot") or "")[:80]
    print(f"   {tid:12s}  ctx={ctx:6s}  sup={sup:30s}  fs={findspot}")

# Phaistos breakdown - what contexts?
phaistos = collect(lambda tid, rec: rec.get("site") == "Phaistos")
ctx_ph = collections.Counter()
for tid, rec in phaistos:
    ctx_ph[(rec.get("context") or "").strip() or "(blank)"] += 1
print(f"\nPhaistos records: {len(phaistos)}")
print("Phaistos by context:")
for c, n in ctx_ph.most_common():
    print(f"   {n:3d}  {c}")

# Knossos by context
knossos = collect(lambda tid, rec: rec.get("site") == "Knossos")
ctx_kn = collections.Counter()
for tid, rec in knossos:
    ctx_kn[(rec.get("context") or "").strip() or "(blank)"] += 1
print(f"\nKnossos records: {len(knossos)}")
print("Knossos by context:")
for c, n in ctx_kn.most_common():
    print(f"   {n:3d}  {c}")

# Quartier Mu Mallia? Check findspot for Q.M.
qm_records = collect(lambda tid, rec: "Quartier Mu" in (rec.get("findspot") or "")
                     or "Q.M." in (rec.get("findspot") or "")
                     or "Quartier Mu" in (rec.get("name") or ""))
print(f"\nQuartier Mu candidate records: {len(qm_records)}")
for tid, rec in qm_records:
    print(f"   {tid}  site={rec.get('site')}  ctx={rec.get('context')}  fs={(rec.get('findspot') or '')[:80]}")

# Malia records (site = "Malia")
malia = collect(lambda tid, rec: rec.get("site") == "Malia")
print(f"\nMalia records: {len(malia)}")
for tid, rec in malia:
    ctx = rec.get("context") or "(blank)"
    sup = rec.get("support") or "(blank)"
    fs = (rec.get("findspot") or "")[:60]
    print(f"   {tid:14s}  ctx={ctx:6s}  sup={sup:30s}  fs={fs}")

# Arkhalkhori?
arkh = collect(lambda tid, rec: rec.get("site") == "Arkhalkhori")
print(f"\nArkhalkhori records: {len(arkh)}")
for tid, rec in arkh:
    ctx = rec.get("context") or "(blank)"
    sup = rec.get("support") or "(blank)"
    fs = (rec.get("findspot") or "")[:60]
    print(f"   {tid:14s}  ctx={ctx:6s}  sup={sup:30s}  fs={fs}")
