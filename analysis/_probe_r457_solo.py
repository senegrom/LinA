"""Probe: reconcile R457 CYP-solo (19) + CYP-multi (34) != 58 CYP tablets.
Which CYP tablets does commodity_of() catch NO CYP token on?"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
       "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def ns(t):
    return "".join(SUB.get(c, c) for c in t)


def is_cyp(t):
    return isinstance(t, str) and "CYP" in ns(t)


BASE = {"CYP": "CYP"}


def commodity_of(tok):
    if not isinstance(tok, str):
        return None
    n = ns(tok)
    return BASE.get(n.split("+")[0].split("-")[0]) or BASE.get(n.split("+")[0])


cyp_tablets = []
none_caught = []
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    cyptoks = [t.strip() for t in tw if isinstance(t, str) and is_cyp(t)]
    if not cyptoks:
        continue
    cyp_tablets.append(tid)
    if not any(commodity_of(t) == "CYP" for t in cyptoks):
        none_caught.append((tid, cyptoks))

print("Total CYP-bearing tablets:", len(cyp_tablets))
print("CYP tablets where commodity_of catches NO CYP token (dropped from "
      "solo/multi build):", len(none_caught))
for tid, toks in none_caught:
    print("  ", tid, toks)
