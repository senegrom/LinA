"""Probe: confirm inscriptions.json fields + access pattern for R493."""
import json
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(PATH, encoding="utf-8"))
print("type(raw):", type(raw).__name__)
print("N records:", len(raw))

# raw[0] KeyErrors -- iterate values
vals = list(raw.values())
r0 = vals[0]
print("type(record):", type(r0).__name__)
print("keys of first record:", sorted(r0.keys()))
print()
# show a few records with transliteratedWords + support + site
shown = 0
for k, v in raw.items():
    tw = v.get("transliteratedWords")
    if tw and len(tw) >= 3 and shown < 4:
        print("id:", k)
        print("   support:", repr(v.get("support")))
        print("   site:", repr(v.get("site")))
        print("   transliteratedWords[:8]:", tw[:8])
        print("   words[:8]:", (v.get("words") or [])[:8])
        print("   translatedWords:", v.get("translatedWords"))
        print("   has parsedInscription:", "parsedInscription" in v)
        shown += 1
print()
# field presence census
fieldcount = Counter()
for v in vals:
    for kk in v.keys():
        fieldcount[kk] += 1
print("field presence (out of %d):" % len(vals))
for kk, c in fieldcount.most_common():
    print("   %-24s %d" % (kk, c))
