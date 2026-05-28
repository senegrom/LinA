"""For each of the 4 signature logograms, show full per-attestation listing
with scribe/support/findspot."""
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
    inscr = json.load(f)

NUM_RE = re.compile(r"^\d+$")
def is_numeral_token(s):
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    return False

def is_punct_or_blank(s):
    s = (s or "").strip()
    return (not s) or s == "\n" or s == "𐄁" or s == "—"

SIG_LOGOS = ["*411-VS", "*164", "CYP", "*401"]

# Khania records sorted by tid number
def kh_key(tid):
    m = re.match(r"KH(\d+)", tid)
    return int(m.group(1)) if m else 99999

khania_tids = sorted(
    [t for t, r in inscr.items()
     if isinstance(r, dict) and (r.get("site") or "").strip() == "Khania"],
    key=kh_key,
)

for lg in SIG_LOGOS:
    print(f"=== {lg} attestations at Khania ===")
    n = 0
    by_scribe = collections.Counter()
    by_support = collections.Counter()
    for tid in khania_tids:
        rec = inscr[tid]
        tw = rec.get("transliteratedWords") or []
        for t in tw:
            s = str(t).strip()
            if s == lg or s.split("+")[0] == lg:
                sc = (rec.get("scribe") or "(unassigned)").strip() or "(unassigned)"
                sup = (rec.get("support") or "(none)").strip() or "(none)"
                # normalize scribe variant
                sc_norm = sc.replace("H Wc Scribe 54", "KH Wc Scribe 54")
                n += 1
                by_scribe[sc_norm] += 1
                by_support[sup] += 1
                break  # one per inscription
    print(f"  {lg}: n_inscr={n}")
    print(f"  by support: {dict(by_support)}")
    print(f"  by scribe (normalized H->KH Scribe 54):")
    for k, v in by_scribe.most_common():
        print(f"      {k:<28} {v}")
    print()

# Also output the full transliteratedWords for each *411-VS attestation to confirm
# format
print("=== *411-VS full inscriptions ===")
for tid in khania_tids:
    rec = inscr[tid]
    tw = rec.get("transliteratedWords") or []
    found = False
    for t in tw:
        s = str(t).strip()
        if s == "*411-VS" or s.split("+")[0] == "*411-VS":
            found = True
            break
    if found:
        sc = rec.get("scribe")
        sup = rec.get("support")
        print(f"  {tid:<10} scribe={sc!s:<25} support={sup!s:<14}")
        print(f"            trans={tw}")
print()

# *164 full
print("=== *164 full inscriptions ===")
for tid in khania_tids:
    rec = inscr[tid]
    tw = rec.get("transliteratedWords") or []
    found = False
    for t in tw:
        s = str(t).strip()
        if s == "*164" or s.split("+")[0] == "*164":
            found = True
            break
    if found:
        sc = rec.get("scribe")
        sup = rec.get("support")
        print(f"  {tid:<10} scribe={sc!s:<25} support={sup!s:<14}")
        print(f"            trans={tw}")
