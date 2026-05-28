"""Why do the R364 long metal-object words score low? Inspect tokenisation."""
from __future__ import annotations
import json, re, sys
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
recs = json.loads(DATA.read_text(encoding="utf-8"))
for tid in ["KNZf13","KNZf31","KO(?)Zf2","CR(?)Zf1","ARKHZf9","KNZc7","PLZf1"]:
    r = recs.get(tid)
    if not r:
        print(tid,"NOT FOUND"); continue
    tw = [str(t) for t in r.get("transliteratedWords",[]) if str(t).strip() and str(t)!="\n"]
    # count signs in the longest token
    longest = max(tw, key=lambda x: len(re.split(r"[-+]", x)))
    nsigns = len(re.split(r"[-+]", longest))
    print(f"{tid:10s} support={r.get('support'):14s} ntok(content)={len(tw)} longest={nsigns}signs")
    print(f"    tokens: {tw}")
    print()
