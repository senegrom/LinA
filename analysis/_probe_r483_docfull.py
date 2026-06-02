"""
_probe_r483 -- full document dumps for the residue tokens' host inscriptions,
to read off (a) document genre (via R476-style cues) and (b) the within-line
slot (via R478-style PN/COM/CLF/NUM tagging) for each residue attestation.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}


def norm(t):
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


# documents to dump in full
DOCS = ["HT81", "HT132", "HT93a", "ZAZb3", "HT15", "HT140", "HT13", "HT88",
        "KH86", "HT87", "KH79+89", "ARKH1a", "HT141", "PH6", "MA1b", "ZA7b",
        "HSZg1", "ZA10a", "ZA10b", "ZA20", "IOZa12", "SAMWa1", "MAZb8", "PH16b",
        "ARKH6", "PH(?)31b", "HT6b", "HT91"]


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    for d in DOCS:
        v = data.get(d)
        if not isinstance(v, dict):
            print(f"### {d} -- NOT FOUND")
            continue
        tw = v.get("transliteratedWords") or []
        flat = " ".join(t if t != "\n" else "/" for t in tw if isinstance(t, str))
        print(f"### {d}  [{(v.get('site') or '').strip()}/{(v.get('support') or '').strip()}]"
              f"  scribe={(v.get('scribe') or '-').strip()}")
        print(f"    {flat}")
        # translatedWords gloss line if present & aligned
        en = v.get("translatedWords") or []
        if en and len(en) == len(tw):
            gl = " ".join((e if e else "·") if e != "\n" else "/" for e in en)
            print(f"    GLOSS: {gl}")
        print()


if __name__ == "__main__":
    main()
