"""Probe r511: confirm corpus structure, fields, support classes, and the
adjunct families of interest (CYP+D/+E, OLE+KI/+U/+MI/+DI/+TU, GRA+ variants).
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
recs = [r for r in data.values() if isinstance(r, dict)]
print("N dict recs:", len(recs))
print("keys sample:", sorted(recs[0].keys()))
print()

sup = collections.Counter((r.get("support") or "").strip() for r in recs)
print("supports (top 25):")
for k, v in sup.most_common(25):
    print(f"   {k!r:40} {v}")
print()

site = collections.Counter((r.get("site") or "").strip() for r in recs)
print("sites (top 25):")
for k, v in site.most_common(25):
    print(f"   {k!r:30} {v}")
print()

# Field examples
print("transliteratedWords sample (first rec):")
print("  ", recs[0].get("transliteratedWords"))
print("words sample (first rec):", repr(recs[0].get("words"))[:120])
print()

# Find CYP, OLE, GRA ligature tokens raw, with context
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


for base in ("CYP", "OLE", "GRA"):
    forms = collections.Counter()
    for r in recs:
        for t in (r.get("transliteratedWords") or []):
            if isinstance(t, str) and base in norm_sub(t) and "+" in norm_sub(t):
                forms[norm_sub(t).strip()] += 1
    print(f"{base}+ ligature raw forms (top 30):")
    for f, c in forms.most_common(30):
        print(f"   {f:30} {c}")
    print()
