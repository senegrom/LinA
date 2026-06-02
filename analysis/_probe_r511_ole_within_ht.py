"""Probe r511: confound check -- does the OLE bulk-vs-trace quantity split
hold WITHIN Hagia Triada alone? If yes, the split is not a HT-vs-KH site
artefact. Also: aromatic-line vs not, restricted to HT."""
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
COMMODITY = {"GRA", "OLE", "OLIV", "VIN", "CYP", "VIR", "MUL", "FIC", "NI",
             "HIDE", "TELA", "AROM", "CROC"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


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
            val += int(t)
            has = True
            i += 1
            continue
        if t in FRAC:
            val += FRAC[t]
            has = True
            i += 1
            continue
        if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in t):
            has = True
            i += 1
            continue
        break
    return val if has else None


BULK = {"U", "KI", "MI", "DI", "E"}
TRACE = {"NE", "TA", "TU", "RI"}

bulk_ht, trace_ht = [], []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    if (rec.get("site") or "").strip() != "Haghia Triada":
        continue
    toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
    for i, tok in enumerate(toks):
        n = norm_sub(tok)
        for chunk in n.split("-"):
            if "+" in chunk and chunk.split("+")[0] == "OLE":
                adj = chunk.split("+")[1] if len(chunk.split("+")) > 1 else ""
                q = read_qty(toks, i + 1)
                if q is None:
                    continue
                if adj in BULK:
                    bulk_ht.append(q)
                elif adj in TRACE:
                    trace_ht.append(q)


def median(xs):
    s = sorted(xs)
    return s[len(s)//2] if s else float("nan")


def cliffs(a, b):
    gt = lt = 0
    for x in a:
        for y in b:
            if x > y:
                gt += 1
            elif x < y:
                lt += 1
    return (gt - lt) / (len(a)*len(b)) if a and b else float("nan")


print("WITHIN HAGIA TRIADA ONLY (site confound check):")
print(f"  BULK adjuncts  N={len(bulk_ht)} median={median(bulk_ht):.3f} "
      f"mean={sum(bulk_ht)/len(bulk_ht):.2f}  vals={sorted(bulk_ht)}")
print(f"  TRACE adjuncts N={len(trace_ht)} median={median(trace_ht):.3f} "
      f"mean={sum(trace_ht)/len(trace_ht):.2f}  vals={sorted(trace_ht)}")
print(f"  Cliff's delta(bulk vs trace, HT-only) = {cliffs(bulk_ht, trace_ht):.3f}")
print()
print("  => If delta stays strongly positive within HT alone, the bulk/trace")
print("     split is NOT a HT-vs-KH site artefact.")
