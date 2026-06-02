"""Probe r511: why does qty=0 for ligature tokens? Dump raw token windows
around CYP+/OLE+/GRA+ ligature tokens to see what follows them."""
from __future__ import annotations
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


count = {"OLE": 0, "CYP": 0, "GRA": 0}
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    toks = [str(t) for t in (rec.get("transliteratedWords") or [])]
    for i, tok in enumerate(toks):
        n = norm_sub(tok)
        for base in ("OLE", "CYP", "GRA"):
            if "+" in n and n.split("-")[0].split("+")[0] == base and count[base] < 8:
                window = toks[i:i + 5]
                window_repr = [norm_sub(x).strip() if x.strip() != "\n" else "\\n"
                               for x in window]
                print(f"{base:4} {tid:12} {rec.get('site','')[:10]:10} {window_repr}")
                count[base] += 1
    if all(c >= 8 for c in count.values()):
        break

print()
print("Now check: how many ligature tokens have a digit-bearing aegean number or")
print("a unicode aegean numeral block char anywhere near. Sample raw chars:")
# Inspect a few aegean numeral tokens to know their codepoints
seen = 0
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    toks = rec.get("transliteratedWords") or []
    for t in toks:
        if isinstance(t, str) and any(0x10100 <= ord(c) <= 0x1018F for c in t):
            print("  aegean-num token:", repr(t), "codepoints:",
                  [hex(ord(c)) for c in t])
            seen += 1
            if seen >= 6:
                break
    if seen >= 6:
        break
