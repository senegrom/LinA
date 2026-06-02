"""Probe r511: quick commodity-ID sanity check for the bases in play.
For OLE, OLIV, GRA, CYP, VIN, NI: total entries, quantity profile, top
co-occurring commodity classes -- to confirm the established identifications
behave as expected (staples large & paired; aromatic small & in its own
register). This supports the 'usable established readings' premise."""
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
FRAC = {"¹⁄₂": 0.5, "¹⁄₃": 1/3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1/6, "¹⁄₇": 1/7,
        "¹⁄₈": 0.125, "¹⁄₁₆": 1/16, "²⁄₃": 2/3, "²⁄₅": 0.4, "³⁄₄": 0.75,
        "³⁄₈": 0.375, "³⁄₅": 0.6, "⁴⁄₅": 0.8, "⁵⁄₈": 0.625, "¹⁄16": 1/16,
        "¹⁄4": 0.25, "¹⁄2": 0.5, "¹⁄3": 1/3, "¹⁄8": 0.125, "¹⁄5": 0.2,
        "¹⁄6": 1/6, ".3": 0.3}
COMMODITY = {"GRA": "grain", "OLE": "oil", "OLIV": "olive", "VIN": "wine",
             "CYP": "aromatic", "VIR": "personnel", "NI": "fig", "FIC": "fig",
             "HIDE": "hide", "TELA": "textile", "AROM": "aromatic"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def cls_of(tok):
    n = norm_sub(tok).split("+")[0].split("-")[0]
    n = re.sub(r"[\[\]\(\)'\"]", "", n)
    return COMMODITY.get(n)


def base_match(tok, base):
    """token's head logogram == base (bare or '+'-ligatured), excluding OLIV when base=OLE."""
    n = norm_sub(tok)
    head = n.split("+")[0].split("-")[0]
    head = re.sub(r"[\[\]\(\)'\"]", "", head)
    return head == base


def read_qty(toks, start):
    val = 0.0
    has = False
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
            val += int(t); has = True; i += 1; continue
        if t in FRAC:
            val += FRAC[t]; has = True; i += 1; continue
        if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in t):
            has = True; i += 1; continue
        break
    return val if has else None


def median(xs):
    s = sorted(xs)
    return s[len(s)//2] if s else float("nan")


for base in ("GRA", "OLE", "OLIV", "VIN", "NI", "CYP"):
    qtys = []
    cooc = collections.Counter()
    tablets = set()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
        on = False
        cc = set()
        for t in toks:
            c = cls_of(t)
            if c:
                cc.add(c)
        for i, tok in enumerate(toks):
            if base_match(tok, base):
                on = True
                q = read_qty(toks, i + 1)
                if q is not None:
                    qtys.append(q)
        if on:
            tablets.add(tid)
            for c in cc:
                if c != COMMODITY.get(base):
                    cooc[c] += 1
    mean = sum(qtys)/len(qtys) if qtys else 0
    print(f"{base:6} tablets={len(tablets):4} qN={len(qtys):4} "
          f"median={median(qtys):7.3f} mean={mean:8.2f} "
          f"max={max(qtys) if qtys else 0:8.1f}  cooc={dict(cooc.most_common(5))}")
