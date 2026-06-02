"""Probe: learn the exact id/side encoding for two-sided LinA tablets.

We want to know:
  - what the inscription-id strings look like (HT122a / HT122b? recto/verso?)
  - which fields hold the id, transliteration, site, support
  - how to PAIR the two sides of one physical tablet
  - guard against a/b/c/d multi-fragment vs true recto-verso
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

print("type(data) =", type(data).__name__, "  len =", len(data))

# sample one record's keys
first_key = next(iter(data))
print("\nfirst key:", repr(first_key))
print("first record keys:", list(data[first_key].keys()))

# dump the HT122 family completely (the R459 cross-side case)
print("\n" + "=" * 70)
print("HT122 family (raw)")
print("=" * 70)
for k, v in data.items():
    if isinstance(v, dict):
        # try a few likely id fields
        idval = v.get("id") or v.get("name") or v.get("inscriptionId") or k
        if isinstance(idval, str) and idval.upper().startswith("HT122"):
            print("\n--- dict-key=%r ---" % k)
            for fk, fv in v.items():
                if fk in ("transliteratedWords",):
                    print("  %s (len %d): %r" % (fk, len(fv) if hasattr(fv, "__len__") else -1, fv))
                else:
                    sv = repr(fv)
                    print("  %s: %s" % (fk, sv[:200]))

# what field actually holds the id? compare dict key to candidate fields
print("\n" + "=" * 70)
print("Which field == dict key?")
print("=" * 70)
sample = list(data.items())[:5]
for k, v in sample:
    if isinstance(v, dict):
        print("key=%r  id=%r  name=%r" % (k, v.get("id"), v.get("name")))

# enumerate the trailing-letter pattern over ALL ids
print("\n" + "=" * 70)
print("Trailing-suffix patterns across all ids")
print("=" * 70)
suffix_counter = Counter()
# pattern: a base like 'HT122' followed by trailing lowercase letters / greek?
# We'll capture the trailing alpha run after the last digit.
pat = re.compile(r"^(.*?\d)([a-zA-Zα-ω]+)$")
sided = defaultdict(list)   # stem -> list of (full_id, suffix)
for k, v in data.items():
    if not isinstance(v, dict):
        continue
    iid = k  # we will confirm key==id below
    m = pat.match(iid)
    if m:
        stem, suf = m.group(1), m.group(2)
        suffix_counter[suf] += 1
        sided[stem].append((iid, suf))

print("\nTrailing-suffix value counts (top 40):")
for suf, n in suffix_counter.most_common(40):
    print("  suffix=%-8r  count=%d" % (suf, n))

# How many physical 'stems' have >1 side, and what suffix sets do they carry?
print("\n" + "=" * 70)
print("Stems with multiple sides/fragments (suffix-set distribution)")
print("=" * 70)
setcount = Counter()
multi = {s: v for s, v in sided.items() if len(v) > 1}
for stem, lst in multi.items():
    sufs = tuple(sorted(s for _, s in lst))
    setcount[sufs] += 1
for sufs, n in setcount.most_common(40):
    print("  suffix-set=%-28r  #stems=%d" % (sufs, n))

print("\n#stems with >1 side/fragment:", len(multi))
print("#total ids with a trailing-alpha suffix:", sum(suffix_counter.values()))

# show 12 example multi-side stems with their support types
print("\n" + "=" * 70)
print("Example multi-side stems (12) with support + site")
print("=" * 70)
shown = 0
for stem, lst in sorted(multi.items()):
    print("\nstem=%r" % stem)
    for iid, suf in sorted(lst):
        rec = data[iid]
        tw = rec.get("transliteratedWords") or []
        print("   id=%-12r suf=%-4r support=%-22r site=%-10r n_tok=%d"
              % (iid, suf, (rec.get("support") or "")[:22],
                 rec.get("site"), len(tw)))
    shown += 1
    if shown >= 12:
        break

# inspect support-type vocabulary
print("\n" + "=" * 70)
print("Support-type vocabulary (top 25)")
print("=" * 70)
sup = Counter((v.get("support") or "") for v in data.values() if isinstance(v, dict))
for s, n in sup.most_common(25):
    print("  %-40r %d" % (s[:40], n))
