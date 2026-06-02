"""Probe r511: verify the candidate partition signals before formal testing.
1. OLE bulk-vs-trace quantity bimodality + which adjuncts pair with CYP.
2. CYP+D vs CYP+E quantity + figs(NI) co-occurrence contrast.
3. GRA+PA cult/other support anomaly: what supports, what context (votive?).
4. Adjacency: when OLE+TA co-occurs with CYP, are they on the same LINE?"""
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


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


# 3. GRA+PA support + raw context
print("=" * 70)
print("GRA+PA: support + supports of cult/other instances, raw tokens")
print("=" * 70)
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    toks = [norm_sub(str(t)).strip() for t in (rec.get("transliteratedWords") or [])]
    if any(t.split("-")[0].split("+")[0] == "GRA" and "+PA" in t for t in toks):
        sup = (rec.get("support") or "").strip()
        site = (rec.get("site") or "").strip()
        # only show non-tablet supports to spot votive/vessel contexts
        if "Tablet" not in sup and "Nodule" not in sup and "Roundel" not in sup:
            disp = [t if t != "\n" else "\\n" for t in toks][:14]
            print(f"  {tid:12} {site[:10]:10} {sup:18} {disp}")
print()

# 4. OLE+TA / OLE+RI / OLE+NE: are they on the same LINE as CYP?
print("=" * 70)
print("OLE 'trace-tier' adjuncts (TA/RI/NE/TU) vs CYP same-line adjacency")
print("=" * 70)
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}


def lines_of(rec):
    lines, cur = [], []
    for t in (rec.get("transliteratedWords") or []):
        s = norm_sub(str(t)).strip()
        if s == "\n":
            if cur:
                lines.append(cur)
                cur = []
        elif s in WORD_DIV or s == "":
            continue
        else:
            cur.append(s)
    if cur:
        lines.append(cur)
    return lines


for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    for line in lines_of(rec):
        has_trace = any(t.split("-")[0].split("+")[0] == "OLE"
                        and any("+" + a in t for a in ("TA", "RI", "NE", "TU"))
                        for t in line)
        has_cyp = any("CYP" in t for t in line)
        if has_trace and has_cyp:
            print(f"  SAME-LINE {tid:10} {(rec.get('site') or '')[:8]:8} {line}")
print()

# 1. OLE quantity bimodality: print sorted entry qtys per adjunct (compact)
print("=" * 70)
print("OLE per-adjunct quantity lists (to eyeball bimodality)")
print("=" * 70)
NUM_RE = re.compile(r"^\d+$")
FRAC = {"¹⁄₂": 0.5, "¹⁄₃": 1/3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1/6, "¹⁄₇": 1/7,
        "¹⁄₈": 0.125, "¹⁄₁₆": 1/16, "²⁄₃": 2/3, "²⁄₅": 0.4, "³⁄₄": 0.75,
        "³⁄₈": 0.375, "³⁄₅": 0.6, "⁴⁄₅": 0.8, "⁵⁄₈": 0.625, "¹⁄16": 1/16,
        "¹⁄4": 0.25, "¹⁄2": 0.5, "¹⁄3": 1/3, "¹⁄8": 0.125, ".3": 0.3}
DAMAGE = "\U0001076b"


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


ole_q = collections.defaultdict(list)
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
    for i, tok in enumerate(toks):
        n = norm_sub(tok)
        for chunk in n.split("-"):
            if "+" in chunk and chunk.split("+")[0] == "OLE":
                adj = "+".join(chunk.split("+")[1:])
                q = read_qty(toks, i + 1)
                if q is not None:
                    ole_q["OLE+" + adj].append(round(q, 3))
for form in sorted(ole_q, key=lambda f: -len(ole_q[f])):
    qs = sorted(ole_q[form])
    print(f"  {form:12} n={len(qs):2}  {qs}")
