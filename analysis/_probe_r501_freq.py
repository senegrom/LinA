"""Probe: rank *NNN signs by corpus frequency; learn bare vs compound encoding.

Counts every *NNN sign occurrence (as a CONSTITUENT, split on -/+) and also
how many of those occurrences are BARE (token == '*NNN') vs in-compound.
GUARD: *NNN is a sign id, NOT a numeral (the R464 trap).
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
raw = json.loads(DATA.read_text(encoding="utf-8"))

STAR_RE = re.compile(r"\*\d+[A-Za-z]?")
DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈", "|", ":"}


def raw_tokens(rec):
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])]


def split_signs(tok):
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok)
            if p.strip("[]()?'\" ")]


# occurrence-count of each *NNN sign as a constituent
total_occ = Counter()          # any occurrence (constituent)
bare_occ = Counter()           # token == '*NNN'
compound_occ = Counter()       # appears inside a multi-sign token
ligature_occ = Counter()       # appears inside a '+' token
docs_with = defaultdict(set)   # distinct docs

n_records = 0
for tid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    n_records += 1
    toks = raw_tokens(rec)
    for t in toks:
        if t in SEP:
            continue
        stars_in_token = set(STAR_RE.findall(t))
        if not stars_in_token:
            continue
        is_bare = bool(re.fullmatch(r"\*\d+[A-Za-z]?", t))
        is_lig = "+" in t
        for s in stars_in_token:
            total_occ[s] += 1
            docs_with[s].add(tid)
            if is_bare and t == s:
                bare_occ[s] += 1
            else:
                compound_occ[s] += 1
                if is_lig:
                    ligature_occ[s] += 1

print(f"records: {n_records}")
print(f"distinct *NNN signs: {len(total_occ)}")
print()
print(f"{'sign':8s} {'occ':>4s} {'docs':>4s} {'bare':>4s} {'cmpd':>4s} {'lig':>4s}")
print("-" * 40)
for s, c in total_occ.most_common(40):
    print(f"{s:8s} {c:4d} {len(docs_with[s]):4d} {bare_occ[s]:4d} "
          f"{compound_occ[s]:4d} {ligature_occ[s]:4d}")

# sanity: is the integer 304 (etc.) ever a bare numeral token?
print()
print("TRAP CHECK -- tokens that are a bare 3-digit number 300-371 (would be a")
print("numeral contaminating a sign count):")
trap = Counter()
for rec in raw.values():
    if not isinstance(rec, dict):
        continue
    for t in raw_tokens(rec):
        if re.fullmatch(r"\d{3}", t) and 300 <= int(t) <= 399:
            trap[t] += 1
print(f"  {dict(trap) if trap else 'NONE'}")
