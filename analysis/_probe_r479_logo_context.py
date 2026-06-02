"""Probe 3: confirm logographic animal uses are NUMERAL-ADJACENT (counted
livestock), inventory ALL standalone animal logograms incl. OVIS/SUS/EQU,
and re-verify VIR/MUL on the corpus.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")


def is_numeral(tok):
    s = (tok or "").replace(DAMAGE, "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() and c.isascii() for c in s):
        return True
    return False


def tw_of(r):
    return [str(t) for t in (r.get("transliteratedWords") or [])]


def is_logo_standalone(ts):
    core = ts.replace(DAMAGE, "").strip()
    return bool(re.fullmatch(r"\*2[1-8][MF]?", core) or
                re.fullmatch(r"(OVIS|CAP|SUS|BOS|EQU)[mf]?", core))


def is_logo_ligature(ts):
    core = ts.replace(DAMAGE, "").strip()
    if "+" not in core:
        return False
    return bool(re.search(r"(OVIS|CAP|SUS|BOS|EQU|\*2[1-8])", core))


# Inventory: standalone animal logograms + their following numeral.
print("=" * 72)
print("STANDALONE/LIGATURE animal logograms with following-token (numeral?):")
print("=" * 72)
logo_rows = []
for tid, r in data.items():
    if not isinstance(r, dict):
        continue
    site = (r.get("site") or "").strip()
    sup = (r.get("support") or "").strip()
    tw = tw_of(r)
    for j, tok in enumerate(tw):
        ts = tok.strip()
        if not (is_logo_standalone(ts) or is_logo_ligature(ts)):
            continue
        # find next non-divider token
        nxt = ""
        k = j + 1
        while k < len(tw):
            c = tw[k].strip()
            if c in (WORD_DIV, WORD_DIV2, "\n", ""):
                k += 1
                continue
            nxt = c
            break
        logo_rows.append((tid, site, sup, ts, nxt, is_numeral(nxt)))

for tid, site, sup, ts, nxt, isn in logo_rows:
    flag = "NUM" if isn else "   "
    print(f"  {ts!r:14s} {flag} next={nxt!r:8s} @{tid:12s} {site[:14]:14s} {sup[:10]}")
print()
n_logo = len(logo_rows)
n_num = sum(1 for *_, isn in logo_rows if isn)
print(f"Total standalone/ligature animal-logogram tokens: {n_logo}")
print(f"  followed by a numeral (counted): {n_num} ({100*n_num/n_logo:.0f}%)")
print()

# Re-verify VIR / MUL.
print("=" * 72)
print("VIR / MUL re-verification on the current corpus:")
print("=" * 72)
person = collections.Counter()
person_inscr = collections.defaultdict(set)
SIGN_SPLIT = re.compile(r"[\-\+]")
for tid, r in data.items():
    if not isinstance(r, dict):
        continue
    for tok in tw_of(r):
        ts = tok.strip()
        signs = [p.strip("[]()") for p in SIGN_SPLIT.split(ts)]
        if "VIR" in signs or ts.startswith("VIR"):
            person["VIR"] += 1
            person_inscr["VIR"].add(tid)
        if "MUL" in signs or ts == "MUL":
            person["MUL"] += 1
            person_inscr["MUL"].add(tid)
        # also REC (LinB rec=child?), GAL
        for p in ("GAL", "REC"):
            if ts == p or p in signs:
                person[p] += 1
                person_inscr[p].add(tid)
for p in ("VIR", "MUL", "GAL", "REC"):
    print(f"  {p:6s}: tokens={person.get(p,0):4d}  inscriptions={len(person_inscr.get(p,set()))}")
print()
print("DONE PROBE 3")
