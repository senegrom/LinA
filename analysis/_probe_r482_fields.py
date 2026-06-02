# -*- coding: utf-8 -*-
"""Probe: confirm fields, site vocabulary, support vocabulary, per-site counts."""
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(CORPUS, encoding="utf-8") as fh:
    raw = json.load(fh)

print("TYPE:", type(raw))
recs = list(raw.values())
print("N records:", len(recs))

# field inventory
keys = Counter()
for r in recs:
    if isinstance(r, dict):
        keys.update(r.keys())
print("\nFIELD KEYS (count present):")
for k, c in keys.most_common():
    print("  %-22s %d" % (k, c))

# sample a couple of records
print("\nSAMPLE RECORDS (first 3):")
for rid, r in list(raw.items())[:3]:
    print("  id=%s" % rid)
    for k, v in r.items():
        sv = repr(v)
        if len(sv) > 110:
            sv = sv[:110] + "..."
        print("      %-20s %s" % (k, sv))

# site vocabulary + counts
print("\nSITE vocabulary (count):")
sites = Counter((r.get("site") or "(none)").strip() or "(empty)" for r in recs if isinstance(r, dict))
for s, c in sites.most_common():
    print("  %-28s %d" % (s, c))

# support vocabulary
print("\nSUPPORT vocabulary (count):")
sups = Counter((r.get("support") or "(none)").strip() or "(empty)" for r in recs if isinstance(r, dict))
for s, c in sups.most_common():
    print("  %-34s %d" % (s, c))

# id-prefix vs site cross-check: extract leading letters of id
print("\nID-PREFIX (leading alpha) top 25:")
import re
pref = Counter()
for rid in raw:
    m = re.match(r"^[A-Z]+", rid)
    pref[m.group(0) if m else "(none)"] += 1
for p, c in pref.most_common(25):
    print("  %-10s %d" % (p, c))

# support x site small cross-tab for top sites
print("\nSUPPORT x SITE (top 6 sites):")
top_sites = [s for s, _ in sites.most_common(6)]
from collections import defaultdict
xt = defaultdict(Counter)
for r in recs:
    if not isinstance(r, dict):
        continue
    s = (r.get("site") or "").strip() or "(empty)"
    sup = (r.get("support") or "").strip() or "(empty)"
    if s in top_sites:
        xt[s][sup] += 1
for s in top_sites:
    print("  %s (N=%d):" % (s, sites[s]))
    for sup, c in xt[s].most_common():
        print("       %-34s %d" % (sup, c))
