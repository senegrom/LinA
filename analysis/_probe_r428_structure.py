"""Probe 2: understand BASE vs ADJUNCT split, multi-part compounds, and the
*NNN ligature-core contexts. Also collect numeric/site context for a few key
ligatures to design the main script.
"""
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

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)

SEP_CHARS = {"", "\n", "\U0001076b", "\U00010101", "\U00010100", "\U00010102",
             "—", "–", "?", "𐄁", "[", "]", "・", "·"}

# Known commodity / logogram bases (caps glyph names + *NNN + *NNNVAS).
# A ligature BASE is the head: the first sub-unit that is a commodity logogram.
COMMODITY_BASES = {
    "GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "*OLIV", "VIR", "FIC", "VAS",
    "TEL", "TELA", "BOS", "BOSm", "OVIS", "SUS", "CAP", "CAPm", "CAPf", "EQU",
    "FAR", "LANA", "AROM", "CROC", "HIDE", "AES", "AUR", "ARG", "MUL",
}
STAR_RE = re.compile(r"^\*\d+[A-Za-z]*$")        # *301, *306, *406VAS, *313b
STARVAS_RE = re.compile(r"^\*\d+VAS$")

def clean_tokens(rec):
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s or s in SEP_CHARS:
            continue
        out.append(s)
    return out

# How do tokens combine '+' and '-'? Show all tokens that have BOTH.
both = collections.Counter()
for rec in INSCR.values():
    if not isinstance(rec, dict):
        continue
    for t in clean_tokens(rec):
        if "+" in t and "-" in t:
            both[t] += 1
print("TOKENS WITH BOTH '+' AND '-' (compound ligatures embedded in words):")
for tok, c in both.most_common():
    print(f"  {c:3d}  {tok!r}")
print()

# For the '+' ligatures, what is the FIRST element after splitting on '-' that
# is a commodity base? That's the ligature head. Let's test a base/adjunct
# splitter that handles the leading '-' phonetic-prefix case (I-GRA+PA, PA-OLE+MI).
def is_base(sign):
    s = sign.strip("[]()? '\"")
    if s in COMMODITY_BASES:
        return True
    if STAR_RE.match(s):
        return True
    return False

print("BASE/ADJUNCT decomposition test on every '+' token:")
print("(strategy: find the '+' ; the sub-unit immediately LEFT of first '+' is")
print(" base-candidate; everything after is adjunct chain. Leading hyphen-prefix")
print(" before the base is a separate phonetic prefix.)")
print()

plus_tokens = collections.Counter()
for rec in INSCR.values():
    if not isinstance(rec, dict):
        continue
    for t in clean_tokens(rec):
        if "+" in t:
            plus_tokens[t] += 1

for tok in sorted(plus_tokens):
    # split into '+' segments first
    plus_parts = tok.split("+")
    # the head segment may itself contain '-' (phonetic prefix - base)
    head_seg = plus_parts[0]
    if "-" in head_seg:
        hsub = head_seg.split("-")
        base = hsub[-1]
        prefix = "-".join(hsub[:-1])
    else:
        base = head_seg
        prefix = ""
    adjuncts = plus_parts[1:]
    # adjuncts may also carry trailing '-...' continuation (rare)
    print(f"  {tok!r:45s} -> prefix={prefix!r:8s} base={base!r:10s} adj={adjuncts}")
