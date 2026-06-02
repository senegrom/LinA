"""Probe r511 behaviour: for each adjunct form of CYP/OLE/GRA, dump
(site, support, quantity, co-occurring commodity classes) so I can design the
partition tests (grade vs processing-state vs destination vs sub-kind).
Stdlib only; reconfigure stdout."""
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
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0/3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1.0/6,
    "¹⁄₇": 1.0/7, "¹⁄₈": 0.125, "¹⁄₁₆": 1.0/16, "²⁄₃": 2.0/3, "²⁄₅": 0.4,
    "³⁄₄": 0.75, "³⁄₈": 0.375, "³⁄₅": 0.6, "⁴⁄₅": 0.8, "⁵⁄₈": 0.625,
    "≈ ¹⁄₄": 0.25, "≈ ¹⁄₆": 1.0/6, "≈ ¹⁄₃": 1.0/3, "≈ ¹⁄₂": 0.5,
    "13/20": 0.65, "1/2": 0.5, ".3": 0.3,
}
SITE_SHORT = {"Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH",
              "Knossos": "KN", "Zakros": "ZA", "Palaikastro": "PK",
              "Malia": "MA", "Thera": "TH", "Iouktas": "IO"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def site_of(r):
    s = (r.get("site") or "").strip()
    return SITE_SHORT.get(s, s[:6] if s else "(none)")


def support_class(r):
    sup = (r.get("support") or "").strip().lower()
    if any(k in sup for k in ("tablet", "nodule", "roundel", "sealing", "label",
                              "bar", "lames", "medallion")):
        return "admin"
    return "cult/other"


def read_qty(toks, start):
    val = 0.0
    has = False
    has_frac = False
    i = start
    n = len(toks)
    while i < n:
        t = toks[i].strip() if isinstance(toks[i], str) else ""
        if t in WORD_DIV:
            i += 1
            continue
        break
    while i < n:
        t = toks[i].strip() if isinstance(toks[i], str) else ""
        if t in WORD_DIV:
            i += 1
            continue
        if t == "\n" or t == "" or DAMAGE in t:
            break
        if NUM_RE.match(t):
            val += int(t)
            has = True
            i += 1
            continue
        if t in FRAC:
            val += FRAC[t]
            has = True
            has_frac = True
            i += 1
            continue
        # aegean number block
        if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in t):
            has = True
            i += 1
            continue
        break
    return (val if has else None), has_frac


COMMODITY = {"GRA", "OLE", "OLIV", "VIN", "CYP", "VIR", "MUL", "FIC", "NI",
             "HIDE", "TELA", "TEL", "LANA", "AROM", "CROC", "VAS", "FAR",
             "HORD", "OLEA", "BOS", "OVIS", "SUS", "CAP", "EQU"}


def commodity_class(tok):
    n = norm_sub(tok).split("+")[0].split("-")[0]
    return n if n in COMMODITY else None


# For target forms, dump entries
def base_seg_adjuncts(tok, base):
    """Return adjuncts of the base-headed '+' segment, or None if base not headed."""
    norm = norm_sub(tok)
    for chunk in norm.split("-"):
        if "+" not in chunk:
            continue
        parts = [re.sub(r"[\[\]\(\)'\"]", "", p).strip() for p in chunk.split("+")]
        if parts and parts[0] == base:
            return parts[1:]
    return None


for base in ("CYP", "OLE", "GRA"):
    print("=" * 70)
    print(f"BASE {base}")
    print("=" * 70)
    by_form = collections.defaultdict(list)  # form -> list of (site,sup,qty,frac,cooc)
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
        # tablet-level commodity co-occurrence
        cooc = set()
        for t in toks:
            c = commodity_class(t)
            if c and c != base:
                cooc.add(c)
        for i, tok in enumerate(toks):
            adjs = base_seg_adjuncts(tok, base)
            if adjs is None:
                continue
            form = base + "".join("+" + a for a in adjs) if adjs else base + "(bare?)"
            qty, frac = read_qty(toks, i + 1)
            by_form[form].append((site_of(rec), support_class(rec), qty, frac,
                                  tuple(sorted(cooc)), tid))
    for form in sorted(by_form, key=lambda f: -len(by_form[f])):
        rows = by_form[form]
        sites = collections.Counter(r[0] for r in rows)
        sups = collections.Counter(r[1] for r in rows)
        qtys = [r[2] for r in rows if r[2] is not None]
        fracn = sum(1 for r in rows if r[3])
        coocs = collections.Counter()
        for r in rows:
            for c in r[4]:
                coocs[c] += 1
        meanq = sum(qtys)/len(qtys) if qtys else 0
        print(f"\n  {form}  (N={len(rows)})")
        print(f"     sites: {dict(sites.most_common())}")
        print(f"     support: {dict(sups)}")
        print(f"     qty n={len(qtys)} mean={meanq:.2f} "
              f"min={min(qtys) if qtys else '-'} max={max(qtys) if qtys else '-'} "
              f"frac={fracn}/{len(rows)}")
        print(f"     cooc-commodity: {dict(coocs.most_common(8))}")
