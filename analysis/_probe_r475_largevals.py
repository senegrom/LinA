"""Probe 3: scrutinise the large values + VIR aggregation for artifacts.
 - HT31 *815=3000 : real quantity or vessel-ideogram/sign-id confusion?
 - VIR personnel total 2943 : carry-forward attribution sanity.
 - Inspect the thousands-sign occurrences (only 4 glyph occurrences).
"""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}
DAMAGE = "\U0001076b"

def tw_int(t):
    return int(t) if isinstance(t,str) and t.isdecimal() else None

# ---- 1. HT31 full dump ----
print("="*70); print("HT31 FULL TOKEN DUMP (the '*815=3000' tablet)"); print("="*70)
rec = data["HT31"]
print("support:", rec.get("support"), " site:", rec.get("site"))
tw = rec.get("transliteratedWords") or []; w = rec.get("words") or []
for i,(t,g) in enumerate(zip(tw,w)):
    if t=="\n":
        print("   --newline--"); continue
    cps = " ".join("U+%05X"%ord(c) for c in g) if isinstance(g,str) else g
    print("   [%2d] tw=%-14r glyph=%-8r cps=%s" % (i,t,g,cps))

# ---- 2. Where does '3000' come from? Find all entries >= 200 and show context ----
print("\n" + "="*70)
print("ALL quantified tw tokens >= 200 with tablet + neighbouring tokens")
print("="*70)
big = []
for k, r in data.items():
    if not isinstance(r, dict): continue
    tw = r.get("transliteratedWords") or []; w = r.get("words") or []
    if len(tw)!=len(w): continue
    for i,(t,g) in enumerate(zip(tw,w)):
        v = tw_int(t)
        if v is not None and v >= 200:
            # nearest non-divider preceding token (the head)
            ctx_prev = [x for x in tw[max(0,i-3):i] if isinstance(x,str) and x not in ("\n","\U00010101")]
            big.append((v, k, ctx_prev, t, g))
for v,k,ctx,t,g in sorted(big, reverse=True):
    cps = " ".join("U+%05X"%ord(c) for c in g) if isinstance(g,str) else g
    print("   %-6d %-10s prev=%-30s cps=%s" % (v, k, str(ctx), cps))

# ---- 3. VIR attribution: every entry tagged VIR (with carry-forward) and its line ----
print("\n" + "="*70)
print("VIR-tagged numeric lines (verify carry-forward is sane)")
print("="*70)
COMMODITY_HEADS = ("GRA","OLE","OLIV","VIN","FIC","FIG","CYP","VIR","MUL","CAPm","CAP",
                   "BOS","OVIS","SUS","TELA","TEL","HIDE","LANA","AROM","CROC","FAR")
def commodity_of(tok):
    if not isinstance(tok,str): return None
    t = tok.strip()
    if t=="NI": return "FIG"
    for h in COMMODITY_HEADS:
        if t.startswith(h): return h
    if t.startswith("*"): return t.split("-")[0].split("+")[0]
    return None
def split_lines(tw,w):
    lines=[];cur=[]
    for t,g in zip(tw,w):
        if t=="\n":
            if cur: lines.append(cur);cur=[]
        else: cur.append((t,g))
    if cur: lines.append(cur)
    return lines

vir_total = 0; vir_lines = []
for k, r in data.items():
    if not isinstance(r, dict): continue
    tw = r.get("transliteratedWords") or []; w = r.get("words") or []
    if len(tw)!=len(w): continue
    sup = r.get("support") or ""
    if not ("Tablet" in sup or "Roundel" in sup or "Nodul" in sup or "Sealing" in sup
            or "bar" in sup.lower() or "label" in sup.lower()): continue
    lines = split_lines(tw,w); carried=None
    for line in lines:
        lc=None
        for t,g in line:
            c=commodity_of(t)
            if c: lc=c
        if lc: carried=lc
        head = line[0][0] if line else None
        iv=0;has=False
        for t,g in line:
            v=tw_int(t)
            if v is not None: iv+=v;has=True
        if not has: continue
        comm = lc or carried
        if comm=="VIR" and head not in ("KU-RO","KI-RO","PO-TO-KU-RO"):
            vir_total+=iv
            vir_lines.append((k, iv, lc is not None, " ".join(t for t,g in line)[:50]))
print("VIR entries-only total:", vir_total, " n_lines:", len(vir_lines))
print("  (tablet, value, comm-on-line?, line text)")
for k,iv,onln,txt in sorted(vir_lines, key=lambda x:-x[1])[:25]:
    print("   %-10s %-6d on-line=%-5s %s" % (k,iv,onln,txt))

# ---- 4. The thousands signs (glyph >= 1000) -- where ----
print("\n" + "="*70)
print("Aegean THOUSANDS-sign glyph occurrences (value>=1000)")
print("="*70)
for k, r in data.items():
    if not isinstance(r, dict): continue
    tw = r.get("transliteratedWords") or []; w = r.get("words") or []
    if len(tw)!=len(w): continue
    for i,(t,g) in enumerate(zip(tw,w)):
        if not isinstance(g,str): continue
        bare=g.replace(DAMAGE,"")
        if bare and all(ord(c) in AEGEAN_NUM for c in bare):
            val=sum(AEGEAN_NUM[ord(c)] for c in bare)
            if val>=1000:
                ctx=[x for x in tw[max(0,i-3):i+1] if isinstance(x,str) and x not in ("\n","\U00010101")]
                print("   %-10s val=%-6d tw=%r ctx=%s" % (k,val,t,ctx))
