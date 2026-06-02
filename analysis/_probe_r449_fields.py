"""Probe: which field preserves line structure / header?

Inspect parsedInscription, transcription, words for a multi-commodity tablet.
Also check whether transliteratedWords has any newline tokens at all.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
data = json.loads(DATA.read_text(encoding="utf-8"))

# Count newline tokens across all transliteratedWords
nl_total = 0
tablets_with_nl = 0
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    nls = sum(1 for t in tw if isinstance(t, str) and t.strip() == "\n")
    nl_total += nls
    if nls:
        tablets_with_nl += 1
print(f"Newline tokens in transliteratedWords: {nl_total} across {tablets_with_nl} tablets")
print()

# Look at HT14 (multi-commodity, repeated GRA->OLE->OLE->*30x->OLIV pattern)
for tid in ("HT14", "HT28a", "HT18"):
    rec = data.get(tid)
    if not rec:
        continue
    print(f"========== {tid} ==========")
    for field in ("transcription", "parsedInscription"):
        val = rec.get(field)
        print(f"--- {field} (type {type(val).__name__}) ---")
        if isinstance(val, str):
            print(val[:1500])
        elif isinstance(val, list):
            for item in val[:30]:
                print("   ", repr(item)[:200])
        elif isinstance(val, dict):
            print("   keys:", list(val.keys()))
            for k, v in list(val.items())[:10]:
                print(f"   {k}: {repr(v)[:200]}")
        print()
    # words / translatedWords
    print("--- words (first 20) ---")
    print(rec.get("words")[:20] if isinstance(rec.get("words"), list) else rec.get("words"))
    print()
