"""Probe 2: nail down the pairing rule + distinguish true recto-verso (a/b, r/v)
from multi-fragment joins (a..f, ja/jb, etc).

Questions:
  - For 'a','b','c' stems: do c/d look like THIRD sides, or join-fragments?
    (A tablet has at most 2 inscribed faces; c/d are almost always separate
     fragments of the same tablet number, or edges.)
  - Are paired sides always same site / same support / same scribe / same
    GORILA page (imageRightsURL)?  That confirms they are ONE physical object.
  - How many a/b (+r/v) TABLET pairs where BOTH sides are 'Tablet'?
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

pat = re.compile(r"^(.*?\d)([a-zA-Zα-ω]+)$")
sided = defaultdict(dict)   # stem -> {suffix: id}
for k, v in data.items():
    if not isinstance(v, dict):
        continue
    m = pat.match(k)
    if m:
        stem, suf = m.group(1), m.group(2)
        sided[stem][suf] = k

# 1) Inspect every stem that has a 'c' (third element) -- show all members
print("=" * 70)
print("Stems that include a 'c' suffix -- are c/d sides or join-fragments?")
print("=" * 70)
for stem, d in sorted(sided.items()):
    if "c" in d:
        print("\nstem=%r members=%s" % (stem, sorted(d.keys())))
        for suf in sorted(d.keys()):
            iid = d[suf]
            rec = data[iid]
            print("   %-12r support=%-14r scribe=%-14r page=%-30r"
                  % (iid, (rec.get("support") or "")[:14],
                     (rec.get("scribe") or "")[:14],
                     (rec.get("imageRightsURL") or "")[:30]))

# 2) For the clean a/b pairs: how consistent are site/support/scribe/page?
print("\n" + "=" * 70)
print("Clean a/b pairs: consistency of physical-object metadata")
print("=" * 70)
ab_pairs = []
same_site = same_sup = same_scribe = same_page = 0
both_tablet = 0
for stem, d in sided.items():
    if set(d.keys()) >= {"a", "b"}:
        a, b = data[d["a"]], data[d["b"]]
        ab_pairs.append((stem, d["a"], d["b"]))
        if a.get("site") == b.get("site"):
            same_site += 1
        if a.get("support") == b.get("support"):
            same_sup += 1
        if a.get("scribe") == b.get("scribe"):
            same_scribe += 1
        if a.get("imageRightsURL") == b.get("imageRightsURL"):
            same_page += 1
        if a.get("support") == "Tablet" and b.get("support") == "Tablet":
            both_tablet += 1
n = len(ab_pairs)
print("#stems with both a&b present:", n)
print("  same site   : %d/%d" % (same_site, n))
print("  same support : %d/%d" % (same_sup, n))
print("  same scribe  : %d/%d" % (same_scribe, n))
print("  same GORILA page (imageRightsURL): %d/%d" % (same_page, n))
print("  BOTH sides support=='Tablet' : %d/%d" % (both_tablet, n))

# 3) r/v pair detail
print("\n" + "=" * 70)
print("r/v (recto/verso) pairs")
print("=" * 70)
for stem, d in sided.items():
    if set(d.keys()) >= {"r", "v"}:
        for suf in ("r", "v"):
            rec = data[d[suf]]
            print("  %-10r support=%r site=%r n_tok=%d"
                  % (d[suf], rec.get("support"), rec.get("site"),
                     len(rec.get("transliteratedWords") or [])))

# 4) support breakdown of the TWO-SIDED tablet set (a/b or r/v, both Tablet)
print("\n" + "=" * 70)
print("Two-sided TABLET inventory (both faces support=='Tablet')")
print("=" * 70)
twosided_tablets = []
for stem, d in sided.items():
    keys = set(d.keys())
    pair = None
    if keys >= {"a", "b"}:
        pair = ("a", "b")
    elif keys >= {"r", "v"}:
        pair = ("r", "v")
    if pair:
        ra, rb = data[d[pair[0]]], data[d[pair[1]]]
        if ra.get("support") == "Tablet" and rb.get("support") == "Tablet":
            twosided_tablets.append((stem, d[pair[0]], d[pair[1]]))
print("#two-sided TABLET pairs:", len(twosided_tablets))
# site distribution
sc = Counter(data[a].get("site") for _, a, _ in twosided_tablets)
for s, c in sc.most_common():
    print("   site=%-18r pairs=%d" % (s, c))

# 5) sanity: list every two-sided tablet stem
print("\nAll two-sided TABLET stems:")
print("   " + ", ".join(stem for stem, _, _ in sorted(twosided_tablets)))
