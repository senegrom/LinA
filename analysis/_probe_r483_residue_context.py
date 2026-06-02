"""
_probe_r483 -- examine each TIER-3 residue token's full attestation context, so
I can design the R483 deep-dive (genre/slot/co-text via R476/R477/R478 tools).

For each residue token, dump every attestation: doc id, site, support, scribe,
and the full line it sits on (with the token marked), plus whether the doc
carries KU-RO/KI-RO/SA-RA2/A-DU and any libation-formula token.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}


def norm(t: str) -> str:
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


NEWLINE = "\n"
CHANCERY = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "A-DU", "SA-RA2", "KU-RO-TU"}
LIB = {"A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "U-NA-KA-NA-SI",
       "I-PI-NA-MA", "SI-RU-TE", "*28B-NU-MA-RE", "JA-SA-MU", "A-TA-I-*301-DE-KA",
       "SA-RA-ME", "DI-DI-KA-SE", "A-SA-MU-NE"}

RESIDUE = ["A-SE", "JA-SA", "U-*34-SI", "PA3-NI-NA", "TE-RI", "RE-ZA", "A-RA",
           "A-RI", "A-MA", "DU-RE-ZA-SE", "SI-KA"]


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == NEWLINE:
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    vals = {k: v for k, v in data.items() if isinstance(v, dict)}

    for tok in RESIDUE:
        nt = norm(tok)
        print("=" * 78)
        print(f"TOKEN: {tok}")
        print("=" * 78)
        atts = []
        for k, v in vals.items():
            tw = v.get("transliteratedWords") or []
            if any(norm(t) == nt for t in tw if isinstance(t, str)):
                atts.append((k, v, tw))
        for k, v, tw in atts:
            site = (v.get("site") or "").strip()
            sup = (v.get("support") or "").strip()
            scr = (v.get("scribe") or "").strip()
            ntoks = {norm(t) for t in tw if isinstance(t, str)}
            chanc = sorted(ntoks & CHANCERY)
            lib = sorted(ntoks & LIB)
            # find the line(s) containing the token
            lines = split_lines([t for t in tw if isinstance(t, str)])
            for ln in lines:
                if any(norm(t) == nt for t in ln):
                    disp = " ".join((">" + t) if norm(t) == nt else t for t in ln)
                    print(f"  [{k}] {site}/{sup} scr={scr or '-'}")
                    print(f"      LINE: {disp}")
                    if chanc:
                        print(f"      doc-chancery: {chanc}")
                    if lib:
                        print(f"      doc-libation: {lib}")
        print()


if __name__ == "__main__":
    main()
