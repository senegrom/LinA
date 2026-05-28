import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
d = json.load(open(r"E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))
recs = list(d.values())
thera = [r for r in recs if str(r.get("site", "")).strip().lower() == "thera"]
print("Thera (exact site=='Thera'):", len(thera))
from collections import Counter
print("supports:", dict(Counter(str(r.get("support")) for r in thera)))
# inspect how a record stores tokens
r0 = thera[0]
print("\nsample Theran record fields with content:")
for f in ("transcription", "words", "transliteratedWords", "parsedInscription", "translatedWords"):
    v = r0.get(f)
    print("  ", f, "=>", repr(v)[:200])
