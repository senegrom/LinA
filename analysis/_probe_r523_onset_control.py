"""Probe: the REAL-ONSET CONTROL null.

For each frequent onset O (A, I, JA, KU, DA, U, ...), count O-initial types whose
bare stem (signs after O) is itself an attested >=2-sign pool type.  If A- is a
productive prefix, A should show MORE bare-stem alternation than control onsets
of comparable frequency.  If A- is just a frequent onset, A's alternation rate
should sit in the pack.

Two stem definitions:
  (a) bare stem must be a >=2-sign pool type   (conservative, what we care about)
  (b) bare stem attested as any pure-syl token (incl single sign)  (liberal)
"""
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


freq = Counter()
allsyl = Counter()
for tid, e in raw.items():
    if not isinstance(e, dict):
        continue
    for ww in (e.get("transliteratedWords") or []):
        s = str(ww).strip()
        if is_pure_syl(s):
            allsyl[s] += 1
        if in_pool(s):
            freq[s] += 1

pool = set(freq)
by_onset = defaultdict(list)
for t in pool:
    by_onset[signs(t)[0]].append(t)

print(f"pool {len(pool)} types")
print(f"\n{'onset':<6}{'#types':>7}{'#bareStem(pool>=2)':>20}"
      f"{'rate':>8}{'#bareStem(anysyl)':>19}{'rate':>8}")
rows = []
for O, types in sorted(by_onset.items(), key=lambda kv: -len(kv[1])):
    if len(types) < 8:
        continue
    npool = 0
    nany = 0
    for t in types:
        sg = signs(t)
        if len(sg) < 2:
            continue
        stem = "-".join(sg[1:])
        if stem in pool:
            npool += 1
        if stem in allsyl:
            nany += 1
    n = len(types)
    rows.append((O, n, npool, nany))
    print(f"{O:<6}{n:>7}{npool:>20}{npool/n:>8.3f}{nany:>19}{nany/n:>8.3f}")

# aggregate non-A control
A = next(r for r in rows if r[0] == "A")
ctrl = [r for r in rows if r[0] != "A"]
tot_n = sum(r[1] for r in ctrl)
tot_pool = sum(r[2] for r in ctrl)
tot_any = sum(r[3] for r in ctrl)
print(f"\nA           : {A[1]} types, bareStem(pool>=2)={A[2]} "
      f"({A[2]/A[1]:.3f}), bareStem(any)={A[3]} ({A[3]/A[1]:.3f})")
print(f"control sum : {tot_n} types, bareStem(pool>=2)={tot_pool} "
      f"({tot_pool/tot_n:.3f}), bareStem(any)={tot_any} ({tot_any/tot_n:.3f})")
