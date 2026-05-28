"""Probe known special docs + site/support cross-tabs for R423 cross-reference."""
from __future__ import annotations
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
recs = json.loads(DATA.read_text(encoding="utf-8"))

# 1. Metal objects (R364 long KN metal-object words)
print("=== METAL OBJECTS ===")
for tid, r in recs.items():
    if (r.get("support") or "").strip().lower() == "metal object":
        tw = [t for t in r.get("transliteratedWords", []) if t not in ("\n","𐄁","")]
        print(f"  {tid:10s} {r.get('site'):14s} {' '.join(tw)[:90]}")
print()

# 2. Stone vessels at Zakros (R361 admin-on-stone-vessel)
print("=== ZAKROS records (support breakdown) ===")
zak = [r for tid,r in recs.items() if r.get("site")=="Zakros"]
print("  supports:", Counter(r.get("support") for r in zak))
print()

# 3. Site x support cross-tab
print("=== SITE x SUPPORT-CLASS ===")
adminsupp = {"Tablet","Nodule","Roundel","Sealing","Label","Lames (short thin tablet)","3-sided bar","4-sided bar"}
cultsupp = {"Stone vessel","Clay vessel","clay vessel","Stone object","Metal object","Inked inscription","Architecture","Graffito","ivory object","Loom weight","Triton"}
xt = defaultdict(Counter)
for tid,r in recs.items():
    s = r.get("site")
    sup = r.get("support")
    cls = "ADMIN" if sup in adminsupp else ("CULT/OBJ" if sup in cultsupp else "?")
    xt[s][cls]+=1
for s,c in sorted(xt.items(), key=lambda kv:-sum(kv[1].values())):
    print(f"  {s:16s} {dict(c)}")
print()

# 4. Theran -(J)E vessels (R342)
print("=== THERA records ===")
for tid,r in recs.items():
    if r.get("site")=="Thera":
        tw = [t for t in r.get("transliteratedWords", []) if t not in ("\n","𐄁","")]
        print(f"  {tid:10s} {r.get('support'):14s} {' '.join(tw)[:80]}")
print()

# 5. length distribution by support (token count, excl numerals/sep)
print("=== TOKEN-COUNT by SUPPORT (syllabic+logo tokens only) ===")
SEP={"\n","𐄁","","—","–","?","["}
def ntok(r):
    n=0
    for t in r.get("transliteratedWords",[]):
        s=str(t).strip()
        if not s or s in SEP: continue
        if s.isdigit(): continue
        if any(0x10740<=ord(c)<=0x1077F for c in s): continue
        n+=1
    return n
bysup=defaultdict(list)
for tid,r in recs.items():
    bysup[r.get("support")].append(ntok(r))
for sup,lens in sorted(bysup.items(), key=lambda kv:-len(kv[1])):
    import statistics
    lens2=[x for x in lens]
    print(f"  {sup:30s} n={len(lens2):4d} mean={statistics.mean(lens2):5.1f} max={max(lens2):3d} median={statistics.median(lens2):4.1f}")
