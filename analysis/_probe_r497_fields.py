"""Probe: confirm inscriptions.json fields, the type/freq build, hapax counts,
and the R464 numeral guard before building r497."""
import sys, json, re
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(CORPUS, encoding="utf-8"))
recs = [v for v in raw.values() if isinstance(v, dict)]
print("N dict records:", len(recs))

# field census
keys = Counter()
for r in recs:
    for k in r.keys():
        keys[k] += 1
print("field presence (top):", keys.most_common())

# sample a few records
ks = list(raw.keys())
for k in ks[:3]:
    e = raw[k]
    print("---", k)
    print("  site:", repr(e.get("site")))
    print("  support:", repr(e.get("support")))
    print("  transliteratedWords:", e.get("transliteratedWords"))
    print("  words:", repr(e.get("words"))[:120])

# distinct site / support values
sites = Counter((r.get("site") or "?") for r in recs)
sups = Counter((r.get("support") or "?") for r in recs)
print("\nN distinct sites:", len(sites))
print("top sites:", sites.most_common(12))
print("\nN distinct supports:", len(sups))
print("top supports:", sups.most_common(20))

# R464 numeral guard test -- show some tokens that look numeric / starred / subscript
SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm(t): return "".join(SUB.get(c,c) for c in (t or "")).strip()
all_toks = Counter()
for r in recs:
    for w in (r.get("transliteratedWords") or []):
        if isinstance(w, str):
            all_toks[w] += 1
print("\nN distinct raw token strings:", len(all_toks))
print("N total token occ:", sum(all_toks.values()))
# show tokens containing subscripts, *, digits
sub_ex = [t for t in all_toks if any(c in SUB for c in t)][:15]
print("subscript-bearing examples:", sub_ex)
star_ex = [t for t in all_toks if "*" in t][:15]
print("star examples:", star_ex)
digit_ex = [t for t in all_toks if re.search(r"\d", norm(t)) and "*" not in t][:25]
print("digit-bearing (norm, non-star) examples:", digit_ex)
# pure numeric
pure_num = [t for t in all_toks if re.fullmatch(r"\d+", t.strip())][:15]
print("pure-numeric examples:", pure_num)
