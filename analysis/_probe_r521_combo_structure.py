"""R521 PROBE 2 -- combinatorial structure of fraction combinations.

(1) Which signs co-occur in multi-sign tokens (adjacency).
(2) Distinguish doublings (X+X) from heterogeneous combinations (X+Y).
(3) For each multi-sign token, compute the ADDITIVE sum under the R507/R468
    pinned values {J=1/2, 1/8, 1/4, 3/20} extended by editor values, and see
    whether the editorial decimal (when a genuine rational) matches the sum.
(4) Commodity context of the three PRICED ligatures.
(5) Largest / smallest single-sign editor value; is there a regular series?
"""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
from fractions import Fraction

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
DAMAGE = "\U0001076b"
AEGEAN_NUM = set(range(0x10107, 0x1012B))
FRAC_LO, FRAC_HI = 0x10740, 0x1075F
def is_frac_cp(cp): return FRAC_LO <= cp <= FRAC_HI
def strip_damage(w): return w.replace(DAMAGE, "") if isinstance(w, str) else w
def names(g): return "+".join("U+%05X" % ord(c) for c in g)

# editor single-sign decimals (external comparison only)
ED = {
    "\U00010746": Fraction(1,2), "\U00010743": Fraction(1,4), "\U00010755": Fraction(3,4),
    "\U00010747": Fraction(1,16), "\U00010741": Fraction(1,3), "\U00010742": Fraction(1,5),
    "\U00010745": Fraction(1,6), "\U00010740": Fraction(1,6), "\U00010744": Fraction(1,8),
    "\U0001074E": Fraction(3,10), "\U0001074F": Fraction(1,4),
    "\U00010749": Fraction(3,20),   # R507 PINNED(N=1) value
}

COMMODITY_HEADS=("GRA","OLE","OLIV","VIN","FIC","CYP","VIR","MUL","CAPm","CAP","BOS",
                 "OVIS","SUS","TELA","TEL","HIDE","LANA","AROM","CROC","FAR","NI","KU")

def classify(w):
    if not isinstance(w, str): return ("other",)
    bare = strip_damage(w)
    if bare == "": return ("other",)
    iv = 0; fr = []; other = False
    for ch in bare:
        cp = ord(ch)
        if cp in AEGEAN_NUM: iv += 1
        elif is_frac_cp(cp): fr.append(ch)
        else: other = True
    if fr and iv == 0 and not other: return ("frac", tuple(fr))
    if iv and not fr and not other: return ("int", iv)
    if fr or iv: return ("mixed", (iv, tuple(fr)))
    return ("other",)

def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())

    multi = Counter()        # combo -> count
    multi_undmg = Counter()
    co = Counter()           # unordered sign pair -> count of tokens containing both distinct
    appears_with = defaultdict(set)
    for tid, rec in data.items():
        if not isinstance(rec, dict): continue
        tw = rec.get("transliteratedWords") or []
        wds = rec.get("words") or []
        if len(tw) != len(wds): continue
        for raw in wds:
            if not isinstance(raw, str): continue
            had = DAMAGE in raw
            c = classify(raw)
            fr = c[1] if c[0]=="frac" else (c[1][1] if c[0]=="mixed" and c[1][1] else None)
            if not fr or len(fr) < 2: continue
            multi[fr] += 1
            if not had: multi_undmg[fr] += 1
            uniq = sorted(set(fr), key=ord)
            for i in range(len(uniq)):
                for j in range(i+1, len(uniq)):
                    co[(uniq[i], uniq[j])] += 1
                appears_with[uniq[i]] |= set(u for u in uniq if u != uniq[i])

    print("="*78)
    print("PROBE 2 -- structure of the multi-sign fraction combinations")
    print("="*78)
    print()
    # (2) doublings vs heterogeneous
    doublings = {k:v for k,v in multi.items() if len(set(k))==1}
    hetero    = {k:v for k,v in multi.items() if len(set(k))>1}
    print("Multi-sign tokens: %d distinct, %d total attestations" % (len(multi), sum(multi.values())))
    print("  Homogeneous doublings (X repeated): %d distinct, %d tokens" % (len(doublings), sum(doublings.values())))
    for k,v in sorted(doublings.items(), key=lambda kv:-kv[1]):
        print("     %-26s n=%d  (=%d x %s)" % (names(k), v, len(k), names(k[:1])))
    print("  Heterogeneous combinations (>=2 distinct signs): %d distinct, %d tokens" % (len(hetero), sum(hetero.values())))
    print()
    # (3) additive sums
    print("--- ADDITIVE SUM of each multi-sign token under editor+R507 values ---")
    print("(sum in (0,1)? ; matches a genuine precomposed decimal?)")
    for k,v in sorted(multi.items(), key=lambda kv:(-kv[1], names(kv[0]))):
        vals = [ED.get(ch) for ch in k]
        if all(x is not None for x in vals):
            s = sum(vals, Fraction(0))
            ok = "<1" if s < 1 else ">=1 (NOT a proper fraction!)"
            print("  %-30s n=%-3d sum=%-6s %s" % (names(k), v, str(s), ok))
        else:
            miss = [names(ch) for ch in set(k) if ED.get(ch) is None]
            print("  %-30s n=%-3d sum=?     (no value for %s)" % (names(k), v, ",".join(miss)))
    print()
    # (4) adjacency
    print("--- WHICH SIGNS COMBINE WITH WHICH (distinct-sign co-occurrence) ---")
    allsigns = sorted(appears_with, key=ord)
    for g in sorted(appears_with, key=lambda s:-len(appears_with[s])):
        partners = sorted(appears_with[g], key=ord)
        print("  %-10s combines with %d others: %s" % (names(g), len(partners),
              ", ".join(names(p) for p in partners)))
    print()
    print("--- Most frequent heterogeneous PAIRS ---")
    for (a,b),n in co.most_common(20):
        print("  %-10s + %-10s : %d" % (names(a), names(b), n))
    print()
    # (5) editor value series
    print("--- EDITOR single-sign value series (external) ---")
    series = sorted(set(ED.values()))
    print("  values:", [str(x) for x in series])
    print("  largest:", str(max(ED.values())), " smallest:", str(min(ED.values())))

if __name__ == "__main__":
    main()
