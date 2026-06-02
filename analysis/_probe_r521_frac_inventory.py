"""R521 PROBE -- inventory every fraction-bearing token in the corpus.

Goal: see EXACTLY which fraction-sign combinations (single + multi-sign
ligatures) are attested, how often, on which support/commodity, and what
editorial decimal (if any) aligns to each.  Pure description; no value asserted.
"""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

DAMAGE = "\U0001076b"
AEGEAN_NUM = set(range(0x10107, 0x1012B))
FRAC_LO, FRAC_HI = 0x10740, 0x1075F

def is_frac_cp(cp): return FRAC_LO <= cp <= FRAC_HI
def strip_damage(w): return w.replace(DAMAGE, "") if isinstance(w, str) else w
def names(g): return "+".join("U+%05X" % ord(c) for c in g)

def classify(w):
    """('frac', tuple_of_frac_chars) | ('int',v) | ('mixed',(iv,fr)) | ('other',)"""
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

    # combination -> Counter of (editorial decimal) ; tablets ; support types ; damaged?
    combo_dec = defaultdict(Counter)
    combo_tablets = defaultdict(set)
    combo_support = defaultdict(Counter)
    combo_n = Counter()
    combo_n_undmg = Counter()
    single_freq = Counter()
    multi_combos = set()

    for tid, rec in data.items():
        if not isinstance(rec, dict): continue
        tw = rec.get("transliteratedWords") or []
        wds = rec.get("words") or []
        sup = (rec.get("support") or "").strip()
        if len(tw) != len(wds): continue
        for dec, raw in zip(tw, wds):
            if not isinstance(raw, str): continue
            had_dmg = DAMAGE in raw
            c = classify(raw)
            frac = None
            if c[0] == "frac":
                frac = c[1]
            elif c[0] == "mixed" and c[1][1]:
                frac = c[1][1]   # the fraction component of a mixed token
            if frac is None:
                continue
            key = frac
            combo_n[key] += 1
            if not had_dmg: combo_n_undmg[key] += 1
            combo_dec[key][dec if isinstance(dec, str) else repr(dec)] += 1
            combo_tablets[key].add(tid)
            combo_support[key][sup.split(",")[0] if sup else "(none)"] += 1
            if len(frac) == 1:
                single_freq[frac[0]] += 1
            else:
                multi_combos.add(key)

    print("="*78)
    print("R521 PROBE -- ALL fraction-bearing tokens (single + multi-sign)")
    print("="*78)
    print("records:", len(data))
    print()
    print("Distinct single signs:", len(single_freq))
    print("Distinct MULTI-sign combinations:", len(multi_combos))
    print()
    print("--- SINGLE SIGNS (freq) ---")
    for g, n in single_freq.most_common():
        decs = combo_dec[(g,)]
        topdec = ", ".join("%r:%d" % (d, c) for d, c in decs.most_common(4))
        print("  %-10s n=%-4d undmg=%-4d  decimals: %s" % (names(g), n, combo_n_undmg[(g,)], topdec))
    print()
    print("--- MULTI-SIGN COMBINATIONS (freq) ---")
    for key in sorted(multi_combos, key=lambda k: -combo_n[k]):
        decs = combo_dec[key]
        topdec = ", ".join("%r:%d" % (d, c) for d, c in decs.most_common(5))
        tabs = ",".join(sorted(combo_tablets[key]))
        print("  %-26s n=%-3d undmg=%-3d" % (names(key), combo_n[key], combo_n_undmg[key]))
        print("      decimals: %s" % topdec)
        print("      tablets : %s" % tabs)
        print("      support : %s" % dict(combo_support[key]))
    print()

if __name__ == "__main__":
    main()
