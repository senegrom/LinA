"""Probe: are `words` and `transliteratedWords` aligned index-by-index?

If so, I can use the \\n positions in `words` to segment transliteratedWords
into lines, recovering header (line 0) vs body.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
data = json.loads(DATA.read_text(encoding="utf-8"))

# Check length equality of words vs transliteratedWords
mismatch = 0
equal = 0
nl_in_words_positions_match = 0
checked = 0
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    w = rec.get("words")
    tw = rec.get("transliteratedWords")
    if not isinstance(w, list) or not isinstance(tw, list):
        continue
    checked += 1
    if len(w) == len(tw):
        equal += 1
    else:
        mismatch += 1

print(f"Checked {checked} tablets: len(words)==len(transliteratedWords) for {equal}, mismatch {mismatch}")
print()

# For HT14, show the alignment: words vs transliteratedWords side by side
for tid in ("HT14", "HT18"):
    rec = data[tid]
    w = rec.get("words")
    tw = rec.get("transliteratedWords")
    print(f"=== {tid}: len(words)={len(w)} len(tw)={len(tw)} ===")
    for i in range(max(len(w), len(tw))):
        wi = w[i] if i < len(w) else "<<MISSING>>"
        twi = tw[i] if i < len(tw) else "<<MISSING>>"
        wd = "<NL>" if wi == "\n" else repr(wi)
        twd = "<NL>" if (isinstance(twi, str) and twi.strip() == "\n") else repr(twi)
        print(f"   [{i:3}] words={wd:<14}  tw={twd}")
    print()
