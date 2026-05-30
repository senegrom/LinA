"""Probe: inspect data structure + enumerate every *NNN sign that EVER appears
standalone-and-numeral-adjacent (the count-unit candidate set for R440)."""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
data = json.loads(DATA.read_text(encoding="utf-8"))

vals = [v for v in data.values() if isinstance(v, dict)]
print("N records:", len(vals))
print("keys:", sorted(vals[0].keys()))
print()
# show a couple of full records
for tid, rec in list(data.items())[:2]:
    if not isinstance(rec, dict):
        continue
    print(tid, "::")
    for k, v in rec.items():
        print("   ", k, "=", repr(v)[:160])
    print()

# ---- numeral helper (R439-correct: exclude U+1076B + subscripts) ----
DAMAGE = "\U0001076b"
SUBSCRIPT_DIGITS = set("₀₁₂₃₄₅₆₇₈₉")
FRAC_GLYPHS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")
WS = {"", "\n", "𐄁", "—", "–", DAMAGE, "\U00010101", "\U00010100", "?"}


def _is_aegean_numeral_char(c):
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c)
        return True
    except (ValueError, TypeError):
        return False


def is_numeral(s):
    s = (s or "").strip()
    if not s or s in WS:
        return False
    if LATIN.search(s):
        return False
    if NUM_RE.match(s):
        return True
    if any(_is_aegean_numeral_char(c) for c in s):
        return True
    if any(c in FRAC_GLYPHS for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    if s and all(c in SUBSCRIPT_DIGITS for c in s):
        return True
    return False


STAR_RE = re.compile(r"\*\d+[A-Za-z]?")
star_total = Counter()           # every *NNN sign, raw token freq containing it
star_standalone = Counter()      # token == '*NNN' exactly
star_standalone_numadj = Counter()  # token == '*NNN' AND next token numeral

for rec in vals:
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    cleaned = [t for t in tw if t and t not in WS]
    for j, t in enumerate(cleaned):
        for m in set(STAR_RE.findall(t)):
            star_total[m] += 1
        # standalone *NNN
        if STAR_RE.fullmatch(t):
            star_standalone[t] += 1
            nxt = cleaned[j + 1] if j + 1 < len(cleaned) else ""
            if is_numeral(nxt):
                star_standalone_numadj[t] += 1

print("=" * 70)
print("EVERY *NNN sign with >=1 STANDALONE-numeral-adjacent use (count-unit cand):")
print(f"{'sign':10s} {'tot':>5s} {'SA':>5s} {'SA+num':>7s}")
cands = sorted(star_standalone_numadj, key=lambda s: -star_standalone_numadj[s])
for s in cands:
    print(f"{s:10s} {star_total[s]:5d} {star_standalone.get(s,0):5d} "
          f"{star_standalone_numadj[s]:7d}")
print()
print("Total distinct *NNN signs in corpus:", len(star_total))
print("Distinct *NNN with >=2 standalone-num-adjacent:",
      sum(1 for s in star_standalone_numadj if star_standalone_numadj[s] >= 2))
print()
# the task-named candidates -- report each
NAMED = ["*301", "*304", "*305", "*306", "*307", "*310", "*311", "*312",
         "*118", "*188", "*86", "*22F", "*21F"]
print("Task-named candidates: standalone / standalone-numadj / total")
for s in NAMED:
    print(f"  {s:8s} SA={star_standalone.get(s,0):3d} "
          f"SA+num={star_standalone_numadj.get(s,0):3d} tot={star_total.get(s,0):3d}")
