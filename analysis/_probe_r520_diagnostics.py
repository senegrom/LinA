"""R520 diagnostics -- scrutinise (a) the cross-site direction (obs 21% vs null
58%: names are MORE site-faithful than chance, not 'at chance'); (b) whether the
PN+commodity signal is driven by a few large tablets or by GRA-ubiquity; (c) the
per-name commodity-coherence detail so the bottom line is grounded.
Stdlib only.  Python 3.14."""
from __future__ import annotations

import collections
import itertools
import json
import sys
from pathlib import Path

# reuse the main module's extraction by importing it
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r520_cross_document_linkage as R  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

tabs_named = R.tabs_named
name_docs = R.name_docs
name_df = R.name_df
name_doc_site = R.name_doc_site
name_comm_docs = R.name_comm_docs

print("=== (a) CROSS-SITE DIRECTION ===")
print(f"observed cross-site repeated names: {R.OBS_XSITE_NAMES}/{len(R.repeated_names)}"
      f" = {100*R.FRAC_XSITE:.0f}%")
print(f"null mean cross-site: {sum(R.null_xsite)/len(R.null_xsite):.1f}"
      f" (= {100*sum(R.null_xsite)/len(R.null_xsite)/len(R.repeated_names):.0f}% of 63)")
print("INTERPRETATION: observed << null => names are MORE site-FAITHFUL than a")
print("site-blind reshuffle would give.  R471's '~35% cross by chance' was an")
print("observational fraction; here the degree-preserving (site-blind) null puts")
print("the chance fraction at ~58%, so the OBSERVED 21% is a site-CLUSTERING")
print("signal (names stay in their archive), the opposite of 'at chance'.")
print()
# which repeated names actually cross sites?
xs = [(nm, sorted(name_doc_site[nm]), sorted(name_docs[nm]))
      for nm in R.repeated_names if len(name_doc_site[nm]) >= 2]
print(f"the {len(xs)} repeated names that DO cross sites:")
for nm, sites, docs in sorted(xs, key=lambda x: -len(x[2])):
    print(f"   {nm:16s} sites={sites} docs={docs}")
print()

print("=== (b) IS PN+commodity DRIVEN BY A FEW BIG TABLETS / GRA-UBIQUITY? ===")
# per (name, commodity) document pairs, list the top contributors
bykey = collections.defaultdict(set)
for t in tabs_named:
    for a in t.allocs:
        if a.comm is not None:
            bykey[(a.name, a.comm)].add(t.tid)
pairs = []
for (nm, comm), ds in bykey.items():
    d = len(ds)
    if d >= 2:
        pairs.append((nm, comm, d, d*(d-1)//2, sorted(ds)))
pairs.sort(key=lambda x: -x[3])
print(f"top (name,commodity) cross-doc contributors (pair-count = C(#docs,2)):")
tot = 0
for nm, comm, d, pc, ds in pairs[:25]:
    tot += pc
    print(f"   {nm:16s} {comm:6s} #docs={d:2d} pairs={pc:3d}  {ds}")
print(f"sum of shown pairs: {tot} (observed PN+commodity total uses the doc-")
print(f"inherited model; this exact-attachment model is a cross-check).")
print()
# commodity breakdown of the matches: is it mostly GRA (ubiquitous) or spread?
comm_pairs = collections.Counter()
for nm, comm, d, pc, ds in pairs:
    comm_pairs[comm] += pc
print(f"PN+commodity pair-count by commodity: {dict(comm_pairs.most_common())}")
print()

print("=== (c) COMMODITY-COHERENCE per recurring name (exact attachment) ===")
print("for each name on >=2 docs, the commodities it heads and on how many docs:")
for nm in sorted(R.repeated_names, key=lambda n: -name_df[n])[:25]:
    cmap = name_comm_docs.get(nm, {})
    prof = {c: len(ds) for c, ds in cmap.items()}
    # is the name commodity-coherent (one dominant good) or mixed?
    print(f"   {nm:16s} df={name_df[nm]:2d}  comm-docs={dict(sorted(prof.items(), key=lambda kv:-kv[1]))}")
print()

print("=== (d) BRIDGE-NULL DIRECTION CHECK ===")
print(f"observed bridges={R.OBS_BRIDGES}, null mean={sum(R.null_bridges)/len(R.null_bridges):.1f}")
print(f"null range=[{min(R.null_bridges)},{max(R.null_bridges)}]")
print("z<0 means observed bridging is at-or-below chance: most 'bridges' are an")
print("automatic consequence of df + the fact that many tablets carry both an")
print("assessment good and a KI-RO/ration line, NOT a designed flow.")
