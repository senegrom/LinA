"""R514 probe: enumerate GRA / VIN / FIG(=NI) adjunct families with the proven
R465 ligature parsing, plus quantity/site/co-occurrence raw counts, BEFORE
writing the main test script.  Stdlib only.  Probe-only; not committed-grade."""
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
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")
BRACKET_RE = re.compile(r"[\[\]\(\)'\"]")

COMMODITY = {
    "GRA": "grain", "FAR": "grain", "HORD": "grain",
    "OLE": "oil", "OLEA": "oil",
    "OLIV": "olive", "OLIVb": "olive",
    "VIN": "wine", "VINb": "wine",
    "NI": "fig", "FIC": "fig", "FIG": "fig",
    "CYP": "aromatic", "AROM": "aromatic", "CROC": "aromatic",
    "VIR": "personnel", "MUL": "personnel",
    "HIDE": "hide",
    "TELA": "textile", "TEL": "textile", "LANA": "textile",
    "BOS": "livestock", "BOSm": "livestock", "BOSf": "livestock",
    "OVIS": "livestock", "SUS": "livestock", "CAP": "livestock", "EQU": "livestock",
    "VAS": "vessel",
}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def clean_part(p):
    return BRACKET_RE.sub("", p).strip()


def base_adjuncts(tok, base):
    """R465: '+' = ligature; only a `base`-headed '+' segment yields adjuncts."""
    norm = norm_sub(tok)
    for chunk in norm.split("-"):
        if "+" not in chunk:
            continue
        parts = [clean_part(p) for p in chunk.split("+")]
        if parts and parts[0] == base:
            return [a if a else "?" for a in parts[1:]]
    return None


data = json.loads(DATA.read_text(encoding="utf-8"))
N = sum(1 for r in data.values() if isinstance(r, dict))
print(f"records: {N}")

for base in ("GRA", "VIN", "NI"):
    forms = collections.Counter()
    sites = collections.defaultdict(collections.Counter)
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        site = (rec.get("site") or "").strip()[:6] or "(none)"
        toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
        for tok in toks:
            adjs = base_adjuncts(tok, base)
            if adjs is None:
                continue
            adj = "+".join(adjs)
            forms[adj] += 1
            sites[adj][site] += 1
    print(f"\n=== {base} '+'-ligature adjuncts ({sum(forms.values())} occ, "
          f"{len(forms)} distinct) ===")
    for adj, n in forms.most_common():
        print(f"  {base}+{adj:<8} n={n:<3} sites={dict(sites[adj])}")

# Also: bare NI ideogram vs syllabic NI count, and raw VIN forms (any '+' or '-')
vin_raw = collections.Counter()
ni_bare = 0
ni_sylab = 0
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        if not isinstance(t, str):
            continue
        nt = norm_sub(t).strip()
        if "VIN" in nt:
            vin_raw[nt] += 1
        if nt == "NI":
            ni_bare += 1
        elif nt.startswith("NI-") or nt.endswith("-NI") or "-NI-" in nt:
            ni_sylab += 1
print(f"\nbare-NI ideogram tokens: {ni_bare}; NI-syllabic tokens: {ni_sylab}")
print(f"\nall VIN-bearing forms ({len(vin_raw)} distinct):")
for f, n in vin_raw.most_common():
    print(f"  {f:<18} n={n}")
