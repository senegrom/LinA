"""Probe support types for -JE-final tokens and check A-RE/A-RE-SA-NA family."""
from __future__ import annotations
import json
import sys
import io
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

INSCR_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.load(INSCR_PATH.open(encoding="utf-8"))

# track A-RE family for stem-variant comparison
re_family = ("A-RE", "A-RE-SA-NA", "A-RE-SA", "A-RE-NE", "RE-SA")
for fam in re_family + ("A-RE-SA-NA", "A-TA-NA", "A-TA-NA-TE", "A-TA-NA-JE"):
    pass

prefixes_to_track = ["A-RE", "A-TA-NA"]
matches = defaultdict(list)

for tab_id, entry in data.items():
    if not isinstance(entry, dict):
        continue
    site = entry.get("site") or "?"
    support = entry.get("support") or "?"
    tw = entry.get("transliteratedWords") or []
    for w in tw:
        s = str(w).strip()
        if s in ("A-RE", "A-RE-SA-NA", "A-RE-SA", "A-RE-NE",
                 "A-TA-NA", "A-TA-NA-JE", "A-TA-NA-TE",
                 "A-JE", "JE", "TA-NA-MA-JE", "RI-TA-JE",
                 "KA-JE", "SE-JE", "*306-TA-JE",
                 "RE-SA", "TA-NA-TE", "TA-NA-TI",
                 "TA-NA-SU-TE-KE"):
            matches[s].append((tab_id, site, support, tw))

for tok in sorted(matches.keys()):
    print(f"\n{tok}:")
    for tab_id, site, support, tw in matches[tok]:
        print(f"  {tab_id:<14s}  site={site:<14s}  support={support:<40s}")
        print(f"     tw={tw}")
