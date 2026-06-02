# -*- coding: utf-8 -*-
"""Probe: (1) what drives Malia 'textile' enrichment; (2) HT/KH nodule-vs-roundel
balance; (3) sanity on TEL/TELA matching."""
import json
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import importlib.util
spec = importlib.util.spec_from_file_location(
    "r482", "E:/OneDrive/Coding/LinA/analysis/r482_per_site_archive_profiles.py")
r482 = importlib.util.module_from_spec(spec)
# prevent main() from running on import: it only runs under __main__, safe
spec.loader.exec_module(r482)

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(CORPUS, encoding="utf-8") as fh:
    raw = json.load(fh)

# 1. Malia textile-touching docs: what tokens trigger the 'textile' group?
print("=== MALIA: tokens mapping to commodity-group 'textile' ===")
for rid, rec in raw.items():
    if (rec.get("site") or "").strip() != "Malia":
        continue
    toks = r482.content_tokens(rec)
    trig = [(t, r482.commodity_base(t)) for t in toks
            if r482.commodity_group(t) == "textile"]
    if trig:
        print("  %-10s support=%-22s %s" % (rid, rec.get("support"), trig))

# 2. HT vs Khania nodule/roundel raw balance + what genres roundels at HT get
print("\n=== HT vs KHANIA sealing instrument balance ===")
for site in ("Haghia Triada", "Khania"):
    nod = rnd = seal = 0
    for rid, rec in raw.items():
        if (rec.get("site") or "").strip() != site:
            continue
        sl = (rec.get("support") or "").strip().lower()
        if sl == "nodule":
            nod += 1
        elif sl == "roundel":
            rnd += 1
        elif sl == "sealing":
            seal += 1
    print("  %-16s nodule=%d roundel=%d sealing=%d  nod/rnd ratio=%.2f"
          % (site, nod, rnd, seal, (nod / rnd if rnd else float('inf'))))

# 3. TEL/TELA over-match sanity: which tokens corpus-wide map to textile, and
#    are any of them NOT genuine cloth (e.g. a PN like TE-... wrongly caught)?
print("\n=== CORPUS-WIDE 'textile'-group tokens (distinct, with count) ===")
tex = Counter()
for rid, rec in raw.items():
    for t in r482.content_tokens(rec):
        if r482.commodity_group(t) == "textile":
            tex[r482.normsub(t)] += 1
for t, c in tex.most_common():
    print("  %-16s %d   base=%s" % (t, c, r482.commodity_base(t)))

# 4. aromatic-group tokens (Khania driver) sanity
print("\n=== CORPUS-WIDE 'aromatic'-group tokens (distinct, count) ===")
aro = Counter()
arо_sites = defaultdict(Counter)
for rid, rec in raw.items():
    s = (rec.get("site") or "").strip()
    for t in r482.content_tokens(rec):
        if r482.commodity_group(t) == "aromatic":
            aro[r482.normsub(t)] += 1
            arо_sites[r482.normsub(t)][s] += 1
for t, c in aro.most_common():
    print("  %-16s %d   sites=%s" % (t, c, dict(arо_sites[t].most_common(4))))

# 5. Zakros grain/wine driver (3.7x grain, 4.0x wine) - small N, verify
print("\n=== ZAKROS grain/oil/wine-group tokens ===")
for rid, rec in raw.items():
    if (rec.get("site") or "").strip() != "Zakros":
        continue
    toks = r482.content_tokens(rec)
    trig = [(t, r482.commodity_group(t)) for t in toks
            if r482.commodity_group(t) in ("grain", "oil", "wine")]
    if trig:
        print("  %-10s support=%-14s %s" % (rid, rec.get("support"), trig))
