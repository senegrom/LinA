"""Probe edge-case scribe codes (AR/PS) -> confirm their site, so R420
normalization can fold them onto the canonical site-prefixed hand if and
only if site agrees.  Stdlib only, Python 3.14.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
corpus = json.load(open(DATA, encoding="utf-8"))
TARGET = {"AR Scribe 1", "AR Scribe 2", "PS Scribe 1", "ARKH Scribe 1",
          "H Wc Scribe 54", "KH Wc Scribe 54"}
for k, rec in corpus.items():
    if not isinstance(rec, dict):
        continue
    sc = (rec.get("scribe") or "").strip()
    if sc in TARGET:
        print(f"{k}: scribe={sc!r} site={rec.get('site')!r} "
              f"support={rec.get('support')!r} ctx={rec.get('context')!r}")
