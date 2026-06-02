"""
_probe_r502_formula_subset.py -- replicate R462's PRIMARY libation corpus
(Z-series AND >=1 formula token) and inspect per-site formula content +
tail-ending base rates across ALL Z-series tokens (for a proper null).
EXPLORATORY. results -> stdout.
"""
from __future__ import annotations
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
corpus = json.loads(DATA.read_text(encoding="utf-8"))

Z_RE = re.compile(r"Z[a-g]")
WORDDIV = "\U00010101"; DAMAGE = "\U0001076b"
SEP = {WORDDIV, DAMAGE, "—", "≈", "", "·", "|", ":", "–", "?", "\U00010100"}
NUM_RE = re.compile(r"^\d+$")

def is_num(s):
    s = s.strip()
    if not s: return False
    if any(("A" <= c <= "Z") or c == "*" for c in s): return False
    if NUM_RE.match(s): return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s): return True
    if any(0x10120 <= ord(c) <= 0x1013F for c in s): return True
    if "⁄" in s or s.startswith("≈"): return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s): return True
    if any(ch in "¹²³⁴⁵⁶⁷⁸⁹⁰½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞" for ch in s): return True
    return False

def clean_seq(tw):
    out = []
    for t in (tw or []):
        if not isinstance(t, str): continue
        s = t.strip()
        if not s or s == "\n" or s in SEP or is_num(s): continue
        out.append(s)
    return out

def normsub(s):
    return s.replace("₂","2").replace("₃","3").replace("₄","4").replace("₅","5")

# the R462 formula token inventory (subscript-normalised keys)
FORMULA = set(normsub(t) for t in [
 "A-TA-I-*301-WA-JA","A-TA-I-*301-WA-E","A-NA-TI-*301-WA-JA","JA-TA-I-*301-U-JA",
 "TA-NA-I-*301-U-TI-NU","TA-NA-I-*301-TI","*301-WA",
 "JA-DI-KI-TU","JA-DI-KI-TE","A-DI-KI-TE","A-DI-KI-TE-TE","JA-DI-KI-TE-TE-*307-PU2-RE",
 "JA-DI-KI-TE-TE-DU-PU2-RE","I-DA-A","I-DA-MI",
 "JA-SA-SA-RA-ME","A-SA-SA-RA-ME","SA-SA-RA-ME","JA-SA-SA-RA-MA","JA-SA-SA-RA","A-SA-SA-RA",
 "U-NA-KA-NA-SI","U-NA-KA-NA","U-NA-KA","U-NA-RU-KA-NA-SI","U-NA-RU-KA-NA-TI",
 "U-NA-RU-KA-JA-SI","U-NA-KA-NA-SI-OLE","JA-SA-U-NA-KA-NA-SI","SE-KA-NA-SI",
 "I-PI-NA-MA","I-PI-NA-MI-NA","I-PI",
 "SI-RU-TE","SI-RU",
 "TA-NA-RA-TE-U-TI-NU",
])

# folds from R462
FOLD_RULES = [
    (("JA-SA-SA-RA","ME"),"JA-SA-SA-RA-ME"),
    (("A","SA-SA-RA-ME"),"A-SA-SA-RA-ME"),
    (("SI","RA-ME"),"SA-SA-RA-ME"),
    (("NA-SI",),"U-NA-KA-NA-SI"),
    (("JA-SA","SA-RA-ME"),"JA-SA-SA-RA-ME"),
]
def apply_folds(seq):
    out=[]; i=0; n=len(seq)
    while i<n:
        m=False
        for frags,repl in FOLD_RULES:
            L=len(frags)
            if tuple(seq[i:i+L])==frags:
                out.append(repl); i+=L; m=True; break
        if not m:
            out.append(seq[i]); i+=1
    return out

# --- PRIMARY libation corpus ---
primary=[]
for k,e in corpus.items():
    if not Z_RE.search(k): continue
    raw=clean_seq(e.get("transliteratedWords"))
    seq=apply_folds(raw)
    seqn=[normsub(t) for t in seq]
    hits=[t for t in seqn if t in FORMULA]
    if hits:
        primary.append((k,(e.get("site") or "?").strip(),(e.get("support") or "?").strip(),seq,hits))
primary.sort(key=lambda r:(r[1],r[0]))
print(f"PRIMARY libation corpus (Z AND >=1 formula token): N={len(primary)}")
site_ct=Counter(r[1] for r in primary)
print("per-site N:")
for s,c in site_ct.most_common():
    print(f"  {c:3d}  {s}")

print("\nFull listing:")
for k,site,sup,seq,hits in primary:
    print(f"  {k:<9s} {site:<14s} [{sup:<13s}] hits={hits}")
    print(f"            seq: {' '.join(seq)}")

# --- base-rate of token endings across ALL Z-series LEXICAL tokens ---
# This is the NULL pool: do -JE/-SE/-E endings cluster by site beyond the
# overall Z-series base rate?
print("\n\n=== ENDING BASE RATES across ALL Z-series lexical tokens ===")
tok_by_site=defaultdict(list)
all_toks=[]
for k,e in corpus.items():
    if not Z_RE.search(k): continue
    site=(e.get("site") or "?").strip()
    for t in clean_seq(e.get("transliteratedWords")):
        # lexical sign-group only
        if not any("A"<=c<="Z" or c=="*" for c in t): continue
        tok_by_site[site].append(t)
        all_toks.append((site,t))
print(f"total Z-series lexical tokens: {len(all_toks)}")

def tail(t,suf):
    return t.endswith(suf)

for suf in ("-JE","-SE","-E","-TE","-NU","-TI","-RA","-ME","-NA"):
    tot=sum(1 for _,t in all_toks if tail(t,suf))
    bysite=Counter(s for s,t in all_toks if tail(t,suf))
    rate=100.0*tot/len(all_toks)
    print(f"  {suf:<4s}: total {tot:3d} ({rate:4.1f}%)  bysite: " +
          ", ".join(f"{s}({n})" for s,n in bysite.most_common()))
