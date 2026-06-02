import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")
from collections import Counter

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
records = list(raw.values())
sign_counter = Counter()
for v in records:
    tlw = v.get("transliteratedWords")
    if not tlw: continue
    if isinstance(tlw, str): tlw=[tlw]
    for w in tlw:
        if not isinstance(w,str): continue
        for s in w.split("-"):
            sign_counter[s]+=1

SUBS={"₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₀":"0","₁":"1","₇":"7","₈":"8","₉":"9"}
def norm(s): return "".join(SUBS.get(c,c) for c in s)
ALPHA=re.compile(r'^[A-Z]+[₂₃₄₅₆]?$')

CORE_VALUES = {"A","E","I","O","U","DA","DE","DI","DU","JA","JE","JU","KA","KE","KI","KO","KU",
 "MA","ME","MI","MU","NA","NE","NI","NU","PA","PI","PO","PU","QA","QE","QI","RA","RE","RI","RO","RU",
 "SA","SE","SI","SU","TA","TE","TI","TO","TU","WA","WI","ZA","ZE","ZO"}
SUPP_VALUES={"PA2","PA3","PU2","TA2","RA2","AU","TWE","NWA","PI2"}
SCAFFOLD=CORE_VALUES|SUPP_VALUES
LOGO={"VIN","GRA","CYP","OLE","OLIV","AROM","CAP","GAL","VAS","VS","VIR","BOS","OVIS","SUS","TELA","HIDE"}

alpha_other={}
core_attested=set()
supp_attested=set()
for s,c in sign_counter.items():
    if ALPHA.match(s):
        ns=norm(s)
        if ns in CORE_VALUES: core_attested.add(ns)
        elif ns in SUPP_VALUES: supp_attested.add(ns)
        elif s in LOGO or ns in LOGO: pass
        else: alpha_other[s]=c

print("CORE scaffold values total:", len(CORE_VALUES))
print("CORE attested in corpus    :", len(core_attested))
print("CORE unattested            :", sorted(CORE_VALUES-core_attested))
print()
print("SUPP scaffold values total :", len(SUPP_VALUES))
print("SUPP attested in corpus    :", sorted(supp_attested))
print("SUPP unattested            :", sorted(SUPP_VALUES-supp_attested))
print()
print("=> attested syllabograms = core %d + supp %d = %d" % (len(core_attested),len(supp_attested),len(core_attested)+len(supp_attested)))
print()
print("ALPHA_OTHER (alpha tokens neither syllabary nor known-logogram):")
for s,c in sorted(alpha_other.items(), key=lambda x:-x[1]):
    print(f"   {c:5d}  {s!r}")
