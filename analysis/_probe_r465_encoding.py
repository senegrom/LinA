"""R465 PROBE: learn the exact encoding of logograms, ligatures, adjuncts.

Goals:
  1. Print one HT-tablet record's keys + raw transliteratedWords.
  2. Enumerate ALL distinct tokens containing '+' (the ligature marker) and
     classify their left base (is it a logogram?).
  3. Enumerate all tokens that LOOK like a bare logogram (caps name or *NNN).
  4. Show how subscripts / brackets / damage appear in raw token reprs.
  5. Show the support / type fields available per record.
"""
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
data = json.loads(DATA.read_text(encoding="utf-8"))

print("N records:", len(data))
first_key = next(iter(data))
print("First key:", first_key)
print("First record keys:", list(data[first_key].keys()))
print()

# Dump a couple of logogram-rich HT tablets raw.
def find_rich(n=3):
    scored = []
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        score = sum(1 for t in tw if isinstance(t, str) and "+" in t)
        if score:
            scored.append((score, tid))
    scored.sort(reverse=True)
    return [tid for _, tid in scored[:n]]

print("=== RAW DUMP of ligature-rich records ===")
for tid in find_rich(4):
    rec = data[tid]
    print(f"\n--- {tid}  site={rec.get('site')!r} ---")
    for k, v in rec.items():
        if k == "transliteratedWords":
            continue
        sv = json.dumps(v, ensure_ascii=True)
        if len(sv) > 160:
            sv = sv[:160] + "..."
        print(f"   {k}: {sv}")
    tw = rec.get("transliteratedWords") or []
    print("   transliteratedWords (raw):")
    print("     ", [t for t in tw])
print()

# Which keys hold support/type info?
print("=== keys present across all records (freq) ===")
keyct = collections.Counter()
for rec in data.values():
    if isinstance(rec, dict):
        for k in rec:
            keyct[k] += 1
for k, c in keyct.most_common():
    print(f"   {k:<28} {c}")
print()

# Inspect candidate support / type fields' value distributions.
for field in ("support", "type", "documentType", "objectType", "category",
              "class", "scribe", "findspot", "material"):
    vals = collections.Counter()
    for rec in data.values():
        if isinstance(rec, dict) and field in rec:
            v = rec[field]
            vals[str(v) if not isinstance(v, (dict, list)) else type(v).__name__] += 1
    if vals:
        print(f"=== field {field!r} value distribution (top 20) ===")
        for v, c in vals.most_common(20):
            print(f"   {v!r:<40} {c}")
        print()

# All '+' tokens, grouped by LEFT base.
print("=== ALL '+' (ligature) TOKENS by LEFT base ===")
plus_by_base = collections.defaultdict(collections.Counter)
plus_total = collections.Counter()
for rec in data.values():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        if isinstance(t, str) and "+" in t:
            plus_total[t.strip()] += 1
            base = t.strip().split("+")[0]
            plus_by_base[base][t.strip()] += 1

print(f"distinct '+' tokens: {len(plus_total)}; total occ: {sum(plus_total.values())}")
print(f"distinct LEFT bases of '+' tokens: {len(plus_by_base)}")
for base, forms in sorted(plus_by_base.items(), key=lambda kv: -sum(kv[1].values())):
    tot = sum(forms.values())
    print(f"\n  base {base!r}  total={tot}  distinct_forms={len(forms)}")
    for f, c in forms.most_common(12):
        print(f"      {f!r:<28} {c}")
print()

# Raw char repr of a few ligature tokens to see subscripts/brackets.
print("=== RAW CHAR REPR of sample ligature tokens ===")
samples = ["CYP+D", "OLE+U", "GRA+PA", "VIR+KA", "*301+*311"]
seen = set()
for rec in data.values():
    if not isinstance(rec, dict):
        continue
    for t in (rec.get("transliteratedWords") or []):
        if isinstance(t, str):
            s = t.strip()
            base = s.split("+")[0]
            if "+" in s and s not in seen and len(seen) < 20:
                seen.add(s)
                print(f"   {s!r:<24} -> {[hex(ord(c)) for c in s]}")
