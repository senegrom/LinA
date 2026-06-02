import json, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
vs = list(d.values())
print("n records =", len(vs))
recs = [x for x in vs if isinstance(x, dict)]
print("n dict recs =", len(recs))
print("keys =", list(recs[0].keys()))
# site distribution
sites = Counter((str(r.get("site") or "").strip()) for r in recs)
print("\nSITE distribution (top 25):")
for s, n in sites.most_common(25):
    print(f"  {s!r:30s} {n}")
# show a sample transliteratedWords
for r in recs[:3]:
    print("\nsite=", r.get("site"), "support=", r.get("support"))
    print("  tw=", r.get("transliteratedWords"))
