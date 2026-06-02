"""Probe: OLE-subtype quantities/sites, OLIV total, aromatic co-occ, dossier."""
import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0 / 3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1.0 / 6,
    "¹⁄₇": 1.0 / 7, "¹⁄₈": 0.125, "¹⁄₁₆": 1.0 / 16,
    "²⁄₃": 2.0 / 3, "²⁄₅": 0.4, "³⁄₄": 0.75, "³⁄₈": 0.375, "³⁄₅": 0.6,
    "⁴⁄₅": 0.8, "⁵⁄₈": 0.625, "≈ ¹⁄₄": 0.25, "≈ ¹⁄₆": 1.0 / 6, ".3": 0.3,
}
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}


def is_int_token(s):
    return bool(NUM_RE.match(s.strip()))


def read_run(tw, start):
    val = 0.0; has = False; i = start; n = len(tw)
    while i < n and isinstance(tw[i], str) and tw[i].strip() in (WORD_DIV, WORD_DIV2):
        i += 1
    while i < n:
        t = tw[i].strip() if isinstance(tw[i], str) else ""
        if t in (WORD_DIV, WORD_DIV2):
            i += 1; continue
        if t == "\n" or DAMAGE in t:
            break
        if is_int_token(t):
            val += int(t); has = True; i += 1; continue
        if t in FRAC:
            val += FRAC[t]; has = True; i += 1; continue
        break
    return val if has else None


def is_aromatic(tok):
    t = "".join(SUB.get(c, c) for c in tok)
    if re.match(r"^(CYP|AROM|CROC)(\+|$)", t):
        return True
    if "KA-NA-KO" in t:
        return True
    if t.startswith("KU-PA3") or t.startswith("KU-PA-RI"):
        return True
    return False


# OLE-subtype rollup: adjunct -> qty, n, sites
sub_qty = collections.defaultdict(float)
sub_n = collections.Counter()
sub_sites = collections.defaultdict(collections.Counter)
ole_total = 0.0
ole_n = 0
ole_site_qty = collections.defaultdict(float)
oliv_total = 0.0
oliv_n = 0
oliv_site_qty = collections.defaultdict(float)

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "")[:12]
    tw = rec.get("transliteratedWords") or []
    for j, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if "OLIV" in ts:
            q = read_run(tw, j + 1)
            if q is not None:
                oliv_total += q; oliv_n += 1; oliv_site_qty[site] += q
        elif "OLE" in ts:
            q = read_run(tw, j + 1)
            if q is not None:
                ole_total += q; ole_n += 1; ole_site_qty[site] += q
            # adjunct
            norm = "".join(SUB.get(c, c) for c in ts)
            if "+" in norm:
                adjs = norm.split("+")[1:]
                for a in adjs:
                    a = a.split("-")[0].strip()
                    sub_qty[a] += (q or 0.0); sub_n[a] += 1
                    sub_sites[a][site] += 1
            else:
                sub_qty["(bare)"] += (q or 0.0); sub_n["(bare)"] += 1
                sub_sites["(bare)"][site] += 1

print("OLE total recorded units:", round(ole_total, 2), " entries:", ole_n)
print("OLE per site:", {k: round(v, 1) for k, v in sorted(ole_site_qty.items(), key=lambda x: -x[1])})
print()
print("OLIV total recorded units:", round(oliv_total, 2), " entries:", oliv_n)
print("OLIV per site:", {k: round(v, 1) for k, v in sorted(oliv_site_qty.items(), key=lambda x: -x[1])})
print()
print("=== OLE-subtype (adjunct) economic structure ===")
print(f"{'adj':<8}{'qty':>10}{'n':>5}{'mean':>8}   sites")
for a in sorted(sub_qty, key=lambda x: -sub_qty[x]):
    n = sub_n[a]
    sites = dict(sub_sites[a].most_common(4))
    print(f"{a:<8}{sub_qty[a]:>10.2f}{n:>5}{(sub_qty[a]/n if n else 0):>8.1f}   {sites}")
print()

# aromatic co-occurrence with OLE
ole_tablets = set()
arom_tablets = set()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    toks = [t.strip() for t in tw if isinstance(t, str)]
    if any("OLE" in t and "OLIV" not in t for t in toks):
        ole_tablets.add(tid)
    if any(is_aromatic(t) for t in toks):
        arom_tablets.add(tid)
print("OLE tablets:", len(ole_tablets), " aromatic tablets:", len(arom_tablets),
      " BOTH:", sorted(ole_tablets & arom_tablets))
print()

# A-RE-PA search
arepa = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        if isinstance(t, str) and ("A-RE-PA" in t.upper() or t.strip().upper().startswith("A-RE-PA")):
            arepa[t.strip()] += 1
print("A-RE-PA tokens:", dict(arepa) or "NONE")
print()

# dossier: OLE-bearing tablets by findspot + scribe
fs_ct = collections.Counter()
sc_ct = collections.Counter()
for tid in ole_tablets:
    rec = data[tid]
    fs_ct[(rec.get("findspot") or "").strip() or "(none)"] += 1
    sc_ct[(rec.get("scribe") or "").strip() or "(none)"] += 1
print("OLE tablets by findspot:")
for fs, n in fs_ct.most_common():
    print(f"   {fs:<28}{n}")
print("OLE tablets by scribe:")
for sc, n in sc_ct.most_common(12):
    print(f"   {sc:<20}{n}")
