"""Probe: confirm corpus shape, site distribution, and what a syllabogram token stream looks like per site."""
import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(CORPUS, encoding="utf-8"))
print("type(raw):", type(raw).__name__, "  n keys:", len(raw))
recs = list(raw.values())
print("first key:", list(raw.keys())[0])
r0 = recs[0]
print("record keys:", sorted(r0.keys()))
print("sample site:", repr(r0.get("site")), " support:", repr(r0.get("support")))
print("sample transliteratedWords:", r0.get("transliteratedWords"))
print("sample words:", repr(r0.get("words"))[:120])

# site distribution
sites = Counter((r.get("site") or "(none)").strip() or "(none)" for r in recs)
print("\nTop 15 sites by record count:")
for s, c in sites.most_common(15):
    print("  %-22s %5d  %5.1f%%" % (s, c, 100*c/len(recs)))

# how many carry transliteratedWords
ntlw = sum(1 for r in recs if r.get("transliteratedWords"))
print("\nrecords w/ transliteratedWords:", ntlw, "/", len(recs))

# what do raw signs look like (sample tokens, split on '-')
sample_signs = Counter()
for r in recs:
    tlw = r.get("transliteratedWords")
    if not tlw: continue
    if isinstance(tlw, str): tlw=[tlw]
    for w in tlw:
        if not isinstance(w,str): continue
        for sg in w.split("-"):
            sample_signs[sg]+=1
print("\nTop 30 raw sign-tokens (split on '-'):")
for s,c in sample_signs.most_common(30):
    print("  %-12r %5d" % (s,c))
print("\ndistinct raw tokens:", len(sample_signs))
