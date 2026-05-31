"""Probe: exact slot relationship KU-NI-SU <-> GRA, and NI contexts."""
from __future__ import annotations
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
with open(DATA, "r", encoding="utf-8") as f:
    inscr = json.load(f)


def show(tid, rec, hi=None):
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    # collapse newlines to ' / '
    out = []
    for t in tw:
        if t == "\n":
            out.append("/")
        elif t == "":
            continue
        else:
            out.append(t)
    line = " ".join(out)
    print(f"  [{tid}] ({rec.get('site')}, {rec.get('support')}): {line}")


print("=== Inscriptions containing KU-NI-SU ===")
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    if "KU-NI-SU" in tw:
        show(tid, rec)

print("\n=== Inscriptions containing GRA+K+L (the KU-NI-SU co-occurrent) ===")
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    if any("GRA+K+L" in t or t == "GRA+K" for t in tw):
        show(tid, rec)

print("\n=== A sample of bare-GRA inscriptions (first 8) ===")
n = 0
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    if "GRA" in tw:
        show(tid, rec)
        n += 1
        if n >= 8:
            break

print("\n=== Inscriptions containing bare NI (first 15) + supports ===")
n = 0
import collections
ni_support = collections.Counter()
ni_neighbours = collections.Counter()
for tid, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    if "NI" in tw:
        ni_support[(rec.get("support") or "").strip()] += 1
        # neighbours
        for i, t in enumerate(tw):
            if t == "NI":
                # right neighbour skipping blanks
                for j in range(i+1, len(tw)):
                    if tw[j] in ("", "\n"):
                        continue
                    ni_neighbours[tw[j]] += 1
                    break
        if n < 15:
            show(tid, rec)
            n += 1

print("\n--- NI support distribution ---")
for s, c in ni_support.most_common():
    print(f"  {s!r}: {c}")
print("\n--- NI right-neighbour distribution (top 20) ---")
for t, c in ni_neighbours.most_common(20):
    print(f"  {t!r}: {c}")
