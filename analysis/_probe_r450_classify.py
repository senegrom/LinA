"""Probe 3: classify roundel vs nodule tokens as LOGOGRAM vs PN/syllabogram.
Also inspect parsedInscription / words fields for any quantity hints."""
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
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

# Inspect full record for a roundel to see parsedInscription/words
print("=== FULL KHWc2011 RECORD (*411-VS roundel) ===")
r = inscr["KHWc2011"]
for k in ("transliteratedWords", "words", "parsedInscription", "translatedWords",
          "transcription", "names", "name"):
    print(f"  {k}: {r.get(k)!r}")

print("\n=== FULL KHWc2018 area (look for *301+*311 / VIR+KA) ===")
for tid, rec in inscr.items():
    if rec.get("transliteratedWords") and "*301+*311" in (rec.get("transliteratedWords") or []):
        print(f"  {tid}: words={rec.get('words')!r} parsed={str(rec.get('parsedInscription'))[:120]!r}")
        break

# Check: do any KH roundels have a numeral hidden in 'words' or transcription?
print("\n=== KH ROUNDEL transcription field sample (quantity check) ===")
kh_roundels = {tid: rec for tid, rec in inscr.items()
               if (rec.get("site") or "").strip() == "Khania"
               and (rec.get("support") or "").strip() == "Roundel"}
trans_with_digit = 0
for tid, rec in list(kh_roundels.items())[:8]:
    tr = rec.get("transcription")
    print(f"  {tid}: transcription={tr!r}")
for tid, rec in kh_roundels.items():
    tr = str(rec.get("transcription") or "")
    if re.search(r"\d", tr):
        trans_with_digit += 1
print(f"\nKH roundels whose transcription contains a digit: {trans_with_digit}")

# CLASSIFICATION: logogram vs PN-shaped vs syllabogram
LOGO_RE = re.compile(r"^\*\d+")  # starts with *NNN
VS_RE = re.compile(r"-VS$")
SUB_DIGITS = "₀₁₂₃₄₅₆₇₈₉"
SYL_RE = re.compile(r"^[A-Z][A-Z]?(?:[0-9" + SUB_DIGITS + r"])?$")
PN_SHAPE_RE = re.compile(
    r"^[A-Z]+(?:[0-9" + SUB_DIGITS + r"])?(?:-[A-Z]+(?:[0-9" + SUB_DIGITS + r"])?)+$")

KNOWN_LOGO_WORDS = {"VIR", "MUL", "GAL", "CAP", "BOS", "OVIS", "SUS", "EQU",
                    "HIDE", "GRA", "VIN", "OLE", "OLIV", "CYP", "FIC", "AROM",
                    "TE-LA", "MA-RU", "*164", "AES", "AUR"}
DAMAGE = "\U0001076b"
DIVIDERS = {"𐄁", "—", "\n", "", "≈", " "}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")


def is_numeral(s):
    s = (s or "").strip()
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "-" in s or any(c.isascii() and c.isalpha() for c in s):
        return False
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def classify(tok):
    s = tok.strip()
    if s in DIVIDERS:
        return "DIVIDER"
    if DAMAGE in s:
        return "DAMAGE"
    if is_numeral(s):
        return "NUMERAL"
    base = s.split("+")[0]
    # logogram: starts with *, or ends -VS, or in known logo words, or compound w/ *
    if LOGO_RE.match(s) or VS_RE.search(s) or "+" in s and ("*" in s or base in KNOWN_LOGO_WORDS or base.startswith("VIR") or base.startswith("MI")):
        return "LOGOGRAM"
    if s in KNOWN_LOGO_WORDS or base in KNOWN_LOGO_WORDS:
        return "LOGOGRAM"
    if "-" not in s and SYL_RE.match(s) and len(s) <= 3:
        return "SYLLABOGRAM"
    if PN_SHAPE_RE.match(s):
        return "PN_SHAPED"
    return "OTHER"


def clean(rec):
    return [t for t in (rec.get("transliteratedWords") or [])
            if (t or "").strip() not in DIVIDERS]


print("\n=== KH ROUNDEL TOKEN CLASS DISTRIBUTION (by occurrence) ===")
cc = Counter()
for tid, rec in kh_roundels.items():
    for t in clean(rec):
        cc[classify(t)] += 1
tot = sum(cc.values())
for c, n in cc.most_common():
    print(f"  {c:<12} {n:>4} ({100*n/tot:.1f}%)")

print("\n=== HT Wa NODULE TOKEN CLASS DISTRIBUTION (by occurrence) ===")
ht_wa = {tid: rec for tid, rec in inscr.items() if tid.startswith("HTWa")}
cc2 = Counter()
for tid, rec in ht_wa.items():
    for t in clean(rec):
        cc2[classify(t)] += 1
tot2 = sum(cc2.values())
for c, n in cc2.most_common():
    print(f"  {c:<12} {n:>4} ({100*n/tot2:.1f}%)")

# also: classify each *distinct* token to verify
print("\n=== KH ROUNDEL: distinct token -> class ===")
seen = {}
for tid, rec in kh_roundels.items():
    for t in clean(rec):
        seen[t] = classify(t)
for t, c in sorted(seen.items(), key=lambda x: x[1]):
    print(f"  {c:<12} {t!r}")
