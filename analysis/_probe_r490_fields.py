import json, sys
sys.stdout.reconfigure(encoding="utf-8")

P = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(P, encoding="utf-8"))
print("type(raw):", type(raw))
print("n entries:", len(raw))
vals = list(raw.values())
print("\n--- field keys of first 3 entries ---")
for v in vals[:3]:
    print(sorted(v.keys()))

print("\n--- sample entry HT1 ---")
e = raw["HT1"]
for k in sorted(e.keys()):
    val = e[k]
    s = repr(val)
    if len(s) > 200:
        s = s[:200] + "..."
    print(f"  {k}: {s}")

# Look for the named fields the task mentions
print("\n--- check field presence across corpus ---")
from collections import Counter
fieldc = Counter()
for v in vals:
    for k in v.keys():
        fieldc[k] += 1
for k, c in fieldc.most_common():
    print(f"  {k}: {c}/{len(raw)}")

# transliteratedWords / words / glyph / translatedWords
print("\n--- examples of transliteratedWords / words / translatedWords ---")
for name, v in list(raw.items())[:5]:
    print(f"\n{name}:")
    for fld in ("transliteratedWords", "words", "glyph", "translatedWords", "support", "site"):
        if fld in v:
            s = repr(v[fld])
            if len(s) > 300: s = s[:300]+"..."
            print(f"   {fld}: {s}")
