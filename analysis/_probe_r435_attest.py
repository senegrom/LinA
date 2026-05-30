"""Probe: raw attestation of the 5 R433 candidate PNs across the whole corpus.
Inspect exact token forms, sites, supports, neighbours."""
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
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WS = {"", "\n", "𐄁", "—", "≈", "?", " "}


def norm(t):
    return "".join(SUB.get(c, c) for c in t)


TARGETS = ["QA-*310-I", "JE-DI", "SA-RO", "*306-TU", "DI-NA-U"]

# whole-corpus search: how many records, which sites/supports, exact forms
for tgt in TARGETS:
    print("=" * 70)
    print("TARGET:", tgt)
    recs = []
    forms = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = [str(t) for t in (rec.get("transliteratedWords") or [])]
        cleaned = [norm(t.strip()) for t in tw if t.strip() not in WS]
        # exact-match token
        if tgt in cleaned:
            recs.append((tid, rec.get("site", ""), rec.get("support", ""),
                         rec.get("scribe", ""), rec.get("findspot", ""), cleaned))
            forms[tgt] += cleaned.count(tgt)
    print(f"  exact-match records: {len(recs)}")
    for tid, site, sup, sc, fs, cl in recs:
        print(f"   {tid:12s} {site:14s} {sup:14s} sc={sc:14s} fs={fs}")
        print(f"        tokens: {cl}")
    # also: any token CONTAINING the target string (variant ligatures etc.)
    contain = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = [norm(str(t).strip()) for t in (rec.get("transliteratedWords") or [])]
        for t in tw:
            if tgt != t and (tgt in t):
                contain[t] += 1
    if contain:
        print(f"  tokens CONTAINING '{tgt}' (variants):", dict(contain))
    print()
