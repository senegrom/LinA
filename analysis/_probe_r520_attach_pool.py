"""R520 probe -- the EXACT name-heads-commodity attachment, per document:
what commodities are actually HEADED-BY-A-NAME on each tablet (vs merely present
on the tablet)?  This is the pool a permuted name should inherit for the tight
PN+commodity null.  Also counts how many name-doc edges have a headed commodity
at all."""
from __future__ import annotations

import collections
import sys

sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r520_cross_document_linkage as R  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

tabs_named = R.tabs_named

# per-document: the multiset of commodities HEADED by a name (from allocs),
# vs the set of commodities merely PRESENT (comm_set).
doc_headed = {}
doc_present = {}
n_alloc_with_comm = 0
n_alloc_total = 0
for t in tabs_named:
    headed = [a.comm for a in t.allocs if a.comm is not None]
    doc_headed[t.tid] = headed
    doc_present[t.tid] = sorted(c for c in t.comm_set if c is not None)
    n_alloc_total += len(t.allocs)
    n_alloc_with_comm += len(headed)

print(f"total name-allocations (name occurrences on tablets): {n_alloc_total}")
print(f"... with a headed commodity                          : {n_alloc_with_comm}"
      f" ({100*n_alloc_with_comm/n_alloc_total:.0f}%)")
print()
# distribution of #headed commodities per doc
hc = collections.Counter(len(v) for v in doc_headed.values())
print(f"#headed-commodities per name-bearing doc: {dict(sorted(hc.items()))}")
print()
# show docs where present-set is much bigger than headed (the inflation source)
print("docs where many commodities are PRESENT but few are name-HEADED")
print("(these inflate the doc-inherited PN+commodity test):")
gap = []
for t in tabs_named:
    np_ = len(doc_present[t.tid])
    nh = len(set(doc_headed[t.tid]))
    if np_ >= 2 and np_ - nh >= 2:
        gap.append((t.tid, np_, nh, doc_present[t.tid], sorted(set(doc_headed[t.tid]))))
gap.sort(key=lambda x: -(x[1]-x[2]))
for tid, np_, nh, pres, head in gap[:15]:
    print(f"   {tid:12s} present={np_} headed={nh}  present={pres} headed={head}")
print()
# the tight exact-attachment cross-doc match: same name HEADS same commodity on
# >=2 docs.
bykey = collections.defaultdict(set)
for t in tabs_named:
    for a in t.allocs:
        if a.comm is not None:
            bykey[(a.name, a.comm)].add(t.tid)
tight = [(nm, c, sorted(ds)) for (nm, c), ds in bykey.items() if len(ds) >= 2]
print(f"TIGHT exact-attachment cross-doc PN+commodity matches "
      f"(same name heads same good on >=2 docs): {len(tight)} (name,comm) keys")
for nm, c, ds in sorted(tight, key=lambda x: -len(x[2])):
    print(f"   {nm:16s} {c:6s} {ds}")
pair_tight = sum(len(ds)*(len(ds)-1)//2 for (nm, c), ds in bykey.items() if len(ds) >= 2)
print(f"=> tight cross-doc PAIR count: {pair_tight}")
