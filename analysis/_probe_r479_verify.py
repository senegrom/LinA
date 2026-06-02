"""Probe 5 (verification): confirm the HT20 *21M fraction, and break down the
*22 family counts by admin vs cult so the 192 / mean 13.7 is not misleading.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))


def tw_of(r):
    return [str(t) for t in (r.get("transliteratedWords") or [])]


# HT20 raw
print("HT20 transliteratedWords:")
print("  ", tw_of(data["HT20"]))
print()

# *22 family: list every standalone *22F/*22M with its count + support context
print("*22 family standalone counts (token, count, support):")
admin_vals, cult_vals = [], []
for tid, r in data.items():
    if not isinstance(r, dict):
        continue
    tw = tw_of(r)
    sup = (r.get("support") or "").strip()
    is_cult = "vessel" in sup.lower() or "stone" in sup.lower()
    for j, tok in enumerate(tw):
        ts = tok.strip()
        if ts in ("*22F", "*22M"):
            # next real
            nxt = ""
            k = j + 1
            while k < len(tw):
                c = tw[k].strip()
                if c in ("\U00010101", "\U00010100", "\n", ""):
                    k += 1
                    continue
                nxt = c
                break
            print(f"   {ts:5s} next={nxt!r:8s} @{tid:10s} {sup[:16]:16s} "
                  f"{'CULT' if is_cult else 'admin'}")
            import re
            if re.match(r"^\d+$", nxt.replace("\U0001076b", "")):
                v = int(nxt.replace("\U0001076b", ""))
                (cult_vals if is_cult else admin_vals).append(v)
print()
print(f"  *22 admin counted values: {sorted(admin_vals)} sum={sum(admin_vals)}")
print(f"  *22 cult  counted values: {sorted(cult_vals)} sum={sum(cult_vals)}")
print()
print("DONE PROBE 5")
