"""Verify site fields are real (not id-fallback garbage)."""
import json, sys
from collections import Counter
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
corpus = json.loads(DATA.read_text(encoding="utf-8"))
# what keys exist?
sample = next(iter(corpus.values()))
print("record keys:", sorted(sample.keys()))
print()
sites = Counter()
no_site = 0
for k, e in corpus.items():
    s = None
    for key in ("site", "findspot", "provenance", "location"):
        v = e.get(key)
        if isinstance(v, str) and v.strip():
            s = v.strip()
            break
    if s is None:
        no_site += 1
    else:
        sites[s] += 1
print(f"records with explicit site field: {sum(sites.values())}, without: {no_site}")
print("top sites:")
for s, n in sites.most_common(20):
    print(f"  {s:<24} {n}")
