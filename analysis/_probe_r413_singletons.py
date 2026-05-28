"""Check singleton-family libation attestations + line structure to decide
inclusion + whether split-deity fragments are on same line."""
from __future__ import annotations
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

CHECK = ["IOZa14", "IOZa15", "IOZb10", "PKZa4", "PKZa10", "KHZc106",
         "APZa2", "IOZa16", "PKZa11", "PKZa12", "IOZa9", "PKZa27",
         "PKZa8", "PSZa2", "IOZa6", "KOZa1"]
for cid in CHECK:
    e = INSCR.get(cid)
    if not e:
        print(f"{cid}: NOT FOUND")
        continue
    print(f"\n{cid} [{e.get('site')}/{e.get('support')}]")
    print(f"  raw tw: {e.get('transliteratedWords')}")
