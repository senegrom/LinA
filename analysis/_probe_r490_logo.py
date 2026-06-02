"""Probe: enumerate the LOGOGRAM and STAR sign-populations by head, replicating
R486's classifier exactly, so the scorecard's SIGN-level tier rules match R486."""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
from collections import Counter

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
IDG = "E:/OneDrive/Coding/LinA/data/lineara.xyz/ideograms.js"
raw = json.load(open(CORPUS, encoding="utf-8"))
records = list(raw.values())

# --- replicate R486 sign classifier ---
SUBS = {"₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₀":"0","₁":"1","₇":"7","₈":"8","₉":"9"}
def norm(s): return "".join(SUBS.get(ch,ch) for ch in s)
ALPHA_RE = re.compile(r'^[A-Z]+[₂₃₄₅₆]?$')
NUM_RE   = re.compile(r'^[0-9]+$')
VOWELS=["a","e","i","o","u"]
CV_GRID = {
 "(V)": {"a":("A","*08"),"e":("E","*38"),"i":("I","*28"),"o":("O","*61"),"u":("U","*10")},
 "d-":{"a":("DA",1),"e":("DE",1),"i":("DI",1),"o":None,"u":("DU",1)},
 "j-":{"a":("JA",1),"e":("JE",1),"i":None,"o":None,"u":("JU",1)},
 "k-":{"a":("KA",1),"e":("KE",1),"i":("KI",1),"o":("KO",1),"u":("KU",1)},
 "m-":{"a":("MA",1),"e":("ME",1),"i":("MI",1),"o":None,"u":("MU",1)},
 "n-":{"a":("NA",1),"e":("NE",1),"i":("NI",1),"o":None,"u":("NU",1)},
 "p-":{"a":("PA",1),"e":None,"i":("PI",1),"o":("PO",1),"u":("PU",1)},
 "q-":{"a":("QA",1),"e":("QE",1),"i":("QI",1),"o":None,"u":None},
 "r-":{"a":("RA",1),"e":("RE",1),"i":("RI",1),"o":("RO",1),"u":("RU",1)},
 "s-":{"a":("SA",1),"e":("SE",1),"i":("SI",1),"o":None,"u":("SU",1)},
 "t-":{"a":("TA",1),"e":("TE",1),"i":("TI",1),"o":("TO",1),"u":("TU",1)},
 "w-":{"a":("WA",1),"e":None,"i":("WI",1),"o":None,"u":None},
 "z-":{"a":("ZA",1),"e":("ZE",1),"i":None,"o":("ZO",1),"u":("ZU",1)},
}
SUPP = {"PA2","PA3","PU2","TA2","RA2","AU","TWE","NWA","PI2"}
SCAFFOLD=set(SUPP)
for row,cells in CV_GRID.items():
    for vw,cell in cells.items():
        if cell: SCAFFOLD.add(cell[0])
LOGOGRAM_NAMES = {"VIN","GRA","CYP","OLE","OLIV","AROM","CAP","GAL","VAS","VS",
                  "VIR","BOS","OVIS","SUS","TELA","HIDE","OLIVm","VINa","VINb"}
KLASMA_LABELS = {"L","L2","L3","L4","L6","B","D","F","H","K","W","X","Y"}
SEP_CHARS = "\n𐄁\U0001076b\U000fd1eb|,— "
FRAC_MARK = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄≈")
def is_klasma_glyph(s):
    return all(0x10740<=ord(ch)<=0x1077F or ch in SEP_CHARS for ch in s) and s.strip("".join(SEP_CHARS))!=""
def classify(sign):
    core=sign.strip()
    if core=="" or core=="None" or all(ch in SEP_CHARS for ch in sign): return "SEP"
    if NUM_RE.match(core): return "NUMERAL"
    if (any(ch in FRAC_MARK for ch in core) and not re.search(r'[A-Z]',core)) or "/" in core or "." in core: return "FRACTION"
    if is_klasma_glyph(sign): return "FRACTION"
    if "+" in core: return "LOGOGRAM"
    if "*" in core: return "STAR"
    if ALPHA_RE.match(core):
        ns=norm(core)
        if ns in SCAFFOLD: return "SYLLABOGRAM"
        if core in LOGOGRAM_NAMES or ns in LOGOGRAM_NAMES: return "LOGOGRAM"
        if core in KLASMA_LABELS: return "FRACTION"
        return "ALPHA_OTHER"
    return "OTHER"

sign_counter=Counter()
for v in records:
    tlw=v.get("transliteratedWords")
    if not tlw: continue
    if isinstance(tlw,str): tlw=[tlw]
    for w in tlw:
        if not isinstance(w,str): continue
        for sign in w.split("-"):
            sign_counter[sign]+=1

pop=Counter()
logo=Counter(); star=Counter(); syl=Counter()
for s,c in sign_counter.items():
    cl=classify(s); pop[cl]+=1
    if cl=="LOGOGRAM": logo[s]+=c
    elif cl=="STAR": star[s]+=c
    elif cl=="SYLLABOGRAM": syl[norm(s)]+=c

print("populations (distinct):", dict(pop))
print("\n=== LOGOGRAM distinct heads (by occ) ===")
# head = before + or -
logohead=Counter()
for s,c in logo.items(): logohead[norm(s).split("+")[0].split("-")[0]]+=c
for h,c in logohead.most_common(): print(f"  {h:<10} {c}")
print(f"  total LOGOGRAM distinct={len(logo)}  heads={len(logohead)}")

print("\n=== STAR top 30 by occ ===")
for s,c in star.most_common(30): print(f"  {s:<10} {c}")
print(f"  total STAR distinct={len(star)}")

# ideograms.js metadata
idg_txt=open(IDG,encoding="utf-8").read()
idg_pairs=re.findall(r'\["([^"]*)","([^"]*)"\]', idg_txt)
idg_values=set(v for k,v in idg_pairs)
star_in = [s for s in star if norm(s) in idg_values or s in idg_values]
print(f"\n  STAR catalogued as ideogram: {len(star_in)} of {len(star)}")

# which STAR are the standard livestock/personnel count-units?
LIVESTOCK_PERSON = {"*21","*22","*23","*21F","*21M","*22F","*22M","*23F","*23M","*24"}
present_lp = [s for s in star if norm(s).split("+")[0].split("-")[0] in LIVESTOCK_PERSON]
print(f"  STAR livestock/person-series present: {sorted(set(norm(s) for s in present_lp))}")
