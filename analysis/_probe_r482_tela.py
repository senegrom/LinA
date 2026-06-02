# -*- coding: utf-8 -*-
"""Locate TELA cloth tokens and confirm the HT inf-enrichment edge case."""
import json
import sys
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json",
                     encoding="utf-8"))
docs = Counter()
for rid, rec in raw.items():
    site = (rec.get("site") or "").strip()
    tw = rec.get("transliteratedWords") or []
    if any(isinstance(t, str) and t.startswith("TELA") for t in tw):
        toks = [t for t in tw if isinstance(t, str) and t.startswith("TELA")]
        print(rid, site, toks)
        docs[site] += 1
print("TELA-bearing docs per site:", dict(docs))
