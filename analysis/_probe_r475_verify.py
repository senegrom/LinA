"""Probe 4: verify HT102 VIR de-dup, the untagged/vessel attribution, and
recompute VIR KU-RO-preferred by hand to confirm 2943 is NOT a double-count.
Also tally how much of the entry mass is (untagged) vs vessel ideograms.
"""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

def tw_int(t):
    return int(t) if isinstance(t,str) and t.isdecimal() else None
DAMAGE="\U0001076b"
COMMODITY_HEADS = ("GRA","OLE","OLIV","VIN","FIC","FIG","CYP","VIR","MUL","CAPm","CAP",
                   "BOS","OVIS","SUS","TELA","TEL","HIDE","LANA","AROM","CROC","FAR")
def commodity_of(tok):
    if not isinstance(tok,str): return None
    t=tok.strip()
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
ADMIN_PREFIXES=("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")
def is_admin(tid,r):
    sup=r.get("support") or ""
    if not ("Tablet" in sup or "Roundel" in sup or "Nodul" in sup or "Sealing" in sup
            or "bar" in sup.lower() or "label" in sup.lower()): return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

# ---- HT102 full dump ----
print("="*70); print("HT102 FULL DUMP (KU-RO VIR 1060 + GRA 976)"); print("="*70)
r=data["HT102"]
for t,g in zip(r.get("transliteratedWords") or [], r.get("words") or []):
    if t=="\n": print("   --nl--"); continue
    print("   tw=%-14r v=%s" % (t, tw_int(t)))

# ---- Replicate the main-script harvest and recompute VIR pref by hand ----
entries=[]; kuro=[]
for tid,r in data.items():
    if not isinstance(r,dict) or not is_admin(tid,r): continue
    tw=r.get("transliteratedWords") or []; w=r.get("words") or []
    if len(tw)!=len(w): continue
    lines=split_lines(tw,w); carried=None
    for line in lines:
        lc=None
        for t,g in line:
            c=commodity_of(t)
            if c: lc=c
        if lc: carried=lc
        head=line[0][0] if line else None
        iv=0;has=False;dmg=False
        for t,g in line:
            v=tw_int(t)
            if v is not None:
                iv+=v;has=True
                if isinstance(g,str) and DAMAGE in g: dmg=True
        if not has: continue
        comm=lc or carried
        if head=="KU-RO": kuro.append((tid,comm,iv,dmg))
        elif head in ("KI-RO","PO-TO-KU-RO"): pass
        else: entries.append((tid,comm,iv,dmg))

# VIR de-dup by hand
print("\n" + "="*70); print("VIR KU-RO-PREFERRED RECONSTRUCTION (by tablet)"); print("="*70)
vir_kuro = defaultdict(int)
for tid,comm,iv,dmg in kuro:
    if comm=="VIR": vir_kuro[tid]+=iv
vir_ent = defaultdict(int)
for tid,comm,iv,dmg in entries:
    if comm=="VIR": vir_ent[tid]+=iv
all_tabs = set(vir_kuro)|set(vir_ent)
total=0
for tab in sorted(all_tabs):
    if tab in vir_kuro:
        use=vir_kuro[tab]; src="KU-RO"
    else:
        use=vir_ent[tab]; src="entries"
    total+=use
    print("   %-10s use=%-5d (%s)   [kuro=%d ent=%d]"
          % (tab, use, src, vir_kuro.get(tab,0), vir_ent.get(tab,0)))
print("VIR KU-RO-preferred TOTAL =", total)
print("VIR entries-only TOTAL =", sum(vir_ent.values()))

# ---- How much entry mass is untagged / vessel? ----
print("\n" + "="*70); print("ENTRY MASS BY TAG CLASS"); print("="*70)
mass=Counter(); cnt=Counter()
for tid,comm,iv,dmg in entries:
    if comm is None: key="(untagged)"
    elif comm.startswith("*"): key="vessel/ideogram %s"%comm
    else: key=comm
    mass[key]+=iv; cnt[key]+=1
for key,m in mass.most_common(25):
    print("   %-22s sum=%-7d n=%d" % (key, m, cnt[key]))
print("\nTotal entry mass:", sum(mass.values()))
print("untagged mass:", mass.get("(untagged)",0),
      "(%.1f%%)" % (100.0*mass.get("(untagged)",0)/sum(mass.values())))

# ---- HT31 attribution: what commodity did each big number get? ----
print("\n" + "="*70); print("HT31 entry attributions (carry-forward)"); print("="*70)
r=data["HT31"]; tw=r.get("transliteratedWords") or []; w=r.get("words") or []
lines=split_lines(tw,w); carried=None
for line in lines:
    lc=None
    for t,g in line:
        c=commodity_of(t)
        if c: lc=c
    if lc: carried=lc
    iv=0;has=False
    for t,g in line:
        v=tw_int(t)
        if v is not None: iv+=v;has=True
    if has:
        print("   line=%-40s -> value=%-5d comm=%s"
              % (" ".join(t for t,g in line)[:40], iv, lc or carried))
