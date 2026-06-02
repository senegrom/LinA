"""R512 probe 2: use the FULL quantity-run (R504 quantity_run) to catch multi-token
quantities like '*312 1 3/4' (int 7 THEN fraction), and dump company / fraction
profile for the R512 candidate set, so verdicts rest on the correct fraction
incidence (not the single-next-token undercount in probe 1)."""
from __future__ import annotations
import json, re, sys, unicodedata
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

AEGEAN_NUM = {0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
 0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
 0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
 0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000}
DAMAGE = "\U0001076b"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F
LETTER = {0x10740:"A",0x10741:"B",0x10742:"D",0x10743:"E",0x10744:"F",0x10745:"H",
 0x10746:"J",0x10747:"K",0x10748:"L",0x10749:"L2",0x1074A:"L3",0x1074B:"L4",
 0x1074C:"L6",0x1074D:"W",0x1074E:"X",0x1074F:"Y",0x10753:"DD",0x10755:"JE"}
def glyph_letter(cp): return LETTER.get(cp, "U+%05X" % cp)

SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈", "|", ":"}
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")
STAR_RE = re.compile(r"\*\d+[A-Za-z]?")
ADMIN_PREFIXES = ("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")
COMMODITY_LOGOS = {"GRA","VIN","VINb","OLE","CYP","OLIV","OLIVb","VIR","FIC","VAS",
 "VS","TEL","TELA","BOS","BOSm","BOSf","OVIS","OVISm","OVISf","SUS","CAP","CAPm",
 "CAPf","EQU","FAR","LANA","AROM","CROC","HIDE","AES","AUR","ARG","MUL","HORD",
 "OLEA","GAL","NI","FIG"}
STAPLES = {"GRA","OLE","OLIV","VIN","CYP","NI","FIC","FIG","AROM","CROC","FAR","OLEA","HORD"}
COUNT_HEADS = {"VIR","MUL","BOS","BOSm","BOSf","OVIS","OVISm","OVISf","CAP","CAPm","CAPf","SUS","EQU","HIDE"}

def base_head(t): return (t or "").split("+")[0].split("-")[0]
def is_commod(s):
    n=base_head(s)
    if n in COMMODITY_LOGOS: return True
    if re.fullmatch(r"[A-Z][A-Z0-9]*", n) and len(n)>=3: return True
    return False

def is_aegean_num_char(c):
    if not (0x10740 <= ord(c) <= 0x1077F): return False
    try:
        unicodedata.numeric(c); return True
    except (ValueError, TypeError): return False

def is_numeral(s):
    s=(s or "").strip()
    if not s or s in SEP: return False
    if LATIN.search(s) or "*" in s: return False
    if NUM_RE.match(s): return True
    if any(is_aegean_num_char(c) for c in s): return True
    if "/" in s and re.fullmatch(r"\d+/\d+", s): return True
    return False

def glyph_int(gl):
    if not isinstance(gl,str): return None
    bare=gl.replace(DAMAGE,"")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None

def frac_cps(gl):
    if not isinstance(gl,str): return []
    bare=gl.replace(DAMAGE,"")
    if bare and all(FRAC_LO<=ord(c)<=FRAC_HI for c in bare):
        return [ord(c) for c in bare]
    return []

_TW_FRAC_RE = re.compile(r"^(\d+/\d+|[¹²³⁴⁵⁶⁷⁸⁹⁰⁄½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]+)$")
def is_frac_token(tw_tok, gl):
    if frac_cps(gl): return True
    s=(tw_tok or "").strip()
    return bool(_TW_FRAC_RE.match(s)) or ("⁄" in s)

def is_int_token(tw_tok, gl):
    s=(tw_tok or "").strip()
    if s and not LATIN.search(s) and "*" not in s and NUM_RE.match(s): return True
    return glyph_int(gl) is not None

def quantity_run(tw, wd, start):
    j=start+1; int_sum=0; fr=[]; saw=False; steps=0
    while j < len(tw) and steps < 6:
        t=tw[j]; g=wd[j] if j<len(wd) else ""
        if (not t or t in SEP) and not frac_cps(g):
            j+=1; continue
        if is_int_token(t,g):
            gi=glyph_int(g)
            int_sum += gi if gi is not None else (int(t) if t.strip().isdecimal() else 0)
            saw=True; j+=1; steps+=1; continue
        if is_frac_token(t,g):
            fr.extend(frac_cps(g) or [-1]); saw=True; j+=1; steps+=1; continue
        break
    return int_sum, fr, saw

def is_admin(tid, rec):
    sup=(rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

def split_lines(tw, wd):
    lines=[]; cur=[]
    for t,g in zip(tw,wd):
        if t=="\n":
            if cur: lines.append(cur); cur=[]
        else: cur.append((t,g))
    if cur: lines.append(cur)
    return lines

data = json.loads(open(CORPUS, encoding="utf-8").read())
admin_docs = {}
for tid, rec in data.items():
    if not isinstance(rec, dict) or not is_admin(tid, rec): continue
    tw=[str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    wd=list(rec.get("words") or [])
    if len(tw)!=len(wd): continue
    admin_docs[tid]=(tw,wd)

CANDS = ["*305","*312","*131C","*316","*118","*131B","*22F","*21M","*23M","*21F","*22M","*309","*317","*164"]

print("Full quantity-RUN profile (catches multi-token '*312 1 3/4'):")
print("  %-8s %5s %5s %6s %8s  %-22s %s" % ("sign","b+q","b+int","b+frac","int(med/max)","fracGlyphs","company"))
for s in CANDS:
    bq=0; bint=0; bfrac=0; ivs=[]; fg=Counter(); comp=Counter()
    exs=[]
    for tid,(tw,wd) in admin_docs.items():
        for line in split_lines(tw, wd):
            toks=[t for t,g in line]; glyphs=[g for t,g in line]
            for i,t in enumerate(toks):
                if not STAR_RE.fullmatch(t) or t!=s: continue
                # company: commodity classes on the line
                for tt in toks:
                    if tt==s: continue
                    bh=base_head(tt)
                    if bh in STAPLES: comp["STAPLE"]+=1
                    elif bh in COUNT_HEADS: comp["COUNT"]+=1
                isum, fr, saw = quantity_run(toks, glyphs, i)
                if saw:
                    bq+=1
                    if isum>0: bint+=1; ivs.append(isum)
                    if fr: bfrac+=1
                    for c in fr:
                        if c!=-1: fg[c]+=1
                    if len(exs)<5:
                        exs.append((tid, "I=%d"%isum if isum else "", "F=%s"%"+".join(glyph_letter(c) for c in fr if c!=-1) if fr else ""))
    med = sorted(ivs)[len(ivs)//2] if ivs else "-"
    mx = max(ivs) if ivs else "-"
    fgs = ",".join("%s×%d"%(glyph_letter(c),n) for c,n in fg.most_common())
    dom = comp.most_common(1)[0][0] if comp else "(none)"
    print("  %-8s %5d %5d %6d %5s/%-4s  %-22s %s(S%d/C%d)" % (s, bq, bint, bfrac, str(med), str(mx), fgs or "(none)", dom, comp.get("STAPLE",0), comp.get("COUNT",0)))
    for tid,iv,f in exs:
        print("        %-12s %s %s" % (tid, iv, f))
