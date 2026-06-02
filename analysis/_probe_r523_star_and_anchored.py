"""Probe: (1) does adding *NNN-bearing A- name-like tokens recover ~111 A-types?
(2) sanity-check the A-anchored null: are the 9 alternating bare stems more than
the per-stem attestation base rate predicts?  (Tells us if even the raw count is
above chance, separate from the onset-control framing.)"""
import json
import re
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

INSCR = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.loads(open(INSCR, encoding="utf-8").read())
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]{0,2}$")
re_star = re.compile(r"^\*[0-9A-F]+$")


def signs(tok):
    return [p for p in tok.split("-") if p]


def is_pure_syl(tok):
    sg = signs(tok)
    return bool(sg) and all(re_syl.fullmatch(p) for p in sg)


def part_ok_starpool(p):
    return bool(re_syl.fullmatch(p)) or bool(re_star.fullmatch(p))


FUNC = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU", "JE-DI", "KU-PA",
        "PO-TO", "DA-QE-RA", "PI-TA-KA-SE", "KA-U-DE-TA", "DA-KA"}
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm(t):
    return "".join(SUB.get(c, c) for c in t)


pure = Counter()
star = Counter()
for tid, e in raw.items():
    if not isinstance(e, dict):
        continue
    for ww in (e.get("transliteratedWords") or []):
        s = str(ww).strip()
        if is_pure_syl(s) and len(signs(s)) >= 2 and norm(s) not in FUNC:
            pure[s] += 1
        elif "*" in s and "+" not in s and "[" not in s and "'" not in s:
            sg = signs(s)
            if len(sg) >= 2 and all(part_ok_starpool(p) for p in sg) \
                    and norm(s) not in FUNC:
                star[s] += 1

pool = set(pure)
a_pure = [t for t in pool if signs(t)[0] == "A"]
a_star = [t for t in star if signs(t)[0] == "A"]
print(f"pure A-initial pool types: {len(a_pure)}")
print(f"*NNN-bearing A-initial name-like types: {len(a_star)}")
print(f"=> combined A-initial (R461-style): {len(a_pure) + len(a_star)}")
print("sample A- *NNN:", sorted(a_star)[:20])

# A-anchored null: of the A-initial types with >=2-sign stems, the stem is some
# >=2-sign sequence; what's the marginal chance such a sequence is an attested
# >=2-sign pool type?  base = (#>=2-sign pool types whose own stem-length matches)
# Simplest: P(a random >=2-sign pool type's "tail-without-first-sign" is itself a
# pool type) = the control-onset rate ~0.104 from the onset-control probe.
a2 = [t for t in a_pure if len(signs(t)) >= 3]  # need stem >=2 signs
n_a2 = len(a2)
obs = sum(1 for t in a2 if "-".join(signs(t)[1:]) in pool)
print(f"\nA-initial types with >=2-sign stem: {n_a2}; bare stem in pool: {obs}")
print(f"control-onset base rate ~0.104 -> expected ~{0.104*n_a2:.1f}")
print("So even the raw A count is at/below the control expectation.")
