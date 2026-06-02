"""Why does PA3 land in OTHER not SYLLABOGRAM? Inspect the raw token forms."""
import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")
from collections import Counter

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(CORPUS, encoding="utf-8"))
SUBS = {"₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₀":"0","₁":"1","₇":"7","₈":"8","₉":"9"}
def norm(s): return "".join(SUBS.get(ch,ch) for ch in s)

# find every raw token that normalises to a PA-family form, show exact repr + codepoints
fam = Counter()
raw_forms = Counter()
for r in raw.values():
    tlw = r.get("transliteratedWords")
    if not tlw: continue
    if isinstance(tlw,str): tlw=[tlw]
    for w in tlw:
        if not isinstance(w,str): continue
        for sg in w.split("-"):
            n = norm(sg.strip())
            if n.startswith("PA") or n.startswith("RA2") or n.startswith("RA3"):
                fam[n]+=1
                raw_forms[sg]+=1
print("normalised PA*/RA2*/RA3* forms:")
for k,c in fam.most_common():
    print("  %-8r %5d" % (k,c))
print("\nraw forms (repr + codepoints) for any that DON'T match ^[A-Z]+[₂₃₄₅₆]?$:")
ALPHA_RE = re.compile(r'^[A-Z]+[₂₃₄₅₆]?$')
for sg,c in raw_forms.most_common():
    core = sg.strip()
    if not ALPHA_RE.match(core):
        cps = " ".join("U+%04X" % ord(ch) for ch in core)
        print("  %-10r count=%-4d  norm=%-6r  match=%s  cps=%s" % (sg, c, norm(core), bool(ALPHA_RE.match(core)), cps))
