"""R465 sanity checks before finalising:
  1. Confirm OLIV / NI(fig) / BOS / OVIS / CAP / SUS bare-vs-lig counts (frozen?).
  2. Confirm VIR+[?] (the 'unknown' adjunct) really is the GORILA '[?]' editorial
     undetermined-adjunct, not a parse artifact.
  3. Re-derive the shared-pool null intuition: print, per base, the
     concentration (top-adjunct share) to show adjuncts are base-CLUSTERED
     (which is WHY observed distinct < shuffled distinct).
  4. A WITHIN-BASE saturation check: shuffle each base's own adjunct-occurrence
     stream and plot distinct-count growth -> does OLE keep gaining adjuncts
     (open paradigm) or saturate (closed set)?  Compare slope across bases.
"""
from __future__ import annotations

import collections
import json
import random
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
       "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
def ns(t): return "".join(SUB.get(c, c) for c in t)
STAR = re.compile(r"^\*\d+[A-Za-z]?$")
AB = {"A","E","I","O","U","DA","DE","DI","DO","DU","JA","JE","JU","JO","JI",
      "KA","KE","KI","KO","KU","MA","ME","MI","MO","MU","NA","NE","NI","NO","NU",
      "PA","PE","PI","PO","PU","QA","QE","QI","QO","RA","RE","RI","RO","RU",
      "SA","SE","SI","SO","SU","TA","TE","TI","TO","TU","WA","WE","WI","WO",
      "ZA","ZE","ZO","ZU","RA2","RA3","PA3","PU2","TA2","QA2","NWA","TWE","TWO",
      "DWE","DWO","RAI","SU2","TE2","AU","A2","AI"}
COMM = {"GRA","VIN","VINb","OLE","CYP","OLIV","OLIVb","VIR","MUL","FIC","FIG",
        "VAS","TEL","TELA","LANA","AROM","CROC","HIDE","BOS","BOSm","BOSf",
        "OVIS","OVISm","OVISf","SUS","SUSm","SUSf","CAP","CAPm","CAPf","EQU","NI"}

def is_star(s): return bool(STAR.match(ns(s)))
def is_comm(s):
    n = ns(s)
    if n in AB: return False
    if n in COMM: return True
    return bool(re.fullmatch(r"[A-Z][A-Za-z0-9]*", n)) and len(re.sub(r"[a-z0-9]","",n))>=3
def is_logo(s): return is_comm(s) or is_star(s)

BR = re.compile(r"[\[\]\(\)'\"]")
def cp(p): return BR.sub("", p).strip()

# 1. bare vs lig for the "frozen" candidates
print("=== 1. BARE vs LIG for frozen-candidate logograms ===")
counts = collections.defaultdict(lambda: [0, 0])  # base -> [bare, lig]
for rec in data.values():
    if not isinstance(rec, dict): continue
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s: continue
        n = ns(s)
        # find logogram-headed '+' segments
        haslig = False
        for chunk in n.split("-"):
            if "+" in chunk:
                parts = [cp(p) for p in chunk.split("+") if cp(p)]
                if parts and is_logo(parts[0]):
                    counts[parts[0]][1] += 1
                    haslig = True
        if not haslig and "+" not in n:
            c = cp(n)
            if is_logo(c):
                counts[c][0] += 1
for b in ["OLIV","OLIVb","NI","FIC","BOS","BOSm","BOSf","OVIS","OVISm","OVISf",
          "CAP","CAPm","CAPf","SUS","EQU","VAS","AROM","CROC","MUL","FAR"]:
    if b in counts:
        print(f"   {b:<8} bare={counts[b][0]:>4}  lig={counts[b][1]:>3}")
print("   (any commodity base with lig=0 is FROZEN)")

# 2. VIR+[?] verification -- print raw tokens
print("\n=== 2. RAW tokens with VIR + bracket-? (is '[?]' the GORILA undetermined?) ===")
seen = collections.Counter()
for rec in data.values():
    if not isinstance(rec, dict): continue
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s.startswith("VIR+["):
            seen[s] += 1
for s, c in seen.most_common(12):
    print(f"   {s!r:<28} {c}   chars={[hex(ord(ch)) for ch in s[:9]]}")

# 3. concentration: top-adjunct share per base (why obs<shuffle)
print("\n=== 3. ADJUNCT CONCENTRATION per ligaturing commodity base ===")
adj = collections.defaultdict(collections.Counter)
for rec in data.values():
    if not isinstance(rec, dict): continue
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        n = ns(s)
        for chunk in n.split("-"):
            if "+" not in chunk: continue
            parts = [cp(p) for p in chunk.split("+") if cp(p)]
            if not parts or not is_logo(parts[0]): continue
            base = parts[0]
            for a in parts[1:]:
                adj[base][a if a not in ("","?") else "?"] += 1
for b in ["OLE","GRA","CYP","VIR","HIDE","VIN"]:
    c = adj[b]
    tot = sum(c.values())
    distinct = len(c)
    top = c.most_common(1)[0] if c else ("-",0)
    # Simpson-style concentration: sum p_i^2
    simpson = sum((v/tot)**2 for v in c.values()) if tot else 0
    print(f"   {b:<5} ligTok={tot:<4} distinct={distinct:<3} top={top[0]}({top[1]}) "
          f"topShare={100*top[1]/tot:>4.0f}%  Simpson={simpson:.2f}")

# 4. within-base saturation: expected distinct adjuncts vs #tokens drawn
#    (rarefaction of each base's OWN stream).  Slope at the end ~ openness.
print("\n=== 4. WITHIN-BASE rarefaction (distinct adjuncts vs tokens drawn) ===")
rng = random.Random(7)
for b in ["OLE","GRA","CYP","VIR","HIDE","VIN"]:
    stream = []
    for a, n in adj[b].items():
        stream += [a]*n
    if len(stream) < 3:
        print(f"   {b:<5} N<3, skip"); continue
    N = len(stream)
    # average rarefaction curve over 400 shuffles
    REP = 400
    curve = [0.0]*(N+1)
    for _ in range(REP):
        rng.shuffle(stream)
        seen=set();
        for k in range(1, N+1):
            seen.add(stream[k-1])
            curve[k]+=len(seen)
    curve=[x/REP for x in curve]
    # sample points
    pts=[1, max(1,N//4), max(1,N//2), max(1,3*N//4), N]
    desc=", ".join(f"{k}:{curve[k]:.1f}" for k in pts)
    tail_slope = curve[N]-curve[max(1,N-3)]  # new types in last ~3 draws
    print(f"   {b:<5} N={N:<4} distinct={curve[N]:.0f}  curve[{desc}]  "
          f"tailSlope(last3)={tail_slope:.2f}  ({'OPEN' if tail_slope>0.4 else 'SATURATED'})")
