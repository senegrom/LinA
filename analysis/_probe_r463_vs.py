import json, re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
data = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
sus = ["VS", "GRA", "VIN", "CYP", "OLE", "OLIV", "VIR", "CAP", "GAL", "VAS", "GRA-S", "FIC", "TEL", "AROM"]
ctx = Counter()
for _id, rec in data.items():
    for wd in (rec.get("transliteratedWords") or []):
        if wd in sus:
            ctx[wd] += 1
print("standalone commodity-as-word counts:", dict(ctx))
vshyp = Counter()
for _id, rec in data.items():
    for wd in (rec.get("transliteratedWords") or []):
        if isinstance(wd, str) and "VS" in wd:
            vshyp[wd] += 1
print("all VS-containing tokens:", vshyp.most_common(20))
# Also: which 'PLAIN CV' inventory members are NOT among the 60-odd standard LinA CV values?
# Standard AB syllabary CV values (Younger/GORILA core, ~60):
STD = set("""A E I O U DA DE DI DO DU JA JE JO JU KA KE KI KO KU MA ME MI MO MU
NA NE NI NO NU PA PE PI PO PU QA QE QI QO RA RE RI RO RU SA SE SI SO SU TA TE TI
TO TU WA WE WI WO ZA ZE ZO NWA TWE TWO RA2 RA3 PA3 PU2 TA2 RO2 A2 A3 AU DWE DWO
SU2 TYE PTE QA2""".split())
inv_plain = "KU KA SI A RO I JA TA NA TE SA DA NI KI RE MA RA DI TI PA MI RU RI DU TU U SE GRA VIN NU NE PI CYP SU WA ZE QE QA ME ZA JU DE VS E ZU O OLE PU WI JE TO KE KO MU AU PO CAP L QI TWE ZO GAL NWA VAS".split()
nonstd = [s for s in inv_plain if s not in STD]
print("PLAIN-CV members NOT in standard CV syllabary (=> logograms/abbrev):", nonstd)
