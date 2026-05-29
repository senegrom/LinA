"""Probe: findspot / scribe / support coverage for HT and other tablet sites,
and basic content stats, to calibrate the R433 dossier-reconstruction graph."""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

print(f"total records: {len(data)}")

# field presence
keys = collections.Counter()
for rec in data.values():
    if isinstance(rec, dict):
        for k in rec:
            keys[k] += 1
print("\nfield presence:")
for k, n in keys.most_common():
    print(f"  {k:<24} {n}")

# per-site counts
site_ct = collections.Counter()
for rec in data.values():
    if isinstance(rec, dict):
        site_ct[(rec.get("site") or "").strip()] += 1
print("\nper-site counts:")
for s, n in site_ct.most_common(20):
    print(f"  {s!r:<24} {n}")

# HT focus: findspot, scribe, support coverage
ht = [rec for rec in data.values()
      if isinstance(rec, dict) and (rec.get("site") or "").strip() == "Haghia Triada"]
print(f"\nHT records: {len(ht)}")
fs = sum(1 for r in ht if (r.get("findspot") or "").strip())
sc = sum(1 for r in ht if (r.get("scribe") or "").strip())
print(f"  HT with findspot: {fs}  ({100*fs/len(ht):.1f}%)")
print(f"  HT with scribe  : {sc}  ({100*sc/len(ht):.1f}%)")

# distinct findspots at HT
fsc = collections.Counter((r.get("findspot") or "").strip() for r in ht)
print(f"\nHT distinct findspots (top 30): {len(fsc)} distinct")
for f, n in fsc.most_common(30):
    print(f"  {f!r:<40} {n}")

# distinct supports at HT
supc = collections.Counter((r.get("support") or "").strip() for r in ht)
print(f"\nHT supports: {len(supc)} distinct")
for f, n in supc.most_common(20):
    print(f"  {f!r:<30} {n}")

# sample HT record
print("\nsample HT records:")
shown = 0
for k, r in data.items():
    if isinstance(r, dict) and (r.get("site") or "").strip() == "Haghia Triada":
        print(f"  id={k}")
        for fld in ("name", "site", "findspot", "scribe", "support"):
            print(f"     {fld}: {r.get(fld)!r}")
        print(f"     transliteratedWords ({len(r.get('transliteratedWords') or [])}): "
              f"{(r.get('transliteratedWords') or [])[:30]}")
        shown += 1
        if shown >= 4:
            break

# Other tablet sites: findspot coverage
print("\nother tablet-site findspot coverage:")
for site in ("Zakros", "Khania", "Phaistos", "Malia", "Knossos", "Tylissos", "Gournia", "Petras", "Palaikastro"):
    recs = [rec for rec in data.values()
            if isinstance(rec, dict) and (rec.get("site") or "").strip() == site]
    if not recs:
        continue
    fs = sum(1 for r in recs if (r.get("findspot") or "").strip())
    sc = sum(1 for r in recs if (r.get("scribe") or "").strip())
    nfs = len(set((r.get("findspot") or "").strip() for r in recs if (r.get("findspot") or "").strip()))
    print(f"  {site:<14} N={len(recs):<5} findspot={fs:<5} ({100*fs/len(recs):.0f}%) "
          f"distinct_fs={nfs:<4} scribe={sc}")
