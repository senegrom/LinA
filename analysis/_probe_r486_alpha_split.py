import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")
from collections import Counter

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
vals = list(raw.values())

sign_counter = Counter()
for v in vals:
    tlw = v.get("transliteratedWords")
    if not tlw: continue
    if isinstance(tlw, str): tlw = [tlw]
    for w in tlw:
        if not isinstance(w, str): continue
        for sign in w.split("-"):
            sign_counter[sign] += 1

# Canonical CV-grid syllabogram values from sign-inventory.md (standard AB scaffold)
# core + supplementary; normalise subscripts to base+digit form for matching
CORE = {
 "A","E","I","O","U",
 "DA","DE","DI","DU",
 "JA","JE","JU",
 "KA","KE","KI","KO","KU",
 "MA","ME","MI","MU",
 "NA","NE","NI","NU",
 "PA","PI","PO","PU",
 "QA","QE","QI",
 "RA","RE","RI","RO","RU",
 "SA","SE","SI","SU",
 "TA","TE","TI","TO","TU",
 "WA","WI",
 "ZA","ZE","ZO",
}
SUPP = {  # supplementary / rare CV signs (still syllabic)
 "PI2","PU2","NWA","PA2","PA3","TA2","RA2","AU","TWE","DWE","TWO","NWA",
 "JO","WO","WE","SO","DO","ZU","ZI","JI","QO","QU","WU",  # possible-gap fillers if attested
}

def norm(s):
    # convert unicode subscripts to ascii digit form: RA₂ -> RA2
    sub = {"₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₀":"0","₁":"1","₇":"7","₈":"8","₉":"9"}
    return "".join(sub.get(ch, ch) for ch in s)

# pure alpha+optional subscript
ALPHA = re.compile(r'^[A-Z]+[₂₃₄₅₆]?$')

alpha_signs = {s: c for s, c in sign_counter.items() if ALPHA.match(s)}
print("Total ALPHA-form distinct signs:", len(alpha_signs))

in_syll = {}
not_in_syll = {}
for s, c in alpha_signs.items():
    ns = norm(s)
    if ns in CORE or ns in SUPP:
        in_syll[s] = c
    else:
        not_in_syll[s] = c

print()
print("=== ALPHA signs MATCHING canonical syllabary (CORE+SUPP) ===")
print("count distinct:", len(in_syll), " total occ:", sum(in_syll.values()))
for s, c in sorted(in_syll.items(), key=lambda x:-x[1]):
    print(f"   {c:6d}  {s}  (norm {norm(s)})")

print()
print("=== ALPHA signs NOT in canonical syllabary (these are LOGOGRAM names) ===")
print("count distinct:", len(not_in_syll), " total occ:", sum(not_in_syll.values()))
for s, c in sorted(not_in_syll.items(), key=lambda x:-x[1]):
    print(f"   {c:6d}  {s}")
