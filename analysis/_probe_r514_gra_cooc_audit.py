"""R514 audit: the GRA secondary-basket co-occurrence (p=0.012) and support
(p=0.032) partitions came out significant on small N.  Inspect WHICH tablets
drive them and whether one adjunct/one tablet dominates -- decide if it's a
robust SUB-KIND/DEST signal or a small-N artefact.  Also the VIN site p=0.036."""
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
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
BRACKET_RE = re.compile(r"[\[\]\(\)'\"]")
COMMODITY = {"GRA": "grain", "OLE": "oil", "OLIV": "olive", "VIN": "wine",
             "NI": "fig", "CYP": "aromatic", "VIR": "personnel", "MUL": "personnel"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def clean(p):
    return BRACKET_RE.sub("", p).strip()


def base_adjuncts(tok, base):
    for chunk in norm_sub(tok).split("-"):
        if "+" not in chunk:
            continue
        parts = [clean(p) for p in chunk.split("+")]
        if parts and parts[0] == base:
            return [a if a else "?" for a in parts[1:]]
    return None


def base_of(tok):
    n = clean(norm_sub(tok).split("+")[0].split("-")[0])
    return COMMODITY.get(n)


def support_class(rec):
    sup = (rec.get("support") or "").strip().lower()
    if any(k in sup for k in ("tablet", "nodule", "roundel", "sealing", "label",
                              "bar", "lames", "medallion")):
        return "admin"
    return "cult/other"


data = json.loads(DATA.read_text(encoding="utf-8"))

# Per GRA-adjunct (testable set), list tablet, support, secondary-basket members
print("=== GRA testable adjuncts: per-tablet secondary basket + support ===")
TEST = {"GRA+PA", "GRA+KU", "GRA+QE"}  # the qN>=3 set used in the categorical N=34
rows = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
    tab = set(c for t in toks if (c := base_of(t)))
    for tok in toks:
        adjs = base_adjuncts(tok, "GRA")
        if adjs is None:
            continue
        adj = "GRA+" + "+".join(adjs)
        if adj not in TEST:
            continue
        sec = tab & {"fig", "oil", "wine", "aromatic"}
        rows.append((adj, tid[:10], support_class(rec),
                     "SEC:" + ",".join(sorted(sec)) if sec else "nosec",
                     "VIR" if "personnel" in tab else "-"))
for adj in sorted(TEST):
    sub = [r for r in rows if r[0] == adj]
    sec_n = sum(1 for r in sub if r[3].startswith("SEC"))
    cult_n = sum(1 for r in sub if r[2] == "cult/other")
    print(f"\n{adj}: {len(sub)} entries, sec={sec_n}, cult/other={cult_n}")
    for r in sub:
        print(f"    {r[1]:<11} {r[2]:<11} {r[3]:<22} {r[4]}")

# VIN adjunct sites
print("\n=== VIN adjuncts: per-entry site ===")
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip()[:8]
    toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
    for tok in toks:
        adjs = base_adjuncts(tok, "VIN")
        if adjs is None:
            continue
        print(f"    VIN+{'+'.join(adjs):<6} site={site} tid={tid[:10]}")
