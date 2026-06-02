"""Probe: characterise the ACCOUNT-tablet population for R485 predictive tasks.

Reuse the R478 segmentation + token typing and R476 genre classifier (imported
read-only) to count: per-tablet entry counts, multi-slot entries (the order
task population), KU-RO presence, genre distribution. This informs the
TRAIN/TEST split design and which prediction tasks are feasible.
"""
from __future__ import annotations
import json, sys, importlib.util
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = "E:/OneDrive/Coding/LinA"
DATA = ROOT + "/data/lineara.xyz/inscriptions.json"

# import r478 module for build_entries / tok_type / is_admin / classify_genre
def load(modpath, name):
    spec = importlib.util.spec_from_file_location(name, modpath)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

r478 = load(ROOT + "/analysis/r478_admin_entry_template.py", "r478mod")

raw = json.loads(open(DATA, encoding="utf-8").read())

# Account-only admin filter (Tablet/bar/Lames) -- multi-entry documents
def is_account(tid, rec):
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "bar" in sup.lower() or "Lames" in sup):
        return False
    return any(tid.upper().startswith(p) for p in r478.ADMIN_PREFIXES)

tablets = []
for tid, rec in raw.items():
    if not isinstance(rec, dict) or not is_account(tid, rec):
        continue
    tw = rec.get("transliteratedWords") or []
    ents = r478.build_entries(tid, tw)
    if not ents:
        continue
    genre = r478.classify_genre(ents)
    for e in ents:
        e.genre = genre
        if "COM" not in e.slots and "PN" in e.slots and "NUM" in e.slots:
            e.hoisted_com = r478.section_header_commodity(ents, ents.index(e))
    tablets.append({"tid": tid, "genre": genre, "ents": ents,
                    "has_kuro": any("TOTAL" in e.slots for e in ents),
                    "site": (rec.get("site") or "")})

print("ACCOUNT tablets with >=1 entry:", len(tablets))
print("genre distribution:", Counter(t["genre"] for t in tablets).most_common())
print("KU-RO/TOTAL present:", sum(t["has_kuro"] for t in tablets), "/", len(tablets))

# entry-level stats
all_content = []
for t in tablets:
    for e in t["ents"]:
        if "TOTAL" not in e.slots:
            all_content.append(e)
print("\ntotal content entries:", len(all_content))

# multi-slot entries (the ORDER task population): >=2 distinct ordering slots
def order_slots(e, hoist):
    seq = r478.hoisted_slot_seq(e) if hoist else r478.raw_slot_seq(e)
    return seq
multi_raw = [e for e in all_content if not e.damaged and len(set(order_slots(e, False))) >= 2]
multi_hoist = [e for e in all_content if not e.damaged and len(set(order_slots(e, True))) >= 2]
print("multi-slot entries (RAW, undamaged):", len(multi_raw))
print("multi-slot entries (HOIST, undamaged):", len(multi_hoist))

# slot-set signature -> how many distinct CONTENT-sets, and order variety per set
from collections import defaultdict
setcount = Counter()
order_per_set = defaultdict(Counter)
for e in multi_raw:
    seq = tuple(order_slots(e, False))
    s = frozenset(seq)
    setcount[s] += 1
    order_per_set[s][seq] += 1
print("\nRAW: distinct slot-content SETS among multi-slot entries:", len(setcount))
for s, c in setcount.most_common(12):
    orders = order_per_set[s]
    print(f"  set={sorted(s)} N={c}  orders={dict(orders)}")

# tablets with >=2 multi-slot entries (needed if we split BY TABLET and still
# want order pairs in test)
def n_multi(t):
    return sum(1 for e in t["ents"] if "TOTAL" not in e.slots and not e.damaged
               and len(set(order_slots(e, False))) >= 2)
tmulti = [t for t in tablets if n_multi(t) >= 1]
print("\ntablets with >=1 RAW multi-slot entry:", len(tmulti))
print("distribution of #multi-slot entries per tablet:",
      Counter(n_multi(t) for t in tablets).most_common(15))

# total-position task: tablets with a TOTAL and >=3 lines
tk = [t for t in tablets if t["has_kuro"] and len(t["ents"]) >= 3]
print("\ntablets w/ TOTAL and >=3 entries (total-position task):", len(tk))

# KU-RO prediction features: how separable? quick look
print("\nKU-RO presence by genre:")
g_kuro = defaultdict(lambda: [0,0])
for t in tablets:
    g_kuro[t["genre"]][0] += int(t["has_kuro"])
    g_kuro[t["genre"]][1] += 1
for g, (k, n) in sorted(g_kuro.items(), key=lambda x:-x[1][1]):
    print(f"  {g:<12} {k}/{n} = {100*k/n:.0f}%")
