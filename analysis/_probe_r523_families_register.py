"""Probe: decompose A-initial population into fixed A-X families vs residual,
and check register/site distribution of the A-initial population vs pool."""
import json
import re
import sys
from collections import Counter, defaultdict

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


ADMIN_KEYS = ("tablet", "roundel", "nodule", "noduli", "nodulus",
              "sealing", "lames", "sided bar", "label", "inked", "bar")
CULT_KEYS = ("libation", "stone vessel", "stone vase", "pithos", "altar",
             "stone table", "libation table", "ladle", "plaster",
             "stone object", "clay vessel", "metal object", "architecture",
             "graffito", "ivory", "loom weight", "triton", "rhyton",
             "stone ladle", "stone cup", "vase")


def register(sup):
    sup = (sup or "").strip().lower()
    if not sup:
        return "UNK"
    a = any(k in sup for k in ADMIN_KEYS)
    c = any(k in sup for k in CULT_KEYS)
    if a and not c:
        return "ADMIN"
    if c and not a:
        return "CULT"
    if a and c:
        return "MIXED"
    return "OTHER"


# token-level: count occurrences with register + site
freq = Counter()
tok_reg = defaultdict(Counter)
tok_site = defaultdict(Counter)
for tid, e in raw.items():
    if not isinstance(e, dict):
        continue
    reg = register(e.get("support"))
    site = (e.get("site") or "?").strip()
    seen = set()
    for ww in (e.get("transliteratedWords") or []):
        s = str(ww).strip()
        if in_pool(s):
            freq[s] += 1
            if s not in seen:
                tok_reg[s][reg] += 1
                tok_site[s][site] += 1
                seen.add(s)

pool = set(freq)
a_types = sorted([t for t in pool if signs(t)[0] == "A"])

# Families already studied: A-TA-, A-RA-, A-DU-, A-SE-, plus A-SA- (asasarame),
# A-DI-KI (adikite), A-KA. Decompose by 2-sign prefix A-Y.
fam2 = Counter()
for t in a_types:
    sg = signs(t)
    fam2["A-" + sg[1]] += 1
print("A-Y 2-sign-prefix families (#types):")
for f, c in fam2.most_common():
    print(f"  {f:<8} {c}")

studied = {"A-TA", "A-RA", "A-DU", "A-SE"}
n_studied = sum(c for f, c in fam2.items() if f in studied)
print(f"\nstudied families {sorted(studied)}: {n_studied} types")
print(f"residual A-: {len(a_types) - n_studied} types")

# Register: A-initial occurrences vs pool
def reg_profile(types):
    c = Counter()
    for t in types:
        for r, n in tok_reg[t].items():
            c[r] += n
    return c

ra = reg_profile(a_types)
rp = reg_profile(list(pool))
print("\nregister (inscription-level token counts):")
print(f"  A-initial : {dict(ra)}  tot={sum(ra.values())}")
print(f"  whole pool: {dict(rp)}  tot={sum(rp.values())}")
ta, tp = sum(ra.values()), sum(rp.values())
print(f"  A- ADMIN frac {ra['ADMIN']/ta:.3f} vs pool {rp['ADMIN']/tp:.3f}; "
      f"CULT {ra['CULT']/ta:.3f} vs {rp['CULT']/tp:.3f}")

# Site
def site_profile(types):
    c = Counter()
    for t in types:
        for s, n in tok_site[t].items():
            c[s] += n
    return c

sa = site_profile(a_types)
sp = site_profile(list(pool))
print("\ntop sites A-initial vs pool:")
for s in ["Haghia Triada", "Khania", "Phaistos", "Knossos", "Zakros"]:
    print(f"  {s:<16} A-{sa.get(s,0):>4} ({sa.get(s,0)/sum(sa.values()):.3f})  "
          f"pool {sp.get(s,0):>5} ({sp.get(s,0)/sum(sp.values()):.3f})")

# A-DU is a function word (deleted from pool) - check it's not in a_types
print("\nA-DU in pool?", "A-DU" in pool, " (should be False; it's a function word)")
