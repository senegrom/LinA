"""R499 self-correction probe: WHY do *NNN 'vessel' entries show 26% fractions?
A discrete-object count should be integer.  Inspect every *NNN entry that carries
a fraction sign -- is it (a) a genuine vessel count with a spurious fraction from
a neighbouring commodity on the same line, (b) a *NNN that is really a
commodity/metrogram ligature, or (c) the fraction is the WHOLE quantity (int=0)?

Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/_probe_r499_vessel_fracs.py
"""
from __future__ import annotations
import json, sys
from collections import Counter
if hasattr(sys.stdout,"reconfigure"): sys.stdout.reconfigure(encoding="utf-8")

CORPUS="E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT="E:/OneDrive/Coding/LinA/analysis/_probe_r499_vessel_fracs_out.txt"

AEGEAN_NUM={0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
 0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
 0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
 0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000}
DAMAGE="\U0001076b"; FRAC_LO,FRAC_HI=0x10740,0x1075F
ADMIN_PREFIXES=("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")
TOTAL_WORDS={"KU-RO","KI-RO","PO-TO-KU-RO"}
# bulk staples / commodity heads that would explain a fraction on the same line
COMM_HEADS=("GRA","OLE","OLIV","VIN","NI","CYP","AROM","FAR","FIC")

def is_admin(tid,rec):
    sup=(rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower() or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

def tw_int(t): return int(t) if isinstance(t,str) and t.isdecimal() else None
def fr_cps(g):
    if not isinstance(g,str): return []
    b=g.replace(DAMAGE,"")
    return [ord(c) for c in b] if b and all(FRAC_LO<=ord(c)<=FRAC_HI for c in b) else []
def is_int_glyph(g):
    if not isinstance(g,str): return False
    b=g.replace(DAMAGE,"")
    return bool(b) and all(ord(c) in AEGEAN_NUM for c in b)

def split_lines(tw,w):
    lines=[];cur=[]
    for t,g in zip(tw,w):
        if t=="\n":
            if cur: lines.append(cur);cur=[]
        else: cur.append((t,g))
    if cur: lines.append(cur)
    return lines

def main():
    data=json.loads(open(CORPUS,encoding="utf-8").read())
    L=[];w=L.append
    star_heads_with_frac=Counter()
    n_vessel_entry=0; n_vessel_frac=0
    cases=[]
    for tid,rec in data.items():
        if not isinstance(rec,dict) or not is_admin(tid,rec): continue
        tw=rec.get("transliteratedWords") or []; wd=rec.get("words") or []
        if len(tw)!=len(wd): continue
        for line in split_lines(tw,wd):
            head=line[0][0].strip() if line and isinstance(line[0][0],str) else ""
            if head in TOTAL_WORDS: continue
            # find first commodity-ish token on the line
            toks=[t.strip() if isinstance(t,str) else "" for t,_ in line]
            # is the line headed by a *NNN (vessel) and NOT by a known bulk head?
            first_comm=None
            for t in toks:
                base=t.split("+")[0].split("-")[0]
                if base in COMM_HEADS or t=="NI":
                    first_comm=("BULK",t); break
                if base.startswith("*"):
                    first_comm=("STAR",t); break
            if not first_comm or first_comm[0]!="STAR": continue
            # this is a *NNN-headed line; gather int + fracs across the line
            ints=[]; fracs=[]
            other_comm=[t for t in toks if (t.split("+")[0].split("-")[0] in COMM_HEADS or t=="NI")]
            for t,g in line:
                if tw_int(t) is not None: ints.append(tw_int(t))
                fracs.extend(fr_cps(g))
            if not ints and not fracs: continue
            n_vessel_entry+=1
            if fracs:
                n_vessel_frac+=1
                star_heads_with_frac[first_comm[1].split("-")[0].split("+")[0]]+=1
                cps="+".join("U+%05X"%c for c in fracs)
                cases.append((tid, " ".join(toks), sum(ints), cps, bool(other_comm)))
    w("*NNN-headed quantified lines: %d ; with a fraction: %d (%.1f%%)"
      % (n_vessel_entry,n_vessel_frac,100*n_vessel_frac/max(1,n_vessel_entry)))
    w("")
    w("Top *NNN heads that carry fractions:")
    for h,n in star_heads_with_frac.most_common(25):
        w("  %-10s x%d" % (h,n))
    w("")
    w("All *NNN-headed fraction cases (tablet | line tokens | int | frac cps | other_bulk_commodity_on_line):")
    for tid,toks,iv,cps,oc in cases:
        w("  %-10s | %-45s | int=%-4d | %s | other_comm=%s" % (tid, toks[:45], iv, cps, oc))
    open(OUT,"w",encoding="utf-8").write("\n".join(L)+"\n")
    print("\n".join(L)); print("\nWROTE",OUT)

if __name__=="__main__": main()
