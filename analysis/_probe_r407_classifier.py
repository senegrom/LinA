"""R407 probe: classifier for *306 (admin / cult / other) + position + numeral adj."""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

WS = {"", "\n", "𐄁", "—"}
NUM_RE = re.compile(r"^\d+$")


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    if s in {"𐝇𐝉", "𐝆𐝁", "𐝍"}:  # fraction signs (Linear A range)
        return True
    return False


inscriptions_with_306 = []
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t) for t in (rec.get("transliteratedWords") or [])]
    hits = [t.strip() for t in tw if "*306" in t]
    if not hits:
        continue
    inscriptions_with_306.append((tid, rec, hits, tw))

# Position within inscription
print("Position WITHIN INSCRIPTION analysis")
print("-" * 80)
ip_counter = collections.Counter()
for tid, rec, hits, tw in inscriptions_with_306:
    cleaned = [t.strip() for t in tw if t.strip() not in WS]
    n_real = len(cleaned)
    if n_real == 0:
        continue
    for j, t in enumerate(cleaned):
        if "*306" not in t:
            continue
        if j == 0:
            region = "INITIAL"
        elif j == n_real - 1:
            region = "FINAL"
        else:
            region = "MEDIAL"
        ip_counter[region] += 1
        nxt = cleaned[j + 1] if j + 1 < n_real else ""
        prv = cleaned[j - 1] if j - 1 >= 0 else ""
        print(f"  {tid:14s} pos={j:>2d}/{n_real-1:<2d} {region:8s}  prev={prv!r:24s}  this={t!r:24s}  next={nxt!r}")

print()
print(f"INITIAL: {ip_counter['INITIAL']}  MEDIAL: {ip_counter['MEDIAL']}  FINAL: {ip_counter['FINAL']}")
print(f"Total positions counted: {sum(ip_counter.values())}")
print()

# Numeral adjacency
print("Numeral adjacency")
print("-" * 80)
adj_num = 0
no_adj_num = 0
for tid, rec, hits, tw in inscriptions_with_306:
    cleaned = [t.strip() for t in tw if t.strip() not in WS]
    n_real = len(cleaned)
    for j, t in enumerate(cleaned):
        if "*306" not in t:
            continue
        nxt = cleaned[j + 1] if j + 1 < n_real else ""
        if is_numeral(nxt):
            adj_num += 1
        else:
            no_adj_num += 1
print(f"  *306 + numeral: {adj_num}")
print(f"  *306 + NON-numeral: {no_adj_num}")
print()

# Admin/cult split
print("Admin / cult classification")
print("-" * 80)
admin_inscr = []
cult_inscr = []
other_inscr = []

LIB_MARKERS = ("JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "JA-DI-KI-TE", "JA-SA-U-NA-KA-NA-SI",
               "U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE", "A-TA-I-*301-WA-",
               "JA-TA-I-*301-U-JA", "A-DI-KI-TE")

for tid, rec, hits, tw in inscriptions_with_306:
    sup = (rec.get("support") or "").strip()
    sup_lo = sup.lower()
    site = (rec.get("site") or "")
    ctx = (rec.get("context") or "")
    cleaned = [t.strip() for t in tw if t.strip() not in WS]
    cult_hits = [t for t in cleaned for m in LIB_MARKERS if m in t]
    is_cult_support = ("stone" in sup_lo) or ("vessel" in sup_lo) or ("dedic" in sup_lo) or ("inked" in sup_lo) or ("ladle" in sup_lo) or ("table" in sup_lo and "offering" in sup_lo) or ("votive" in sup_lo)
    is_admin = ("tablet" in sup_lo) or ("nodule" in sup_lo) or ("roundel" in sup_lo) or ("sealing" in sup_lo) or ("label" in sup_lo)
    cat = "?"
    if is_admin and not cult_hits:
        cat = "ADMIN"
        admin_inscr.append((tid, site, sup, ctx, hits, cleaned))
    elif is_cult_support:
        cat = "CULT" if cult_hits or "Zc" in tid or "Za" in tid else "BOUNDARY"
        if cat == "CULT":
            cult_inscr.append((tid, site, sup, ctx, hits, cleaned, cult_hits))
        else:
            other_inscr.append((tid, site, sup, ctx, hits, cleaned))
    else:
        cat = "OTHER"
        other_inscr.append((tid, site, sup, ctx, hits, cleaned))
    print(f"  {tid:14s} [{cat:8s}] sup={sup:20s} site={site:18s} ctx={ctx:8s}")

print()
print(f"ADMIN:    {len(admin_inscr)}")
print(f"CULT:     {len(cult_inscr)}")
print(f"OTHER:    {len(other_inscr)}")

# Logogram co-occurrence
ADMIN_LOGOS = ["VIR", "OLE", "GRA", "OLIV", "VIN", "CYP", "FIC", "NI",
               "JE", "KU-RO", "KI-RO", "TO-SO", "AROM"]
print()
print("Admin logogram co-occurrence")
print("-" * 80)
logo_count = collections.Counter()
for tid, rec, hits, tw in inscriptions_with_306:
    cleaned = [t.strip() for t in tw if t.strip() not in WS]
    seen = set()
    for t in cleaned:
        for lg in ADMIN_LOGOS:
            if lg in t and lg not in seen:
                logo_count[lg] += 1
                seen.add(lg)
for lg, c in logo_count.most_common():
    print(f"  {c:3d}  {lg}")
