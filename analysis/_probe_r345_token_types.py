"""Categorize tokens in transliteratedWords to identify syllabic vs numeral vs logogram."""
from __future__ import annotations
import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.loads(DATA.read_text(encoding="utf-8"))

def syllabic_only(token: str) -> bool:
    if not token:
        return False
    if any(c in token for c in "*+,/[](){}"):
        return False
    if "<" in token or ">" in token:
        return False
    for c in token:
        if c == "-":
            continue
        if c.isdigit():
            continue
        if '₀' <= c <= '₉':  # subscript digits
            continue
        if c.isalpha() and c.isupper():
            continue
        return False
    return True

# Common LinA logograms (single-character or known names)
KNOWN_LOGOGRAMS = {
    "GRA", "OLE", "VIN", "FIC", "OLIV", "OLIV+TI", "OLIV+",
    "CYP", "MA+RU", "BOSf", "BOSm", "OVISf", "OVISm",
    "CAPf", "CAPm", "SUSf", "SUSm",
    "VINb", "VAS+B",
    "VIR", "MUL",
    "*566", "*565", "*505", "*514",
}

# Numerals
def is_numeral(t: str) -> bool:
    # Strings like "197", "10", "70", etc.
    if not t:
        return False
    if t.isdigit():
        return True
    # Linear A numeric Unicode is in U+10140-10174 range
    if re.fullmatch(r"[\U00010140-\U000101FF]+", t):
        return True
    return False

def is_logogram(t: str) -> bool:
    # Logograms start with '*' or are uppercase-only labels like GRA/OLE etc.
    if not t:
        return False
    if t.startswith("*"):
        return True
    # Single non-syllabic Linear A character (logogram in unicode block)
    if t in KNOWN_LOGOGRAMS:
        return True
    return False

token_counter = Counter()
syllabic_counter = Counter()
numeral_counter = Counter()
logogram_counter = Counter()
unknown_counter = Counter()

structure_chars = set(["𐄁", "\n", "|", " "])

for k, e in d.items():
    twords = e.get("transliteratedWords") or []
    for w in twords:
        if not isinstance(w, str):
            continue
        ws = w.strip()
        if not ws or ws in structure_chars:
            continue
        token_counter[ws] += 1
        if syllabic_only(ws):
            syllabic_counter[ws] += 1
        elif is_numeral(ws):
            numeral_counter[ws] += 1
        elif is_logogram(ws):
            logogram_counter[ws] += 1
        else:
            unknown_counter[ws] += 1

print(f"Distinct tokens: {len(token_counter)}")
print(f"Total tokens (occurrences): {sum(token_counter.values())}")
print(f"  Syllabic-only distinct: {len(syllabic_counter)}  (occurrences: {sum(syllabic_counter.values())})")
print(f"  Numeral distinct:        {len(numeral_counter)}  (occurrences: {sum(numeral_counter.values())})")
print(f"  Logogram distinct:       {len(logogram_counter)}  (occurrences: {sum(logogram_counter.values())})")
print(f"  Unknown/other distinct:  {len(unknown_counter)}  (occurrences: {sum(unknown_counter.values())})")

print("\n--- Logograms by frequency (top 30) ---")
for t, c in logogram_counter.most_common(30):
    print(f"  {c:5d}  {t!r}")

print("\n--- Unknown/other tokens (top 50) ---")
for t, c in unknown_counter.most_common(50):
    print(f"  {c:5d}  {t!r}")

# Hapax stats among syllabic-only
hapax_syl = [t for t, c in syllabic_counter.items() if c == 1]
print(f"\nHapax syllabic-only count: {len(hapax_syl)}  (fraction of syll distinct: {len(hapax_syl)/max(1,len(syllabic_counter)):.3f})")
hapax_all = [t for t, c in token_counter.items() if c == 1]
print(f"Hapax all-distinct count: {len(hapax_all)}  (fraction of all distinct: {len(hapax_all)/max(1,len(token_counter)):.3f})")
