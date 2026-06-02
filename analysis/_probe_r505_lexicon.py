#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check lexicon.json / sequences.json for any independent gloss on the object-class signs,
and look at *401+RU's quantity context (fractions) more closely + *412-VS-VIN ligature meaning."""
import sys, json, re
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path("E:/OneDrive/Coding/LinA")

for fn in ("lexicon.json", "sequences.json", "wordsInCorpus.json"):
    p = ROOT / "data" / "lineara.xyz" / fn
    if not p.exists():
        print(f"-- {fn} MISSING"); continue
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        print(f"-- {fn}: load error {e}"); continue
    print(f"== {fn}: type={type(d).__name__} len={len(d)}")
    # find any entries referencing our signs
    targets = ["*411", "*164", "*322", "*409", "*408", "*417", "VAS", "GAL", "*4"]
    s = json.dumps(d, ensure_ascii=False)
    for t in targets:
        c = s.count(t)
        if c:
            print(f"     contains {t!r}: {c} times")
    # show a sample entry
    if isinstance(d, dict):
        k = next(iter(d))
        print(f"     sample key={k!r} val={json.dumps(d[k], ensure_ascii=False)[:200]}")
    elif isinstance(d, list) and d:
        print(f"     sample[0]={json.dumps(d[0], ensure_ascii=False)[:200]}")
    print()
