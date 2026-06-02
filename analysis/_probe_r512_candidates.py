"""R512 probe: find the REMAINING measure-class *NNN count-unit candidates that
R504 did NOT cover (R504 did *301/*304/*306/*307/*308).  Target the R440/R501
count-unit family residue -- *305, *312, *310, *22F, *21F -- and any other *NNN
that stands BARE next to a numeral with reasonable frequency.

For each candidate: bare-token occurrences, bare-+-quantity occurrences, the
fraction-glyph profile of its own quantity, and a couple of example lines, so we
can decide which are testable at R512 and which are too low-N.
"""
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

def is_aegean_num_char(c):
    if not (0x10740 <= ord(c) <= 0x1077F): return False
    try:
        unicodedata.numeric(c); return True
    except (ValueError, TypeError): return False

def is_numeral(s):
    s = (s or "").strip()
    if not s or s in SEP: return False
    if LATIN.search(s) or "*" in s: return False
    if NUM_RE.match(s): return True
    if any(is_aegean_num_char(c) for c in s): return True
    if "/" in s and re.fullmatch(r"\d+/\d+", s): return True
    return False

def glyph_int(gl):
    if not isinstance(gl, str): return None
    bare = gl.replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None

def frac_cps(gl):
    if not isinstance(gl, str): return []
    bare = gl.replace(DAMAGE, "")
    if bare and all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return [ord(c) for c in bare]
    return []

def is_admin(tid, rec):
    sup = (rec.get("support") or "")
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

# admin docs
admin_docs = {}
for tid, rec in data.items():
    if not isinstance(rec, dict) or not is_admin(tid, rec): continue
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    wd = list(rec.get("words") or [])
    if len(tw) != len(wd): continue
    admin_docs[tid] = (tw, wd)

print("admin docs:", len(admin_docs))

# Frequency of BARE *NNN tokens + bare-and-numeral-adjacent, across admin docs.
bare = Counter()
bare_q = Counter()       # bare followed by a quantity (int or fraction)
bare_q_frac = defaultdict(int)   # of those, how many carry a fraction
examples = defaultdict(list)
for tid, (tw, wd) in admin_docs.items():
    for line in split_lines(tw, wd):
        toks = [t for t,g in line]; glyphs=[g for t,g in line]
        for i, t in enumerate(toks):
            if not STAR_RE.fullmatch(t):  # bare *NNN token only
                continue
            bare[t] += 1
            # next non-sep token
            j=i+1
            while j < len(toks) and (not toks[j] or toks[j] in SEP) and not frac_cps(glyphs[j]):
                j+=1
            if j < len(toks):
                nt=toks[j]; ng=glyphs[j]
                isq = is_numeral(nt) or glyph_int(ng) is not None or bool(frac_cps(ng))
                if isq:
                    bare_q[t]+=1
                    if frac_cps(ng): bare_q_frac[t]+=1
                    if len(examples[t])<4:
                        ctx=" ".join(toks[max(0,i-1):i+3])
                        examples[t].append((tid, ctx, "F=%s"%"+".join(glyph_letter(c) for c in frac_cps(ng)) if frac_cps(ng) else ("I=%s"%(glyph_int(ng) if glyph_int(ng) is not None else nt))))

print("\nBARE *NNN tokens by freq (admin), with bare+quantity (b+q) and b+q-frac:")
print("  %-8s %5s %5s %6s" % ("sign","bare","b+q","b+qF"))
already_r504 = {"*301","*304","*306","*307","*308"}
for s,n in bare.most_common(40):
    mark = " <-R504" if s in already_r504 else ""
    print("  %-8s %5d %5d %6d%s" % (s, n, bare_q.get(s,0), bare_q_frac.get(s,0), mark))

print("\nCANDIDATES NOT in R504 with b+q>=3 (the R512 testable set):")
for s,n in bare.most_common(60):
    if s in already_r504: continue
    if bare_q.get(s,0) >= 3:
        print("  %-8s bare=%d b+q=%d b+qF=%d" % (s, n, bare_q.get(s,0), bare_q_frac.get(s,0)))
        for tid,ctx,q in examples[s]:
            print("        %-10s %-40s %s" % (tid, ctx[:40], q))

print("\nTask-named *305 / *312 detail:")
for s in ("*305","*312","*310","*22F","*21F"):
    print("  %-8s bare=%d b+q=%d b+qF=%d" % (s, bare.get(s,0), bare_q.get(s,0), bare_q_frac.get(s,0)))
    for tid,ctx,q in examples[s]:
        print("        %-10s %-40s %s" % (tid, ctx[:40], q))
