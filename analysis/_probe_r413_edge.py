"""Probe edge cases: all *301 inscriptions, split-deity tokens, and
check the boundary of the libation set (>=2 families)."""
from __future__ import annotations
import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

SEP = {"𐄁", "—", "≈", "", "\n", "·", "|", ":"}
NUM_RE = re.compile(r"^\d+$")


def is_num(s):
    s = s.strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s):
        return True
    return False


def clean(tw):
    return [t.strip() for t in tw if isinstance(t, str)
            and t.strip() not in SEP and not is_num(t.strip())]


# All inscriptions containing *301
print("=== ALL *301-BEARING INSCRIPTIONS ===")
for k, e in INSCR.items():
    seq = clean(e.get("transliteratedWords") or [])
    hits = [t for t in seq if "*301" in t]
    if hits:
        print(f"{k} [{e.get('site')}] {hits}  ::  {seq}")

print("\n=== ALL SI-RU* INSCRIPTIONS ===")
for k, e in INSCR.items():
    seq = clean(e.get("transliteratedWords") or [])
    hits = [t for t in seq if t.startswith("SI-RU")]
    if hits:
        print(f"{k} [{e.get('site')}] {hits}")

print("\n=== ALL SA-SA-RA + RA-ME (split deity) INSCRIPTIONS ===")
for k, e in INSCR.items():
    seq = clean(e.get("transliteratedWords") or [])
    hits = [t for t in seq if "SA-SA-RA" in t or t == "RA-ME" or t == "ME"]
    if any("SA-SA-RA" in t for t in hits):
        print(f"{k} [{e.get('site')}] seq={seq}")

print("\n=== ALL I-PI* and TA-NA-RA-TE INSCRIPTIONS ===")
for k, e in INSCR.items():
    seq = clean(e.get("transliteratedWords") or [])
    hits = [t for t in seq if t.startswith("I-PI") or "TA-NA-RA-TE" in t]
    if hits:
        print(f"{k} [{e.get('site')}] {hits}")

# Boundary: inscriptions with exactly 1 core family but a known head
print("\n=== 1-FAMILY-ONLY libation-token inscriptions (context) ===")
HEADS = {"A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "TA-NA-I-*301-U-TI-NU",
         "TA-NA-I-*301-TI", "A-NA-TI-*301-WA-JA", "A-TA-I-*301-DE-KA",
         "*301-WA"}
for k, e in INSCR.items():
    seq = clean(e.get("transliteratedWords") or [])
    if any(t in HEADS for t in seq):
        # how many distinct core fams?
        print(f"{k} [{e.get('site')}] HEAD-bearing: {seq}")
