"""Probe: is the apparent 'cultural-value over-representation' real symbolic
loading, or just the universal small-integer decline + decimal rounding?

Two honest diagnostics:
  (1) Local-spike test: for each candidate cultural value v, compare count(v)
      to the mean of its immediate non-round neighbours. A symbolic spike
      sticks far above neighbours; a value that merely sits on the natural
      decline does not.
  (2) Separate the 'small universal' values (3,7) from genuine 'big symbolic'
      values (12,40,60,100,360). The decimal-rounding peaks (40,60,100) are
      ALREADY captured by the round-number test; double-counting them as
      'cultural' is wrong. The true ritual-loading test is non-decimal
      culturally-loaded values like 7 and 12.
"""
import json
import sys
import collections
import re

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    inscr = json.load(f)

NUM_RE = re.compile(r"^\d+$")
WORD_DIV = "\U00010101"
DAMAGE = "\U0001076b"
FRAC = {"¹⁄₂","¹⁄₃","¹⁄₄","¹⁄₅","¹⁄₆","¹⁄₇","¹⁄₈","¹⁄₁₆","²⁄₃","²⁄₅",
        "³⁄₄","³⁄₈","³⁄₅","⁴⁄₅","⁵⁄₈","≈ ¹⁄₄","≈ ¹⁄₆",".3"}
BASE_CLASS = {"GRA","OLE","OLIV","VIN","NI","FIC","VIR","MUL","CYP","AROM",
              "CROC","HIDE","TELA","TEL","*164","LANA","MA-RU",
              "*21F","*21M","*22F","*22M","*23M","*23F","BOS","BOSm","BOSf",
              "OVIS","OVISm","OVISf","CAP","CAPm","CAPf","SUS","SUSm","SUSf",
              "EQU","*304","*305","*306","*307","*308"}

pos = []
for rec in inscr.values():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    n = len(tw)
    for i, tok in enumerate(tw):
        if not isinstance(tok, str):
            continue
        if tok.strip().split("+")[0] not in BASE_CLASS:
            continue
        j = i + 1
        ip = 0
        hi = False
        while j < n:
            u = tw[j].strip() if isinstance(tw[j], str) else ""
            if u == WORD_DIV:
                j += 1; continue
            if u == "\n" or DAMAGE in u:
                break
            if NUM_RE.match(u):
                ip += int(u); hi = True; j += 1; continue
            if u in FRAC:
                j += 1; continue
            break
        if hi and ip >= 1:
            pos.append(ip)

cnt = collections.Counter(pos)
N = len(pos)
print("N =", N)
print()
print("Local-spike test for candidate cultural values:")
print(f"{'v':>4}{'count':>7}{'neighbours(v-2..v+2 excl v)':>32}{'nbr_mean':>10}{'ratio':>8}")
for v in [3, 7, 12, 40, 50, 60, 100]:
    nbrs = [cnt.get(v+d, 0) for d in (-2, -1, 1, 2)]
    nm = sum(nbrs) / len(nbrs)
    ratio = cnt.get(v, 0) / nm if nm else float("inf")
    print(f"{v:>4}{cnt.get(v,0):>7}{str(nbrs):>32}{nm:>10.2f}{ratio:>8.2f}")

print()
print("Decimal (mult-of-10) vs non-decimal cultural values:")
decimal_cult = [40, 50, 60, 100]
nondec_cult = [7, 12]  # 3 is trivial-small
print("  decimal-cult share (ALREADY in round test):",
      sum(cnt.get(v,0) for v in decimal_cult), "=",
      f"{100*sum(cnt.get(v,0) for v in decimal_cult)/N:.1f}%")
print("  non-decimal cult (7,12) share:",
      sum(cnt.get(v,0) for v in nondec_cult), "=",
      f"{100*sum(cnt.get(v,0) for v in nondec_cult)/N:.1f}%")
print("  3,7 small-int share:",
      sum(cnt.get(v,0) for v in (3,7)), "=",
      f"{100*sum(cnt.get(v,0) for v in (3,7))/N:.1f}%")
# compare 7 vs 6 and 8 (its neighbours) and 12 vs 11,13
print()
print("  count(6)=%d count(7)=%d count(8)=%d  -> 7 is %s its neighbours" % (
    cnt.get(6,0), cnt.get(7,0), cnt.get(8,0),
    "BELOW" if cnt.get(7,0) < (cnt.get(6,0)+cnt.get(8,0))/2 else "above"))
print("  count(11)=%d count(12)=%d count(13)=%d -> 12 is %s its neighbours" % (
    cnt.get(11,0), cnt.get(12,0), cnt.get(13,0),
    "ABOVE" if cnt.get(12,0) > (cnt.get(11,0)+cnt.get(13,0))/2 else "below"))
