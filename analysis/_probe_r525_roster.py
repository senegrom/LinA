"""Probe: how many multi-tablet (recurring) PNs exist, and how many tablet-PAIRS
share >=2 of them (needed for the roster-order rank-correlation test in R525)?
Reuse R478's segmentation + PN tagging conceptually (inline minimal version)."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
       "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
def norm(t): return "".join(SUB.get(c, c) for c in t)

AB_SYLL = {
    "A","E","I","O","U","DA","DE","DI","DO","DU","JA","JE","JU","JO","JI",
    "KA","KE","KI","KO","KU","MA","ME","MI","MO","MU","NA","NE","NI","NO","NU",
    "PA","PE","PI","PO","PU","QA","QE","QI","QO","RA","RE","RI","RO","RU",
    "SA","SE","SI","SO","SU","TA","TE","TI","TO","TU","WA","WE","WI","WO",
    "ZA","ZE","ZO","ZU","RA2","RA3","PA3","PU2","TA2","QA2","A2","AI","AU",
}
CHANCERY = {"KU-RO","KI-RO","SA-RA2","PO-TO-KU-RO","KU-RO-TU","TO-SO"}
KNOWN_NON_PN = {"PA-I-TO","KU-NI-SU","PA-I-TO-NA","DA-RE","SA-RU","A-DU","DA-ME",
                "PA-TA-NE","SI-KA","DA-KA","I-RA2","MA-DI","TA-I-AROM","PA-DE",
                "TU-RU-NU-SE-ME","WA-JA-PI"}
COMMODITY_HEADS = {"GRA","OLE","OLIV","VIN","FIC","CYP","VIR","MUL","CAP","CAPm",
    "BOS","BOSm","OVIS","OVISm","SUS","SUSm","TELA","TEL","HIDE","LANA","AROM",
    "CROC","FAR","NI","FIG","EQU","VAS"}

def is_pn(tok):
    t = norm(tok).strip()
    if not t or t in CHANCERY or t in KNOWN_NON_PN:
        return False
    if "+" in t or "*" in t:
        return False
    if re.split(r"[\-+]", t)[0] in COMMODITY_HEADS:
        return False
    units = t.split("-")
    if len(units) < 2:
        return False
    return all(u in AB_SYLL for u in units)

ADMIN_PREFIXES = ("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY",
                  "PS","WY","KE")
def is_admin(tid, rec):
    sup = rec.get("support") or ""
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()
            or "Lames" in sup):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

# For each admin tablet, the ORDERED list of PN tokens (first-occurrence order).
tablet_pn_order = {}
for tid, rec in data.items():
    if not isinstance(rec, dict) or not is_admin(tid, rec):
        continue
    tw = rec.get("transliteratedWords") or []
    seen = []
    for t in tw:
        if not isinstance(t, str):
            continue
        if is_pn(t):
            nt = norm(t).strip()
            if nt not in seen:
                seen.append(nt)
    if seen:
        tablet_pn_order[tid] = seen

# PN -> set of tablets
pn_tablets = defaultdict(set)
for tid, pns in tablet_pn_order.items():
    for p in pns:
        pn_tablets[p].add(tid)

recurring = {p: ts for p, ts in pn_tablets.items() if len(ts) >= 2}
print(f"admin tablets with >=1 PN: {len(tablet_pn_order)}")
print(f"distinct PN tokens: {len(pn_tablets)}")
print(f"recurring PNs (>=2 tablets): {len(recurring)}")
print(f"recurring PNs (>=3 tablets): {sum(1 for ts in recurring.values() if len(ts)>=3)}")

# tablet PAIRS sharing >=2 recurring PNs (candidate for rank-correlation)
rec_set = set(recurring)
shared = Counter()
pair_shared_pns = defaultdict(list)
tids = sorted(tablet_pn_order)
for a, b in combinations(tids, 2):
    sa = set(tablet_pn_order[a]) & rec_set
    sb = set(tablet_pn_order[b]) & rec_set
    common = sa & sb
    if len(common) >= 2:
        shared[(a, b)] = len(common)
        pair_shared_pns[(a, b)] = sorted(common)

print(f"\ntablet-pairs sharing >=2 recurring PNs: {len(shared)}")
print("top pairs by #shared PNs:")
for (a, b), n in shared.most_common(25):
    print(f"  {a:8s} {b:8s}  shared={n}  {pair_shared_pns[(a,b)]}")

# distribution of #shared
dist = Counter(shared.values())
print("\n#shared-PN distribution over qualifying pairs:")
for k in sorted(dist, reverse=True):
    print(f"  {k} shared: {dist[k]} pairs")
