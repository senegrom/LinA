"""Probe: locate each R446 opaque target's attestations + immediate context.

Goal: confirm normalisation (subscripts), counts, and show the raw token
neighbourhood (preceding/following token, numeral adjacency, line structure)
so the main script's adjacency logic is correct.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
d = json.loads(DATA.read_text(encoding="utf-8"))

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in (t or ""))


TARGETS = ["I-RA2", "A-SE", "JA-SA", "*324-DI-RA", "PA-DE", "U-*325-ZA",
           "U-*34-SI", "PA3-NI-NA", "TE-TU", "TE-RI", "RE-ZA", "A-RA",
           "A-RI", "SI-PI-KI"]

# Build normalised frequency to confirm counts.
freq = Counter()
where = defaultdict(list)
for k, e in d.items():
    if not isinstance(e, dict):
        continue
    tw = e.get("transliteratedWords") or []
    site = (e.get("site") or "").strip()
    name = (e.get("name") or k).strip()
    for i, ww in enumerate(tw):
        if not isinstance(ww, str):
            continue
        nt = norm(ww.strip())
        if nt in TARGETS:
            freq[nt] += 1
            where[nt].append((name, site, i))

print("TARGET COUNTS (normalised over transliteratedWords):")
for t in TARGETS:
    print(f"  {t:<14} {freq.get(t,0):>3}   sites={Counter(s for _,s,_ in where[t])}")
print()

# Show neighbourhoods for a sample of targets.
DIVIDER = {"𐄁", "\n", "—"}


def is_num(tok):
    s = (tok or "").strip()
    if not s:
        return False
    if re.match(r"^\d+([.,]\d+)?$", s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s:
        return True
    return False


for t in TARGETS:
    print(f"=== {t} ({freq.get(t,0)}x) ===")
    for k, e in d.items():
        if not isinstance(e, dict):
            continue
        tw = e.get("transliteratedWords") or []
        name = (e.get("name") or k).strip()
        for i, ww in enumerate(tw):
            if isinstance(ww, str) and norm(ww.strip()) == t:
                lo = max(0, i - 4)
                hi = min(len(tw), i + 5)
                ctx = []
                for j in range(lo, hi):
                    tok = tw[j]
                    mark = ">>" if j == i else ""
                    ctx.append(f"{mark}{tok!r}")
                print(f"  [{name}/{(e.get('support') or '')[:6]}] " + " ".join(ctx))
    print()
