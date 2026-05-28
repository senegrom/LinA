"""Probe: corpus-wide `scribe` field shape for R420 stylometry.

Reports:
 - total records, how many have a non-empty `scribe`
 - distinct raw scribe strings + counts
 - which sites carry attributed scribes
 - support-type distribution among attributed records
 - a few sample records (keys + scribe + site + support)
Stdlib only, Python 3.14.  No PYTHONIOENCODING.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")

with open(DATA, "r", encoding="utf-8") as f:
    corpus = json.load(f)

print(f"total records: {len(corpus)}")

n_attr = 0
scribe_counts = Counter()
site_attr = Counter()
support_attr = Counter()
site_for_scribe = defaultdict(Counter)
fields_seen = Counter()
samples = []

for k, rec in corpus.items():
    if not isinstance(rec, dict):
        continue
    for fld in rec.keys():
        fields_seen[fld] += 1
    sc = rec.get("scribe")
    sc = (sc or "").strip() if isinstance(sc, str) else ""
    if sc:
        n_attr += 1
        scribe_counts[sc] += 1
        site = (rec.get("site") or "").strip() or "(no site)"
        sup = (rec.get("support") or "").strip() or "(no support)"
        site_attr[site] += 1
        support_attr[sup] += 1
        site_for_scribe[sc][site] += 1
        if len(samples) < 8:
            samples.append((k, sc, site, sup))

print(f"records with non-empty scribe: {n_attr}  ({100*n_attr/len(corpus):.1f}%)")
print(f"distinct raw scribe strings: {len(scribe_counts)}")
print()
print("ALL fields seen (field -> #records):")
for fld, c in fields_seen.most_common():
    print(f"  {fld:<24} {c}")
print()
print("TOP 40 scribe strings (raw):")
for sc, c in scribe_counts.most_common(40):
    sites = ",".join(f"{s}:{n}" for s, n in site_for_scribe[sc].most_common())
    print(f"  {c:>4}  {sc!r:<32} sites=[{sites}]")
print()
print("Scribe strings that look like typos / odd prefixes (no standard site code):")
KNOWN_PREFIX = ("HT", "KH", "ZA", "PH", "KN", "PK", "MA", "GO", "PE", "TY", "ARKH")
for sc, c in scribe_counts.most_common():
    if not any(sc.startswith(p) for p in KNOWN_PREFIX) and "Scribe" in sc:
        print(f"  {c:>4}  {sc!r}")
print()
print("Attributed records by SITE:")
for s, c in site_attr.most_common():
    print(f"  {c:>4}  {s}")
print()
print("Attributed records by SUPPORT:")
for s, c in support_attr.most_common():
    print(f"  {c:>4}  {s}")
print()
print("Sample attributed records:")
for k, sc, site, sup in samples:
    rec = corpus[k]
    tw = rec.get("transliteratedWords") or []
    print(f"  {k}: scribe={sc!r} site={site!r} support={sup!r}")
    print(f"     transliteratedWords[:12]={tw[:12]}")
