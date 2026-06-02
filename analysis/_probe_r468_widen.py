"""R468 probe 4: widen the equation net + sanity-check against editor readings.

(1) Verify HT9a closes under editor fraction values (it is the textbook clean
    KU-RO tablet: 5 3/4 +10+4+2+2 1/2+2 1/2+4 1/4 = 31 3/4).
(2) Capture fraction-bearing equations under BOTH a LOCAL read and a COLUMN read
    (commodity-tagged KU-RO sums the like-tagged column), per R459 STRUCTURAL.
(3) For every fraction glyph appearing in any equation, print the editor reading
    so we can map glyph<->proposed value and see which glyphs actually appear in
    *arithmetic* (not just in the corpus at large).
"""
import json, sys
from collections import Counter, defaultdict
from fractions import Fraction
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

DAMAGE = "\U0001076b"; NEWLINE = "\n"
AEGEAN_NUM = {0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900}
def is_frac_cp(cp): return 0x10740 <= cp <= 0x1075F
KURO="KU-RO"; POTOKURO="PO-TO-KU-RO"; KIRO="KI-RO"; TOTAL_WORDS={KURO,POTOKURO,KIRO}
ADMIN_PREFIXES=("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")
COMMODITY_HEADS=("GRA","OLE","OLIV","VIN","FIC","CYP","VIR","MUL","CAPm","CAP","BOS","OVIS","SUS","TELA","TEL","HIDE","LANA","AROM","CROC","FAR")
def is_admin(tid,rec):
    sup=(rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower() or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()): return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)
def commodity_of(tok):
    if not isinstance(tok,str): return None
    t=tok.strip()
    if t in ("NI","KU"): return t
    for h in COMMODITY_HEADS:
        if t.startswith(h): return h
    if t.startswith("*"): return t.split("-")[0]
    return None
def first_commodity(line):
    for w,t in line:
        c=commodity_of(t)
        if c: return c
    return None
def norm(w): return w.replace(DAMAGE,"")
def classify(w):
    if not isinstance(w,str): return ("other",None)
    bare=norm(w)
    if bare=="": return ("other",None)
    iv=0; fr=[]; other=False
    for ch in bare:
        cp=ord(ch)
        if cp in AEGEAN_NUM: iv+=AEGEAN_NUM[cp]
        elif is_frac_cp(cp): fr.append(ch)
        else: other=True
    if fr and iv==0 and not other: return ("frac",tuple(fr))
    if iv and not fr and not other: return ("int",iv)
    if fr or iv: return ("mixed",(iv,tuple(fr)))
    return ("other",None)
def split_lines(words,tw):
    lines=[]; cur=[]
    for w,t in zip(words,tw):
        if t==NEWLINE:
            if cur: lines.append(cur); cur=[]
        else: cur.append((w,t))
    if cur: lines.append(cur)
    return lines
def qty(line):
    iv=0; fr=Counter()
    for w,t in line:
        k,p=classify(w)
        if k=="int": iv+=p
        elif k=="frac": fr[p]+=1
        elif k=="mixed":
            iv+=p[0]
            if p[1]: fr[p[1]]+=1
    return iv,fr

# editor reading map (from probe 2): glyph-codepoint-tuple -> editor reading string
# We rebuild it directly so the probe is self-contained.
glyph_reading=defaultdict(Counter)
for k,v in raw.items():
    words=v.get("words") or []; tw=v.get("transliteratedWords") or []
    if len(words)!=len(tw): continue
    for w,t in zip(words,tw):
        if not isinstance(w,str) or not isinstance(t,str): continue
        k2,p=classify(w)
        if k2=="frac": glyph_reading[p][t]+=1
def reading_of(glyph_tuple):
    if glyph_tuple in glyph_reading:
        return glyph_reading[glyph_tuple].most_common(1)[0][0]
    return "?"

# (1) HT9a check using editor FULL values
FRAC_VALUE={"¹⁄₂":Fraction(1,2),"¹⁄₄":Fraction(1,4),"³⁄₄":Fraction(3,4),"¹⁄₃":Fraction(1,3),
    "¹⁄₅":Fraction(1,5),"¹⁄₆":Fraction(1,6),"¹⁄₈":Fraction(1,8),"¹⁄₁₆":Fraction(1,16),
    "³⁄₈":Fraction(3,8),"⅝":Fraction(5,8)}
def editor_frac_val(reading):
    r=reading.replace("≈","").strip()
    return FRAC_VALUE.get(r,None)

print("=== HT9a editor-value check ===")
rec=raw["HT9a"]; lines=split_lines(rec["words"],rec["transliteratedWords"])
tot=Fraction(0)
for line in lines:
    iv,fr=qty(line); head=line[0][1] if line else "?"
    fval=Fraction(0)
    for g,c in fr.items():
        ev=editor_frac_val(reading_of(g))
        fval += (ev*c) if ev is not None else Fraction(0)
    q=iv+fval
    tag="KU-RO" if head==KURO else "entry"
    if iv or fr:
        print(f"  {tag:<6} {head:<14} int={iv} frac={ {''.join(g):c for g,c in fr.items()} } val={q}")
print()

# (2)+(3) widen: capture ALL fraction-bearing equations, local + column read.
print("=== ALL fraction-bearing KU-RO equations (LOCAL + COLUMN reads) ===")
def fmt_fc(fc): return "{"+", ".join(f"{''.join(g)}({reading_of(g)})x{c}" for g,c in fc.items())+"}" if fc else "{}"
eqs=[]
for tid,rec in raw.items():
    if not isinstance(rec,dict) or not is_admin(tid,rec): continue
    words=rec.get("words") or []; tw=rec.get("transliteratedWords") or []
    if len(words)!=len(tw) or KURO not in tw: continue
    lines=split_lines(words,tw)
    prev=-1
    for bi,line in enumerate(lines):
        head=line[0][1] if line else None
        if head in TOTAL_WORDS or any(t=="—" for w,t in line):
            if head==KURO:
                kint,kfr=qty(line[1:])
                kcomm=first_commodity(line[1:])
                # LOCAL block
                block=lines[prev+1:bi]
                lint=0; lfr=Counter()
                for el in block:
                    iv,fr=qty(el); lint+=iv; lfr+=fr
                # COLUMN: like-commodity entries above (if commodity-tagged)
                cint=0; cfr=Counter(); used_col=False
                if kcomm:
                    for el in lines[:bi]:
                        if not el or el[0][1] in TOTAL_WORDS: continue
                        if first_commodity(el)==kcomm:
                            iv,fr=qty(el); cint+=iv; cfr+=fr; used_col=True
                for mode,(eint,efr) in (("local",(lint,lfr)),("column",(cint,cfr) if used_col else (None,None))):
                    if eint is None: continue
                    if not (kfr or efr): continue
                    eqs.append((tid,mode,kcomm,eint,efr,kint,kfr))
    # reset prev across boundaries
    prev=-1
    for bi,line in enumerate(lines):
        head=line[0][1] if line else None
        if head in TOTAL_WORDS or any(t=="—" for w,t in line):
            prev=bi
seen=set()
for tid,mode,kcomm,eint,efr,kint,kfr in eqs:
    key=(tid,mode)
    if key in seen: continue
    seen.add(key)
    net=Counter(efr); net.subtract(kfr); net=Counter({g:c for g,c in net.items() if c})
    R=kint-eint
    print(f"{tid:<11} [{mode:<6}] comm={str(kcomm):<6} ent_int={eint:<4} ent_frac={fmt_fc(efr)} "
          f"KU-RO={kint}+{fmt_fc(kfr)}")
    print(f"            => coeffs={ {''.join(g):c for g,c in net.items()} }  R(int)={R}")
