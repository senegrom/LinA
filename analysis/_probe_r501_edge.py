"""Probe: inspect the OTHER-bucket attestations for *411 and *22F to confirm
   the classification edges (411-VS as roundel tag; 22F bare on cult vessels)."""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
raw = json.loads(DATA.read_text(encoding="utf-8"))
SEP = {"", "\n", "\U0001076b", "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈", "|", ":"}


def stars_in(t):
    return set(re.findall(r"\*\d+[A-Za-z]?", t))


for s in ["*411", "*22F", "*323"]:
    print("=" * 60, s)
    for tid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        toks = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
        for i, t in enumerate(toks):
            if t in SEP or s not in stars_in(t):
                continue
            j = i + 1
            while j < len(toks) and (not toks[j] or toks[j] in SEP):
                j += 1
            nxt = toks[j] if j < len(toks) else "<end>"
            print(f"  {tid:10s} {t:22s} next={nxt!r:10s} "
                  f"sup={rec.get('support')!r}")
