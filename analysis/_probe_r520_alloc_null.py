"""R520 probe -- design the EXACT-ATTACHMENT allocation null.

Unit = a name-allocation slot (doc, headed-commodity).  Observed: each slot is
filled by a specific NAME.  Null: permute which name fills which slot, holding
(a) each name's #allocation-slots fixed and (b) each slot's (doc, commodity)
fixed.  Statistic = sum over (name,commodity) of C(#distinct docs, 2): does a
name attach to the same commodity across docs more than chance?  This removes
the 'every name on a multi-name tablet inherits every headed commodity' leak."""
from __future__ import annotations

import collections
import itertools
import random
import sys

sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r520_cross_document_linkage as R  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

tabs_named = R.tabs_named

# build allocation slots that HAVE a headed commodity
slots = []           # (doc, commodity)
slot_names = []      # the name filling that slot (parallel list)
for t in tabs_named:
    for a in t.allocs:
        if a.comm is not None:
            slots.append((t.tid, a.comm))
            slot_names.append(a.name)

n_slots = len(slots)
print(f"name-allocation slots WITH a headed commodity: {n_slots}")
name_slotcount = collections.Counter(slot_names)
print(f"distinct names filling commodity slots: {len(name_slotcount)}")


def stat_exact(names_for_slots):
    """sum over (name,commodity) of C(#distinct docs,2)."""
    bykey = collections.defaultdict(set)
    for nm, (doc, comm) in zip(names_for_slots, slots):
        bykey[(nm, comm)].add(doc)
    tot = 0
    for ds in bykey.values():
        d = len(ds)
        if d >= 2:
            tot += d * (d - 1) // 2
    return tot


OBS = stat_exact(slot_names)
print(f"OBSERVED exact-attachment cross-doc PN+commodity pairs: {OBS}")

# permutation null: shuffle the name labels across slots (preserves each name's
# slot-count exactly because we permute the multiset of name labels)
B = 5000
labels = list(slot_names)
null = []
rng = random.Random(520123)
for b in range(B):
    rng.shuffle(labels)
    null.append(stat_exact(labels))
import statistics
mu = statistics.mean(null)
sd = statistics.pstdev(null)
z = (OBS - mu) / sd if sd else float("nan")
p = (sum(1 for v in null if v >= OBS) + 1) / (B + 1)
print(f"null: mean={mu:.2f} sd={sd:.2f} range=[{min(null)},{max(null)}]")
print(f"z={z:.2f}  p(obs>=null)={p:.4f}")
print()
# NOTE: pure label-shuffle does NOT preserve which doc a name sits on; it only
# preserves slot-counts.  A name could be assigned two slots on the SAME doc.
# That's acceptable for the commodity-association question (it can only DEFLATE
# cross-doc pairs slightly).  Report the exact matches too.
byk = collections.defaultdict(set)
for nm, (doc, comm) in zip(slot_names, slots):
    byk[(nm, comm)].add(doc)
print("exact cross-doc (name,commodity) matches (#docs>=2):")
for (nm, comm), ds in sorted(byk.items(), key=lambda kv: -len(kv[1])):
    if len(ds) >= 2:
        print(f"   {nm:16s} {comm:6s} {sorted(ds)}")
