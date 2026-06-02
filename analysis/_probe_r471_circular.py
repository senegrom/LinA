"""R471 probe 3: check the *306-TU count-unit finding is NOT circular.
*306-TU is a NAME containing '*306'; *306 is also a COUNT_UNIT logogram.
Does commodity_base('*306-TU') wrongly return '*306' (which would make the
name trivially co-occur with its own 'commodity')? And what are the ACTUAL
commodity tokens on *306-TU's tablets? Throwaway."""
import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

SUB_TO_PLAIN = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm_sub(t): return "".join(SUB_TO_PLAIN.get(c, c) for c in t)
COUNT_UNITS = {"*301","*304","*305","*306","*307","*308","*309","*311"}
COMMODITY_LOGOS = COUNT_UNITS | {"GRA","OLE","NI","VIN","CYP","VIR","AROM","FIC","OLIV","FAR","MUL"}

def commodity_base(tok):
    t = norm_sub(tok).strip()
    if t in COMMODITY_LOGOS: return t
    base = t.split("+")[0].split("-")[0]
    if base in COMMODITY_LOGOS: return base
    parts = re.split(r"[\-\+]", t)
    for p in parts:
        if p in COMMODITY_LOGOS: return p
    return None

# THE KEY CHECK: does the NAME *306-TU itself get classified as commodity *306?
print("commodity_base('*306-TU') =", commodity_base("*306-TU"))
print("  ^ if this is '*306', the name is SELF-CLASSIFYING as a count-unit (CIRCULAR!)")
print("commodity_base('QA-*310-I') =", commodity_base("QA-*310-I"))
print()

# Show *306-TU's tablets and what count-unit tokens are ACTUALLY there (other
# than the name itself)
for tid in ["HT119","HT122a","HT9a","HT9b"]:
    rec = raw.get(tid)
    if not rec: continue
    tw = [norm_sub(str(t).strip()) for t in (rec.get("transliteratedWords") or [])]
    print(f"{tid}: {tw}")
    # which tokens are count-units, and is *306-TU present?
    cu = [t for t in tw if commodity_base(t) in COUNT_UNITS]
    print(f"    count-unit-class tokens: {cu}")
    print(f"    *306-TU present as token: {'*306-TU' in tw}")
    print()
