"""Probe R374 - examine numeral adjacency in transliteratedWords."""
import json
import sys
import collections
import re
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.load(open(DATA, encoding="utf-8"))

# Test: for OLE, GRA, VIN, what's adjacency-to-numeral rate at token-level?

# Patterns: token is a numeral if matches /^[0-9]+$/ or starts with fraction or is the Unicode numerals
NUM_RE = re.compile(r"^\d+$")
FRAC_TOKENS = {"¹⁄₂", "¹⁄₃", "¹⁄₄", "¹⁄₅", "¹⁄₆", "¹⁄₈", "¹⁄₁₆", "³⁄₄", "³⁄₈", "²⁄₃", "²⁄₅"}


def is_numeral_token(s):
    s = s.strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    # Linear A numerals U+10760..U+1077F
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if s in FRAC_TOKENS:
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        # like '≈ ¹⁄₆'
        return True
    return False


def is_logogram_token(s):
    """Token is a logogram if it has an asterisk OR matches known ALPHA logogram names."""
    s = s.strip()
    if not s:
        return False
    # Strip + suffix
    base = s.split("+")[0]
    if base.startswith("*"):
        return True
    return False


# For OLE specifically, count adjacency
def adjacency_check(label):
    inscr_w = 0
    inscr_w_adj = 0
    token_total = 0
    token_adj = 0
    for tid, rec in d.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        # Position-aware scan
        hit_inscr = False
        hit_adj_inscr = False
        for i, w in enumerate(tw):
            s = str(w).strip()
            base = s.split("+")[0]
            if base == label or s == label:
                hit_inscr = True
                token_total += 1
                # Look at neighbors
                left = tw[i-1].strip() if i > 0 else ""
                right = tw[i+1].strip() if i+1 < len(tw) else ""
                if is_numeral_token(left) or is_numeral_token(right):
                    token_adj += 1
                    hit_adj_inscr = True
        if hit_inscr:
            inscr_w += 1
            if hit_adj_inscr:
                inscr_w_adj += 1
    return inscr_w, inscr_w_adj, token_total, token_adj


for lab in ["OLE", "GRA", "VIN", "CYP", "VIR", "OLIV", "*301", "*304", "*411-VS", "FIC"]:
    iw, iwa, tt, ta = adjacency_check(lab)
    print(f"{lab:12s}: inscr {iw}, inscr-with-adj-num {iwa} ({100*iwa/iw if iw else 0:.0f}%);"
          f" tokens {tt}, token-with-adj {ta} ({100*ta/tt if tt else 0:.0f}%)")
