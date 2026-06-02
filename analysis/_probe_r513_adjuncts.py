"""Probe for R513: map VIR adjunct forms KA, *313a/b/c, *306, *307.

Confirms data access and the exact token shapes so the main R513 script can
parse VIR+KA / VIR+*313b ligatures, *306-prefix VIR, and the standalone *306/
*307 / VIR-context. STDLIB ONLY. Writes a results file.
"""
from __future__ import annotations

import collections
import io
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "_probe_r513_adjuncts_out.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

recs = [r for r in INSCR.values() if isinstance(r, dict)]

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


buf = io.StringIO()


def w(s=""):
    buf.write(s + "\n")


w(f"N records: {len(recs)}")
w(f"keys: {sorted(recs[0].keys())}")
w()

# ---- every token that mentions VIR, KA-as-adjunct, *306, *307, *313 ----
vir_forms = collections.Counter()
star306 = collections.Counter()
star307 = collections.Counter()
star313 = collections.Counter()
ka_adjunct = collections.Counter()   # VIR+KA specifically
vir_ka_inscr = collections.defaultdict(list)
star306_inscr = collections.defaultdict(list)
star307_inscr = collections.defaultdict(list)

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    for t in toks:
        tn = norm_sub(t)
        if "VIR" in tn:
            vir_forms[tn] += 1
            if re.search(r"VIR\+KA(\b|$|-)", tn):
                ka_adjunct[tn] += 1
                vir_ka_inscr[tn].append(tid)
        if "*306" in tn:
            star306[tn] += 1
            star306_inscr[tn].append(tid)
        if "*307" in tn:
            star307[tn] += 1
            star307_inscr[tn].append(tid)
        if "*313" in tn:
            star313[tn] += 1

w("=== ALL VIR-bearing token forms (normalised) ===")
for f, c in vir_forms.most_common():
    w(f"  {c:3d}  {f}")
w()
w("=== VIR+KA forms (KA-as-adjunct) ===")
for f, c in ka_adjunct.most_common():
    w(f"  {c:3d}  {f}   inscr={vir_ka_inscr[f]}")
w()
w("=== ALL *306-bearing tokens ===")
for f, c in star306.most_common():
    w(f"  {c:3d}  {f}   inscr={star306_inscr[f]}")
w()
w("=== ALL *307-bearing tokens ===")
for f, c in star307.most_common():
    w(f"  {c:3d}  {f}   inscr={star307_inscr[f]}")
w()
w("=== ALL *313-bearing tokens ===")
for f, c in star313.most_common():
    w(f"  {c:3d}  {f}")
w()

# ---- raw token stream for the key VIR+KA / *306 / *307 inscriptions ----
key_ids = set()
for d in vir_ka_inscr.values():
    key_ids.update(d)
for d in star306_inscr.values():
    key_ids.update(d)
w("=== RAW transliteratedWords for VIR+KA and *306 inscriptions ===")
for tid in sorted(key_ids):
    rec = INSCR[tid]
    toks = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    w(f"  {tid} @{rec.get('site')} [{rec.get('support')}]:")
    w(f"     {toks}")
w()

OUT.write_text(buf.getvalue(), encoding="utf-8")
sys.stdout.write(buf.getvalue())
