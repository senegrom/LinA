"""Probe: inspect inscription record structure + sign conventions for R414."""
import json, sys, collections, re
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
d = json.load(open(DATA, encoding="utf-8"))

recs = [(k, v) for k, v in d.items() if isinstance(v, dict)]
print("N records:", len(recs))
print("Sample keys:", sorted(recs[0][1].keys()))
print()
for k, v in recs[:4]:
    print("ID", k)
    print("  transliteratedWords:", v.get("transliteratedWords"))
    print("  site:", v.get("site"), "| support:", v.get("support"), "| context:", v.get("context"))
    print()

# Gather all *NNN signs and AB signs across corpus
star_re = re.compile(r"\*\d+[A-Za-z]?")
ab_re = re.compile(r"^[A-Z0-9]+$")
all_tokens = collections.Counter()
star_signs = collections.Counter()
for k, v in recs:
    for t in (v.get("transliteratedWords") or []):
        t = str(t).strip()
        if not t:
            continue
        all_tokens[t] += 1
        for m in star_re.findall(t):
            star_signs[m] += 1

print("Distinct tokens:", len(all_tokens))
print("Distinct *NNN signs:", len(star_signs))
print("Top 40 *NNN signs:")
for s, c in star_signs.most_common(40):
    print(f"  {c:5d}  {s}")
