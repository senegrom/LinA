"""R500: confirm normalize-then-is_numeral fixes the subscript hazard, and
quantify how many cult/admin types are affected by the fix."""
from __future__ import annotations
import json, re, sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
AEGEAN_SEP = {0x10100, 0x10101, 0x10102}
SUBSCRIPT_MAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                 "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
SUPERSCRIPT_MAP = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
                   "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}


def norm_subscript(s: str) -> str:
    """Map subscript digits to ascii (RA₂ -> RA2). Leaves superscripts &
    fraction glyphs alone so true fractions (¹⁄₂) still read as numerals."""
    return "".join(SUBSCRIPT_MAP.get(c, c) for c in s)


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if all(ord(c) in AEGEAN_SEP for c in s):
        return False
    # A token with any latin letter or '*' is a SIGN, never a numeral.
    if re.search(r"[A-Za-z*]", s):
        return False
    if s.isdigit():
        return True
    if re.match(r"^\d+([/⁄.]\d+)?$", s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F and ord(c) not in AEGEAN_SEP for c in s):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈") or s.startswith("."):
        return True
    if "mina" in s.lower():
        return True
    return False


print("CORRECTED is_numeral (letter/asterisk guard FIRST):")
for s in ["RA2", "RA₂", "SA-RA₂", "PA₃", "TA₂", "*301", "*23M", "KU-RO",
          "197", "₂", "²", "¹⁄₂", "³⁄₄", "≈ ¹⁄₆", "CYP+D"]:
    print(f"  raw={s!r:10s} norm={norm_subscript(s)!r:10s} "
          f"is_numeral(norm)={is_numeral(norm_subscript(s))}")

# How many tokens does the fix RESCUE (would be stripped by old, kept by new)?
SEP_CHARS = {"", "\n", "\U0001076b", "\U00010101", "\U00010100", "\U00010102",
             "—", "–", "?", "𐄁", "[", "]", "・", "·", "𐄂", "|", ":"}


def old_is_numeral(s: str) -> bool:
    # R425 original: NO letter guard, raw token
    s = (s or "").strip()
    if not s:
        return False
    if all(ord(c) in AEGEAN_SEP for c in s):
        return False
    if s.isdigit():
        return True
    if re.match(r"^\d+([/⁄.]\d+)?$", s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F and ord(c) not in AEGEAN_SEP for c in s):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈") or s.startswith("."):
        return True
    if "mina" in s.lower():
        return True
    return False


rescued = Counter()
for rec in INSCR.values():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s or s in SEP_CHARS:
            continue
        n = norm_subscript(s)
        if old_is_numeral(s) and not is_numeral(n):
            rescued[n] += 1
print(f"\nTOKENS RESCUED by the fix (old=numeral, new=KEPT): "
      f"{len(rescued)} types, {sum(rescued.values())} occ")
for s, c in rescued.most_common():
    print(f"  {s!r:18s} n={c}")
