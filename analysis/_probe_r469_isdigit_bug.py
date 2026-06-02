"""R469 -- confirm the str.isdigit() subscript hazard (the R464 bug)."""
import sys
sys.stdout.reconfigure(encoding="utf-8")

for s in ["2", "₂", "₃", "²", "³", "¹⁄₂",
          ".3", "13/20", "RA₂", "SA-RA₂", "*23M", "197"]:
    isdec = s.isdecimal()
    isdig = s.isdigit()
    intok = False
    try:
        int(s)
        intok = True
    except ValueError:
        pass
    print("%-14r isdigit=%-5s isdecimal=%-5s int()=%s" % (s, isdig, isdec, intok))

print()
# Is there any bare subscript token in the corpus that .isdigit() would eat?
import json
raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json",
                     encoding="utf-8"))
hazards = set()
for v in raw.values():
    if not isinstance(v, dict):
        continue
    for t in (v.get("transliteratedWords") or []):
        if isinstance(t, str) and t and t.isdigit():
            try:
                int(t)
            except ValueError:
                hazards.add(t)  # isdigit True but int() fails -> the bug
print("Tokens where isdigit()==True but int() FAILS (the hazard set):",
      sorted(hazards) if hazards else "NONE")
