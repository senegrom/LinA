import json, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

# Find tablets with PO-TO-KU-RO and with KI-RO
poto = []
kiro = []
kuro = []
for k, v in raw.items():
    tw = v.get("transliteratedWords", []) or []
    if any(t == "PO-TO-KU-RO" for t in tw):
        poto.append(k)
    if any(t == "KI-RO" for t in tw):
        kiro.append(k)
    if any(t == "KU-RO" for t in tw):
        kuro.append(k)

print("Tablets with KU-RO       :", len(kuro))
print("Tablets with PO-TO-KU-RO :", len(poto), poto)
print("Tablets with KI-RO       :", len(kiro), kiro[:50])
print()

# Tablets with BOTH PO-TO-KU-RO and KU-RO (the nesting test set)
both = [k for k in poto if k in set(kuro)]
print("Tablets with BOTH PO-TO-KU-RO and KU-RO:", len(both), both)
print()

# Dump the full transliteratedWords for each PO-TO-KU-RO tablet
for tid in poto:
    v = raw[tid]
    print("="*70)
    print(tid, "site=", v.get("site"), "support=", v.get("support"))
    print("transliteratedWords:")
    print("   ", v.get("transliteratedWords"))
    print("words (raw glyph):")
    print("   ", v.get("words"))
    print()
