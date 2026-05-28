"""R375 probe: full left/right neighbours, support/site distribution."""
import json
import re
import sys
import collections
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)

NUM_RE = re.compile(r"^\d+$")
FRAC_TOKENS = {
    "¹⁄₂", "¹⁄₃", "¹⁄₄", "¹⁄₅", "¹⁄₆", "¹⁄₇", "¹⁄₈", "¹⁄₁₆",
    "²⁄₃", "²⁄₅", "³⁄₄", "³⁄₈", "³⁄₅", "⁴⁄₅",
}

def is_numeral_token(s):
    s = s.strip()
    if not s: return False
    if NUM_RE.match(s): return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s): return True
    if s in FRAC_TOKENS or "⁄" in s: return True
    if s.startswith("≈"): return True
    if re.match(r"^\.\d+$", s): return True
    return False

def is_punct_or_blank(s):
    s = s.strip()
    return (not s) or s == "\n" or s == "𐄁" or s == "—"


# Collect left+right neighbours of standalone NI
left_counter = collections.Counter()
right_counter = collections.Counter()
left_logo_counter = collections.Counter()
support_counter = collections.Counter()
site_counter = collections.Counter()
co_logo_counter = collections.Counter()
quantities = []
n_standalone = 0
n_inscr_logo = 0
inscr_with_logo = set()

LOGOS_SET = {"GRA", "VIN", "OLE", "OLIV", "CYP", "FIC", "VIR", "HIDE",
             "AROM", "CROC", "LANA", "FAR", "VAS", "TEL", "TELA",
             "BOS", "BOSm", "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf",
             "SUS", "EQU", "MUL", "AES", "AUR"}

for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    sup = (rec.get("support") or "").strip()
    site = (rec.get("site") or "").strip()
    tw = rec.get("transliteratedWords") or []
    norm = [str(w).strip() for w in tw]

    found_standalone = False
    for i, t in enumerate(norm):
        if is_punct_or_blank(t) or is_numeral_token(t):
            continue
        base = t.split("+")[0]
        if base != "NI":
            continue
        n_standalone += 1
        found_standalone = True
        # left non-blank/non-punct
        left = None
        for j in range(i - 1, -1, -1):
            tj = norm[j]
            if is_punct_or_blank(tj):
                continue
            left = tj
            break
        # right non-blank
        right = None
        for j in range(i + 1, len(norm)):
            tj = norm[j]
            if is_punct_or_blank(tj):
                continue
            right = tj
            break
        left_counter[left or "(NONE)"] += 1
        right_counter[right or "(NONE)"] += 1
        # If left is a non-numeral, count it as preceding token
        if left and not is_numeral_token(left):
            left_logo_counter[left] += 1
        # quantity
        if right and is_numeral_token(right):
            try:
                quantities.append((tid, int(right) if right.isdigit() else None, right))
            except Exception:
                quantities.append((tid, None, right))
    if found_standalone:
        inscr_with_logo.add(tid)
        support_counter[sup] += 1
        site_counter[site] += 1
        for tok in norm:
            if is_punct_or_blank(tok) or is_numeral_token(tok):
                continue
            base = tok.split("+")[0]
            if base in LOGOS_SET or base.startswith("*"):
                co_logo_counter[base] += 1

print(f"Total standalone NI tokens: {n_standalone}")
print(f"Inscriptions with standalone NI: {len(inscr_with_logo)}")
print()
print(f"Top 15 LEFT neighbours of standalone NI:")
for k, v in left_counter.most_common(15):
    short = k if len(k) < 60 else k[:57]+"..."
    print(f"  {short!r}: {v}")
print()
print(f"Top 15 RIGHT neighbours of standalone NI:")
for k, v in right_counter.most_common(15):
    print(f"  {k!r}: {v}")
print()
print(f"Support distribution (inscription-level):")
for k, v in support_counter.most_common(10):
    print(f"  {k}: {v}")
print()
print(f"Site distribution (inscription-level):")
for k, v in site_counter.most_common(10):
    print(f"  {k}: {v}")
print()
print(f"Co-occurring logograms (in NI inscriptions, by inscription):")
for k, v in co_logo_counter.most_common(15):
    print(f"  {k}: {v}")
