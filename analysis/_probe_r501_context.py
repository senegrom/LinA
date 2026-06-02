"""Probe: context for the candidate second-tier *NNN signs.

For each candidate: bare-vs-compound forms, numeral adjacency of bare form,
support distribution, the docs where bare 3-digit numerals occur (trap),
and the in-compound form inventory.
"""
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
raw = json.loads(DATA.read_text(encoding="utf-8"))

DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈", "|", ":"}
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SUB = set("₀₁₂₃₄₅₆₇₈₉")
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")


def _aeg_num(c):
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c)
        return True
    except (ValueError, TypeError):
        return False


def is_numeral(s):
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s) or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(_aeg_num(c) for c in s):
        return True
    if any(c in FRAC for c in s) or "⁄" in s:
        return True
    if re.match(r"^\.\d+$", s):
        return True
    if s and all(c in SUB for c in s):
        return True
    return False


def raw_tokens(rec):
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])]


def split_signs(tok):
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok)
            if p.strip("[]()?'\" ")]


CANDS = ["*304", "*188", "*118", "*86", "*306", "*21F", "*305", "*307",
         "*308", "*311", "*34", "*323", "*401", "*164", "*22F", "*411",
         "*310", "*516", "*312"]

for s in CANDS:
    forms = Counter()
    bare_next = Counter()      # next-token after bare form
    bare_numadj = 0
    bare_total = 0
    supports = Counter()
    sites = Counter()
    docs = set()
    for tid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        toks = raw_tokens(rec)
        present = False
        for i, t in enumerate(toks):
            if t in SEP:
                continue
            if s not in t:
                continue
            if re.search(re.escape(s) + r"(?![0-9A-Za-z])", t) is None and t != s:
                # ensure we matched the whole sign id, not a prefix of a longer id
                if s not in set(re.findall(r"\*\d+[A-Za-z]?", t)):
                    continue
            present = True
            forms[t] += 1
            if t == s:
                bare_total += 1
                j = i + 1
                while j < len(toks) and (not toks[j] or toks[j] in SEP):
                    j += 1
                nxt = toks[j] if j < len(toks) else ""
                bare_next[nxt or "<end>"] += 1
                if is_numeral(nxt):
                    bare_numadj += 1
        if present:
            docs.add(tid)
            supports[(rec.get("support") or "?").strip()] += 1
            sites[(rec.get("site") or "?").strip()] += 1
    print("=" * 70)
    print(f"{s}  | docs={len(docs)} bare={bare_total} bare+num={bare_numadj}")
    print(f"  forms: {dict(forms.most_common(12))}")
    print(f"  bare-next-token: {dict(bare_next.most_common(8))}")
    print(f"  supports: {dict(supports.most_common(6))}")
    print(f"  sites: {dict(sites.most_common(6))}")
print("=" * 70)

# Investigate the trap docs: bare numerals 300/335/353
print("\nTRAP DOCS (bare 3-digit numeral tokens) -- confirm these are NOT signs:")
for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    toks = raw_tokens(rec)
    for i, t in enumerate(toks):
        if re.fullmatch(r"\d{3}", t) and 300 <= int(t) <= 399:
            ctx = [x for x in toks[max(0, i - 3):i + 4]]
            print(f"  {tid}: ...{ctx}...  support={rec.get('support')!r}")
