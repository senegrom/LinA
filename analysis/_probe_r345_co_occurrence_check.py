"""Sanity-check on co-occurrence within inscriptions. Look at how to split tokens within inscriptions."""
from __future__ import annotations
import json
import sys
import re
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.loads(DATA.read_text(encoding="utf-8"))

# Look at HT1 -- already a good example
e = d["HT1"]
print(f"HT1 transliteratedWords = {e['transliteratedWords']!r}")
print(f"HT1 site = {e['site']}")
print(f"HT1 support = {e['support']}")
print(f"HT1 findspot = {e['findspot']}")
print(f"HT1 context = {e['context']}")

# Now classify each token
def classify(t: str) -> str:
    # structural
    if not t or t in ("\n", "𐄁", "—", "≈", "?"):
        return "structural"
    # numerical fractions (¹⁄₂, ¹⁄₄)
    if "⁄" in t or "⅝" in t:
        return "numeral_frac"
    # LinA unicode (U+10600 - U+1077F)
    if all(0x10600 <= ord(c) <= 0x1077F for c in t):
        return "numeral_lina"
    # ASCII digits
    if t.replace("+", "").replace(",", "").replace(".", "").isdigit():
        return "numeral_arabic"
    # logogram (starts with * or contains +)
    if t.startswith("*"):
        return "logogram_star"
    if "+" in t and any(c.isupper() for c in t.split("+")[0]):
        return "logogram_ligature"
    # All-caps with hyphens = syllabic
    parts = t.split("-")
    if all(re.fullmatch(r"[A-Z0-9₀-₉]+(?:\+[A-Z0-9₀-₉]+)?", p) for p in parts if p):
        if "*" in t:
            return "syllabic_with_star"  # like A-TA-I-*301-WA-JA
        return "syllabic"
    return "other"

twords = e["transliteratedWords"]
print("\nHT1 token classifications:")
for w in twords:
    if not isinstance(w, str):
        continue
    print(f"  {classify(w)!s:20s} {w!r}")

# What about HT2?
e = d["HT2"]
print(f"\nHT2 twords = {e['transliteratedWords']!r}")

# Look at one with cult content -- find an inscription with A-TA-I-*301-WA-JA
print("\n--- Cult inscription (A-TA-I-*301-WA-JA) ---")
for k, v in d.items():
    tw = v.get("transliteratedWords") or []
    if any(isinstance(w, str) and "A-TA-I" in w and "WA-JA" in w for w in tw):
        print(f"  {k}: site={v['site']!r} support={v['support']!r} context={v.get('context')!r}")
        for w in tw:
            if isinstance(w, str):
                print(f"     {classify(w)!s:25s} {w!r}")
        break

# Check JA-SA-SA-RA-ME
print("\n--- Cult inscription (JA-SA-SA-RA-ME) ---")
for k, v in d.items():
    tw = v.get("transliteratedWords") or []
    if any(isinstance(w, str) and ("JA-SA-SA-RA-ME" in w or "A-SA-SA-RA-ME" in w) for w in tw):
        print(f"  {k}: site={v['site']!r} support={v['support']!r}")
        for w in tw:
            if isinstance(w, str):
                print(f"     {classify(w)!s:25s} {w!r}")
        print()
