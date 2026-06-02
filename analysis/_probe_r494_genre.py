#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R494 probe: confirm series<->support mapping, AR vs ARKH, doc-id prefixes."""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

def norm_scribe(s):
    s = (s or "").strip()
    if s == "H Wc Scribe 54":
        return "KH Wc Scribe 54"
    return s

# For each scribe, what supports / sites / doc-id prefixes does it touch?
rows = []
for docid, r in raw.items():
    if not isinstance(r, dict):
        continue
    sc = norm_scribe(r.get("scribe"))
    if not sc:
        continue
    rows.append((docid, sc, r.get("support") or "(none)", r.get("site") or "(none)"))

# series token of a scribe = the Wx series in the id (Wa/Wc/'' )
def series_of(sc):
    m = re.match(r"^[A-Za-z]+\s+(W[a-z])\s+Scribe", sc)
    if m:
        return m.group(1)
    return "(tablet/plain)"

# Cross-tab series x support
print("SERIES (from scribe-id) x SUPPORT (from record):")
ct = collections.defaultdict(collections.Counter)
for docid, sc, sup, site in rows:
    ct[series_of(sc)][sup] += 1
for ser in sorted(ct):
    print(f"  series {ser!r}:")
    for sup, c in ct[ser].most_common():
        print(f"      {sup!r:18s} {c}")

# AR vs ARKH: which sites?
print("\nAR* and ARKH* scribes -> sites + doc ids:")
for docid, sc, sup, site in rows:
    if sc.startswith("AR"):
        print(f"  {docid:14s} {sc!r:16s} site={site!r} support={sup!r}")

# Doc-id prefix vs scribe-prefix mismatch check (sanity)
print("\nDoc-id prefix (letters before first digit) for each scribe-prefix family:")
fam = collections.defaultdict(collections.Counter)
for docid, sc, sup, site in rows:
    scfam = sc.split("Scribe")[0].strip()
    m = re.match(r"^([A-Za-z]+)", docid)
    docpref = m.group(1) if m else "?"
    fam[scfam][docpref] += 1
for f in sorted(fam):
    print(f"  scribe-family {f!r:10s} -> doc-id prefixes {dict(fam[f])}")

# Series-level: roundel scribes (Wc) -- do they ever appear on Tablets?
print("\nGENRE PURITY of each scribe (support entropy):")
sc_sup = collections.defaultdict(collections.Counter)
for docid, sc, sup, site in rows:
    sc_sup[sc][sup] += 1
mixed = [(sc, dict(c)) for sc, c in sc_sup.items() if len(c) > 1]
print(f"  scribes touching >1 support type: {len(mixed)} of {len(sc_sup)}")
for sc, c in sorted(mixed):
    print(f"    {sc!r:20s} {c}")
