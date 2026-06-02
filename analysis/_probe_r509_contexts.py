"""R509 probe 2: dump full co-text + positional context for the shortlisted
toponym candidates, plus the anchors, so the formal test's predictions can be
grounded in actual attestations.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "_probe_r509_contexts_out.txt"

raw = json.loads(DATA.read_text(encoding="utf-8"))
RECS = [r for r in raw.values() if isinstance(r, dict)]
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}


def norm(s):
    return "".join(SUB.get(c, c) for c in s)


def tokens_of(rec):
    v = rec.get("transliteratedWords")
    return [w for w in v if isinstance(w, str)] if isinstance(v, list) else []


def rid(rec):
    return str(rec.get("name", "?"))


def stream(rec, anchor):
    out = []
    for t in tokens_of(rec):
        if t == "\n":
            out.append("/")
        elif norm(t) == norm(anchor):
            out.append(f"<<{t}>>")
        else:
            out.append(t)
    return " ".join(out)


TARGETS = ["U-NA-KA-NA-SI", "KI-RE-TA-NA", "MI-NU-TE", "PA-TA-NE",
           "DU-RE-ZA-SE", "A-RA", "TE-RI", "A-MA", "A-JA", "SA-MA",
           "DA-I-PI-TA", "MA-KA-I-TA", "A-RI-NI-TA", "JA-SI", "I-SI",
           "SI-RU-TE", "I-PI-NA-MA", "DI-NA",
           # anchors
           "PA-I-TO", "U-MI-NA-SI", "SU-KI-RI-TA", "SE-TO-I-JA"]

lines = []
def p(s=""):
    lines.append(s)

for tgt in TARGETS:
    recs = [r for r in RECS if any(norm(t) == norm(tgt) for t in tokens_of(r))]
    p("=" * 76)
    p(f"{tgt}   ({len(recs)} doc(s))")
    p("-" * 76)
    for r in recs:
        site = (r.get("site") or "?").strip()
        sup = (r.get("support") or "?").strip()
        ctx = (r.get("context") or "").strip()
        p(f"  [{rid(r):10s}] site={site:14s} sup={sup:18s} ctx={ctx}")
        p(f"     {stream(r, tgt)}")
        # translatedWords (glosses) if any non-trivial
        tw = r.get("translatedWords")
        if isinstance(tw, list):
            glosses = [g for g in tw if isinstance(g, str) and g not in
                       ("\n", "𐄁") and not g.replace(".", "").isdigit()]
            # show only if differs meaningfully from transliteration
            p(f"     gloss: {' '.join(glosses)}")
    p("")

text = "\n".join(lines)
OUT.write_text(text + "\n", encoding="utf-8")
print(text)
print(f"\n[written] {OUT}")
