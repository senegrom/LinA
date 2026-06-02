"""Probe 3 for R513: full roster context of the key tablets + the A-DU lexeme
distribution (does A-DU specifically head VIR+KA gang-totals?).
STDLIB ONLY.
"""
from __future__ import annotations

import collections
import io
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "_probe_r513_context_out.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

buf = io.StringIO()


def w(s=""):
    buf.write(s + "\n")


# full token streams of the key personnel tablets
for tid in ["HT88", "HT89", "HT97a", "HT100", "HT94a", "HT127b", "HT27a",
            "KH7a", "KH9", "KH14", "KH19", "PE1"]:
    rec = INSCR.get(tid)
    if not isinstance(rec, dict):
        w(f"{tid}: NOT FOUND")
        continue
    toks = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    w(f"=== {tid} @{rec.get('site')} [{rec.get('support')}] scribe={rec.get('scribe')} ===")
    w(f"  {toks}")
    w()

# A-DU distribution: where does the lexeme A-DU appear, and is it VIR+KA-adjacent?
w("=== A-DU lexeme occurrences (heads administrative sections?) ===")
adu_inscr = []
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    if any(t == "A-DU" for t in toks):
        # index of A-DU and following token
        idxs = [i for i, t in enumerate(toks) if t == "A-DU"]
        for i in idxs:
            nxt = toks[i + 1] if i + 1 < len(toks) else ""
            # skip blanks
            k = i + 1
            while k < len(toks) and toks[k] in ("", "\U00010101", "𐄁"):
                k += 1
            nxt = toks[k] if k < len(toks) else ""
            adu_inscr.append((tid, rec.get("site"), i, nxt))
for tid, site, i, nxt in adu_inscr:
    w(f"  {tid:10s} @{str(site)[:4]:4s}  A-DU@{i} -> next-content={nxt!r}")
w()

OUT.write_text(buf.getvalue(), encoding="utf-8")
sys.stdout.write(buf.getvalue())
