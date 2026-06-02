"""Probe: confirm data structure, A-onset rate, A-initial population shape."""
import json
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.loads(open(INSCR, encoding="utf-8").read())
print("type(raw):", type(raw), "len:", len(raw))

re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]{0,2}$")


def signs(tok):
    return [p for p in tok.split("-") if p]


def is_pure_syl(tok):
    sg = signs(tok)
    return bool(sg) and all(re_syl.fullmatch(p) for p in sg)


# fields present
sample_keys = None
sites = Counter()
supports = Counter()
n = 0
freq = Counter()         # name-pool type freq (>=2 sign pure-syl)
onset = Counter()        # first-sign distribution over multi-sign pool TYPES
for tid, e in raw.items():
    if not isinstance(e, dict):
        continue
    n += 1
    if sample_keys is None:
        sample_keys = sorted(e.keys())
    sites[(e.get("site") or "?")] += 1
    supports[(e.get("support") or "?")] += 1
    tw = e.get("transliteratedWords") or []
    for ww in tw:
        s = str(ww).strip()
        if is_pure_syl(s) and len(signs(s)) >= 2:
            freq[s] += 1

print("n inscriptions:", n)
print("fields:", sample_keys)
print("\ntop sites:", sites.most_common(12))
print("\nn distinct supports:", len(supports))
print("top supports:", supports.most_common(15))

# onset distribution over TYPES
for t in freq:
    onset[signs(t)[0]] += 1
tot_types = len(freq)
print("\nname-pool types (pure-syl >=2):", tot_types, " tokens:", sum(freq.values()))
print("top onsets (by #types):")
for s, c in onset.most_common(15):
    print(f"  {s:<4} {c:>4}  ({100*c/tot_types:.1f}%)")

# A-initial population
a_types = sorted([t for t in freq if signs(t)[0] == "A"])
print(f"\nA-initial types: {len(a_types)}")
# second-sign families
fam = Counter()
for t in a_types:
    sg = signs(t)
    fam[sg[1] if len(sg) >= 2 else "?"] += 1
print("A-_ second-sign families (top):")
for s, c in fam.most_common(20):
    print(f"  A-{s:<4} {c:>3}")

print("\nsample A- types:", a_types[:40])
