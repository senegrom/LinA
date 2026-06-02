"""Probe: A-stem / bare-stem co-occurrence (the alternation/productivity signal).

For every A-initial pool type A-X (X = the stem = signs after the leading A),
is X itself an attested pool type (bare form)?  Count the A-/bare pairs.
Then sketch the null: under "A is just a frequent onset", how many A+X types
would have a bare X attested by chance?  We need the onset-rate-aware null.
"""
import json
import re
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.loads(open(INSCR, encoding="utf-8").read())

re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]{0,2}$")


def signs(tok):
    return [p for p in tok.split("-") if p]


def is_pure_syl(tok):
    sg = signs(tok)
    return bool(sg) and all(re_syl.fullmatch(p) for p in sg)


FUNC = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU", "JE-DI", "KU-PA",
        "PO-TO", "DA-QE-RA", "PI-TA-KA-SE", "KA-U-DE-TA", "DA-KA"}
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm(t):
    return "".join(SUB.get(c, c) for c in t)


def in_pool(t):
    return is_pure_syl(t) and len(signs(t)) >= 2 and norm(t) not in FUNC


freq = Counter()
for tid, e in raw.items():
    if not isinstance(e, dict):
        continue
    for ww in (e.get("transliteratedWords") or []):
        s = str(ww).strip()
        if in_pool(s):
            freq[s] += 1

pool = set(freq)
# also single-sign pure-syl set (a bare stem could be a single sign in principle,
# but we require bare stem >=1 sign; track if stem is attested at ANY length)
allsyl = Counter()
for tid, e in raw.items():
    if not isinstance(e, dict):
        continue
    for ww in (e.get("transliteratedWords") or []):
        s = str(ww).strip()
        if is_pure_syl(s):
            allsyl[s] += 1

a_types = sorted([t for t in pool if signs(t)[0] == "A"])
print(f"pool types: {len(pool)};  A-initial: {len(a_types)}")

# A-X with bare stem X attested (X = >=2-sign pool type)
pairs_pool = []      # bare stem is a >=2-sign pool type
pairs_anysyl = []    # bare stem attested as ANY pure-syl token (incl 1-sign)
for t in a_types:
    sg = signs(t)
    if len(sg) < 2:
        continue
    stem = "-".join(sg[1:])
    if stem in pool:
        pairs_pool.append((t, stem))
    if stem in allsyl:
        pairs_anysyl.append((t, stem))

print(f"\nA-X with bare stem X as a >=2-sign POOL type: {len(pairs_pool)}")
for t, stem in pairs_pool:
    print(f"  {t}x{freq[t]}  ||  {stem}x{freq[stem]}")

print(f"\nA-X with bare stem X attested as ANY pure-syl token (incl single sign): "
      f"{len(pairs_anysyl)}")
for t, stem in pairs_anysyl:
    print(f"  {t}x{freq.get(t,0)}  ||  {stem}x{allsyl[stem]}  "
          f"(stem nsign={len(signs(stem))})")

# Reverse: how many bare stems X (>=2 sign pool types not starting with A) have
# an A-X partner?  This is the productivity base.
nonA = [t for t in pool if signs(t)[0] != "A"]
have_A_partner = [t for t in nonA if ("A-" + t) in pool]
print(f"\nnon-A pool types: {len(nonA)}; with an A-<self> partner in pool: "
      f"{len(have_A_partner)}")
for t in have_A_partner:
    print(f"  {t}x{freq[t]}  ->  A-{t}x{freq['A-'+t]}")
