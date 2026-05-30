"""Probe: for each named candidate *NNN sign, show every token-FORM it appears
in, classified as standalone / syllabic-word / ligature / commodity-host, so
R440's membership criterion (>=2 standalone AND >=2 word-building) is grounded
in real data."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
       "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
WS = {"", "\n", "𐄁", "—", "–", "\U0001076b", "?", " "}


def norm(t):
    return "".join(SUB.get(c, c) for c in t)


NAMED = ["*301", "*304", "*305", "*306", "*307", "*310", "*311", "*312",
         "*118", "*188", "*86", "*22F", "*21F", "*308", "*316", "*309",
         "*317", "*131B", "*131C"]

for sign in NAMED:
    print("=" * 72)
    print("SIGN:", sign)
    forms = Counter()
    for rec in data.values():
        if not isinstance(rec, dict):
            continue
        tw = [norm(str(t).strip()) for t in (rec.get("transliteratedWords") or [])]
        for t in tw:
            if t in WS:
                continue
            if sign in re.findall(r"\*\d+[A-Za-z]?", t) or t == sign:
                # only count if the sign string is genuinely present as a token-part
                parts = re.split(r"[\-\+]", t)
                if sign in [p.strip("[]()?") for p in parts] or t == sign:
                    forms[t] += 1
    # classify each form
    standalone = []
    syllabic = []   # multi-sign hyphen token, other parts syllabic, no '+'/no logo
    ligature = []   # has '+'
    other = []
    SYL = re.compile(r"^[A-Z][A-Z0-9]?[A-Z0-9]?[0-9]?$")
    for f, n in forms.most_common():
        if f == sign:
            standalone.append((f, n))
        elif "+" in f:
            ligature.append((f, n))
        elif "-" in f:
            parts = [p.strip("[]()?") for p in f.split("-")]
            others = [p for p in parts if p != sign]
            syl_others = [p for p in others if SYL.match(p) and not p.startswith("*")
                          and len(p) <= 3]
            if others and len(syl_others) == len(others):
                syllabic.append((f, n))
            else:
                other.append((f, n))
        else:
            other.append((f, n))
    print(f"  STANDALONE  : {standalone}")
    print(f"  SYLLABIC-wd : {syllabic}")
    print(f"  LIGATURE(+) : {ligature}")
    print(f"  OTHER       : {other}")
    print()
