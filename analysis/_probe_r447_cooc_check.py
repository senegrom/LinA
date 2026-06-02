"""Probe: confirm the co-occurrence pattern (do any two distinct *313 grades
share a tablet?) and check whether *313 grades are preceded by personal names
vs commodity/section context. Also check whether HT89/HT94a/HT127b rosters are
'one-entry-per-line' lists summed by KU-RO."""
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

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm(t):
    return "".join(SUB.get(c, c) for c in t)


GRADES = ["VIR+*313a", "VIR+*313b", "VIR+*313c"]

# Which grades appear on which tablet?
print("=== GRADE x TABLET co-occurrence matrix ===")
tablet_grades = collections.defaultdict(set)
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks = [norm(str(t).strip()) for t in (rec.get("transliteratedWords") or [])]
    for g in GRADES:
        if g in toks:
            tablet_grades[tid].add(g)
for tid, gs in tablet_grades.items():
    # collapse a/b/c suffix; base tablet (strip trailing a/b for side)
    print(f"  {tid:8s} ({rec.get('site') if (rec:=INSCR.get(tid)) else '?'}): "
          f"{sorted(gs)}")

# tablet-base level (HT94a + HT94b are two sides of HT94)
print("\n=== Grades grouped by tablet-BASE (sides merged) ===")
base_grades = collections.defaultdict(set)
for tid, gs in tablet_grades.items():
    base = re.sub(r"[ab]$", "", tid)
    base_grades[base] |= gs
for base, gs in base_grades.items():
    print(f"  {base:8s}: {sorted(gs)}   ({len(gs)} distinct grades)")

multi = [b for b, gs in base_grades.items() if len(gs) >= 2]
print(f"\nTablets carrying >=2 DISTINCT grades: {multi if multi else 'NONE'}")

# What precedes each *313 occurrence? PN-like (syllabic word) vs logogram/number?
print("\n=== What immediately PRECEDES each *313 occurrence ===")
AB = {"A","E","I","O","U","DA","DE","DI","DO","DU","JA","JE","JU","JO","JI",
      "KA","KE","KI","KO","KU","MA","ME","MI","MO","MU","NA","NE","NI","NO","NU",
      "PA","PE","PI","PO","PU","QA","QE","QI","QO","RA","RE","RI","RO","RU","SA",
      "SE","SI","SO","SU","TA","TE","TI","TO","TU","WA","WE","WI","WO","ZA","ZE",
      "ZO","ZU","RA2","RA3","PA3","PU2","TA2","QA2","A2","AI","AU"}
WS = {"", "𐄁", "—", "–"}
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    toks_raw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    toks = [norm(t) for t in toks_raw]
    for j, t in enumerate(toks):
        if t in GRADES:
            # previous non-ws token
            prev = ""
            for k in range(j - 1, -1, -1):
                if toks[k] not in WS:
                    prev = toks[k]
                    break
            nxt = ""
            for k in range(j + 1, len(toks)):
                if toks[k] not in WS:
                    nxt = toks[k]
                    break
            # is prev a PN (multi-syllable hyphenated word of AB signs)?
            units = prev.split("-")
            is_pn = len(units) >= 1 and all(u in AB for u in units) and prev != ""
            print(f"  {tid:8s} {t:12s} prev={prev!r:14s} (PN-like={is_pn})  "
                  f"next={nxt!r}")

# For the HT rosters: list every (entry, number) pair to show list structure
print("\n=== ROSTER STRUCTURE: (token, following-number) pairs for HT89/HT94a/HT127b/HT100/KH7a ===")
NUMRE = re.compile(r"^\d+$")
for tid in ["HT89", "HT100", "HT94a", "HT127b", "KH7a"]:
    rec = INSCR.get(tid)
    if not isinstance(rec, dict):
        continue
    toks = [norm(str(t).strip()) for t in (rec.get("transliteratedWords") or [])]
    print(f"\n  {tid} ({rec.get('site')}, scribe={rec.get('scribe')!r}):")
    pairs = []
    i = 0
    while i < len(toks):
        t = toks[i]
        if t in WS or t == "":
            i += 1
            continue
        # gather following number(s)/fractions
        nums = []
        k = i + 1
        while k < len(toks) and (NUMRE.match(toks[k]) or
                                 any(c in "¹²³⁴⁵⁶⁷⁸⁹⁰⁄½⅓¼¾⅛⅙⅔" for c in toks[k])
                                 or toks[k].startswith("≈") or "mina" in toks[k]):
            if toks[k] not in WS:
                nums.append(toks[k])
            k += 1
        pairs.append((t, " ".join(nums)))
        i = k if k > i + 1 else i + 1
    for ent, num in pairs:
        mark = "  <== *313" if ent in GRADES else (
            "  <== KU-RO total" if "KU-RO" in ent or "KI-RO" in ent else "")
        print(f"      {ent:24s} {num}{mark}")
