"""Probe: verify the R493 absence claims are not artifacts (false +/-)."""
import json
import sys
import re
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")
PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
DAMAGE = "\U0001076b"
SUBS = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm(s): return "".join(SUBS.get(c,c) for c in s)

raw = json.load(open(PATH, encoding="utf-8"))
toks = Counter()
loc = defaultdict(list)
for k, v in raw.items():
    for t in (v.get("transliteratedWords") or []):
        if not isinstance(t, str):
            continue
        s = norm(t.replace(DAMAGE, "")).strip()
        if s and s not in ("\n", "—", "𐄁"):
            toks[s] += 1
            if len(loc[s]) < 3:
                loc[s].append((k, v.get("support")))

print("=== (1) substrings that could be ta-ra-si-ja / o-pe-ro / land-tenure / ko-wo ===")
for needle in ["TA-RA", "SI-JA", "O-PE", "PE-RO", "A-PU", "KI-TI", "KE-KE",
               "KA-MA", "O-NA", "KO-TO", "KO-WO", "KO-WA", "ME-ZO", "TE-RE-TA"]:
    matches = [(t, c) for t, c in toks.items() if needle in t]
    matches.sort(key=lambda x: -x[1])
    total = sum(c for _, c in matches)
    show = ", ".join(f"{t}({c})" for t, c in matches[:10])
    print(f"  contains {needle:8s}: {len(matches):2d} types, {total:3d} occ -> {show}")

print()
print("=== (2) what IS 'TA-RA' (the false-positive we excluded)? ===")
for t in ["TA-RA", "TA-RA-SI-JA", "TA-RA-SI-JO", "TA-RA-SI-JA-I"]:
    print(f"  {t}: {toks.get(t,0)}x  {loc.get(t, [])}")

print()
print("=== (3) scan for any military/vehicle-like logograms (all-caps bases) ===")
# Mycenaean industrial ideograms we'd expect if present
military = ["CUR","BIG","JAC","ROTA","CORS","GUP","HAS","PUG","SAG","TUN","GAL"]
for m in military:
    hits = [(t,c) for t,c in toks.items() if t.split("+")[0].split("-")[0] == m]
    if hits:
        print(f"  {m}: " + ", ".join(f"{t}({c})" for t,c in sorted(hits,key=lambda x:-x[1])[:6]))
    else:
        print(f"  {m}: ABSENT")

print()
print("=== (4) GAL context (confirm it's a commodity, not armor) ===")
for t,c in sorted([(t,c) for t,c in toks.items() if "GAL" in t], key=lambda x:-x[1]):
    print(f"  {t}: {c}x  {loc.get(t, [])}")

print()
print("=== (5) all '*NNN' star-ideograms with >=10 occ (to see the LinA ideogram world) ===")
stars = [(t,c) for t,c in toks.items() if t.startswith("*")]
for t,c in sorted(stars, key=lambda x:-x[1])[:25]:
    print(f"  {t:14s} {c}")
