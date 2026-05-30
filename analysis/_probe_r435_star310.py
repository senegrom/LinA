"""Probe: is *310 a logogram-class sign? Inspect all *310 tokens corpus-wide,
their numeral-adjacency, and whether *310 ever appears standalone as a
count-unit (like *306). Also check what prior rounds say about *310."""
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
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WS = {"", "\n", "𐄁", "—", "≈", "?", " "}
NUM_RE = re.compile(r"^\d+$")
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")
DAMAGE = "\U0001076b"


def norm(t):
    return "".join(SUB.get(c, c) for c in t)


def is_num(s):
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "-" in s:
        return False
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


# all tokens containing *310 corpus-wide
forms = Counter()
recs = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = [norm(str(t).strip()) for t in (rec.get("transliteratedWords") or [])
          if str(t).strip() not in WS]
    hits = [t for t in tw if "*310" in t]
    if hits:
        recs.append((tid, rec.get("site", ""), rec.get("support", ""), tw, hits))
        for h in hits:
            forms[h] += 1

print("All *310-bearing token FORMS (corpus-wide):")
for f, n in forms.most_common():
    print(f"  {n:3d}  {f}")
print()
print(f"Records with any *310 token: {len(recs)}")
for tid, site, sup, tw, hits in recs:
    print(f"  {tid:12s} {site:14s} {sup:14s} hits={hits}")
    # numeral adjacency for each hit
    for j, t in enumerate(tw):
        if "*310" not in t:
            continue
        nxt = tw[j + 1] if j + 1 < len(tw) else ""
        prv = tw[j - 1] if j - 1 >= 0 else ""
        print(f"      pos {j}/{len(tw)-1}: prev={prv!r} tok={t!r} next={nxt!r} "
              f"num-after={is_num(nxt)}")
print()

# Does *310 EVER appear standalone (like a logogram *306 does)?
standalone = forms.get("*310", 0)
print(f"'*310' standalone token count: {standalone}")
print(f"Distinct *310-bearing forms: {len(forms)}")
