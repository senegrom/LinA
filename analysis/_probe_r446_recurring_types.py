"""Probe: enumerate recurring (count>=3) syllabic types + their PN-scores
to design the R446 domain classifier on REAL data."""
from __future__ import annotations
import json, math, statistics, sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

STRUCTURAL_LITERAL = {"\n", "𐄁", "—", "≈", "?", " "}


def is_syllabic_only(token):
    if not token:
        return False
    for c in token:
        if c == "-":
            continue
        if c.isdigit():
            continue
        if "₀" <= c <= "₉":
            continue
        if c.isalpha() and c.isupper() and ord(c) < 128:
            continue
        return False
    return True


def is_syllabic_mixed(token):
    if "*" not in token:
        return False
    parts = token.split("-")
    if len(parts) < 3:
        return False
    hs = hsp = False
    for p in parts:
        if not p:
            continue
        if p.startswith("*"):
            hsp = True
            continue
        if is_syllabic_only(p):
            hs = True
    return hs and hsp


def is_numeral(token):
    if not token:
        return False
    if "⁄" in token:
        return True
    if token.replace(".", "").replace(",", "").isdigit():
        return True
    if all(0x10700 <= ord(c) <= 0x1077F for c in token):
        return True
    return False


def is_logogram(token):
    if not token:
        return False
    if token.startswith("*"):
        if "-" in token and is_syllabic_mixed(token):
            return False
        return True
    if "+" in token:
        head = token.split("+")[0]
        if head and head.isupper() and head.isalpha():
            return True
        if head.startswith("*"):
            return True
    return False


def classify_token(token):
    if not token or token in STRUCTURAL_LITERAL:
        return "structural"
    if is_numeral(token):
        return "numeral"
    if is_syllabic_mixed(token):
        return "syllabic_mixed"
    if is_logogram(token):
        return "logogram"
    if is_syllabic_only(token):
        return "syllabic"
    return "other"


def signs(tok):
    return [p for p in tok.split("-") if p]


corpus = json.loads(DATA.read_text(encoding="utf-8"))
freq = Counter()
site_of = {}
for k, e in corpus.items():
    tw = e.get("transliteratedWords") or []
    site = e.get("site") or e.get("findspot") or ""
    for ww in tw:
        if not isinstance(ww, str):
            continue
        ws = ww.strip()
        if not ws:
            continue
        cls = classify_token(ws)
        if cls in ("syllabic", "syllabic_mixed"):
            freq[ws] += 1

recurring = sorted([t for t, c in freq.items() if c >= 3], key=lambda t: -freq[t])
print(f"total syllabic types: {len(freq)}")
print(f"recurring (count>=3): {len(recurring)}")
print(f"count==2: {sum(1 for c in freq.values() if c == 2)}")
print(f"hapax: {sum(1 for c in freq.values() if c == 1)}")
print()
print("FULL recurring list (type : count):")
for t in recurring:
    print(f"  {t:<24} {freq[t]}")
