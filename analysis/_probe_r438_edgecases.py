"""Probe: verify MA-RU dual-class, *307 compound, and qty=0 cases for R438."""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def ns(t): return "".join(SUB.get(c,c) for c in t)

# HT117a: is MA-RU here a commodity (TELA) or a PN? Show the line context.
print("HT117a tokens (normalized):")
for t in data["HT117a"]["transliteratedWords"]:
    print("   ", repr(ns(t)))

print("\nHT97a tokens: note *307+*387 (compound) and VIR+KA")
for t in data["HT97a"]["transliteratedWords"]:
    print("   ", repr(ns(t)))

# Count how MA-RU appears across corpus: as bare token vs in ideographic context
maru_ctx = []
for k, rec in data.items():
    if not isinstance(rec, dict): continue
    tw = [ns(x.strip()) if isinstance(x,str) else "" for x in (rec.get("transliteratedWords") or [])]
    for i,t in enumerate(tw):
        if t == "MA-RU":
            nxt = tw[i+1] if i+1 < len(tw) else None
            maru_ctx.append((k, nxt))
print(f"\nMA-RU appears {len(maru_ctx)}x; (tablet, next-token):")
for k,nxt in maru_ctx:
    print(f"    {k}: next={nxt!r}")
